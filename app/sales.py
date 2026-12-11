"""Lògica de negoci de les sales."""
from .db import get_db


def llistar_sales():
    """Retorna totes les sales ordenades pel nom."""
    return get_db().execute(
        "SELECT id, nom, capacitat FROM sala ORDER BY nom"
    ).fetchall()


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
