from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import login_required
from sqlalchemy import or_, select

from .. import db
from ..models import EQUIPMENT_STATUS, Equipment
from ..security import roles_required

bp = Blueprint("equipment", __name__, url_prefix="/equipment")
FIELDS = ("name", "category", "serial_number", "location")


@bp.get("/")
@login_required
def index():
    q = request.args.get("q", "").strip()
    query = select(Equipment).order_by(Equipment.name)
    if q:
        query = query.where(or_(Equipment.name.icontains(q), Equipment.category.icontains(q)))
    return render_template("equipment_list.html", items=db.session.scalars(query).all(), q=q)


def _save(item):
    data = {f: request.form.get(f, "").strip() for f in FIELDS}
    status = request.form.get("status")
    if not all(data.values()) or status not in EQUIPMENT_STATUS:
        flash("Tous les champs sont obligatoires.", "error")
        return False
    duplicate = db.session.scalar(
        select(Equipment.id).where(
            Equipment.serial_number == data["serial_number"], Equipment.id != (item.id or 0)
        )
    )
    if duplicate:
        flash("Ce numéro de série existe déjà.", "error")
        return False
    for field, value in data.items():
        setattr(item, field, value)
    item.status = status
    db.session.add(item)
    db.session.commit()
    flash("Équipement enregistré.", "success")
    return True


@bp.route("/new", methods=["GET", "POST"])
@roles_required("admin")
def create():
    if request.method == "POST" and _save(Equipment()):
        return redirect(url_for("equipment.index"))
    return render_template("equipment_form.html", item=None)


@bp.route("/<int:item_id>/edit", methods=["GET", "POST"])
@roles_required("admin")
def edit(item_id):
    item = db.session.get(Equipment, item_id) or abort(404)
    if request.method == "POST" and _save(item):
        return redirect(url_for("equipment.index"))
    return render_template("equipment_form.html", item=item)


@bp.post("/<int:item_id>/delete")
@roles_required("admin")
def delete(item_id):
    item = db.session.get(Equipment, item_id) or abort(404)
    # On conserve l'historique / keep history: retire instead of delete
    if item.reservations or item.tickets:
        item.status = "retired"
        flash("Équipement retiré (historique conservé).", "success")
    else:
        db.session.delete(item)
        flash("Équipement supprimé.", "success")
    db.session.commit()
    return redirect(url_for("equipment.index"))
