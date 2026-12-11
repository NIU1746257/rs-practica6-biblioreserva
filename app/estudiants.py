"""Lògica d'identificació dels estudiants."""
from .db import get_db


def obtenir_estudiant(niu):
    """Retorna l'estudiant amb aquest NIU o None."""
    return get_db().execute(
        "SELECT niu, nom FROM estudiant WHERE niu = ?", (niu,)
    ).fetchone()


def identificar(nom, niu):
    """Valida i registra l'estudiant si cal. Retorna l'error o None."""
    nom = (nom or "").strip()
    niu = (niu or "").strip()

    if not nom:
        return "El nom és obligatori."

    if len(niu) != 7 or not niu.isdigit():
        return "El NIU ha de tenir exactament 7 dígits."

    db = get_db()
    if obtenir_estudiant(niu) is None:
        db.execute(
            "INSERT INTO estudiant (niu, nom) VALUES (?, ?)", (niu, nom)
        )
        db.commit()

    return None
