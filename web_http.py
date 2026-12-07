"""HTTP-примитивы приложения: запрос и ответ."""

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class Request:
    """Разобранный HTTP-запрос."""

    method: str
    path: str
    query: Dict[str, List[str]] = field(default_factory=dict)
    form: Dict[str, List[str]] = field(default_factory=dict)

    def query_value(self, name: str, default: str = "") -> str:
        values = self.query.get(name)
        return values[0] if values else default

    def form_value(self, name: str, default: str = "") -> str:
        values = self.form.get(name)
        return values[0] if values else default

    def form_dict(self) -> Dict[str, str]:
        return {name: values[0] for name, values in self.form.items() if values}


@dataclass
class Response:
    """HTTP-ответ."""

    status: int = 200
    content_type: str = "text/html; charset=utf-8"
    body: str = ""
    headers: Dict[str, str] = field(default_factory=dict)

    @classmethod
    def html(cls, body: str, status: int = 200) -> "Response":
        return cls(status=status, body=body)

    @classmethod
    def redirect(cls, location: str) -> "Response":
        return cls(status=303, body="", headers={"Location": location})
