"""Données de démonstration / demo seed data."""
import os
from datetime import datetime, timedelta

import click
from flask.cli import with_appcontext
from sqlalchemy import select

from . import db
from .models import Equipment, Reservation, Ticket, User


def seed(password):
    if db.session.scalar(select(User.id).limit(1)):
        return False
    users = {}
    for role, name in (("admin", "Amina Admin"), ("technician", "Tarik Technicien"), ("user", "Yassine Stagiaire")):
        user = User(name=name, email=f"{role}@equipflow.ma", role=role)
        user.set_password(password)
        users[role] = user
    items = [
        Equipment(name="Vidéoprojecteur Epson", category="Audiovisuel", serial_number="VP-001", location="Salle A1"),
        Equipment(name="PC portable Dell", category="Informatique", serial_number="PC-014", location="Labo 2"),
        Equipment(name="Imprimante 3D", category="Atelier", serial_number="I3D-002", location="Atelier", status="maintenance"),
        Equipment(name="Caméra Canon", category="Audiovisuel", serial_number="CAM-007", location="Magasin"),
    ]
    start = (datetime.now() + timedelta(days=1)).replace(hour=9, minute=0, second=0, microsecond=0)
    db.session.add_all([*users.values(), *items])
    db.session.add(Reservation(equipment=items[0], user=users["user"], start_at=start, end_at=start + timedelta(hours=2)))
    db.session.add(Ticket(equipment=items[2], reporter=users["user"], technician=users["technician"],
                          title="Buse bouchée", description="L'impression s'arrête.", priority="high",
                          status="in_progress"))
    db.session.commit()
    return True


@click.command("seed")
@with_appcontext
def seed_command():
    password = os.environ.get("SEED_PASSWORD")
    if not password:
        raise click.ClickException("Définissez SEED_PASSWORD.")
    click.echo("Données créées." if seed(password) else "Base déjà initialisée.")
