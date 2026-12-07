"""Контроллеры MVC: вся логика обработки запросов."""

from customer import Customer, CustomerValidator
from customer_query import CUSTOMER_FIELDS
from observable_repository import ObservableCustomerRep
from page_model import DetailPageModel, MainPageModel
from web_http import Request, Response
from web_view import (
    CustomerFormWindow,
    DetailWindow,
    MainWindow,
    NotFoundWindow,
)

# При добавлении ИНН формирует репозиторий, поэтому для валидации
# остальных полей создаём объект с временным корректным ИНН.
GENERATED_INN_PLACEHOLDER = "0000000000"

FIELD_VALIDATORS = {
    "name": CustomerValidator.validate_name,
    "address": CustomerValidator.validate_address,
    "phone": CustomerValidator.validate_phone,
    "contact_person": CustomerValidator.validate_contact_person,
}


def collect_customer_errors(values: dict) -> list:
    """Проверить поля формы покупателя и вернуть список ошибок."""
    errors = []
    for field_name, validator in FIELD_VALIDATORS.items():
        try:
            validator(values.get(field_name, ""))
        except (ValueError, TypeError) as error:
            errors.append(str(error))
    return errors


class Controller:
    """Базовый контроллер: единый интерфейс обработки запроса."""

    def handle(self, request: Request) -> Response:
        raise NotImplementedError


class MainController(Controller):
    """Главное окно: показывает таблицу краткой информации."""

    def __init__(self, model: MainPageModel):
        self._model = model

    def handle(self, request: Request) -> Response:
        filter_field = request.query_value("filter_field")
        filter_value = request.query_value("filter_value")
        filter_by = (
            {filter_field: filter_value}
            if filter_field in CUSTOMER_FIELDS and filter_value
            else {}
        )
        sort_field = request.query_value("sort_field")
        sort_by = sort_field if sort_field in CUSTOMER_FIELDS else None
        descending = request.query_value("sort_dir") == "desc"

        self._model.apply_query(filter_by, sort_by, descending)
        view = MainWindow(
            short_list=self._model.short_list,
            total=self._model.total,
            filter_by=self._model.filter_by,
            sort_by=self._model.sort_by,
            descending=self._model.descending,
        )
        return Response.html(view.render())


class DetailController(Controller):
    """Окно подробной информации (отдельная вкладка)."""

    def __init__(self, repository: ObservableCustomerRep):
        self._repository = repository
        self._models = {}

    def handle(self, request: Request) -> Response:
        inn = request.query_value("inn")
        model = self._models.get(inn)
        if model is None:
            model = DetailPageModel(self._repository, inn)
            self._models[inn] = model

        if model.customer is None:
            return Response.html(NotFoundWindow().render(), status=404)
        return Response.html(DetailWindow(model.customer).render())


class FormController(Controller):
    """
    Базовый контроллер окна формы (пункт 4).
    Общий сценарий обработки, различия режимов - в наследниках.
    """

    title = "Форма покупателя"
    action = "/"

    def __init__(self, repository: ObservableCustomerRep):
        self._repository = repository

    def handle(self, request: Request) -> Response:
        inn = self.get_inn(request)

        if request.method == "POST":
            values = request.form_dict()
            errors = collect_customer_errors(values)
            if not errors:
                try:
                    self.save(inn, values)
                    return Response.redirect("/")
                except ValueError as error:
                    errors.append(str(error))
            return self.render(inn, values, errors)

        values = self.load_values(inn)
        if values is None:
            return Response.html(NotFoundWindow().render(), status=404)
        return self.render(inn, values)

    def render(self, inn: str, values: dict, errors: list = None) -> Response:
        """Отрисовать единое окно формы с данными текущего режима."""
        view = CustomerFormWindow(
            title=self.title,
            action=self.action,
            values=values,
            errors=errors or [],
            inn=inn or None,
        )
        return Response.html(view.render())

    # --- Шаги, различающиеся в наследниках ---

    def get_inn(self, request: Request) -> str:
        raise NotImplementedError

    def load_values(self, inn: str) -> dict:
        raise NotImplementedError

    def save(self, inn: str, values: dict) -> None:
        raise NotImplementedError


class AddFormController(FormController):
    """Режим добавления: пустая форма, ИНН формирует репозиторий."""

    title = "Добавление покупателя"
    action = "/add"

    def get_inn(self, request: Request) -> str:
        return ""

    def load_values(self, inn: str) -> dict:
        return {}

    def save(self, inn: str, values: dict) -> None:
        data = dict(values, inn=GENERATED_INN_PLACEHOLDER)
        self._repository.add(Customer(data))


class EditFormController(FormController):
    """Режим редактирования: форма заполнена данными из репозитория."""

    title = "Редактирование покупателя"
    action = "/edit"

    def get_inn(self, request: Request) -> str:
        if request.method == "POST":
            return request.form_value("inn")
        return request.query_value("inn")

    def load_values(self, inn: str) -> dict:
        customer = self._repository.get_by_id(inn)
        if customer is None:
            return None
        return {
            field_name: getattr(customer, field_name)
            for field_name in FIELD_VALIDATORS
        }

    def save(self, inn: str, values: dict) -> None:
        self._repository.replace(inn, Customer(values))


class DeleteController(Controller):
    """Удаление записи по ИНН."""

    def __init__(self, repository: ObservableCustomerRep):
        self._repository = repository

    def handle(self, request: Request) -> Response:
        inn = request.form_value("inn")
        try:
            self._repository.delete(inn)
        except ValueError:
            return Response.html(NotFoundWindow().render(), status=404)
        return Response.redirect("/")
