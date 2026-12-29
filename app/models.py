"""Modèles de données / data models."""
from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from . import db, login_manager

ROLES = ("admin", "technician", "user")
ROLE_LABELS = {"admin": "Administrateur", "technician": "Technicien", "user": "Utilisateur"}
EQUIPMENT_STATUS = {"available": "Disponible", "maintenance": "En maintenance", "retired": "Retiré"}
RESERVATION_STATUS = {"confirmed": "Confirmée", "cancelled": "Annulée"}
TICKET_STATUS = {"open": "Ouvert", "in_progress": "En cours", "resolved": "Résolu"}
PRIORITIES = {"low": "Basse", "medium": "Moyenne", "high": "Haute"}


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="user")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Equipment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(60), nullable=False)
    serial_number = db.Column(db.String(60), unique=True, nullable=False)
    location = db.Column(db.String(80), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="available")
    reservations = db.relationship("Reservation", back_populates="equipment", cascade="all, delete-orphan")
    tickets = db.relationship("Ticket", back_populates="equipment", cascade="all, delete-orphan")


class Reservation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    equipment_id = db.Column(db.Integer, db.ForeignKey("equipment.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    start_at = db.Column(db.DateTime, nullable=False)
    end_at = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="confirmed")
    equipment = db.relationship("Equipment", back_populates="reservations")
    user = db.relationship("User")


class Ticket(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    equipment_id = db.Column(db.Integer, db.ForeignKey("equipment.id"), nullable=False)
    reporter_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    technician_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=False)
    priority = db.Column(db.String(10), nullable=False, default="medium")
    status = db.Column(db.String(20), nullable=False, default="open")
    intervention = db.Column(db.Text, nullable=False, default="")
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)
    resolved_at = db.Column(db.DateTime)
    equipment = db.relationship("Equipment", back_populates="tickets")
    reporter = db.relationship("User", foreign_keys=[reporter_id])
    technician = db.relationship("User", foreign_keys=[technician_id])


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))
