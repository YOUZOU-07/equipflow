from datetime import datetime

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import select

from .. import db
from ..models import PRIORITIES, TICKET_STATUS, Equipment, Ticket, User
from ..security import roles_required

bp = Blueprint("tickets", __name__, url_prefix="/tickets")


@bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    if request.method == "POST":
        equipment = db.session.get(Equipment, request.form.get("equipment_id", type=int) or 0)
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        priority = request.form.get("priority")
        if equipment and title and description and priority in PRIORITIES:
            db.session.add(Ticket(equipment=equipment, reporter=current_user, title=title[:120],
                                  description=description, priority=priority))
            db.session.commit()
            flash("Incident signalé.", "success")
            return redirect(url_for("tickets.index"))
        flash("Tous les champs sont obligatoires.", "error")

    query = select(Ticket).order_by(Ticket.created_at.desc())
    if current_user.role == "user":
        query = query.where(Ticket.reporter_id == current_user.id)
    return render_template(
        "tickets.html",
        items=db.session.scalars(query).all(),
        equipment=db.session.scalars(select(Equipment).order_by(Equipment.name)).all(),
        technicians=db.session.scalars(select(User).where(User.role == "technician")).all(),
    )


@bp.post("/<int:item_id>/update")
@roles_required("admin", "technician")
def update(item_id):
    ticket = db.session.get(Ticket, item_id) or abort(404)
    status = request.form.get("status")
    if status not in TICKET_STATUS:
        abort(400)
    if current_user.role == "admin":
        tech = db.session.get(User, request.form.get("technician_id", type=int) or 0)
        ticket.technician = tech if tech and tech.role == "technician" else None
    elif ticket.technician_id not in (None, current_user.id):
        abort(403)
    else:
        ticket.technician = current_user
    ticket.intervention = request.form.get("intervention", "").strip()
    ticket.status = status
    ticket.resolved_at = (ticket.resolved_at or datetime.now()) if status == "resolved" else None
    # L'état de l'équipement suit les tickets / equipment status follows tickets
    equipment = ticket.equipment
    if equipment.status != "retired":
        db.session.flush()
        busy = any(t.status == "in_progress" for t in equipment.tickets)
        equipment.status = "maintenance" if busy else "available"
    db.session.commit()
    flash("Intervention mise à jour.", "success")
    return redirect(url_for("tickets.index"))
