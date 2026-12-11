"""Proves de les validacions de reserves (GS-08 a GS-13)."""
from app import rellotge
from app.db import get_db, init_db
from app.reserves import (
    validar_data,
    validar_durada,
    validar_horari,
    validar_limit_reserves,
    validar_solapament,
)


def _inicia_bd(app):
    with app.app_context():
        init_db()


def _sala_id(db, nom):
    return db.execute("SELECT id FROM sala WHERE nom = ?", (nom,)).fetchone()["id"]


def _inserir_reserva(db, sala_id, niu, data, inici, fi):
    db.execute(
        "INSERT INTO estudiant (niu, nom) VALUES (?, ?)", (niu, "Anna Puig")
    )
    db.execute(
        "INSERT INTO reserva (sala_id, niu, data, hora_inici, hora_fi) "
        "VALUES (?, ?, ?, ?, ?)",
        (sala_id, niu, data, inici, fi),
    )
    db.commit()


def test_gs_08_reserva_fora_de_l_horari():
    error = validar_horari("20:00", "22:00")

    assert error == (
        "Les reserves només es poden fer en hores en punt entre les 08:00 i les 21:00."
    )


def test_gs_09_hora_de_fi_anterior_a_la_d_inici():
    error = validar_horari("12:00", "11:00")

    assert error == "L'hora de fi ha de ser posterior a l'hora d'inici."


def test_hora_no_es_en_punt():
    error = validar_horari("10:30", "12:00")

    assert error == (
        "Les reserves només es poden fer en hores en punt entre les 08:00 i les 21:00."
    )


def test_gs_10_reserva_en_una_data_passada(monkeypatch):
    monkeypatch.setattr(rellotge, "avui", lambda: "2026-12-14")
    monkeypatch.setattr(rellotge, "ara", lambda: "09:30")

    error = validar_data("2026-12-13", "10:00")

    assert error == "No es poden fer reserves en el passat."


def test_gs_11_reserva_avui_en_una_hora_que_ja_ha_passat(monkeypatch):
    monkeypatch.setattr(rellotge, "avui", lambda: "2026-12-14")
    monkeypatch.setattr(rellotge, "ara", lambda: "09:30")

    error = validar_data("2026-12-14", "09:00")

    assert error == "No es poden fer reserves en el passat."


def test_gs_12_reserva_solapada_amb_una_altra(app):
    _inicia_bd(app)

    with app.app_context():
        db = get_db()
        sala_id = _sala_id(db, "Sala A1")
        _inserir_reserva(db, sala_id, "1234567", "2026-12-15", "10:00", "12:00")

        error = validar_solapament(
            sala_id, "2026-12-15", "11:00", "13:00"
        )

    assert error == "La sala ja està reservada en aquesta franja."


def test_gs_13_reserves_contigues(app):
    _inicia_bd(app)

    with app.app_context():
        db = get_db()
        sala_id = _sala_id(db, "Sala A1")
        _inserir_reserva(db, sala_id, "1234567", "2026-12-15", "10:00", "12:00")

        error = validar_solapament(
            sala_id, "2026-12-15", "12:00", "13:00"
        )

    assert error is None


def test_gs_20_validar_durada_mes_de_2_hores():
    assert validar_durada("10:00", "13:00") == (
        "Una reserva no pot durar més de 2 hores."
    )
    assert validar_durada("10:00", "12:00") is None


def test_reserves_passades_no_compten_per_al_limit(app, monkeypatch):
    _inicia_bd(app)
    monkeypatch.setattr(rellotge, "avui", lambda: "2026-12-14")

    with app.app_context():
        db = get_db()
        sala_id = _sala_id(db, "Sala A1")
        db.execute(
            "INSERT INTO estudiant (niu, nom) VALUES (?, ?)",
            ("1234567", "Anna Puig"),
        )
        for dia in ("2026-12-10", "2026-12-15", "2026-12-16"):
            db.execute(
                "INSERT INTO reserva (sala_id, niu, data, hora_inici, hora_fi) "
                "VALUES (?, ?, ?, ?, ?)",
                (sala_id, "1234567", dia, "10:00", "11:00"),
            )
        db.commit()

        assert validar_limit_reserves("1234567") is None
