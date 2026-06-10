from app import db
from datetime import datetime


class Payment(db.Model):
    __tablename__ = "payments"
    METHODS = ["Cash", "Credit Card", "Debit Card", "UPI", "Net Banking", "Cheque"]
    STATUSES = ["Pending", "Completed", "Failed", "Refunded", "Partial"]
    id = db.Column(db.String(20),  primary_key=True)
    booking_id = db.Column(db.String(20),  db.ForeignKey("bookings.id",  ondelete="CASCADE"), nullable=False)
    customer_id = db.Column(db.String(20),  db.ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    discount = db.Column(db.Float, default=0.0)
    tax = db.Column(db.Float, default=0.0)
    net = db.Column(db.Float, nullable=False)
    method = db.Column(db.String(30), default="Cash")
    status = db.Column(db.String(20), default="Pending")
    ref = db.Column(db.String(60))
    refund_amount = db.Column(db.Float, default=0.0)
    refund_date = db.Column(db.DateTime)
    notes = db.Column(db.Text)
    paid_at = db.Column(db.DateTime, default=datetime.utcnow)
    booking = db.relationship("Booking",  back_populates="payment")
    customer = db.relationship("Customer", back_populates="payments")

    @staticmethod
    def compute_net(amount: float, discount: float, tax_rate: float = 9.0) -> dict:
        disc_amt = round(amount * discount / 100, 2) if discount <= 100 else discount
        taxable = amount - disc_amt
        tax_amt = round(taxable * tax_rate / 100, 2)
        net = round(taxable + tax_amt, 2)
        return {"discount_amount": disc_amt, "tax_amount": tax_amt, "net": net}

    def generate_invoice_text(self) -> str:
        sep = "-" * 44
        c = self.customer
        b = self.booking
        return (
            f"\n{'='*44}\n"
            f"       YATRAVERSE — PAYMENT INVOICE\n"
            f"{'='*44}\n"
            f"  Invoice No : {self.id}\n"
            f"  Booking ID : {self.booking_id}\n"
            f"  Customer   : {c.name if c else 'N/A'}\n"
            f"  Package    : {b.package.name if b and b.package else 'N/A'}\n"
            f"  Travel Date: {b.travel_date if b else 'N/A'}\n"
            f"  Persons    : {b.persons if b else 'N/A'}\n"
            f"{sep}\n"
            f"  Base Amount: ₹{self.amount:>10,.2f}\n"
            f"  Discount   : ₹{self.discount:>10,.2f}\n"
            f"  GST (9%)   : ₹{self.tax:>10,.2f}\n"
            f"{sep}\n"
            f"  NET PAYABLE: ₹{self.net:>10,.2f}\n"
            f"{sep}\n"
            f"  Method     : {self.method}\n"
            f"  Status     : {self.status}\n"
            f"  Ref No     : {self.ref or 'N/A'}\n"
            f"  Date       : {str(self.paid_at)[:16]}\n"
            f"{'='*44}\n"
        )

    @property
    def status_color(self):
        return {
            "Completed": "success", "Pending": "warning",
            "Failed": "danger", "Refunded": "info", "Partial": "secondary"
        }.get(self.status, "secondary")

    def __str__(self):
        return f"Payment({self.id}) — ₹{self.net:,.2f} [{self.status}]"

    def __repr__(self):
        return f"<Payment id={self.id!r} net={self.net} status={self.status!r}>"


class Schedule(db.Model):
    __tablename__ = "schedules"
    STATUSES = ["Scheduled", "In Progress", "Completed", "Cancelled", "Delayed"]
    id = db.Column(db.String(20), primary_key=True)
    booking_id = db.Column(db.String(20), db.ForeignKey("bookings.id", ondelete="CASCADE"), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    dep_date = db.Column(db.String(10),  nullable=False)
    dep_from = db.Column(db.String(100), nullable=False)
    arr_at = db.Column(db.String(100))
    return_date = db.Column(db.String(10))
    activities = db.Column(db.Text)
    guide = db.Column(db.String(100))
    guide_contact = db.Column(db.String(20))
    status = db.Column(db.String(30), default="Scheduled")
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    booking = db.relationship("Booking", back_populates="schedule")

    @property
    def status_color(self):
        return {
            "Scheduled": "info", "In Progress": "primary",
            "Completed": "success", "Cancelled": "danger", "Delayed": "warning"
        }.get(self.status, "secondary")

    def __str__(self):
        return f"Schedule({self.id}) — {self.title}"

    def __repr__(self):
        return f"<Schedule id={self.id!r} title={self.title!r}>"
