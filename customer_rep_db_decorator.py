"""Декоратор п. 7 ЛР2: фильтрация и сортировка для репозитория БД."""

from typing import List, Optional, Sequence

from customer import Customer
from customer_query import build_order, build_where
from customer_rep_base import CustomerRepBase
from customer_rep_decorator import CustomerRepDecorator
from customer_short import CustomerShort


class CustomerRepDbQueryDecorator(CustomerRepDecorator):
    """
    Конкретный декоратор для репозитория БД.

    Фильтрация и сортировка транслируются в параметризованный SQL:
    WHERE ... ORDER BY ... LIMIT ... OFFSET ...

    Оборачивает репозиторий, умеющий выполнять запросы к БД
    (метод execute_query, например CustomerRepDbAdapter).
    """

    def __init__(self, wrapped: CustomerRepBase):
        super().__init__(wrapped)
        if not hasattr(wrapped, "execute_query"):
            raise TypeError(
                "CustomerRepDbQueryDecorator требует репозиторий с методом "
                "execute_query (например, CustomerRepDbAdapter)"
            )

    def _get_filtered_short_list(
        self,
        k: int,
        n: int,
        filter_by: Optional[dict],
        sort_by: Optional[str],
        descending: bool,
    ) -> List[CustomerShort]:
        where, params = build_where(filter_by)
        order = build_order(sort_by, descending)

        query = " ".join(
            part
            for part in ("SELECT * FROM customers", where, order, "LIMIT %s OFFSET %s")
            if part
        )
        rows = self._wrapped.execute_query(query, (*params, k, n))
        return [CustomerShort(self._row_to_customer(row)) for row in rows]

    def _get_filtered_count(self, filter_by: Optional[dict]) -> int:
        where, params = build_where(filter_by)
        query = f"SELECT COUNT(*) FROM customers {where}".strip()
        rows = self._wrapped.execute_query(query, tuple(params))
        return rows[0][0] if rows else 0

    @staticmethod
    def _row_to_customer(row: Sequence) -> Customer:
        """Преобразует строку результата SELECT в объект Customer."""
        return Customer(
            {
                "inn": row[0],
                "name": row[1],
                "address": row[2],
                "phone": row[3],
                "contact_person": row[4],
            }
        )
