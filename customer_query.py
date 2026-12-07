"""Общие параметры фильтрации и сортировки для репозиториев покупателей."""

from typing import Any, Dict, Iterable, List, Optional, Tuple

from customer import Customer

# Поля сущности Customer, по которым разрешено фильтровать и сортировать.
CUSTOMER_FIELDS = ("inn", "name", "address", "phone", "contact_person")

FilterDict = Dict[str, Any]


def validate_filter(filter_by: Optional[FilterDict]) -> FilterDict:
    """Проверяет, что фильтр задан только по существующим полям Customer."""
    if not filter_by:
        return {}

    unknown_fields = set(filter_by) - set(CUSTOMER_FIELDS)
    if unknown_fields:
        raise ValueError(
            f"Неизвестные поля фильтра: {', '.join(sorted(unknown_fields))}. "
            f"Допустимые поля: {', '.join(CUSTOMER_FIELDS)}"
        )
    return dict(filter_by)


def matches(customer: Customer, filter_by: FilterDict) -> bool:
    """Проверяет точное совпадение покупателя фильтру (для файловых репозиториев)."""
    return all(
        getattr(customer, field_name) == value
        for field_name, value in filter_by.items()
    )


def build_where(filter_by: Optional[FilterDict]) -> Tuple[str, List[Any]]:
    """Строит SQL-условие WHERE с плейсхолдерами и список параметров."""
    filter_by = validate_filter(filter_by)
    if not filter_by:
        return "", []

    # Имена полей берутся только из белого списка CUSTOMER_FIELDS,
    # а значения передаются параметрами - SQL-инъекция невозможна.
    conditions = " AND ".join(f"{field_name} = %s" for field_name in filter_by)
    return f"WHERE {conditions}", list(filter_by.values())


def validate_sort(sort_by: Optional[str]) -> Optional[str]:
    """Проверяет поле сортировки."""
    if sort_by is None:
        return None
    if sort_by not in CUSTOMER_FIELDS:
        raise ValueError(
            f"Неизвестное поле сортировки: {sort_by}. "
            f"Допустимые поля: {', '.join(CUSTOMER_FIELDS)}"
        )
    return sort_by


def apply_sort(
    customers: Iterable[Customer],
    sort_by: Optional[str] = None,
    descending: bool = False,
) -> List[Customer]:
    """Сортирует покупателей по выбранному полю (для файловых репозиториев)."""
    sort_by = validate_sort(sort_by)
    customers = list(customers)
    if sort_by is None:
        return customers
    return sorted(
        customers,
        key=lambda customer: getattr(customer, sort_by),
        reverse=descending,
    )


def build_order(sort_by: Optional[str] = None, descending: bool = False) -> str:
    """Строит SQL-фрагмент ORDER BY."""
    sort_by = validate_sort(sort_by)
    if sort_by is None:
        return ""
    direction = "DESC" if descending else "ASC"
    return f"ORDER BY {sort_by} {direction}"
