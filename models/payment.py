import uuid
from datetime import datetime


class Payment:
    METHODS = ["Cash", "Credit Card", "Debit Card", "UPI", "Net Banking", "Cheque"]
    STATUSES = ["Pending", "Completed", "Failed", "Refunded", "Partially Refunded"]

    def __init__(
        self,
        payment_id: str,
        booking_id: str,
        customer_id: str,
        amount: float,
        net_amount: float,
        tax_amount: float = 0.0,
        discount_amount: float = 0.0,
        payment_method: str = "Cash",
        payment_status: str = "Pending",
        transaction_ref: str = "",
        refund_amount: float = 0.0,
        refund_date: str = "",
        notes: str = "",
        payment_date: str = None,
    ):
        self.__payment_id: str = payment_id
        self.__booking_id: str = booking_id
        self.__customer_id: str = customer_id
        self.__amount: float = amount
        self.__tax_amount: float = tax_amount
        self.__discount_amount: float = discount_amount
        self.__net_amount: float = net_amount
        self._payment_method: str = payment_method
        self._payment_status: str = payment_status
        self._transaction_ref: str = transaction_ref or f"TXN-{uuid.uuid4().hex[:8].upper()}"
        self._refund_amount: float = refund_amount
        self._refund_date: str = refund_date
        self._notes: str = notes
        self._payment_date: str = payment_date or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @property
    def payment_id(self) -> str:
        return self.__payment_id

    @property
    def booking_id(self) -> str:
        return self.__booking_id

    @property
    def customer_id(self) -> str:
        return self.__customer_id

    @property
    def amount(self) -> float:
        return self.__amount

    @property
    def tax_amount(self) -> float:
        return self.__tax_amount

    @property
    def discount_amount(self) -> float:
        return self.__discount_amount

    @property
    def net_amount(self) -> float:
        return self.__net_amount

    @property
    def payment_method(self) -> str:
        return self._payment_method

    @property
    def payment_status(self) -> str:
        return self._payment_status

    @property
    def transaction_ref(self) -> str:
        return self._transaction_ref

    @property
    def refund_amount(self) -> float:
        return self._refund_amount

    @property
    def payment_date(self) -> str:
        return self._payment_date

    def mark_completed(self) -> None:
        self._payment_status = "Completed"

    def process_refund(self, refund_amount: float) -> None:
        if refund_amount > self.__net_amount:
            raise ValueError("Refund amount cannot exceed payment amount.")
        self._refund_amount = refund_amount
        self._refund_date = datetime.now().strftime("%Y-%m-%d")
        self._payment_status = "Refunded" if refund_amount >= self.__net_amount else "Partially Refunded"

    def generate_invoice(self, customer_name: str = "Customer", booking_ref: str = "") -> str:
        line = "─" * 50
        return (
            f"\n{'═'*50}\n"
            f"       TOUR & TRAVEL MANAGEMENT SYSTEM\n"
            f"              PAYMENT INVOICE\n"
            f"{'═'*50}\n"
            f"  Invoice No   : {self.__payment_id}\n"
            f"  Booking Ref  : {booking_ref or self.__booking_id}\n"
            f"  Customer     : {customer_name}\n"
            f"  Date         : {self._payment_date}\n"
            f"  Txn Ref      : {self._transaction_ref}\n"
            f"{line}\n"
            f"  Base Amount  : ₹{self.__amount:>12,.2f}\n"
            f"  Discount     : ₹{self.__discount_amount:>12,.2f}\n"
            f"  Tax (GST)    : ₹{self.__tax_amount:>12,.2f}\n"
            f"{line}\n"
            f"  NET AMOUNT   : ₹{self.__net_amount:>12,.2f}\n"
            f"{line}\n"
            f"  Method       : {self._payment_method}\n"
            f"  Status       : {self._payment_status}\n"
            f"{'═'*50}\n"
        )

    def to_dict(self) -> dict:
        return {
            "payment_id": self.__payment_id,
            "booking_id": self.__booking_id,
            "customer_id": self.__customer_id,
            "amount": self.__amount,
            "tax_amount": self.__tax_amount,
            "discount_amount": self.__discount_amount,
            "net_amount": self.__net_amount,
            "payment_method": self._payment_method,
            "payment_status": self._payment_status,
            "transaction_ref": self._transaction_ref,
            "refund_amount": self._refund_amount,
            "refund_date": self._refund_date,
            "notes": self._notes,
            "payment_date": self._payment_date,
        }

    def __str__(self) -> str:
        return (
            f"Payment({self.__payment_id}) — Booking:{self.__booking_id} | "
            f"₹{self.__net_amount:,.2f} | {self._payment_method} | {self._payment_status}"
        )

    def __repr__(self) -> str:
        return (
            f"Payment(id={self.__payment_id!r}, booking={self.__booking_id!r}, "
            f"amount={self.__net_amount}, status={self._payment_status!r})"
        )
