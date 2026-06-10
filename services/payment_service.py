import uuid
from database.db_manager import DatabaseManager
from models.payment import Payment
from models.tour_package import TourPackage
from utils.decorators import log_action
from utils.validators import Validators
from utils.helpers import Helpers

class PaymentService:
    def __init__(self, db: DatabaseManager):
        self._db = db

    def get_all(self, search: str = "") -> list:
        return self._db.get_all_payments(search)

    def get_by_id(self, payment_id: str):
        row = self._db.execute_one("SELECT * FROM payments WHERE payment_id=?", (payment_id,))
        if not row:
            raise LookupError(f"Payment ID '{payment_id}' not found.")
        return row

    def get_by_booking(self, booking_id: str):
        return self._db.get_payment_by_booking(booking_id)

    @log_action("Process Payment")
    def process(self, data: dict) -> str:
        errors = Validators.validate_payment_form(data)
        if errors:
            raise ValueError("\n".join(errors))
        booking = self._db.get_booking_by_id(data["booking_id"])
        if not booking:
            raise LookupError(f"Booking '{data['booking_id']}' not found.")
        if booking["status"] == "Cancelled":
            raise RuntimeError("Cannot process payment for a cancelled booking.")
        amount = float(data["amount"])
        discount = float(data.get("discount_amount", 0.0))
        tax = TourPackage.calculate_tax(amount - discount)
        net = round(amount - discount + tax, 2)
        data["tax_amount"] = tax
        data["net_amount"] = data.get("net_amount") or net
        data["customer_id"] = data.get("customer_id") or booking["customer_id"]
        data["payment_status"] = "Completed"
        data["transaction_ref"] = Helpers.generate_transaction_ref()
        pid = self._db.add_payment(data)
        self._db.execute_write(
            "UPDATE bookings SET status='Confirmed', updated_at=datetime('now') WHERE booking_id=?",
            (data["booking_id"],)
        )
        return pid

    @log_action("Process Refund")
    def refund(self, payment_id: str, refund_amount: float) -> None:
        pay = self.get_by_id(payment_id)
        if pay["payment_status"] == "Refunded":
            raise RuntimeError("Payment has already been refunded.")
        if refund_amount > pay["net_amount"]:
            raise ValueError("Refund amount cannot exceed the payment amount.")
        self._db.process_refund(payment_id, refund_amount)
        self._db.execute_write(
            "UPDATE bookings SET status='Cancelled', updated_at=datetime('now') WHERE booking_id=?",
            (pay["booking_id"],)
        )

    def update(self, payment_id: str, data: dict) -> None:
        self.get_by_id(payment_id)
        self._db.update_payment(payment_id, data)

    def delete(self, payment_id: str) -> None:
        self.get_by_id(payment_id)
        self._db.delete_payment(payment_id)

    def generate_invoice(self, payment_id: str) -> str:
        pay = self.get_by_id(payment_id)
        booking = self._db.get_booking_by_id(pay["booking_id"])
        customer = self._db.get_customer_by_id(pay["customer_id"])
        p = Payment(
            payment_id=pay["payment_id"],
            booking_id=pay["booking_id"],
            customer_id=pay["customer_id"],
            amount=pay["amount"],
            net_amount=pay["net_amount"],
            tax_amount=pay["tax_amount"],
            discount_amount=pay["discount_amount"],
            payment_method=pay["payment_method"],
            payment_status=pay["payment_status"],
            transaction_ref=pay["transaction_ref"],
            payment_date=pay["payment_date"],
        )
        customer_name = customer["name"] if customer else "Unknown"
        return p.generate_invoice(customer_name, pay["booking_id"])

    def get_method_options(self) -> list:
        return Payment.METHODS

    def get_total_revenue(self) -> float:
        row = self._db.execute_one(
            "SELECT SUM(net_amount) FROM payments WHERE payment_status IN ('Completed','Paid')"
        )
        return row[0] or 0.0
    @staticmethod
    def calculate_discount(amount: float, pct: float) -> float:
        return TourPackage.calculate_discount(amount, pct)
    @staticmethod
    def calculate_tax(amount: float) -> float:
        return TourPackage.calculate_tax(amount)
