from app import db
from models.base_person import Person
from datetime import datetime


class Customer(db.Model, Person):
    __tablename__ = "customers"
    id = db.Column(db.String(20),  primary_key=True)
    name = db.Column(db.String(120),  nullable=False)
    email = db.Column(db.String(120),  unique=True, nullable=False)
    phone = db.Column(db.String(20),   nullable=False)
    nationality = db.Column(db.String(50),   default="Indian")
    address = db.Column(db.String(255))
    passport = db.Column(db.String(20))
    dob = db.Column(db.String(10))
    notes = db.Column(db.Text)
    _loyalty_points = db.Column("loyalty_points", db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    bookings = db.relationship("Booking",  back_populates="customer", lazy=True, cascade="all, delete-orphan")
    payments = db.relationship("Payment",  back_populates="customer", lazy=True, cascade="all, delete-orphan")
    _total_customers = 0

    def __init__(self, **kwargs):
        lp = kwargs.pop("loyalty_points", 0)
        db.Model.__init__(self, **kwargs)
        Person.__init__(self, self.name or "", self.email or "", self.phone or "")
        self._loyalty_points = lp
        Customer._total_customers += 1

    @property
    def loyalty_points(self):
        return self._loyalty_points

    def add_loyalty_points(self, pts: int):
        if pts < 0:
            raise ValueError("Points must be positive")
        self._loyalty_points += pts

    def redeem_loyalty_points(self, pts: int):
        if pts > self._loyalty_points:
            raise ValueError("Insufficient loyalty points")
        self._loyalty_points -= pts

    def get_role(self) -> str:
        return "Customer"

    def display_details(self) -> str:
        return (
            f"Customer: {self.name} | Email: {self.email} | "
            f"Phone: {self.phone} | Nationality: {self.nationality} | "
            f"Loyalty Points: {self._loyalty_points}"
        )

    def get_total_bookings(self) -> int:
        return len(self.bookings)

    def get_total_spent(self) -> float:
        return sum(p.net for p in self.payments if p.status == "Completed")

    @classmethod
    def get_total_customers(cls) -> int:
        return cls._total_customers

    @staticmethod
    def validate_phone(phone: str) -> bool:
        return phone.isdigit() and len(phone) >= 10

    def to_dict(self) -> dict:
        return {
            "id": self.id, "name": self.name, "email": self.email,
            "phone": self.phone, "nationality": self.nationality,
            "address": self.address, "passport": self.passport,
            "dob": self.dob, "loyalty_points": self._loyalty_points,
        }

    def __str__(self):
        return f"Customer({self.id}) — {self.name}"

    def __repr__(self):
        return f"<Customer id={self.id!r} name={self.name!r} email={self.email!r}>"

    def __lt__(self, other):
        return self.name < other.name
