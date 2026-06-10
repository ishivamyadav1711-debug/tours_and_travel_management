from app import db
from datetime import datetime
import uuid


class ActivityLog(db.Model):
    __tablename__ = "activity_logs"
    id = db.Column(db.String(20), primary_key=True)
    action = db.Column(db.String(100), nullable=False)  # e.g. "Booking Created"
    description = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.String(20), db.ForeignKey("users.id"), nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship("User", backref="activity_logs")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.id:
            self.id = f"ACTV{str(uuid.uuid4())[:8].upper()}"

    def __repr__(self):
        return f"<ActivityLog action={self.action!r}>"
