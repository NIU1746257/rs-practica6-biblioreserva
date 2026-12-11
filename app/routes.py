"""Rutes web de BiblioReserva."""
from flask import Blueprint, flash, redirect, render_template, request, url_for

from .sales import crear_sala, llistar_sales

bp = Blueprint("sales", __name__)


@bp.route("/sales", methods=("GET", "POST"))
def llista():
    """Llista les sales i permet donar-ne d'alta de noves."""
    if request.method == "POST":
        error = crear_sala(request.form.get("nom"), request.form.get("capacitat"))
        if error:
            flash(error)
        else:
            flash("Sala creada correctament.")
        return redirect(url_for("sales.llista"))

    return render_template("sales.html", sales=llistar_sales())
