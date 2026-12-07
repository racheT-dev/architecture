"""Базовый декоратор репозитория покупателей (пп. 7-8 ЛР2)."""

from typing import List, Optional

from customer import Customer
from customer_rep_base import CustomerRepBase
from customer_short import CustomerShort


class CustomerRepDecorator(CustomerRepBase):
    """
    Базовый декоратор (Decorator): оборачивает любой репозиторий
    с интерфейсом CustomerRepBase и делегирует ему все вызовы.

    В методы get_k_n_short_list и get_count добавляются необязательные
    параметры фильтрации и сортировки:
    - filter_by: словарь {поле: значение};
    - sort_by: имя поля сортировки;
    - descending: направление сортировки (True - по убыванию).
    """

    def __init__(self, wrapped: CustomerRepBase):
        # super().__init__() намеренно не вызывается: у декоратора нет
        # собственного файла, вся работа с данными - у оборачиваемого объекта.
        if not isinstance(wrapped, CustomerRepBase):
            raise TypeError("Декоратор требует репозиторий CustomerRepBase")

        self._wrapped = wrapped
        self.filepath = getattr(wrapped, "filepath", None)
        self._format = getattr(wrapped, "_format", None)
        # Общий список объектов: декоратор и оборачиваемый репозиторий
        # должны видеть одни и те же данные.
        self._customers = getattr(wrapped, "_customers", [])

    @property
    def wrapped(self) -> CustomerRepBase:
        """Оборачиваемый (декорируемый) репозиторий."""
        return self._wrapped

    # --- Делегирование базовых операций оборачиваемому объекту ---

    def load_all(self) -> List[Customer]:
        return self._wrapped.load_all()

    def save_all(
        self, target_format: Optional[str] = None, target_filepath: Optional[str] = None
    ) -> None:
        self._wrapped.save_all(target_format, target_filepath)

    def get_by_id(self, inn: str) -> Optional[Customer]:
        return self._wrapped.get_by_id(inn)

    def sort_by_field(self, field_name: str) -> None:
        self._wrapped.sort_by_field(field_name)

    def add(self, customer: Customer) -> None:
        self._wrapped.add(customer)

    def replace(self, inn: str, new_customer: Customer) -> None:
        self._wrapped.replace(inn, new_customer)

    def delete(self, inn: str) -> None:
        self._wrapped.delete(inn)

    # --- Методы с фильтрацией и сортировкой ---

    def get_k_n_short_list(
        self,
        k: int,
        n: int,
        filter_by: Optional[dict] = None,
        sort_by: Optional[str] = None,
        descending: bool = False,
    ) -> List[CustomerShort]:
        """d. Список k элементов начиная с n-го, с фильтром и сортировкой."""
        if filter_by is None and sort_by is None:
            return self._wrapped.get_k_n_short_list(k, n)
        return self._get_filtered_short_list(k, n, filter_by, sort_by, descending)

    def get_count(self, filter_by: Optional[dict] = None) -> int:
        """i. Количество элементов (с учётом фильтра, если он задан)."""
        if filter_by is None:
            return self._wrapped.get_count()
        return self._get_filtered_count(filter_by)

    # --- Точки расширения для конкретных декораторов ---
    # По умолчанию декоратор прозрачен: параметры запроса уходят
    # вложенному репозиторию (декораторы можно наслаивать друг на друга).

    def _get_filtered_short_list(
        self,
        k: int,
        n: int,
        filter_by: Optional[dict],
        sort_by: Optional[str],
        descending: bool,
    ) -> List[CustomerShort]:
        return self._wrapped.get_k_n_short_list(
            k, n, filter_by=filter_by, sort_by=sort_by, descending=descending
        )

    def _get_filtered_count(self, filter_by: Optional[dict]) -> int:
        return self._wrapped.get_count(filter_by=filter_by)
