# AGENTS.md — Directives per a OpenCode (BiblioReserva)

Aquest fitxer defineix com ha de treballar l'agent. Les fonts de veritat són, per ordre:
`SPECIFICATIONS.md` (què ha de fer el sistema) i `TASKS.md` (en quin ordre es construeix).
Si una tasca entra en conflicte amb l'especificació, l'agent s'atura i ho pregunta.

## Entorn i Stack Tècnic
- Python 3.11 dins del Dev Container (`mcr.microsoft.com/devcontainers/python:3.11`).
- Backend: Flask 3 amb el patró *application factory* (`create_app`).
- Frontend: plantilles Jinja2 i un únic full d'estils propi `app/static/style.css`. Sense frameworks CSS ni JavaScript externs (ni Bootstrap, ni CDN).
- Persistència: SQLite3 amb el mòdul estàndard `sqlite3`. Sense ORM. Totes les consultes són parametritzades (`?`), mai amb f-strings.
- Proves: `pytest` + `pytest-flask`, amb una base de dades temporal per a cada test.
- Llibreries autoritzades: NOMÉS les de `requirements.txt`. Està prohibit instal·lar-ne d'altres o modificar `requirements.txt`.

## Estructura del projecte
```
app/
  __init__.py      # create_app(config) i registre de blueprints
  db.py            # connexió, esquema SQL i comanda init-db
  rellotge.py      # funcions avui() i ara(): única font de la data/hora actual
  sales.py         # lògica de sales
  estudiants.py    # lògica d'identificació
  reserves.py      # lògica i validacions de reserves (sense Flask)
  estadistiques.py # consultes del panell (Increment 2)
  routes.py        # rutes web (només criden la lògica)
  templates/       # base.html i una plantilla per pàgina
  static/style.css
test/
  conftest.py      # fixtures app, client i BD temporal
  test_*.py        # un fitxer per mòdul
instance/biblioreserva.db  # BD real (no es puja a Git)
```

## Comandes de Desenvolupament
- Instal·lar dependències: `pip install --user -r requirements.txt`
- Crear la BD amb sales d'exemple: `flask --app app init-db`
- Executar l'aplicació: `flask --app app run --host 0.0.0.0 --port 5000` → http://localhost:5000
- Executar les proves: `python3 -m pytest test -q`

## Convencions de Codi
- PEP 8. Noms de variables, funcions, comentaris, docstrings i textos de la interfície en **català**.
- La lògica de negoci va als mòduls de `app/` i NO a `routes.py`; les rutes només llegeixen el formulari, criden la lògica i mostren el resultat.
- Les funcions de validació retornen el missatge d'error exacte de l'especificació (o `None` si és vàlid). Els missatges s'han de copiar literalment dels escenaris Gherkin.
- La data i l'hora actuals s'obtenen SEMPRE amb `rellotge.avui()` / `rellotge.ara()` perquè els tests les puguin substituir amb `monkeypatch`.
- Les hores es desen com a text `HH:MM` i les dates com a `AAAA-MM-DD`.

## Regles de Gestió de Tasques (`TASKS.md`)
1. Executa **una sola tasca per torn**: la primera amb `[ ]`.
2. Abans de programar, canvia-la a `[/]` (en curs).
3. Implementa-la juntament amb els tests dels escenaris Gherkin (GS) dels requisits que indica.
4. Executa `python3 -m pytest test -q`. Si algun test falla, corregeix-ho abans de continuar.
5. Marca la tasca com `[x]`, mostra un resum (fitxers tocats i resultat de pytest) i **atura't** a esperar confirmació.
6. No facis `git commit`: els commits els fa l'equip després de revisar cada tasca.

## Restriccions de Desenvolupament
- No modifiquis `SPECIFICATIONS.md`, `AGENTS.md`, `requirements.txt` ni `.devcontainer/`.
- Només pots crear o modificar fitxers dins de `app/`, `test/` i marcar l'estat a `TASKS.md`.
- No implementis funcionalitats d'un increment posterior al de la tasca actual.
- Si un requisit és ambigu, no l'inventis: pregunta.
