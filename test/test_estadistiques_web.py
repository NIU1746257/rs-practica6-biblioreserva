"""Proves web del panell d'estadístiques (GS-26 a GS-28)."""
import re

import pytest

from app.db import get_db, init_db


@pytest.fixture
def bd_inicialitzada(app):
    with app.app_context():
        init_db()
        yield get_db()


def _afegir_reserves(db, reserves):
    db.executemany(
        "INSERT INTO reserva (niu, data, hora_inici, hora_fi, estat, sala_id) "
        "SELECT ?, ?, ?, ?, ?, id FROM sala WHERE nom = ?",
        reserves,
    )
    db.commit()


def _fila_sala(html, nom):
    coincidencia = re.search(
        rf'<tr data-sala="{re.escape(nom)}">(.*?)</tr>', html, re.DOTALL
    )
    assert coincidencia is not None
    return coincidencia.group(1)


def _amplada_barra(fila):
    coincidencia = re.search(r'style="width: ([\d.]+)%"', fila)
    assert coincidencia is not None
    return float(coincidencia.group(1))


def test_gs_28_panell_sense_dades(client, bd_inicialitzada):
    resposta = client.get("/estadistiques")

    assert resposta.status_code == 200
    text = resposta.get_data(as_text=True)
    assert "Encara no hi ha dades per mostrar estadístiques." in text
    assert 'class="targetes"' not in text
    assert "data-sala=" not in text


def test_panell_amb_dades_mostra_targetes_i_barres(client, bd_inicialitzada):
    db = bd_inicialitzada
    db.executemany(
        "INSERT INTO estudiant (niu, nom) VALUES (?, ?)",
        [("1234567", "Anna Puig"), ("7654321", "Marc Soler")],
    )
    _afegir_reserves(
        db,
        [
            ("1234567", "2026-12-15", "10:00", "12:00", "activa", "Sala A1"),
            ("7654321", "2026-12-16", "10:00", "11:00", "activa", "Sala A1"),
            ("7654321", "2026-12-15", "16:00", "18:00", "activa", "Sala Gran"),
            ("1234567", "2026-12-15", "10:00", "11:00", "cancel·lada", "Sala A2"),
        ],
    )

    resposta = client.get("/estadistiques")

    assert resposta.status_code == 200
    text = resposta.get_data(as_text=True)
    assert "Encara no hi ha dades per mostrar estadístiques." not in text
    assert '<span class="targeta-valor">3</span>' in text
    assert '<span class="targeta-valor">2</span>' in text

    a1 = _fila_sala(text, "Sala A1")
    assert "<td>2</td>" in a1
    assert "<td>3</td>" in a1
    assert _amplada_barra(a1) == 100

    gran = _fila_sala(text, "Sala Gran")
    assert "<td>1</td>" in gran
    assert "<td>2</td>" in gran
    assert _amplada_barra(gran) == pytest.approx(200 / 3)

    a2 = _fila_sala(text, "Sala A2")
    assert "<td>0</td>" in a2
    assert _amplada_barra(a2) == 0

    assert text.count('class="barra-omplerta"') == 4
    assert text.count('class="barra"') == 4


def test_panell_mostra_les_franges_mes_demandades(client, bd_inicialitzada):
    db = bd_inicialitzada
    db.executemany(
        "INSERT INTO estudiant (niu, nom) VALUES (?, ?)",
        [("1234567", "Anna Puig"), ("7654321", "Marc Soler")],
    )
    _afegir_reserves(
        db,
        [
            ("1234567", "2026-12-15", "10:00", "12:00", "activa", "Sala A1"),
            ("7654321", "2026-12-16", "10:00", "11:00", "activa", "Sala B1"),
            ("7654321", "2026-12-15", "16:00", "18:00", "activa", "Sala Gran"),
        ],
    )

    text = client.get("/estadistiques").get_data(as_text=True)

    assert "Franges més demandades" in text
    assert text.index("10:00 — 2") < text.index("16:00 — 1")
    assert re.search(r"10:00 — 2\s+reserves</li>", text)
    assert re.search(r"16:00 — 1\s+reserva</li>", text)
