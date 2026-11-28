from datetime import datetime, timezone
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from backend.database import db

def utc_now():
    return datetime.now(timezone.utc)

class User(UserMixin, db.Model):
    __tablename__ = "users"
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=utc_now)
    
    # Relationships
    generations = db.relationship("GenerationHistory", backref="user", cascade="all, delete-orphan", lazy="dynamic")
    favorites = db.relationship("Favorite", backref="user", cascade="all, delete-orphan", lazy="dynamic")

    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "is_admin": self.is_admin,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M") if self.created_at else None
        }


class GenerationHistory(db.Model):
    __tablename__ = "generation_history"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True, index=True)
    session_id = db.Column(db.String(64), nullable=True, index=True) # For guest users
    situation = db.Column(db.String(80), nullable=False, index=True)
    context = db.Column(db.Text, nullable=False)
    tone = db.Column(db.String(50), nullable=False)
    language = db.Column(db.String(30), nullable=False)
    length = db.Column(db.String(30), nullable=False)
    format_type = db.Column(db.String(50), nullable=False, default="WhatsApp Message")
    strength = db.Column(db.String(30), nullable=False, default="Balanced")
    engine_used = db.Column(db.String(40), default="Offline Intelligence Engine")
    responses = db.Column(db.JSON, nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now, index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "situation": self.situation,
            "context": self.context,
            "tone": self.tone,
            "language": self.language,
            "length": self.length,
            "format_type": self.format_type,
            "strength": self.strength,
            "engine_used": self.engine_used,
            "responses": self.responses,
            "created_at": self.created_at.strftime("%b %d, %Y - %I:%M %p") if self.created_at else ""
        }


class Favorite(db.Model):
    __tablename__ = "favorites"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True, index=True)
    session_id = db.Column(db.String(64), nullable=True, index=True)
    situation = db.Column(db.String(80), nullable=False)
    response_text = db.Column(db.Text, nullable=False)
    variation_label = db.Column(db.String(60), nullable=False, default="Generated Excuse")
    tone = db.Column(db.String(50), nullable=True)
    language = db.Column(db.String(30), nullable=True)
    format_type = db.Column(db.String(50), nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now, index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "situation": self.situation,
            "response_text": self.response_text,
            "variation_label": self.variation_label,
            "tone": self.tone,
            "language": self.language,
            "format_type": self.format_type,
            "created_at": self.created_at.strftime("%b %d, %Y - %I:%M %p") if self.created_at else ""
        }


class AnalyticsEvent(db.Model):
    __tablename__ = "analytics_events"

    id = db.Column(db.Integer, primary_key=True)
    event_type = db.Column(db.String(50), nullable=False, default="generation") # generation, transform, translate, copy
    situation = db.Column(db.String(80), nullable=True)
    tone = db.Column(db.String(50), nullable=True)
    language = db.Column(db.String(30), nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now, index=True)
