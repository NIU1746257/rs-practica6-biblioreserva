"""Lògica i validacions de les reserves (sense Flask)."""
from . import rellotge
from .db import get_db

ERROR_HORARI = (
    "Les reserves només es poden fer en hores en punt entre les 08:00 i les 21:00."
)
ERROR_ORDRE = "L'hora de fi ha de ser posterior a l'hora d'inici."
ERROR_PASSAT = "No es poden fer reserves en el passat."
ERROR_DURADA = "Una reserva no pot durar més de 2 hores."
ERROR_LIMIT_RESERVES = (
    "Ja tens 3 reserves actives. Cancel·la'n una per poder reservar."
)
ERROR_SOLAPAMENT = "La sala ja està reservada en aquesta franja."
ERROR_CANCELLAR_PROPIA = "Només pots cancel·lar les teves pròpies reserves."
ERROR_NO_CANCELLABLE = "Aquesta reserva no es pot cancel·lar."

HORES_VALIDES = {f"{hora:02d}:00" for hora in range(8, 22)}
HORES_GRAELLA = [f"{hora:02d}:00" for hora in range(8, 21)]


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


def durada_hores(hora_inici, hora_fi):
    """Retorna la durada en hores entre hora_inici i hora_fi (HH:MM)."""
    return int(hora_fi[:2]) - int(hora_inici[:2])


def validar_durada(hora_inici, hora_fi):
    """Valida que la durada de la reserva no superi les 2 hores."""
    if durada_hores(hora_inici, hora_fi) > 2:
        return ERROR_DURADA

    return None


def validar_limit_reserves(niu):
    """Valida que l'estudiant no tingui ja 3 reserves actives (data >= avui)."""
    avui = rellotge.avui()
    actives = get_db().execute(
        "SELECT COUNT(*) FROM reserva "
        "WHERE niu = ? AND estat = 'activa' AND data >= ?",
        (niu, avui),
    ).fetchone()[0]
    if actives >= 3:
        return ERROR_LIMIT_RESERVES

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


def crear_reserva(niu, sala_id, data, hora_inici, hora_fi):
    """Crea una reserva activa aplicant les validacions en ordre."""
    error = validar_horari(hora_inici, hora_fi)
    if error:
        return error

    error = validar_data(data, hora_inici)
    if error:
        return error

    error = validar_durada(hora_inici, hora_fi)
    if error:
        return error

    error = validar_limit_reserves(niu)
    if error:
        return error

    error = validar_solapament(sala_id, data, hora_inici, hora_fi)
    if error:
        return error

    db = get_db()
    db.execute(
        "INSERT INTO reserva (sala_id, niu, data, hora_inici, hora_fi, estat) "
        "VALUES (?, ?, ?, ?, ?, 'activa')",
        (sala_id, niu, data, hora_inici, hora_fi),
    )
    db.commit()
    return None


def cancellar_reserva(reserva_id, niu):
    """Cancel·la una reserva pròpia activa amb data igual o posterior a avui."""
    db = get_db()
    reserva = db.execute(
        "SELECT id, niu, data, estat FROM reserva WHERE id = ?",
        (reserva_id,),
    ).fetchone()

    if reserva is None:
        return ERROR_NO_CANCELLABLE

    if reserva["niu"] != niu:
        return ERROR_CANCELLAR_PROPIA

    if reserva["estat"] != "activa" or reserva["data"] < rellotge.avui():
        return ERROR_NO_CANCELLABLE

    db.execute(
        "UPDATE reserva SET estat = 'cancel·lada' WHERE id = ?",
        (reserva_id,),
    )
    db.commit()
    return None


def llistar_reserves_estudiant(niu):
    """Retorna les reserves d'un estudiant ordenades per data i hora d'inici."""
    return get_db().execute(
        "SELECT r.id, r.sala_id, s.nom AS sala_nom, r.data, "
        "r.hora_inici, r.hora_fi, r.estat "
        "FROM reserva r "
        "JOIN sala s ON s.id = r.sala_id "
        "WHERE r.niu = ? "
        "ORDER BY r.data ASC, r.hora_inici ASC",
        (niu,),
    ).fetchall()


def graella_ocupacio(data, niu_actual):
    """Construeix la graella d'ocupació d'un dia (08:00 a 20:00) per sala."""
    db = get_db()
    sales = db.execute(
        "SELECT id, nom, capacitat FROM sala ORDER BY nom"
    ).fetchall()
    reserves = db.execute(
        "SELECT sala_id, niu, hora_inici, hora_fi FROM reserva "
        "WHERE data = ? AND estat = 'activa'",
        (data,),
    ).fetchall()

    reserves_per_sala = {}
    for reserva in reserves:
        reserves_per_sala.setdefault(reserva["sala_id"], []).append(reserva)

    files = []
    for sala in sales:
        reserves_sala = reserves_per_sala.get(sala["id"], [])
        celles = []
        for hora in HORES_GRAELLA:
            estat = "Lliure"
            classe = "lliure"
            for reserva in reserves_sala:
                if reserva["hora_inici"] <= hora < reserva["hora_fi"]:
                    if reserva["niu"] == niu_actual:
                        estat = "La meva"
                        classe = "la-meva"
                    else:
                        estat = "Ocupada"
                        classe = "ocupada"
                    break
            celles.append({"hora": hora, "estat": estat, "classe": classe})
        files.append({"sala": sala, "celles": celles})

    return files
