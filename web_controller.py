"""Контроллеры MVC: вся логика обработки запросов."""

from customer import Customer, CustomerValidator
from observable_repository import ObservableCustomerRep
from page_model import DetailPageModel, MainPageModel
from web_http import Request, Response
from web_view import AddWindow, DetailWindow, MainWindow, NotFoundWindow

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
        view = MainWindow(
            short_list=self._model.short_list,
            total=self._model.total,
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


class AddController(Controller):
    """Окно добавления: показывает форму и сохраняет новую запись."""

    def __init__(self, repository: ObservableCustomerRep):
        self._repository = repository

    def handle(self, request: Request) -> Response:
        values = {}
        errors = []
        if request.method == "POST":
            values = request.form_dict()
            errors = collect_customer_errors(values)
            if not errors:
                data = dict(values, inn=GENERATED_INN_PLACEHOLDER)
                self._repository.add(Customer(data))
                return Response.redirect("/")
        return Response.html(AddWindow(values, errors).render())
