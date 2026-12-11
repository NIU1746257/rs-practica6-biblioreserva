"""Consultes d'ús de les sales per al panell d'estadístiques."""
from .db import get_db


def obtenir_estadistiques():
    """Retorna els totals, l'ús per sala i les tres franges més demandades."""
    db = get_db()
    totals = db.execute(
        """
        SELECT COUNT(*) AS reserves_actives, COUNT(DISTINCT niu) AS estudiants
        FROM reserva
        WHERE estat = ?
        """,
        ("activa",),
    ).fetchone()
    sales = db.execute(
        """
        SELECT s.id, s.nom, COUNT(r.id) AS reserves_actives,
               COALESCE(SUM(
                   CAST(substr(r.hora_fi, 1, 2) AS INTEGER)
                   - CAST(substr(r.hora_inici, 1, 2) AS INTEGER)
               ), 0) AS hores_reservades
        FROM sala AS s
        LEFT JOIN reserva AS r ON r.sala_id = s.id AND r.estat = ?
        GROUP BY s.id, s.nom
        ORDER BY s.nom
        """,
        ("activa",),
    ).fetchall()
    franges = db.execute(
        """
        SELECT hora_inici, COUNT(*) AS reserves_actives
        FROM reserva
        WHERE estat = ?
        GROUP BY hora_inici
        ORDER BY reserves_actives DESC, hora_inici ASC
        LIMIT 3
        """,
        ("activa",),
    ).fetchall()
    return {"totals": totals, "sales": sales, "franges": franges}
