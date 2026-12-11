"""Proves de les consultes d'estadístiques (GS-26 i GS-27)."""
import pytest

from app.db import get_db, init_db
from app.estadistiques import obtenir_estadistiques


def _afegir_reserves(db, reserves):
    db.executemany(
        "INSERT INTO reserva (niu, data, hora_inici, hora_fi, estat, sala_id) "
        "SELECT ?, ?, ?, ?, ?, id FROM sala WHERE nom = ?",
        reserves,
    )
    db.commit()


@pytest.fixture
def reserves_estadistiques(app):
    with app.app_context():
        init_db()
        db = get_db()
        db.executemany(
            "INSERT INTO estudiant (niu, nom) VALUES (?, ?)",
            [
                ("1234567", "Anna Puig"),
                ("7654321", "Marc Soler"),
                ("1111111", "Joana Rius"),
            ],
        )
        _afegir_reserves(
            db,
            [
                ("1234567", "2026-12-15", "10:00", "12:00", "activa", "Sala A1"),
                ("7654321", "2026-12-16", "10:00", "11:00", "activa", "Sala A1"),
                ("7654321", "2026-12-15", "16:00", "18:00", "activa", "Sala Gran"),
                ("1111111", "2026-12-15", "10:00", "11:00", "cancel·lada", "Sala A2"),
            ],
        )
        yield db


@pytest.mark.usefixtures("reserves_estadistiques")
def test_gs_26_estadistiques_per_sala():
    estadistiques = obtenir_estadistiques()

    assert dict(estadistiques["totals"]) == {"reserves_actives": 3, "estudiants": 2}
    assert {
        sala["nom"]: (sala["reserves_actives"], sala["hores_reservades"])
        for sala in estadistiques["sales"]
    } == {
        "Sala A1": (2, 3),
        "Sala A2": (0, 0),
        "Sala B1": (0, 0),
        "Sala Gran": (1, 2),
    }


@pytest.mark.usefixtures("reserves_estadistiques")
def test_gs_27_franges_mes_demandades():
    assert [tuple(franja) for franja in obtenir_estadistiques()["franges"]] == [
        ("10:00", 2),
        ("16:00", 1),
    ]


def test_franges_limitades_a_tres_i_ordenades_per_hora_en_cas_d_empat(
    reserves_estadistiques,
):
    _afegir_reserves(
        reserves_estadistiques,
        [
            ("1234567", "2026-12-16", "08:00", "09:00", "activa", "Sala B1"),
            ("1234567", "2026-12-16", "09:00", "10:00", "activa", "Sala B1"),
        ],
    )

    assert [tuple(franja) for franja in obtenir_estadistiques()["franges"]] == [
        ("10:00", 2),
        ("08:00", 1),
        ("09:00", 1),
    ]
