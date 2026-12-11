"""Proves web de reserves i «Les meves reserves» (GS-07, GS-14)."""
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
    assert "Les meves reserves" in text
    assert "Sala A1" in text
    assert "15/12/2026" in text
    assert "10:00 - 12:00" in text
    assert "activa" in text
    with app.app_context():
        reserva = get_db().execute(
            "SELECT estat FROM reserva"
        ).fetchone()
    assert reserva["estat"] == "activa"


def test_gs_14_estudiant_sense_reserves(app, client):
    _inicia_bd(app)
    client.post("/login", data={"nom": "Anna Puig", "niu": "1234567"})

    resposta = client.get("/")
    text = resposta.get_data(as_text=True)

    assert "Les meves reserves" in text
    assert "Encara no tens cap reserva." in text


def test_les_meves_reserves_ordenades_i_nomes_propies(app, client, monkeypatch):
    _inicia_bd(app)
    monkeypatch.setattr(rellotge, "avui", lambda: "2026-12-14")
    monkeypatch.setattr(rellotge, "ara", lambda: "09:30")

    with app.app_context():
        db = get_db()
        sala_a1 = db.execute(
            "SELECT id FROM sala WHERE nom = ?", ("Sala A1",)
        ).fetchone()["id"]
        sala_b1 = db.execute(
            "SELECT id FROM sala WHERE nom = ?", ("Sala B1",)
        ).fetchone()["id"]
        db.execute(
            "INSERT INTO estudiant (niu, nom) VALUES (?, ?)",
            ("1234567", "Anna Puig"),
        )
        db.execute(
            "INSERT INTO estudiant (niu, nom) VALUES (?, ?)",
            ("7654321", "Marc Soler"),
        )
        db.execute(
            "INSERT INTO reserva (sala_id, niu, data, hora_inici, hora_fi) "
            "VALUES (?, ?, ?, ?, ?)",
            (sala_a1, "1234567", "2026-12-16", "14:00", "15:00"),
        )
        db.execute(
            "INSERT INTO reserva (sala_id, niu, data, hora_inici, hora_fi) "
            "VALUES (?, ?, ?, ?, ?)",
            (sala_a1, "1234567", "2026-12-15", "11:00", "12:00"),
        )
        db.execute(
            "INSERT INTO reserva (sala_id, niu, data, hora_inici, hora_fi) "
            "VALUES (?, ?, ?, ?, ?)",
            (sala_a1, "1234567", "2026-12-15", "09:00", "10:00"),
        )
        db.execute(
            "INSERT INTO reserva (sala_id, niu, data, hora_inici, hora_fi) "
            "VALUES (?, ?, ?, ?, ?)",
            (sala_b1, "7654321", "2026-12-15", "16:00", "17:00"),
        )
        db.commit()

    client.post("/login", data={"nom": "Anna Puig", "niu": "1234567"})
    text = client.get("/").get_data(as_text=True)

    pos_1 = text.index("15/12/2026</td>\n            <td>09:00 - 10:00")
    pos_2 = text.index("15/12/2026</td>\n            <td>11:00 - 12:00")
    pos_3 = text.index("16/12/2026</td>\n            <td>14:00 - 15:00")
    assert pos_1 < pos_2 < pos_3
    assert "16:00 - 17:00" not in text
