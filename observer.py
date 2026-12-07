"""Паттерн Наблюдатель: интерфейсы субъекта и наблюдателя."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional


@dataclass(frozen=True)
class RepositoryEvent:
    """Событие изменения данных в репозитории."""

    action: str  # "added" | "replaced" | "deleted"
    inn: Optional[str] = None


class Observer(ABC):
    """Наблюдатель: получает уведомления об изменениях субъекта."""

    @abstractmethod
    def update(self, event: RepositoryEvent) -> None:
        """Реакция на изменение данных в репозитории."""


class Subject:
    """Субъект: хранит наблюдателей и рассылает им уведомления."""

    def __init__(self) -> None:
        self._observers: List[Observer] = []

    def attach(self, observer: Observer) -> None:
        """Подписать наблюдателя."""
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: Observer) -> None:
        """Отписать наблюдателя."""
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event: RepositoryEvent) -> None:
        """Уведомить всех подписчиков о событии."""
        for observer in list(self._observers):
            observer.update(event)
