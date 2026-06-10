from app import db
from datetime import datetime


class Hotel(db.Model):
    __tablename__ = "hotels"
    id = db.Column(db.String(20),  primary_key=True)
    name = db.Column(db.String(200),  nullable=False)
    location = db.Column(db.String(100),  nullable=False)
    stars = db.Column(db.Integer, default=3)
    price_per_night = db.Column(db.Float,   nullable=False)
    total_rooms = db.Column(db.Integer, default=50)
    available_rooms = db.Column(db.Integer, default=50)
    amenities = db.Column(db.Text)
    contact_email = db.Column(db.String(120))
    contact_phone = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    bookings = db.relationship("Booking", back_populates="hotel", lazy=True)

    @property
    def occupancy_rate(self):
        if self.total_rooms == 0:
            return 0
        return round(((self.total_rooms - self.available_rooms) / self.total_rooms) * 100)

    @property
    def star_display(self):
        return "★" * self.stars + "☆" * (5 - self.stars)

    def __str__(self):
        return f"Hotel({self.id}) — {self.name} | {self.location}"

    def __repr__(self):
        return f"<Hotel name={self.name!r} stars={self.stars}>"
