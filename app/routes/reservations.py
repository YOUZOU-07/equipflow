from datetime import datetime

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import select

from .. import db
from ..models import Equipment, Reservation
from ..services import BookingError, create_reservation

bp = Blueprint("reservations", __name__, url_prefix="/reservations")


@bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    if request.method == "POST":
        try:
            create_reservation(
                int(request.form["equipment_id"]),
                current_user,
                datetime.fromisoformat(request.form["start_at"]).replace(tzinfo=None),
                datetime.fromisoformat(request.form["end_at"]).replace(tzinfo=None),
            )
            flash("Réservation confirmée.", "success")
            return redirect(url_for("reservations.index"))
        except BookingError as error:
            db.session.rollback()
            flash(str(error), "error")
        except (KeyError, ValueError):
            flash("Données invalides.", "error")

    query = select(Reservation).order_by(Reservation.start_at.desc())
    if current_user.role != "admin":
        query = query.where(Reservation.user_id == current_user.id)
    available = select(Equipment).where(Equipment.status == "available").order_by(Equipment.name)
    return render_template(
        "reservations.html",
        items=db.session.scalars(query).all(),
        equipment=db.session.scalars(available).all(),
    )


@bp.post("/<int:item_id>/cancel")
@login_required
def cancel(item_id):
    item = db.session.get(Reservation, item_id) or abort(404)
    if current_user.role != "admin" and item.user_id != current_user.id:
        abort(403)
    item.status = "cancelled"
    db.session.commit()
    flash("Réservation annulée.", "success")
    return redirect(url_for("reservations.index"))
