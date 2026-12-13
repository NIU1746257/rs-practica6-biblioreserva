"""Rutes web de BiblioReserva."""
from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from . import rellotge
from .estadistiques import obtenir_estadistiques
from .estudiants import identificar, obtenir_estudiant
from .reserves import (
    HORES_GRAELLA,
    HORES_VALIDES,
    cancellar_reserva,
    crear_reserva,
    graella_ocupacio,
    llistar_reserves_estudiant,
)
from .sales import cercar_sales_lliures, crear_sala, llistar_sales

bp = Blueprint("web", __name__)


@bp.route("/")
def inici():
    """Pàgina principal, només per a estudiants identificats."""
    if "niu" not in session:
        return redirect(url_for("web.login"))

    data_graella = (request.args.get("data") or "").strip() or rellotge.avui()
    return render_template(
        "inici.html",
        nom=session["nom"],
        sales=llistar_sales(),
        reserves=llistar_reserves_estudiant(session["niu"]),
        avui=rellotge.avui(),
        data_graella=data_graella,
        hores_graella=HORES_GRAELLA,
        graella=graella_ocupacio(data_graella, session["niu"]),
    )


@bp.route("/reserves", methods=("POST",))
def reservar():
    """Crea una reserva per a l'estudiant identificat."""
    if "niu" not in session:
        return redirect(url_for("web.login"))

    data = request.form.get("data")
    error = crear_reserva(
        session["niu"],
        request.form.get("sala_id"),
        data,
        request.form.get("hora_inici"),
        request.form.get("hora_fi"),
    )
    if error:
        flash(error, "error")
    else:
        flash("Reserva creada correctament.", "exit")

    if data:
        return redirect(url_for("web.inici", data=data))
    return redirect(url_for("web.inici"))


@bp.route("/reserves/<int:reserva_id>/cancellar", methods=("POST",))
def cancellar(reserva_id):
    """Cancel·la una reserva de l'estudiant identificat."""
    if "niu" not in session:
        return redirect(url_for("web.login"))

    error = cancellar_reserva(reserva_id, session["niu"])
    if error:
        flash(error, "error")
    else:
        flash("Reserva cancel·lada correctament.", "exit")

    return redirect(url_for("web.inici"))


@bp.route("/login", methods=("GET", "POST"))
def login():
    """Identifica l'estudiant amb el nom i el NIU."""
    if request.method == "POST":
        nom = request.form.get("nom")
        niu = request.form.get("niu")
        error = identificar(nom, niu)
        if error:
            flash(error, "error")
            return redirect(url_for("web.login"))

        estudiant = obtenir_estudiant(niu.strip())
        session["niu"] = estudiant["niu"]
        session["nom"] = estudiant["nom"]
        return redirect(url_for("web.inici"))

    return render_template("login.html")


@bp.route("/logout")
def logout():
    """Tanca la sessió de l'estudiant."""
    session.clear()
    return redirect(url_for("web.login"))


@bp.route("/sales-lliures")
def sales_lliures():
    """Mostra el formulari de cerca i les sales disponibles."""
    if "niu" not in session:
        return redirect(url_for("web.login"))

    cerca_feta = bool(request.args)
    data = request.args.get("data", rellotge.avui() if not cerca_feta else "")
    hora_inici = request.args.get("hora_inici", "08:00" if not cerca_feta else "")
    hora_fi = request.args.get("hora_fi", "09:00" if not cerca_feta else "")
    capacitat_minima = request.args.get("capacitat_minima", "").strip()
    sales, error = [], None
    if cerca_feta:
        sales, error = cercar_sales_lliures(
            data, hora_inici, hora_fi, capacitat_minima
        )

    return render_template(
        "sales_lliures.html",
        cerca_feta=cerca_feta,
        data=data,
        hora_inici=hora_inici,
        hora_fi=hora_fi,
        capacitat_minima=capacitat_minima,
        hores=sorted(HORES_VALIDES),
        sales=sales,
        error=error,
    )


@bp.route("/sales", methods=("GET", "POST"))
def llista():
    """Llista les sales i permet donar-ne d'alta de noves."""
    if request.method == "POST":
        error = crear_sala(request.form.get("nom"), request.form.get("capacitat"))
        if error:
            flash(error, "error")
        else:
            flash("Sala creada correctament.", "exit")
        return redirect(url_for("web.llista"))

    return render_template("sales.html", sales=llistar_sales())


@bp.route("/estadistiques")
def estadistiques():
    """Mostra el panell d'estadístiques d'ús de les sales."""
    dades = obtenir_estadistiques()
    max_hores = max(
        (sala["hores_reservades"] for sala in dades["sales"]), default=0
    )
    return render_template(
        "estadistiques.html",
        estadistiques=dades,
        max_hores=max_hores,
    )
