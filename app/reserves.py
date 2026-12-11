"""Lògica i validacions de les reserves (sense Flask)."""
from . import rellotge
from .db import get_db

ERROR_HORARI = (
    "Les reserves només es poden fer en hores en punt entre les 08:00 i les 21:00."
)
ERROR_ORDRE = "L'hora de fi ha de ser posterior a l'hora d'inici."
ERROR_PASSAT = "No es poden fer reserves en el passat."
ERROR_SOLAPAMENT = "La sala ja està reservada en aquesta franja."

HORES_VALIDES = {f"{hora:02d}:00" for hora in range(8, 22)}


def validar_horari(hora_inici, hora_fi):
    """Valida que les hores siguin en punt dins de l'horari i ordenades."""
    if hora_inici not in HORES_VALIDES or hora_fi not in HORES_VALIDES:
        return ERROR_HORARI

    if hora_fi <= hora_inici:
        return ERROR_ORDRE

    return None


def validar_data(data, hora_inici):
    """Valida que la data i l'hora d'inici no siguin al passat."""
    avui = rellotge.avui()

    if data < avui:
        return ERROR_PASSAT

    if data == avui and hora_inici < rellotge.ara():
        return ERROR_PASSAT

    return None


def hi_ha_solapament(sala_id, data, hora_inici, hora_fi):
    """Indica si hi ha una reserva activa que se solapi amb la franja."""
    reserves = get_db().execute(
        "SELECT hora_inici, hora_fi FROM reserva "
        "WHERE sala_id = ? AND data = ? AND estat = 'activa'",
        (sala_id, data),
    ).fetchall()

    return any(
        hora_inici < reserva["hora_fi"] and hora_fi > reserva["hora_inici"]
        for reserva in reserves
    )


def validar_solapament(sala_id, data, hora_inici, hora_fi):
    """Retorna l'error de solapament o None si la franja és lliure."""
    if hi_ha_solapament(sala_id, data, hora_inici, hora_fi):
        return ERROR_SOLAPAMENT

    return None
