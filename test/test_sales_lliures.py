"""Proves web de la cerca de sales lliures (GS-23 a GS-25)."""
from html import unescape
from html.parser import HTMLParser

import pytest

from app import rellotge
from app.db import get_db, init_db

DATA = "2026-12-15"


class FormularisReserva(HTMLParser):
    """Recull els camps que el navegador enviaria en reservar."""

    def __init__(self):
        super().__init__()
        self.formularis = []
        self.actual = None

    def handle_starttag(self, tag, attrs):
        atributs = dict(attrs)
        if tag == "form" and atributs.get("action") == "/reserves":
            self.actual = {}
            self.formularis.append(self.actual)
        if tag == "input" and self.actual is not None:
            self.actual[atributs["name"]] = atributs["value"]

    def handle_endtag(self, tag):
        if tag == "form":
            self.actual = None


@pytest.fixture
def estudiant_identificat(app, client, monkeypatch):
    with app.app_context():
        init_db()
    monkeypatch.setattr(rellotge, "avui", lambda: "2026-12-14")
    monkeypatch.setattr(rellotge, "ara", lambda: "09:30")
    client.post("/login", data={"nom": "Anna Puig", "niu": "1234567"})
    return client


def _ocupar_sala(db, sala, inici="10:00", fi="12:00", estat="activa"):
    db.execute(
        "INSERT INTO reserva (sala_id, niu, data, hora_inici, hora_fi, estat) "
        "SELECT id, ?, ?, ?, ?, ? FROM sala WHERE nom = ?",
        ("1234567", DATA, inici, fi, estat, sala),
    )


def _cercar(client, **filtres):
    consulta = {"data": DATA, "hora_inici": "10:00", "hora_fi": "11:00"}
    consulta.update(filtres)
    resposta = client.get("/sales-lliures", query_string=consulta)
    assert resposta.status_code == 200
    return resposta.get_data(as_text=True)


def test_gs_23_cerca_amb_capacitat_minima(app, estudiant_identificat):
    with app.app_context():
        db = get_db()
        _ocupar_sala(db, "Sala B1")
        db.commit()

    text = _cercar(estudiant_identificat, capacitat_minima="6")
    assert text.index("Sala A2") < text.index("Sala Gran")
    assert "Sala A1" not in text
    assert "Sala B1" not in text


def test_gs_24_cerca_sense_resultats(app, estudiant_identificat):
    with app.app_context():
        db = get_db()
        for sala in ("Sala A1", "Sala A2", "Sala B1", "Sala Gran"):
            _ocupar_sala(db, sala)
        db.commit()

    text = _cercar(estudiant_identificat)
    assert "No hi ha cap sala lliure en aquesta franja." in text
    assert 'action="/reserves"' not in text


@pytest.mark.parametrize(
    ("inici", "fi", "missatge"),
    [
        (
            "07:00",
            "09:00",
            "Les reserves només es poden fer en hores en punt entre les 08:00 i les 21:00.",
        ),
        ("11:00", "10:00", "L'hora de fi ha de ser posterior a l'hora d'inici."),
    ],
)
def test_gs_25_cerca_amb_franja_invalida(estudiant_identificat, inici, fi, missatge):
    text = _cercar(estudiant_identificat, hora_inici=inici, hora_fi=fi)
    assert missatge in unescape(text)
    assert 'action="/reserves"' not in text


def test_reserva_directa_amb_franges_contigues_i_cancel_lades(
    app, estudiant_identificat
):
    with app.app_context():
        db = get_db()
        _ocupar_sala(db, "Sala A1", inici="09:00", fi="10:00")
        _ocupar_sala(db, "Sala A2", estat="cancel·lada")
        db.commit()

    text = _cercar(estudiant_identificat)
    assert text.index("Sala A1") < text.index("Sala A2") < text.index("Sala B1")
    formularis = FormularisReserva()
    formularis.feed(text)
    assert len(formularis.formularis) == 4
    resposta = estudiant_identificat.post(
        "/reserves", data=formularis.formularis[0], follow_redirects=True
    )
    assert "Reserva creada correctament." in resposta.get_data(as_text=True)
    with app.app_context():
        reserva = get_db().execute(
            "SELECT s.nom, r.hora_fi FROM reserva AS r "
            "JOIN sala AS s ON s.id = r.sala_id "
            "WHERE r.niu = ? AND r.data = ? AND r.hora_inici = ? AND r.estat = ?",
            ("1234567", DATA, "10:00", "activa"),
        ).fetchone()
    assert tuple(reserva) == ("Sala A1", "11:00")


def test_cerca_requereix_identificacio(client):
    resposta = client.get("/sales-lliures")
    assert resposta.status_code == 302
    assert resposta.location == "/login"
