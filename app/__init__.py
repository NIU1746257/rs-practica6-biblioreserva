"""Application factory de BiblioReserva."""
import os

from flask import Flask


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

    @app.route("/")
    def inici():
        """Ruta provisional de la pàgina principal."""
        return "BiblioReserva"

    return app
