"""Декоратор п. 8 ЛР2: фильтрация и сортировка для файловых репозиториев."""

from typing import List, Optional

from customer import Customer
from customer_query import apply_sort, matches, validate_filter
from customer_rep_decorator import CustomerRepDecorator
from customer_short import CustomerShort


class CustomerRepFileQueryDecorator(CustomerRepDecorator):
    """
    Конкретный декоратор для файловых репозиториев (JSON/YAML).

    Фильтрация и сортировка выполняются в памяти над полным списком
    покупателей, загруженным из файла через оборачиваемый репозиторий.
    """

    def _get_filtered_customers(self, filter_by: Optional[dict]) -> List[Customer]:
        filter_by = validate_filter(filter_by)
        return [
            customer
            for customer in self._wrapped.load_all()
            if matches(customer, filter_by)
        ]

    def _get_filtered_short_list(
        self,
        k: int,
        n: int,
        filter_by: Optional[dict],
        sort_by: Optional[str],
        descending: bool,
    ) -> List[CustomerShort]:
        customers = self._get_filtered_customers(filter_by)
        customers = apply_sort(customers, sort_by, descending)
        return [CustomerShort(customer) for customer in customers[n : n + k]]

    def _get_filtered_count(self, filter_by: Optional[dict]) -> int:
        return len(self._get_filtered_customers(filter_by))
