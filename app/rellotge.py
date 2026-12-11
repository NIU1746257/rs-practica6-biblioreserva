"""Única font de la data i l'hora actuals del sistema."""
from datetime import date, datetime


def avui():
    """Retorna la data actual en format AAAA-MM-DD."""
    return date.today().isoformat()


def ara():
    """Retorna l'hora actual en format HH:MM."""
    return datetime.now().strftime("%H:%M")
