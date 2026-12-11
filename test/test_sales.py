"""Proves de la gestió de sales (GS-01, GS-02, GS-03)."""
from app.db import get_db, init_db


def _inicia_bd(app):
    with app.app_context():
        init_db()


def test_gs_01_alta_d_una_sala_correcta(app, client):
    _inicia_bd(app)

    resposta = client.post(
        "/sales",
        data={"nom": "Sala C1", "capacitat": "5"},
        follow_redirects=True,
    )
    text = resposta.get_data(as_text=True)

    assert "Sala creada correctament." in text
    assert "Sala C1" in text
    with app.app_context():
        sala = get_db().execute(
            "SELECT capacitat FROM sala WHERE nom = ?", ("Sala C1",)
        ).fetchone()
    assert sala["capacitat"] == 5


def test_gs_02_alta_d_una_sala_amb_nom_repetit(app, client):
    _inicia_bd(app)

    resposta = client.post(
        "/sales",
        data={"nom": "sala a1", "capacitat": "4"},
        follow_redirects=True,
    )
    text = resposta.get_data(as_text=True)

    assert "Ja existeix una sala amb aquest nom." in text
    with app.app_context():
        total = get_db().execute("SELECT COUNT(*) FROM sala").fetchone()[0]
    assert total == 4


def test_gs_03_alta_d_una_sala_amb_capacitat_invalida(app, client):
    _inicia_bd(app)

    resposta = client.post(
        "/sales",
        data={"nom": "Sala C2", "capacitat": "25"},
        follow_redirects=True,
    )
    text = resposta.get_data(as_text=True)

    assert "La capacitat ha de ser un nombre enter entre 1 i 20." in text
    with app.app_context():
        sala = get_db().execute(
            "SELECT 1 FROM sala WHERE nom = ?", ("Sala C2",)
        ).fetchone()
    assert sala is None
