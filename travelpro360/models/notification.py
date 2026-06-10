from app import db
from datetime import datetime
import uuid


class Notification(db.Model):
    __tablename__ = "notifications"
    id = db.Column(db.String(20),  primary_key=True)
    user_id = db.Column(db.String(20),  db.ForeignKey("users.id"), nullable=True)  # None means to all admins
    booking_id = db.Column(db.String(20),  db.ForeignKey("bookings.id"), nullable=True)
    notification_type = db.Column(db.String(50),  nullable=False)  # e.g. "Booking Request", "Payment Alert"
    message = db.Column(db.Text,        nullable=False)
    is_read = db.Column(db.Boolean,     default=False)
    created_at = db.Column(db.DateTime,    default=datetime.utcnow)
    # Relationships
    user = db.relationship("User", backref="notifications")
    booking = db.relationship("Booking", backref="notifications")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.id:
            self.id = f"NOTF{str(uuid.uuid4())[:8].upper()}"

    def __repr__(self):
        return f"<Notification type={self.notification_type!r} is_read={self.is_read}>"
