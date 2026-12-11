"""Proves web de reserves, «Les meves reserves» i graella (GS-07, GS-14, GS-15)."""
from app import rellotge
from app.db import get_db, init_db
from app.reserves import HORES_GRAELLA, graella_ocupacio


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


def test_gs_15_graella_d_ocupacio_d_un_dia(app, client, monkeypatch):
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
            (sala_a1, "1234567", "2026-12-15", "10:00", "12:00"),
        )
        db.execute(
            "INSERT INTO reserva (sala_id, niu, data, hora_inici, hora_fi) "
            "VALUES (?, ?, ?, ?, ?)",
            (sala_b1, "7654321", "2026-12-15", "16:00", "17:00"),
        )
        db.commit()

        files = graella_ocupacio("2026-12-15", "1234567")

    assert len(HORES_GRAELLA) == 13
    assert HORES_GRAELLA[0] == "08:00"
    assert HORES_GRAELLA[-1] == "20:00"

    per_sala = {
        fila["sala"]["nom"]: {c["hora"]: c["estat"] for c in fila["celles"]}
        for fila in files
    }
    for nom_sala, celles in per_sala.items():
        for hora, estat in celles.items():
            if nom_sala == "Sala A1" and hora in ("10:00", "11:00"):
                assert estat == "La meva"
            elif nom_sala == "Sala B1" and hora == "16:00":
                assert estat == "Ocupada"
            else:
                assert estat == "Lliure"

    client.post("/login", data={"nom": "Anna Puig", "niu": "1234567"})
    text = client.get("/?data=2026-12-15").get_data(as_text=True)

    assert "Ocupació del dia 15/12/2026" in text
    assert "La meva" in text
    assert "Ocupada" in text
    assert "Lliure" in text


def test_graella_per_defecte_mostra_avui(app, client, monkeypatch):
    _inicia_bd(app)
    monkeypatch.setattr(rellotge, "avui", lambda: "2026-12-14")
    monkeypatch.setattr(rellotge, "ara", lambda: "09:30")

    client.post("/login", data={"nom": "Anna Puig", "niu": "1234567"})
    text = client.get("/").get_data(as_text=True)

    assert "Ocupació del dia 14/12/2026" in text


def test_rf_11_ordre_de_validacions_i_tancar_sessio(app, client, monkeypatch):
    _inicia_bd(app)
    monkeypatch.setattr(rellotge, "avui", lambda: "2026-12-14")
    monkeypatch.setattr(rellotge, "ara", lambda: "09:30")

    client.post("/login", data={"nom": "Anna Puig", "niu": "1234567"})
    with app.app_context():
        sala_id = get_db().execute(
            "SELECT id FROM sala WHERE nom = ?", ("Sala A1",)
        ).fetchone()["id"]

    # Horari invàlid en una data passada -> primer error ha de ser RF-08
    resposta = client.post(
        "/reserves",
        data={
            "sala_id": str(sala_id),
            "data": "2026-12-13",
            "hora_inici": "07:00",
            "hora_fi": "09:00",
        },
        follow_redirects=True,
    )
    assert (
        "Les reserves només es poden fer en hores en punt entre les 08:00 i les 21:00."
        in resposta.get_data(as_text=True)
    )

    # Tancar sessió redirigeix a /login i protegeix "/"
    resposta_logout = client.get("/logout")
    assert resposta_logout.status_code == 302
    assert resposta_logout.headers["Location"].endswith("/login")
    assert client.get("/").status_code == 302


def test_gs_20_reserva_de_mes_de_2_hores(app, client, monkeypatch):
    _inicia_bd(app)
    monkeypatch.setattr(rellotge, "avui", lambda: "2026-12-14")
    monkeypatch.setattr(rellotge, "ara", lambda: "09:30")

    client.post("/login", data={"nom": "Anna Puig", "niu": "1234567"})
    with app.app_context():
        sala_a2 = get_db().execute(
            "SELECT id FROM sala WHERE nom = ?", ("Sala A2",)
        ).fetchone()["id"]

    resposta = client.post(
        "/reserves",
        data={
            "sala_id": str(sala_a2),
            "data": "2026-12-15",
            "hora_inici": "10:00",
            "hora_fi": "13:00",
        },
        follow_redirects=True,
    )
    text = resposta.get_data(as_text=True)

    assert "Una reserva no pot durar més de 2 hores." in text
    with app.app_context():
        total = get_db().execute("SELECT COUNT(*) FROM reserva").fetchone()[0]
    assert total == 0


def test_gs_21_quarta_reserva_activa(app, client, monkeypatch):
    _inicia_bd(app)
    monkeypatch.setattr(rellotge, "avui", lambda: "2026-12-14")
    monkeypatch.setattr(rellotge, "ara", lambda: "09:30")

    client.post("/login", data={"nom": "Anna Puig", "niu": "1234567"})
    with app.app_context():
        sala_a2 = get_db().execute(
            "SELECT id FROM sala WHERE nom = ?", ("Sala A2",)
        ).fetchone()["id"]

    for dia in ("2026-12-15", "2026-12-16", "2026-12-17"):
        client.post(
            "/reserves",
            data={
                "sala_id": str(sala_a2),
                "data": dia,
                "hora_inici": "10:00",
                "hora_fi": "11:00",
            },
        )

    resposta = client.post(
        "/reserves",
        data={
            "sala_id": str(sala_a2),
            "data": "2026-12-18",
            "hora_inici": "10:00",
            "hora_fi": "11:00",
        },
        follow_redirects=True,
    )
    text = resposta.get_data(as_text=True)

    assert (
        "Ja tens 3 reserves actives. Cancel·la&#39;n una per poder reservar."
        in text
        or "Ja tens 3 reserves actives. Cancel·la'n una per poder reservar."
        in text
    )
    with app.app_context():
        total = get_db().execute("SELECT COUNT(*) FROM reserva").fetchone()[0]
    assert total == 3


def test_gs_17_cancellar_una_reserva_propia(app, client, monkeypatch):
    _inicia_bd(app)
    monkeypatch.setattr(rellotge, "avui", lambda: "2026-12-14")
    monkeypatch.setattr(rellotge, "ara", lambda: "09:30")

    client.post("/login", data={"nom": "Anna Puig", "niu": "1234567"})
    with app.app_context():
        db = get_db()
        sala_a1 = db.execute(
            "SELECT id FROM sala WHERE nom = ?", ("Sala A1",)
        ).fetchone()["id"]
        db.execute(
            "INSERT INTO reserva (sala_id, niu, data, hora_inici, hora_fi) "
            "VALUES (?, ?, ?, ?, ?)",
            (sala_a1, "1234567", "2026-12-15", "10:00", "12:00"),
        )
        db.commit()
        reserva_id = db.execute("SELECT id FROM reserva").fetchone()["id"]

    resposta = client.post(
        f"/reserves/{reserva_id}/cancellar", follow_redirects=True
    )
    text = resposta.get_data(as_text=True)

    assert "Reserva cancel·lada correctament." in text
    assert "cancel·lada" in text

    with app.app_context():
        files = graella_ocupacio("2026-12-15", "1234567")
    per_sala = {
        fila["sala"]["nom"]: {c["hora"]: c["estat"] for c in fila["celles"]}
        for fila in files
    }
    assert per_sala["Sala A1"]["10:00"] == "Lliure"
    assert per_sala["Sala A1"]["11:00"] == "Lliure"


def test_gs_18_cancellar_la_reserva_d_un_altre_estudiant(app, client, monkeypatch):
    _inicia_bd(app)
    monkeypatch.setattr(rellotge, "avui", lambda: "2026-12-14")
    monkeypatch.setattr(rellotge, "ara", lambda: "09:30")

    client.post("/login", data={"nom": "Anna Puig", "niu": "1234567"})
    with app.app_context():
        db = get_db()
        sala_b1 = db.execute(
            "SELECT id FROM sala WHERE nom = ?", ("Sala B1",)
        ).fetchone()["id"]
        db.execute(
            "INSERT INTO estudiant (niu, nom) VALUES (?, ?)",
            ("7654321", "Marc Soler"),
        )
        db.execute(
            "INSERT INTO reserva (sala_id, niu, data, hora_inici, hora_fi) "
            "VALUES (?, ?, ?, ?, ?)",
            (sala_b1, "7654321", "2026-12-15", "16:00", "17:00"),
        )
        db.commit()
        reserva_id = db.execute(
            "SELECT id FROM reserva WHERE niu = ?", ("7654321",)
        ).fetchone()["id"]

    resposta = client.post(
        f"/reserves/{reserva_id}/cancellar", follow_redirects=True
    )
    text = resposta.get_data(as_text=True)

    assert "Només pots cancel·lar les teves pròpies reserves." in text
    with app.app_context():
        estat = get_db().execute(
            "SELECT estat FROM reserva WHERE id = ?", (reserva_id,)
        ).fetchone()["estat"]
    assert estat == "activa"


def test_gs_19_cancellar_una_reserva_ja_cancellada_i_passada(
    app, client, monkeypatch
):
    _inicia_bd(app)
    monkeypatch.setattr(rellotge, "avui", lambda: "2026-12-14")
    monkeypatch.setattr(rellotge, "ara", lambda: "09:30")

    client.post("/login", data={"nom": "Anna Puig", "niu": "1234567"})
    with app.app_context():
        db = get_db()
        sala_a1 = db.execute(
            "SELECT id FROM sala WHERE nom = ?", ("Sala A1",)
        ).fetchone()["id"]
        db.execute(
            "INSERT INTO reserva (sala_id, niu, data, hora_inici, hora_fi, estat) "
            "VALUES (?, ?, ?, ?, ?, 'cancel·lada')",
            (sala_a1, "1234567", "2026-12-15", "10:00", "12:00"),
        )
        db.execute(
            "INSERT INTO reserva (sala_id, niu, data, hora_inici, hora_fi, estat) "
            "VALUES (?, ?, ?, ?, ?, 'activa')",
            (sala_a1, "1234567", "2026-12-13", "10:00", "11:00"),
        )
        db.commit()
        id_cancellada = db.execute(
            "SELECT id FROM reserva WHERE data = '2026-12-15'"
        ).fetchone()["id"]
        id_passada = db.execute(
            "SELECT id FROM reserva WHERE data = '2026-12-13'"
        ).fetchone()["id"]

    resp_ja_cancellada = client.post(
        f"/reserves/{id_cancellada}/cancellar", follow_redirects=True
    )
    assert "Aquesta reserva no es pot cancel·lar." in resp_ja_cancellada.get_data(
        as_text=True
    )

    resp_passada = client.post(
        f"/reserves/{id_passada}/cancellar", follow_redirects=True
    )
    assert "Aquesta reserva no es pot cancel·lar." in resp_passada.get_data(
        as_text=True
    )


def test_gs_22_reserves_cancellades_no_compten_per_al_limit(
    app, client, monkeypatch
):
    _inicia_bd(app)
    monkeypatch.setattr(rellotge, "avui", lambda: "2026-12-14")
    monkeypatch.setattr(rellotge, "ara", lambda: "09:30")

    client.post("/login", data={"nom": "Anna Puig", "niu": "1234567"})
    with app.app_context():
        sala_a2 = get_db().execute(
            "SELECT id FROM sala WHERE nom = ?", ("Sala A2",)
        ).fetchone()["id"]

    for dia in ("2026-12-15", "2026-12-16", "2026-12-17"):
        client.post(
            "/reserves",
            data={
                "sala_id": str(sala_a2),
                "data": dia,
                "hora_inici": "10:00",
                "hora_fi": "11:00",
            },
        )

    with app.app_context():
        primera_id = get_db().execute(
            "SELECT id FROM reserva ORDER BY data ASC LIMIT 1"
        ).fetchone()["id"]

    client.post(f"/reserves/{primera_id}/cancellar")

    resposta = client.post(
        "/reserves",
        data={
            "sala_id": str(sala_a2),
            "data": "2026-12-18",
            "hora_inici": "10:00",
            "hora_fi": "11:00",
        },
        follow_redirects=True,
    )
    assert "Reserva creada correctament." in resposta.get_data(as_text=True)


def test_gs_08_reserva_fora_de_l_horari_web(app, client, monkeypatch):
    _inicia_bd(app)
    monkeypatch.setattr(rellotge, "avui", lambda: "2026-12-14")
    monkeypatch.setattr(rellotge, "ara", lambda: "09:30")

    client.post("/login", data={"nom": "Anna Puig", "niu": "1234567"})
    with app.app_context():
        sala_a1 = get_db().execute(
            "SELECT id FROM sala WHERE nom = ?", ("Sala A1",)
        ).fetchone()["id"]

    resposta = client.post(
        "/reserves",
        data={
            "sala_id": str(sala_a1),
            "data": "2026-12-15",
            "hora_inici": "20:00",
            "hora_fi": "22:00",
        },
        follow_redirects=True,
    )

    assert (
        "Les reserves només es poden fer en hores en punt entre les 08:00 i les 21:00."
        in resposta.get_data(as_text=True)
    )
    with app.app_context():
        total = get_db().execute("SELECT COUNT(*) FROM reserva").fetchone()[0]
    assert total == 0


def test_gs_12_reserva_solapada_web(app, client, monkeypatch):
    _inicia_bd(app)
    monkeypatch.setattr(rellotge, "avui", lambda: "2026-12-14")
    monkeypatch.setattr(rellotge, "ara", lambda: "09:30")

    client.post("/login", data={"nom": "Anna Puig", "niu": "1234567"})
    with app.app_context():
        db = get_db()
        sala_a1 = db.execute(
            "SELECT id FROM sala WHERE nom = ?", ("Sala A1",)
        ).fetchone()["id"]
        db.execute(
            "INSERT INTO reserva (sala_id, niu, data, hora_inici, hora_fi) "
            "VALUES (?, ?, ?, ?, ?)",
            (sala_a1, "1234567", "2026-12-15", "10:00", "12:00"),
        )
        db.commit()

    resposta = client.post(
        "/reserves",
        data={
            "sala_id": str(sala_a1),
            "data": "2026-12-15",
            "hora_inici": "11:00",
            "hora_fi": "13:00",
        },
        follow_redirects=True,
    )

    assert "La sala ja està reservada en aquesta franja." in resposta.get_data(
        as_text=True
    )
    with app.app_context():
        total = get_db().execute("SELECT COUNT(*) FROM reserva").fetchone()[0]
    assert total == 1


def test_gs_13_reserves_contigues_web(app, client, monkeypatch):
    _inicia_bd(app)
    monkeypatch.setattr(rellotge, "avui", lambda: "2026-12-14")
    monkeypatch.setattr(rellotge, "ara", lambda: "09:30")

    client.post("/login", data={"nom": "Anna Puig", "niu": "1234567"})
    with app.app_context():
        db = get_db()
        sala_a1 = db.execute(
            "SELECT id FROM sala WHERE nom = ?", ("Sala A1",)
        ).fetchone()["id"]
        db.execute(
            "INSERT INTO reserva (sala_id, niu, data, hora_inici, hora_fi) "
            "VALUES (?, ?, ?, ?, ?)",
            (sala_a1, "1234567", "2026-12-15", "10:00", "12:00"),
        )
        db.commit()

    resposta = client.post(
        "/reserves",
        data={
            "sala_id": str(sala_a1),
            "data": "2026-12-15",
            "hora_inici": "12:00",
            "hora_fi": "13:00",
        },
        follow_redirects=True,
    )

    assert "Reserva creada correctament." in resposta.get_data(as_text=True)
    with app.app_context():
        reserves = get_db().execute(
            "SELECT hora_inici, hora_fi, estat FROM reserva "
            "WHERE data = ? ORDER BY hora_inici",
            ("2026-12-15",),
        ).fetchall()
    assert [tuple(r) for r in reserves] == [
        ("10:00", "12:00", "activa"),
        ("12:00", "13:00", "activa"),
    ]
