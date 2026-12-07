# customer_rep_json.py
from customer_rep_base import CustomerRepBase

class CustomerRepJson(CustomerRepBase):
    def __init__(self, filepath: str = "customers.json"):
        super().__init__(filepath)