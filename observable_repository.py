"""Репозиторий-субъект: уведомляет наблюдателей об изменениях данных."""

from customer import Customer
from customer_rep_base import CustomerRepBase
from customer_rep_decorator import CustomerRepDecorator
from observer import RepositoryEvent, Subject


class ObservableCustomerRep(CustomerRepDecorator, Subject):
    """
    Декоратор репозитория (ЛР2), который дополнительно является
    Субъектом паттерна Наблюдатель: после изменения данных
    уведомляет всех подписанных наблюдателей.
    """

    def __init__(self, wrapped: CustomerRepBase):
        CustomerRepDecorator.__init__(self, wrapped)
        Subject.__init__(self)

    def add(self, customer: Customer) -> None:
        super().add(customer)
        self.notify(RepositoryEvent("added", customer.inn))

    def replace(self, inn: str, new_customer: Customer) -> None:
        super().replace(inn, new_customer)
        self.notify(RepositoryEvent("replaced", new_customer.inn))

    def delete(self, inn: str) -> None:
        super().delete(inn)
        self.notify(RepositoryEvent("deleted", inn))
