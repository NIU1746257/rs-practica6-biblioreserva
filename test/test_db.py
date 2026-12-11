"""Proves de la base de dades i de la comanda init-db."""
from app.db import get_db, init_db

SALES_ESPERADES = {"Sala A1", "Sala A2", "Sala B1", "Sala Gran"}


def test_esquema_crea_les_taules(app):
    with app.app_context():
        init_db()
        db = get_db()
        taules = {
            fila["name"]
            for fila in db.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }

    assert {"sala", "estudiant", "reserva"} <= taules


def test_gs_16_init_db_crea_les_sales_exemple(app):
    runner = app.test_cli_runner()

    resultat = runner.invoke(args=["init-db"])

    assert resultat.exit_code == 0
    with app.app_context():
        db = get_db()
        noms = [fila["nom"] for fila in db.execute("SELECT nom FROM sala")]

    assert len(noms) == 4
    assert set(noms) == SALES_ESPERADES


def test_gs_16_init_db_es_idempotent(app):
    runner = app.test_cli_runner()

    runner.invoke(args=["init-db"])
    runner.invoke(args=["init-db"])

    with app.app_context():
        total = get_db().execute("SELECT COUNT(*) FROM sala").fetchone()[0]

    assert total == 4
