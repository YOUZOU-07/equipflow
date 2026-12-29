"""API JSON en lecture seule, documentée dans static/openapi.yaml."""
from flask import Blueprint
from flask_login import login_required
from sqlalchemy import select

from .. import db
from ..models import Equipment
from ..security import roles_required
from ..services import dashboard_kpis

bp = Blueprint("api", __name__, url_prefix="/api")


@bp.get("/equipment")
@login_required
def equipment():
    return [
        {"id": e.id, "name": e.name, "category": e.category, "location": e.location, "status": e.status}
        for e in db.session.scalars(select(Equipment).order_by(Equipment.id))
    ]


@bp.get("/kpis")
@roles_required("admin", "technician")
def kpis():
    return dashboard_kpis()
