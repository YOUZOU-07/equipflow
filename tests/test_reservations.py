from datetime import datetime, timedelta

import pytest

from app import db
from app.models import Equipment, Reservation, User
from app.services import BookingError, create_reservation

START = datetime(2030, 1, 10, 10, 0)


def book(start_hour, end_hour):
    user = db.session.query(User).filter_by(role="user").one()
    return create_reservation(2, user, START.replace(hour=start_hour), START.replace(hour=end_hour))


@pytest.mark.parametrize("hours", [(10, 12), (9, 11), (11, 13), (9, 13)])
def test_overlap_rejected(app, hours):
    book(10, 12)
    with pytest.raises(BookingError):
        book(*hours)


def test_adjacent_slots_allowed(app):
    book(10, 12)
    assert book(12, 13).status == "confirmed"


def test_invalid_dates(app):
    with pytest.raises(BookingError):
        book(12, 10)
    user = db.session.query(User).first()
    past = datetime.now() - timedelta(days=1)
    with pytest.raises(BookingError):
        create_reservation(2, user, past, past + timedelta(hours=1))


def test_maintenance_equipment_rejected(app):
    user = db.session.query(User).first()
    with pytest.raises(BookingError):
        create_reservation(3, user, START, START + timedelta(hours=1))


def test_booking_and_cancel_by_http(client, login):
    login("user")
    data = {"equipment_id": "2", "start_at": "2030-02-01T09:00", "end_at": "2030-02-01T10:00"}
    assert client.post("/reservations/", data=data).status_code == 302
    assert "Conflit" in client.post("/reservations/", data=data).get_data(as_text=True)
    last = db.session.query(Reservation).order_by(Reservation.id.desc()).first()
    client.post(f"/reservations/{last.id}/cancel")
    assert db.session.get(Reservation, last.id).status == "cancelled"
    assert db.session.get(Equipment, 2).status == "available"
    assert "invalides" in client.post("/reservations/", data={}).get_data(as_text=True)
