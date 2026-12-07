"""Контроллеры MVC: вся логика обработки запросов."""

from observable_repository import ObservableCustomerRep
from page_model import DetailPageModel, MainPageModel
from web_http import Request, Response
from web_view import DetailWindow, MainWindow, NotFoundWindow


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
