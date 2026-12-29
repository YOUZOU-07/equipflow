from urllib.parse import urlsplit

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy import select

from .. import db
from ..models import User

bp = Blueprint("auth", __name__)


def _safe_next(target):
    """Évite les redirections ouvertes / blocks open redirects."""
    if not target or "\\" in target or not target.startswith("/"):
        return url_for("main.dashboard")
    parts = urlsplit(target)
    return url_for("main.dashboard") if parts.scheme or parts.netloc else target


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = db.session.scalar(select(User).where(User.email == email))
        if user and user.check_password(request.form.get("password", "")):
            login_user(user)
            return redirect(_safe_next(request.args.get("next")))
        flash("Identifiants incorrects.", "error")
    return render_template("login.html")


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or "@" not in email or len(password) < 8:
            flash("Nom, e-mail valide et mot de passe (8 caractères min.) requis.", "error")
        elif db.session.scalar(select(User).where(User.email == email)):
            flash("Cet e-mail est déjà utilisé.", "error")
        else:
            user = User(name=name[:80], email=email[:120])  # rôle "user" imposé
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            flash("Compte créé, connectez-vous.", "success")
            return redirect(url_for("auth.login"))
    return render_template("register.html")


@bp.post("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))
