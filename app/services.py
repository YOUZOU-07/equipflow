"""Règles métier / business rules."""
from datetime import datetime

from sqlalchemy import func, select

from . import db
from .models import Equipment, Reservation, Ticket


class BookingError(ValueError):
    pass


def create_reservation(equipment_id, user, start_at, end_at, now=None):
    now = now or datetime.now()
    if end_at <= start_at:
        raise BookingError("La fin doit être après le début.")
    if start_at < now:
        raise BookingError("Impossible de réserver dans le passé.")
    # Verrou de ligne (MySQL) contre les réservations simultanées / row lock
    equipment = db.session.get(Equipment, equipment_id, with_for_update=True)
    if equipment is None or equipment.status != "available":
        raise BookingError("Équipement indisponible.")
    # Chevauchement : début < fin existante ET fin > début existant
    conflict = db.session.scalar(
        select(Reservation.id).where(
            Reservation.equipment_id == equipment_id,
            Reservation.status == "confirmed",
            Reservation.start_at < end_at,
            Reservation.end_at > start_at,
        ).limit(1)
    )
    if conflict:
        raise BookingError("Conflit : ce créneau est déjà réservé.")
    reservation = Reservation(equipment=equipment, user=user, start_at=start_at, end_at=end_at)
    db.session.add(reservation)
    db.session.commit()
    return reservation


def _count_by(column):
    return dict(db.session.execute(select(column, func.count()).group_by(column)).all())


def dashboard_kpis(now=None):
    now = now or datetime.now()
    equipment = _count_by(Equipment.status)
    tickets = _count_by(Ticket.status)
    durations = [
        (t.resolved_at - t.created_at).total_seconds() / 3600
        for t in db.session.scalars(select(Ticket).where(Ticket.resolved_at.is_not(None)))
    ]
    upcoming = db.session.scalar(
        select(func.count()).select_from(Reservation).where(
            Reservation.status == "confirmed", Reservation.end_at >= now
        )
    )
    total = sum(equipment.values())
    return {
        "equipment_total": total,
        "equipment_by_status": equipment,
        "availability_rate": round(100 * equipment.get("available", 0) / total, 1) if total else 0,
        "tickets_by_status": tickets,
        "upcoming_reservations": upcoming,
        "mean_resolution_hours": round(sum(durations) / len(durations), 1) if durations else 0,
    }
