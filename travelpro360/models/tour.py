from app import db
from datetime import datetime
import uuid


class Tour(db.Model):
    __tablename__ = "tours"
    id = db.Column(db.String(20), primary_key=True)
    package_id = db.Column(db.String(20), db.ForeignKey("packages.id", ondelete="CASCADE"), nullable=False)
    destination = db.Column(db.String(200), nullable=False)
    departure_date = db.Column(db.String(10), nullable=False)
    return_date = db.Column(db.String(10), nullable=False)
    capacity = db.Column(db.Integer, default=20)
    occupied_seats = db.Column(db.Integer, default=0)
    status = db.Column(db.String(30), default="Planning")  # Planning, Open, Fully Booked, Ongoing, Completed, Cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    package = db.relationship("Package", backref="tours")
    assignments = db.relationship("GuideAssignment", back_populates="tour", cascade="all, delete-orphan")
    bookings = db.relationship("Booking", back_populates="tour")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.id:
            self.id = f"TR{str(uuid.uuid4())[:8].upper()}"

    @property
    def remaining_seats(self):
        return max(0, self.capacity - self.occupied_seats)

    @property
    def is_full(self):
        return self.occupied_seats >= self.capacity

    @property
    def status_color(self):
        return {
            "Planning": "secondary", "Open": "success", "Fully Booked": "warning",
            "Ongoing": "primary", "Completed": "info", "Cancelled": "danger"
        }.get(self.status, "secondary")

    def __repr__(self):
        return f"<Tour id={self.id!r} package={self.package_id} dep={self.departure_date}>"
