from datetime import datetime
from flask_login import UserMixin
from extensions import db

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default="donor")

    donations = db.relationship("Donation", backref="user", lazy=True)
    ngo_requests = db.relationship("NGORequest", backref="user", lazy=True)


class Donation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    food_item = db.Column(db.String(200), nullable=False)
    quantity = db.Column(db.String(50), nullable=False)
    pickup_address = db.Column(db.String(300), nullable=False)
    contact = db.Column(db.String(50), nullable=False)
    pickup_datetime = db.Column(db.DateTime)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)


class NGORequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ngo_name = db.Column(db.String(150), nullable=False)
    ngo_email = db.Column(db.String(150), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    requirement = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
