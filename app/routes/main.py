from flask import Blueprint, render_template
from flask_login import login_required

from ..services import dashboard_kpis

bp = Blueprint("main", __name__)


@bp.get("/")
@login_required
def dashboard():
    return render_template("dashboard.html", kpis=dashboard_kpis())


@bp.get("/health")
def health():
    return {"status": "ok"}
