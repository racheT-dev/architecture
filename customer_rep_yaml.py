# customer_rep_yaml.py
from customer_rep_base import CustomerRepBase


class CustomerRepYaml(CustomerRepBase):
    def __init__(self, filepath: str = "customers.yaml"):
        super().__init__(filepath)
