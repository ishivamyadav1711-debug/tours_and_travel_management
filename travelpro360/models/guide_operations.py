from app import db
from datetime import datetime
import uuid


class GuideAssignment(db.Model):
    __tablename__ = "guide_assignments"
    id = db.Column(db.String(20), primary_key=True)
    tour_id = db.Column(db.String(20), db.ForeignKey("tours.id", ondelete="CASCADE"), nullable=False)
    guide_id = db.Column(db.String(20), db.ForeignKey("guides.id", ondelete="CASCADE"), nullable=False)
    status = db.Column(db.String(30), default="Assigned")  # Assigned, Completed, Cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    tour = db.relationship("Tour", back_populates="assignments")
    guide = db.relationship("Guide", back_populates="assignments")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.id:
            self.id = f"GAS{str(uuid.uuid4())[:8].upper()}"


class GuidePayment(db.Model):
    __tablename__ = "guide_payments"
    id = db.Column(db.String(20), primary_key=True)
    guide_id = db.Column(db.String(20), db.ForeignKey("guides.id", ondelete="CASCADE"), nullable=False)
    tour_id = db.Column(db.String(20), db.ForeignKey("tours.id", ondelete="SET NULL"), nullable=True)
    amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(30), default="Pending")  # Pending, Approved, Paid
    payment_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    guide = db.relationship("Guide", backref="payments")
    tour = db.relationship("Tour", backref="guide_payments")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.id:
            self.id = f"GPAY{str(uuid.uuid4())[:8].upper()}"
