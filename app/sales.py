"""Lògica de negoci de les sales."""
from datetime import date

from .db import get_db
from .reserves import validar_horari


def llistar_sales():
    """Retorna totes les sales ordenades pel nom."""
    return get_db().execute(
        "SELECT id, nom, capacitat FROM sala ORDER BY nom"
    ).fetchall()


def cercar_sales_lliures(data, hora_inici, hora_fi, capacitat_minima=""):
    """Retorna les sales disponibles i, si escau, l'error de cerca."""
    error = validar_horari(hora_inici, hora_fi)
    if error:
        return [], error

    try:
        data_normalitzada = date.fromisoformat(data).isoformat()
    except ValueError:
        return [], "Introdueix una data vàlida."
    if data_normalitzada != data:
        return [], "Introdueix una data vàlida."

    try:
        capacitat = int(capacitat_minima) if capacitat_minima else 1
    except ValueError:
        return [], "La capacitat mínima ha de ser un nombre enter positiu."
    if capacitat < 1:
        return [], "La capacitat mínima ha de ser un nombre enter positiu."
    if capacitat > 20:
        return [], None

    sales = get_db().execute(
        """
        SELECT s.id, s.nom, s.capacitat
        FROM sala AS s
        WHERE s.capacitat >= ?
          AND NOT EXISTS (
              SELECT 1 FROM reserva AS r
              WHERE r.sala_id = s.id AND r.data = ? AND r.estat = 'activa'
                AND r.hora_fi > ? AND r.hora_inici < ?
          )
        ORDER BY s.capacitat, s.nom
        """,
        (capacitat, data, hora_inici, hora_fi),
    ).fetchall()
    return sales, None


def crear_sala(nom, capacitat):
    """Valida i crea una sala. Retorna el missatge d'error o None."""
    nom = (nom or "").strip()
    if not nom:
        return "El nom de la sala és obligatori."

    try:
        capacitat_num = int(capacitat)
    except (TypeError, ValueError):
        return "La capacitat ha de ser un nombre enter entre 1 i 20."

    if not 1 <= capacitat_num <= 20:
        return "La capacitat ha de ser un nombre enter entre 1 i 20."

    db = get_db()
    existeix = db.execute(
        "SELECT 1 FROM sala WHERE nom = ? COLLATE NOCASE", (nom,)
    ).fetchone()
    if existeix:
        return "Ja existeix una sala amb aquest nom."

    db.execute(
        "INSERT INTO sala (nom, capacitat) VALUES (?, ?)",
        (nom, capacitat_num),
    )
    db.commit()
    return None
