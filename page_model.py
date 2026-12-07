"""Модели страниц, наблюдающие за репозиторием (паттерн Наблюдатель)."""

from typing import List, Optional

from customer import Customer
from customer_short import CustomerShort
from observable_repository import ObservableCustomerRep
from observer import Observer, RepositoryEvent


class MainPageModel(Observer):
    """
    Модель главной страницы: кэширует краткий список покупателей
    и обновляется при каждом изменении репозитория.
    """

    def __init__(self, repository: ObservableCustomerRep, page_size: int = 5):
        self._repository = repository
        self._page_size = page_size
        self._short_list: List[CustomerShort] = []
        self._total = 0
        self._version = 0
        self._filter_by = {}
        self._repository.attach(self)
        self.refresh()

    def update(self, event: RepositoryEvent) -> None:
        """Реакция на изменение данных в репозитории."""
        self.refresh()

    def apply_query(self, filter_by: Optional[dict] = None) -> None:
        """Применить фильтр и перечитать данные (пункт 6)."""
        self._filter_by = filter_by or {}
        self.refresh()

    def refresh(self) -> None:
        """Перечитать данные из репозитория с учётом фильтра."""
        query = self._filter_by or None
        self._short_list = self._repository.get_k_n_short_list(
            self._page_size, 0, filter_by=query
        )
        self._total = self._repository.get_count(filter_by=query)
        self._version += 1

    @property
    def short_list(self) -> List[CustomerShort]:
        return self._short_list

    @property
    def total(self) -> int:
        return self._total

    @property
    def filter_by(self) -> dict:
        return self._filter_by

    @property
    def version(self) -> int:
        """Версия кэша: увеличивается при каждом обновлении."""
        return self._version


class DetailPageModel(Observer):
    """
    Модель окна подробной информации: подписывается на репозиторий
    и хранит актуальный объект покупателя.
    """

    def __init__(self, repository: ObservableCustomerRep, inn: str):
        self._repository = repository
        self._inn = inn
        self._customer: Optional[Customer] = repository.get_by_id(inn)
        self._repository.attach(self)

    def update(self, event: RepositoryEvent) -> None:
        """Обновить данные, если изменение касается открытого покупателя."""
        if event.inn == self._inn or event.inn is None:
            self._customer = self._repository.get_by_id(self._inn)

    @property
    def customer(self) -> Optional[Customer]:
        return self._customer

    def close(self) -> None:
        """Отписаться от репозитория."""
        self._repository.detach(self)
