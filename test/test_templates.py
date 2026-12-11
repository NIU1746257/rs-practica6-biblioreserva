"""Proves de la plantilla base i dels estils."""
from flask import flash, render_template


def test_base_mostra_capcalera_i_navegacio(app):
    with app.test_request_context("/"):
        html = render_template("base.html")

    assert "BiblioReserva" in html
    assert "Inici" in html
    assert "Sales" in html
    assert "viewport" in html
    assert "style.css" in html


def test_base_mostra_missatges_flash(app):
    with app.test_request_context("/"):
        flash("Missatge de prova")
        html = render_template("base.html")

    assert "Missatge de prova" in html
