"""Connexió, esquema SQL i comanda init-db de BiblioReserva."""
import sqlite3

import click
from flask import current_app, g

ESQUEMA = """
CREATE TABLE IF NOT EXISTS sala (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL UNIQUE,
    capacitat INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS estudiant (
    niu TEXT PRIMARY KEY,
    nom TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reserva (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sala_id INTEGER NOT NULL,
    niu TEXT NOT NULL,
    data TEXT NOT NULL,
    hora_inici TEXT NOT NULL,
    hora_fi TEXT NOT NULL,
    estat TEXT NOT NULL DEFAULT 'activa'
        CHECK (estat IN ('activa', 'cancel·lada')),
    creada_el TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sala_id) REFERENCES sala (id),
    FOREIGN KEY (niu) REFERENCES estudiant (niu)
);
"""

SALES_EXEMPLE = [
    ("Sala A1", 4),
    ("Sala A2", 6),
    ("Sala B1", 8),
    ("Sala Gran", 12),
]


def get_db():
    """Retorna la connexió SQLite de la petició actual."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(e=None):
    """Tanca la connexió SQLite de la petició actual."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Crea les taules i, si no hi ha cap sala, afegeix les d'exemple."""
    db = get_db()
    db.executescript(ESQUEMA)

    total_sales = db.execute("SELECT COUNT(*) FROM sala").fetchone()[0]
    if total_sales == 0:
        db.executemany(
            "INSERT INTO sala (nom, capacitat) VALUES (?, ?)",
            SALES_EXEMPLE,
        )
    db.commit()


@click.command("init-db")
def init_db_command():
    """Crea la base de dades i hi afegeix les sales d'exemple."""
    init_db()
    click.echo("Base de dades inicialitzada.")


def init_app(app):
    """Registra el tancament de connexions i la comanda init-db."""
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
