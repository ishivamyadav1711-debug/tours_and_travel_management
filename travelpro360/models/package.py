from app import db
from datetime import datetime


class Package(db.Model):
    __tablename__ = "packages"
    CATEGORIES = ["Heritage", "Nature", "Beach", "Adventure", "Spiritual", "Luxury", "Budget", "Cultural"]
    id = db.Column(db.String(20),  primary_key=True)
    name = db.Column(db.String(200),  nullable=False)
    destination = db.Column(db.String(200),  nullable=False)
    duration = db.Column(db.Integer,       nullable=False)
    price = db.Column(db.Float,         nullable=False)
    description = db.Column(db.Text)
    inclusions = db.Column(db.Text)
    exclusions = db.Column(db.Text)
    category = db.Column(db.String(50), default="Standard")
    is_active = db.Column(db.Boolean, default=True)
    seasonal = db.Column(db.Boolean, default=False)
    discount = db.Column(db.Float, default=0.0)
    image_url = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    bookings = db.relationship("Booking", back_populates="package", lazy=True)

    @staticmethod
    def calculate_discount(price: float, pct: float) -> float:
        return round(price * pct / 100, 2)

    @staticmethod
    def calculate_tax(amount: float, rate: float = 9.0) -> float:
        return round(amount * rate / 100, 2)

    @staticmethod
    def calculate_total_fare(price: float, discount_pct: float, persons: int) -> dict:
        base = price * persons
        disc_amt = Package.calculate_discount(base, discount_pct)
        taxable = base - disc_amt
        tax = Package.calculate_tax(taxable)
        total = round(taxable + tax, 2)
        return {
            "base": base, "discount_pct": discount_pct,
            "discount_amount": disc_amt, "tax": tax, "total": total,
            "persons": persons
        }

    def final_price(self, persons: int = 1) -> float:
        return Package.calculate_total_fare(self.price, self.discount, persons)["total"]

    def to_dict(self) -> dict:
        return {
            "id": self.id, "name": self.name, "destination": self.destination,
            "duration": self.duration, "price": self.price, "category": self.category,
            "discount": self.discount,
            "is_active": self.is_active, "seasonal": self.seasonal,
            "image_url": self.image_url,
        }

    def __str__(self):
        return f"Package({self.id}) — {self.name} | {self.destination}"

    def __repr__(self):
        return f"<Package id={self.id!r} name={self.name!r} price={self.price}>"
