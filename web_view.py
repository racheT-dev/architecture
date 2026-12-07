"""Классы окон (View): только отрисовка HTML, никакой бизнес-логики."""

import html
from typing import List

from customer import Customer
from customer_short import CustomerShort


class HtmlWindow:
    """Базовое окно: общий HTML-каркас страницы."""

    title = "Покупатели"

    def render(self) -> str:
        return (
            "<!DOCTYPE html>\n"
            '<html lang="ru">\n'
            "<head>\n"
            '    <meta charset="utf-8">\n'
            f"    <title>{html.escape(self.title)}</title>\n"
            "    <style>\n"
            "        body { font-family: sans-serif; margin: 2rem; }\n"
            "        table { border-collapse: collapse; }\n"
            "        th, td { border: 1px solid #999; padding: 0.4rem 0.8rem; }\n"
            "        th { background: #eee; }\n"
            "        .error { color: #b00020; }\n"
            "        form.inline { display: inline; }\n"
            "    </style>\n"
            "</head>\n"
            "<body>\n"
            f"{self.render_body()}\n"
            "</body>\n"
            "</html>"
        )

    def render_body(self) -> str:
        raise NotImplementedError


class MainWindow(HtmlWindow):
    """Главное окно: таблица с краткой информацией о покупателях."""

    title = "Покупатели"

    FIELD_LABELS = {
        "inn": "ИНН",
        "name": "Наименование",
        "address": "Адрес",
        "phone": "Телефон",
        "contact_person": "Контактное лицо",
    }

    def __init__(
        self,
        short_list: List[CustomerShort],
        total: int,
        filter_by: dict = None,
        sort_by: str = None,
        descending: bool = False,
    ):
        self._short_list = short_list
        self._total = total
        self._filter_by = filter_by or {}
        self._sort_by = sort_by or ""
        self._descending = descending

    def _render_query(self) -> str:
        """Форма фильтрации и сортировки (пункты 6-7)."""
        current_field, current_value = next(iter(self._filter_by.items()), ("", ""))
        filter_options = "".join(
            f'<option value="{field}"'
            f'{" selected" if field == current_field else ""}>'
            f"{label}</option>"
            for field, label in self.FIELD_LABELS.items()
        )
        sort_options = '<option value="">(нет)</option>' + "".join(
            f'<option value="{field}"'
            f'{" selected" if field == self._sort_by else ""}>'
            f"{label}</option>"
            for field, label in self.FIELD_LABELS.items()
        )
        asc_selected = "" if self._descending else " selected"
        desc_selected = " selected" if self._descending else ""
        return (
            '    <form method="get" action="/">\n'
            "        Фильтр: "
            f'<select name="filter_field">{filter_options}</select>\n'
            '        <input type="text" name="filter_value" '
            f'value="{html.escape(current_value)}" placeholder="точное значение">\n'
            "        Сортировка: "
            f'<select name="sort_field">{sort_options}</select>\n'
            '        <select name="sort_dir">'
            f'<option value="asc"{asc_selected}>по возрастанию</option>'
            f'<option value="desc"{desc_selected}>по убыванию</option>'
            "</select>\n"
            '        <button type="submit">Применить</button>\n'
            '        <a href="/">Сбросить</a>\n'
            "    </form>"
        )

    def render_body(self) -> str:
        rows = "\n".join(
            "        <tr>"
            f"<td>{html.escape(short.inn)}</td>"
            f"<td>{html.escape(short.name)}</td>"
            "<td>"
            f'<a href="/customer?inn={html.escape(short.inn)}">подробнее</a> '
            f'<a href="/edit?inn={html.escape(short.inn)}">редактировать</a> '
            '<form class="inline" method="post" action="/delete">'
            f'<input type="hidden" name="inn" value="{html.escape(short.inn)}">'
            '<button type="submit">удалить</button>'
            "</form>"
            "</td>"
            "</tr>"
            for short in self._short_list
        )
        if not rows:
            rows = '        <tr><td colspan="3">Записей нет</td></tr>'
        return (
            "    <h1>Покупатели</h1>\n"
            f"{self._render_query()}\n"
            f"    <p>Всего записей: {self._total}</p>\n"
            '    <p><a href="/add">+ Добавить покупателя</a></p>\n'
            "    <table>\n"
            "        <tr><th>ИНН</th><th>Наименование</th><th></th></tr>\n"
            f"{rows}\n"
            "    </table>"
        )


class DetailWindow(HtmlWindow):
    """Окно подробной информации о покупателе (отдельная вкладка)."""

    title = "Покупатель"

    def __init__(self, customer: Customer):
        self._customer = customer

    def render_body(self) -> str:
        customer = self._customer
        return (
            f"    <h1>{html.escape(customer.name)}</h1>\n"
            "    <table>\n"
            f"        <tr><th>ИНН</th><td>{html.escape(customer.inn)}</td></tr>\n"
            f"        <tr><th>Наименование</th><td>{html.escape(customer.name)}</td></tr>\n"
            f"        <tr><th>Адрес</th><td>{html.escape(customer.address)}</td></tr>\n"
            f"        <tr><th>Телефон</th><td>{html.escape(customer.phone)}</td></tr>\n"
            "        <tr><th>Контактное лицо</th>"
            f"<td>{html.escape(customer.contact_person)}</td></tr>\n"
            "    </table>\n"
            '    <p><a href="/">&larr; на главную</a></p>'
        )


class NotFoundWindow(HtmlWindow):
    """Окно ошибки 404."""

    title = "Не найдено"

    def render_body(self) -> str:
        return (
            "    <h1>404 &mdash; не найдено</h1>\n"
            '    <p><a href="/">&larr; на главную</a></p>'
        )


class CustomerFormWindow(HtmlWindow):
    """
    Единое окно формы покупателя (пункт 4).
    Отображение зависит только от переданных данных:
    пустые значения - добавление, заполненные - редактирование.
    """

    def __init__(
        self,
        title: str,
        action: str,
        values: dict = None,
        errors: list = None,
        inn: str = None,
    ):
        self.title = title
        self._action = action
        self._values = values or {}
        self._errors = errors or []
        self._inn = inn

    def render_body(self) -> str:
        errors = "\n".join(
            f'    <p class="error">{html.escape(error)}</p>'
            for error in self._errors
        )
        note = "" if self._inn else "    <p>ИНН будет сформирован автоматически.</p>\n"
        return (
            f"    <h1>{html.escape(self.title)}</h1>\n"
            f"{errors}\n"
            f'    <form method="post" action="{html.escape(self._action)}">\n'
            f"{self._render_inn()}"
            f'{self._field("Наименование", "name")}\n'
            f'{self._field("Адрес", "address")}\n'
            f'{self._field("Телефон", "phone")}\n'
            f'{self._field("Контактное лицо", "contact_person")}\n'
            '        <p><button type="submit">Сохранить</button> '
            '<a href="/">Отмена</a></p>\n'
            "    </form>\n"
            f"{note}"
        )

    def _render_inn(self) -> str:
        if not self._inn:
            return ""
        return (
            "        <input type=\"hidden\" name=\"inn\" "
            f'value="{html.escape(self._inn)}">\n'
            "        <p>ИНН:<br>"
            f'<input type="text" value="{html.escape(self._inn)}" readonly></p>\n'
        )

    def _field(self, label: str, name: str) -> str:
        value = html.escape(self._values.get(name, ""))
        return (
            f"        <p>{label}:<br>"
            f'<input type="text" name="{name}" value="{value}"></p>'
        )
