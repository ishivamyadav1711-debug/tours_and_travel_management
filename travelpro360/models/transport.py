from app import db
from datetime import datetime


class Transport(db.Model):
    __tablename__ = "transports"
    TYPES = ["Flight", "Train", "Bus", "Cab", "Ship"]
    id = db.Column(db.String(20),  primary_key=True)
    type = db.Column(db.String(20),  nullable=False)
    operator = db.Column(db.String(100), nullable=False)
    from_loc = db.Column(db.String(100), nullable=False)
    to_loc = db.Column(db.String(100), nullable=False)
    dep_time = db.Column(db.String(10))
    arr_time = db.Column(db.String(10))
    price = db.Column(db.Float, nullable=False)
    total_seats = db.Column(db.Integer, default=40)
    available_seats = db.Column(db.Integer, default=40)
    vehicle_no = db.Column(db.String(30))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    bookings = db.relationship("Booking", back_populates="transport", lazy=True)
    TYPE_ICONS = {
        "Flight": "fa-plane", "Train": "fa-train",
        "Bus": "fa-bus", "Cab": "fa-taxi", "Ship": "fa-ship"
    }

    @property
    def icon(self):
        return self.TYPE_ICONS.get(self.type, "fa-car")

    @property
    def route(self):
        return f"{self.from_loc} → {self.to_loc}"

    def __str__(self):
        return f"Transport({self.id}) — {self.type} | {self.route}"

    def __repr__(self):
        return f"<Transport type={self.type!r} operator={self.operator!r}>"
