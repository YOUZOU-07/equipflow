"""EquipFlow : fabrique d'application / application factory."""
import os

from flask import Flask, render_template
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_swagger_ui import get_swaggerui_blueprint
from flask_wtf import CSRFProtect

db = SQLAlchemy()
migrate = Migrate()
csrf = CSRFProtect()
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "Veuillez vous connecter."


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY"),
        SQLALCHEMY_DATABASE_URI=os.environ.get("DATABASE_URL", "sqlite:///equipflow.db"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    app.config.update(config or {})
    # Pas de clé par défaut / no hard-coded fallback secret
    if not app.config["SECRET_KEY"]:
        raise RuntimeError("SECRET_KEY manquante : copiez .env.example vers .env")

    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)
    login_manager.init_app(app)

    from .routes import api, auth, equipment, main, reservations, tickets, users
    from .seed import seed_command

    for module in (auth, main, equipment, reservations, tickets, users, api):
        app.register_blueprint(module.bp)
    app.register_blueprint(
        get_swaggerui_blueprint("/api/docs", "/static/openapi.yaml")
    )
    app.cli.add_command(seed_command)

    from . import models

    # Libellés définis une seule fois / single source for labels
    app.jinja_env.globals.update(
        equipment_labels=models.EQUIPMENT_STATUS,
        reservation_labels=models.RESERVATION_STATUS,
        ticket_labels=models.TICKET_STATUS,
        priority_labels=models.PRIORITIES,
        role_labels=models.ROLE_LABELS,
    )

    for code in (403, 404):
        app.register_error_handler(
            code, lambda e: (render_template("error.html", error=e), e.code)
        )
    return app
