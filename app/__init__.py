"""Application factory de BiblioReserva."""
import os

from flask import Flask

from . import db
from .routes import bp as routes_bp


def _formatar_data(data_iso):
    """Converteix una data AAAA-MM-DD a format DD/MM/AAAA."""
    parts = (data_iso or "").split("-")
    if len(parts) == 3:
        return f"{parts[2]}/{parts[1]}/{parts[0]}"
    return data_iso


def create_app(config=None):
    """Crea i configura l'aplicació Flask."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY="dev",
        DATABASE=os.path.join(app.instance_path, "biblioreserva.db"),
    )

    if config:
        app.config.update(config)

    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    app.jinja_env.filters["data_cat"] = _formatar_data
    app.register_blueprint(routes_bp)

    return app
