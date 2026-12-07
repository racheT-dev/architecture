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

    def __init__(self, short_list: List[CustomerShort], total: int):
        self._short_list = short_list
        self._total = total

    def render_body(self) -> str:
        rows = "\n".join(
            "        <tr>"
            f"<td>{html.escape(short.inn)}</td>"
            f"<td>{html.escape(short.name)}</td>"
            "<td>"
            f'<a href="/customer?inn={html.escape(short.inn)}">подробнее</a> '
            f'<a href="/edit?inn={html.escape(short.inn)}">редактировать</a>'
            "</td>"
            "</tr>"
            for short in self._short_list
        )
        if not rows:
            rows = '        <tr><td colspan="3">Записей нет</td></tr>'
        return (
            "    <h1>Покупатели</h1>\n"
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


class AddWindow(HtmlWindow):
    """Окно добавления покупателя (новая вкладка)."""

    title = "Добавление покупателя"

    def __init__(self, values: dict = None, errors: list = None):
        self._values = values or {}
        self._errors = errors or []

    def render_body(self) -> str:
        errors = "\n".join(
            f'    <p class="error">{html.escape(error)}</p>'
            for error in self._errors
        )
        return (
            "    <h1>Добавление покупателя</h1>\n"
            f"{errors}\n"
            '    <form method="post" action="/add">\n'
            f'{self._field("Наименование", "name", "text")}\n'
            f'{self._field("Адрес", "address", "text")}\n'
            f'{self._field("Телефон", "phone", "text")}\n'
            f'{self._field("Контактное лицо", "contact_person", "text")}\n'
            '        <p><button type="submit">Сохранить</button> '
            '<a href="/">Отмена</a></p>\n'
            "    </form>\n"
            "    <p>ИНН будет сформирован автоматически.</p>"
        )

    def _field(self, label: str, name: str, input_type: str) -> str:
        value = html.escape(self._values.get(name, ""))
        return (
            f"        <p>{label}:<br>"
            f'<input type="{input_type}" name="{name}" value="{value}"></p>'
        )


class EditWindow(HtmlWindow):
    """Окно редактирования покупателя (новая вкладка, поля заполнены)."""

    title = "Редактирование покупателя"

    def __init__(self, inn: str, values: dict = None, errors: list = None):
        self._inn = inn
        self._values = values or {}
        self._errors = errors or []

    def render_body(self) -> str:
        errors = "\n".join(
            f'    <p class="error">{html.escape(error)}</p>'
            for error in self._errors
        )
        return (
            "    <h1>Редактирование покупателя</h1>\n"
            f"{errors}\n"
            '    <form method="post" action="/edit">\n'
            f'        <input type="hidden" name="inn" value="{html.escape(self._inn)}">\n'
            "        <p>ИНН:<br>"
            f'<input type="text" value="{html.escape(self._inn)}" readonly></p>\n'
            f'{self._field("Наименование", "name", "text")}\n'
            f'{self._field("Адрес", "address", "text")}\n'
            f'{self._field("Телефон", "phone", "text")}\n'
            f'{self._field("Контактное лицо", "contact_person", "text")}\n'
            '        <p><button type="submit">Сохранить</button> '
            '<a href="/">Отмена</a></p>\n'
            "    </form>"
        )

    def _field(self, label: str, name: str, input_type: str) -> str:
        value = html.escape(self._values.get(name, ""))
        return (
            f"        <p>{label}:<br>"
            f'<input type="{input_type}" name="{name}" value="{value}"></p>'
        )
