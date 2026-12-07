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
            f'<td><a href="/customer?inn={html.escape(short.inn)}">подробнее</a></td>'
            "</tr>"
            for short in self._short_list
        )
        if not rows:
            rows = '        <tr><td colspan="3">Записей нет</td></tr>'
        return (
            "    <h1>Покупатели</h1>\n"
            f"    <p>Всего записей: {self._total}</p>\n"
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
