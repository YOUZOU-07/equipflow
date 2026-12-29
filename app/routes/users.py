from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import select

from .. import db
from ..models import ROLES, User
from ..security import roles_required

bp = Blueprint("users", __name__, url_prefix="/users")


@bp.get("/")
@roles_required("admin")
def index():
    return render_template("users.html", items=db.session.scalars(select(User).order_by(User.name)).all())


@bp.post("/<int:user_id>/role")
@roles_required("admin")
def change_role(user_id):
    user = db.session.get(User, user_id) or abort(404)
    role = request.form.get("role")
    if role not in ROLES or user.id == current_user.id:
        flash("Changement de rôle refusé.", "error")
    else:
        user.role = role
        db.session.commit()
        flash("Rôle mis à jour.", "success")
    return redirect(url_for("users.index"))
