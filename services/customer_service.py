from database.db_manager import DatabaseManager
from utils.decorators import log_action
from utils.validators import Validators
from utils.helpers import Helpers


class CustomerService:
    def __init__(self, db: DatabaseManager):
        self._db = db

    @log_action("Get All Customers")
    def get_all(self, search: str = "") -> list:
        return self._db.get_all_customers(search)

    def get_by_id(self, customer_id: str):
        row = self._db.get_customer_by_id(customer_id)
        if not row:
            raise LookupError(f"Customer ID '{customer_id}' not found.")
        return row

    @log_action("Add Customer")
    def add(self, data: dict) -> str:
        errors = Validators.validate_customer_form(data)
        if errors:
            raise ValueError("\n".join(errors))
        existing = self._db.execute_query(
            "SELECT customer_id FROM customers WHERE email=?", (data["email"],)
        )
        if existing:
            raise ValueError(f"A customer with email '{data['email']}' already exists.")
        return self._db.add_customer(data)

    @log_action("Update Customer")
    def update(self, customer_id: str, data: dict) -> None:
        errors = Validators.validate_customer_form(data)
        if errors:
            raise ValueError("\n".join(errors))
        self.get_by_id(customer_id)
        self._db.update_customer(customer_id, data)

    @log_action("Delete Customer")
    def delete(self, customer_id: str) -> None:
        self.get_by_id(customer_id)
        bookings = self._db.get_bookings_by_customer(customer_id)
        active = [b for b in bookings if b["status"] in ("Pending", "Confirmed")]
        if active:
            raise RuntimeError(
                f"Cannot delete customer with {len(active)} active booking(s). "
                "Cancel or complete them first."
            )
        self._db.delete_customer(customer_id)

    def get_booking_history(self, customer_id: str) -> list:
        self.get_by_id(customer_id)
        return self._db.get_bookings_by_customer(customer_id)

    def get_count(self) -> int:
        row = self._db.execute_one("SELECT COUNT(*) FROM customers")
        return row[0] if row else 0
