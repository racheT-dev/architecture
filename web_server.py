"""HTTP-сервер без фреймворка: роутер, обработчик и точка входа."""

import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit

from customer_rep_base import CustomerRepBase
from customer_rep_file_decorator import CustomerRepFileQueryDecorator
from observable_repository import ObservableCustomerRep
from page_model import MainPageModel
from web_controller import (
    AddFormController,
    Controller,
    DeleteController,
    DetailController,
    EditFormController,
    MainController,
)
from web_http import Request, Response
from web_view import NotFoundWindow


class Router:
    """Сопоставляет HTTP-запросы контроллерам."""

    def __init__(self) -> None:
        self._routes = {}

    def register(self, method: str, path: str, controller: Controller) -> None:
        self._routes[(method.upper(), path)] = controller

    def dispatch(self, request: Request) -> Response:
        controller = self._routes.get((request.method.upper(), request.path))
        if controller is None:
            return Response.html(NotFoundWindow().render(), status=404)
        return controller.handle(request)


class RequestHandler(BaseHTTPRequestHandler):
    """Превращает HTTP-запрос в объект Request и отправляет Response."""

    router: Router = None
    server_version = "Lab3Web/1.0"

    def do_GET(self) -> None:
        self._handle()

    def do_POST(self) -> None:
        self._handle()

    def _handle(self) -> None:
        request = self._build_request()
        response = self.router.dispatch(request)

        body = response.body.encode("utf-8")
        self.send_response(response.status)
        self.send_header("Content-Type", response.content_type)
        self.send_header("Content-Length", str(len(body)))
        for name, value in response.headers.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def _build_request(self) -> Request:
        parts = urlsplit(self.path)
        length = int(self.headers.get("Content-Length") or 0)
        form = {}
        if length:
            body = self.rfile.read(length).decode("utf-8")
            form = parse_qs(body)
        return Request(
            method=self.command,
            path=parts.path,
            query=parse_qs(parts.query),
            form=form,
        )

    def log_message(self, format: str, *args) -> None:
        sys.stderr.write("[web] " + (format % args) + "\n")


class Application:
    """Точка сборки приложения (composition root)."""

    def __init__(
        self,
        data_path: str = "customers.json",
        host: str = "127.0.0.1",
        port: int = 8000,
    ):
        self.host = host
        self.port = port

        # Модель: репозиторий из ЛР2 (фильтрация/сортировка через декоратор),
        # обёрнутый в Субъект паттерна Наблюдатель
        self.repository = ObservableCustomerRep(
            CustomerRepFileQueryDecorator(CustomerRepBase(data_path))
        )
        self.main_model = MainPageModel(self.repository)

        # Контроллеры
        router = Router()
        router.register("GET", "/", MainController(self.main_model))
        router.register("GET", "/customer", DetailController(self.repository))
        add_controller = AddFormController(self.repository)
        router.register("GET", "/add", add_controller)
        router.register("POST", "/add", add_controller)
        edit_controller = EditFormController(self.repository)
        router.register("GET", "/edit", edit_controller)
        router.register("POST", "/edit", edit_controller)
        router.register("POST", "/delete", DeleteController(self.repository))
        self.router = router

    def create_server(self) -> HTTPServer:
        """Создать HTTP-сервер с настроенным роутером."""
        RequestHandler.router = self.router
        return HTTPServer((self.host, self.port), RequestHandler)

    def run(self) -> None:
        server = self.create_server()
        print(
            f"Сервер запущен: http://{self.host}:{self.port}/ "
            "(Ctrl+C для остановки)"
        )
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nСервер остановлен")
        finally:
            server.server_close()


if __name__ == "__main__":
    Application().run()
