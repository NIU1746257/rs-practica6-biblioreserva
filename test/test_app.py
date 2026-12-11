"""Proves de l'estructura bàsica de l'aplicació."""
from datetime import date, datetime

from app import create_app
from app import rellotge


def test_create_app_amb_configuracio():
    app = create_app({"TESTING": True})

    assert app.testing is True


def test_ruta_inicial_provisional(client):
    resposta = client.get("/")

    assert resposta.status_code == 200
    assert b"BiblioReserva" in resposta.data


def test_avui_te_format_iso():
    valor = rellotge.avui()

    assert valor == date.today().isoformat()


def test_ara_te_format_hh_mm():
    valor = rellotge.ara()

    assert valor == datetime.now().strftime("%H:%M")
