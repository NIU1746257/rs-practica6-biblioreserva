"""Prova de la creació de reserves (GS-07)."""
from app import rellotge
from app.db import get_db, init_db


def _inicia_bd(app):
    with app.app_context():
        init_db()


def test_gs_07_reserva_correcta(app, client, monkeypatch):
    _inicia_bd(app)
    monkeypatch.setattr(rellotge, "avui", lambda: "2026-12-14")
    monkeypatch.setattr(rellotge, "ara", lambda: "09:30")

    client.post(
        "/login", data={"nom": "Anna Puig", "niu": "1234567"}
    )

    with app.app_context():
        sala_id = get_db().execute(
            "SELECT id FROM sala WHERE nom = ?", ("Sala A1",)
        ).fetchone()["id"]

    resposta = client.post(
        "/reserves",
        data={
            "sala_id": str(sala_id),
            "data": "2026-12-15",
            "hora_inici": "10:00",
            "hora_fi": "12:00",
        },
        follow_redirects=True,
    )
    text = resposta.get_data(as_text=True)

    assert "Reserva creada correctament." in text
    with app.app_context():
        reserva = get_db().execute(
            "SELECT estat FROM reserva"
        ).fetchone()
    assert reserva["estat"] == "activa"
