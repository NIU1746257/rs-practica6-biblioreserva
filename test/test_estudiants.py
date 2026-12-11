"""Proves de la identificació de l'estudiant (GS-04, GS-05, GS-06)."""
from app.db import get_db, init_db


def _inicia_bd(app):
    with app.app_context():
        init_db()


def test_gs_04_identificacio_d_un_estudiant_nou(app, client):
    _inicia_bd(app)

    resposta = client.post(
        "/login",
        data={"nom": "Anna Puig", "niu": "1234567"},
        follow_redirects=True,
    )
    text = resposta.get_data(as_text=True)

    assert "Hola, Anna Puig" in text
    with app.app_context():
        estudiant = get_db().execute(
            "SELECT nom FROM estudiant WHERE niu = ?", ("1234567",)
        ).fetchone()
    assert estudiant["nom"] == "Anna Puig"


def test_gs_05_niu_amb_format_incorrecte(app, client):
    _inicia_bd(app)

    resposta = client.post(
        "/login",
        data={"nom": "Anna Puig", "niu": "12AB"},
        follow_redirects=True,
    )
    text = resposta.get_data(as_text=True)

    assert "El NIU ha de tenir exactament 7 dígits." in text
    assert resposta.request.path == "/login"
    with client.session_transaction() as sessio:
        assert "niu" not in sessio


def test_gs_06_acces_sense_identificar_se(client):
    resposta = client.get("/")

    assert resposta.status_code == 302
    assert resposta.headers["Location"].endswith("/login")
