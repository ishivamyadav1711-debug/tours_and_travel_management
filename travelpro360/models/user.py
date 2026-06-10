from app import db
from flask_login import UserMixin
from werkzeug.security import check_password_hash
from datetime import datetime


class User(UserMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.String(20), primary_key=True)
    username = db.Column(db.String(80),  unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20),  default="Customer")
    full_name = db.Column(db.String(120))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def is_admin(self) -> bool:
        return self.role == "Admin"

    def is_agent(self) -> bool:
        return self.role == "Agent"

    def __repr__(self):
        return f"<User {self.username} [{self.role}]>"
