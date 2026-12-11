"""Fixtures compartides de les proves de BiblioReserva."""
import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    """Aplicació amb una base de dades temporal per a cada test."""
    base_dades = tmp_path / "biblioreserva.db"
    application = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test",
            "DATABASE": str(base_dades),
        }
    )
    yield application


@pytest.fixture
def client(app):
    """Client de proves de Flask."""
    return app.test_client()


@pytest.fixture
def bd_temporal(app):
    """Ruta de la base de dades temporal de la prova."""
    return app.config["DATABASE"]
