from app import db
from datetime import datetime


class Booking(db.Model):
    __tablename__ = "bookings"
    STATUSES = ["Pending", "Confirmed", "Cancelled", "Completed", "On Hold"]
    id = db.Column(db.String(20),  primary_key=True)
    customer_id = db.Column(db.String(20),  db.ForeignKey("customers.id",  ondelete="CASCADE"), nullable=False)
    package_id = db.Column(db.String(20),  db.ForeignKey("packages.id",   ondelete="SET NULL"))
    tour_id = db.Column(db.String(20),  db.ForeignKey("tours.id",      ondelete="SET NULL"))
    hotel_id = db.Column(db.String(20),  db.ForeignKey("hotels.id",     ondelete="SET NULL"))
    transport_id = db.Column(db.String(20),  db.ForeignKey("transports.id", ondelete="SET NULL"))
    travel_date = db.Column(db.String(10),  nullable=False)
    return_date = db.Column(db.String(10))
    persons = db.Column(db.Integer, default=1)
    amount = db.Column(db.Float,   nullable=False)
    status = db.Column(db.String(20), default="Pending")
    notes = db.Column(db.Text)
    booking_date = db.Column(db.String(10))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    customer = db.relationship("Customer",  back_populates="bookings")
    package = db.relationship("Package",   back_populates="bookings")
    tour = db.relationship("Tour",      back_populates="bookings")
    hotel = db.relationship("Hotel",     back_populates="bookings")
    transport = db.relationship("Transport", back_populates="bookings")
    payment = db.relationship("Payment",   back_populates="booking", uselist=False)
    schedule = db.relationship("Schedule",  back_populates="booking", uselist=False)

    def confirm(self):
        if self.status not in ("Pending", "On Hold"):
            raise ValueError(f"Cannot confirm a {self.status} booking")
        self.status = "Confirmed"
        self.updated_at = datetime.utcnow()

    def cancel(self):
        if self.status == "Cancelled":
            raise ValueError("Booking already cancelled")
        self.status = "Cancelled"
        self.updated_at = datetime.utcnow()

    def complete(self):
        if self.status != "Confirmed":
            raise ValueError("Only confirmed bookings can be completed")
        self.status = "Completed"
        self.updated_at = datetime.utcnow()

    @property
    def status_color(self):
        return {
            "Confirmed": "success", "Pending": "warning",
            "Cancelled": "danger", "Completed": "info", "On Hold": "secondary"
        }.get(self.status, "secondary")

    def to_dict(self) -> dict:
        return {
            "id": self.id, "customer_id": self.customer_id,
            "package_id": self.package_id, "hotel_id": self.hotel_id,
            "transport_id": self.transport_id, "travel_date": self.travel_date,
            "return_date": self.return_date, "persons": self.persons,
            "amount": self.amount, "status": self.status,
            "customer_name": self.customer.name if self.customer else "",
            "package_name": self.package.name if self.package else "",
        }

    def __str__(self):
        return f"Booking({self.id}) — {self.customer_id} | {self.status}"

    def __repr__(self):
        return f"<Booking id={self.id!r} status={self.status!r} amount={self.amount}>"
