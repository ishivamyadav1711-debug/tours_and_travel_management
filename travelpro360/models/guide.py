from app import db
from datetime import datetime
import uuid


class Guide(db.Model):
    __tablename__ = "guides"
    id = db.Column(db.String(20), primary_key=True)
    user_id = db.Column(db.String(20), db.ForeignKey("users.id"), nullable=True)
    full_name = db.Column(db.String(100), nullable=False)
    mobile = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    address = db.Column(db.Text)
    city = db.Column(db.String(50))
    state = db.Column(db.String(50))
    languages = db.Column(db.String(200))  # comma separated
    experience_years = db.Column(db.Integer, default=0)
    expertise = db.Column(db.String(200))
    preferred_locations = db.Column(db.String(200))  # comma separated
    gov_id = db.Column(db.String(50))
    license_number = db.Column(db.String(50))
    photo_url = db.Column(db.String(500))
    # Pending Verification, Approved, Rejected, Suspended, Active
    status = db.Column(db.String(30), default="Pending Verification")
    total_tours_assigned = db.Column(db.Integer, default=0)
    tours_completed = db.Column(db.Integer, default=0)
    total_earnings = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    documents = db.relationship("GuideDocument", back_populates="guide", cascade="all, delete-orphan")
    assignments = db.relationship("GuideAssignment", back_populates="guide", cascade="all, delete-orphan")
    availabilities = db.relationship("GuideAvailability", back_populates="guide", cascade="all, delete-orphan")
    ratings = db.relationship("GuideRating", back_populates="guide", cascade="all, delete-orphan")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.id:
            self.id = f"GD{str(uuid.uuid4())[:8].upper()}"

    @property
    def average_rating(self):
        if not self.ratings:
            return 0.0
        return sum(r.rating for r in self.ratings) / len(self.ratings)

    @property
    def status_color(self):
        return {
            "Pending Verification": "warning", "Approved": "primary",
            "Active": "success", "Rejected": "danger", "Suspended": "secondary"
        }.get(self.status, "secondary")


class GuideDocument(db.Model):
    __tablename__ = "guide_documents"
    id = db.Column(db.String(20), primary_key=True)
    guide_id = db.Column(db.String(20), db.ForeignKey("guides.id", ondelete="CASCADE"), nullable=False)
    doc_type = db.Column(db.String(50), nullable=False)  # e.g. "Gov ID", "License", "Certificate"
    file_url = db.Column(db.String(500), nullable=False)
    status = db.Column(db.String(30), default="Pending")
    guide = db.relationship("Guide", back_populates="documents")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.id:
            self.id = f"DOC{str(uuid.uuid4())[:8].upper()}"


class GuideAvailability(db.Model):
    __tablename__ = "guide_availabilities"
    id = db.Column(db.String(20), primary_key=True)
    guide_id = db.Column(db.String(20), db.ForeignKey("guides.id", ondelete="CASCADE"), nullable=False)
    start_date = db.Column(db.String(10), nullable=False)
    end_date = db.Column(db.String(10), nullable=False)
    status = db.Column(db.String(30), default="Available")  # Available, Unavailable, Booked
    guide = db.relationship("Guide", back_populates="availabilities")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.id:
            self.id = f"GAV{str(uuid.uuid4())[:8].upper()}"


class GuideRating(db.Model):
    __tablename__ = "guide_ratings"
    id = db.Column(db.String(20), primary_key=True)
    guide_id = db.Column(db.String(20), db.ForeignKey("guides.id", ondelete="CASCADE"), nullable=False)
    customer_id = db.Column(db.String(20), db.ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    tour_id = db.Column(db.String(20), db.ForeignKey("tours.id", ondelete="SET NULL"), nullable=True)
    rating = db.Column(db.Integer, nullable=False)  # 1 to 5
    review = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    guide = db.relationship("Guide", back_populates="ratings")
    customer = db.relationship("Customer", backref="guide_ratings")
    tour = db.relationship("Tour", backref="guide_ratings")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.id:
            self.id = f"GRT{str(uuid.uuid4())[:8].upper()}"
