# TASKS.md — BiblioReserva

Llegenda: `[ ]` pendent · `[/]` en curs · `[x]` completada.
Cada tasca s'implementa amb els seus tests (escenaris GS indicats) i acaba amb `python3 -m pytest test -q` en verd.

## Increment 1: MVP de reserves

**Objectiu:** un estudiant identificat pot reservar una sala sense solapaments, veure les seves reserves i la graella d'ocupació del dia. El personal pot donar d'alta sales. (US-01 a US-05)

### Tasques d'Execució:
- [x] Tasca 1.1: Crear l'estructura del projecte (`app/__init__.py` amb `create_app(config)`, `app/rellotge.py` amb `avui()` i `ara()`, `test/conftest.py` amb les fixtures `app`, `client` i BD temporal) i una ruta `/` provisional. (Requisits RNF-02, RNF-04)
- [x] Tasca 1.2: Crear `app/db.py` amb l'esquema de les taules `sala`, `estudiant` i `reserva` segons el model de dades 3.1, les funcions `get_db()` / `close_db()` i la comanda `flask --app app init-db` amb les sales d'exemple. (Requisits RF-14, RF-15, RNF-03 · GS-16)
- [x] Tasca 1.3: Crear la plantilla `base.html` (capçalera, menú de navegació, zona de missatges flash) i el full d'estils `style.css` adaptable. (Requisits RNF-01, RNF-05)
- [x] Tasca 1.4: Implementar `app/sales.py` i la pàgina `/sales` per llistar i donar d'alta sales amb les seves validacions. (Requisits RF-01, RF-02, RF-03 · GS-01, GS-02, GS-03)
- [x] Tasca 1.5: Implementar `app/estudiants.py` i les rutes `/login` i `/logout`, i protegir les pàgines d'estudiant perquè redirigeixin a `/login`. (Requisits RF-04, RF-05, RF-06 · GS-04, GS-05, GS-06)
- [x] Tasca 1.6: Implementar a `app/reserves.py` les funcions de validació d'horari, data passada i solapament, sense dependre de Flask. (Requisits RF-08, RF-09, RF-10 · GS-08 a GS-13)
- [x] Tasca 1.7: Implementar `crear_reserva()` i el formulari «Nova reserva» a la pàgina principal (`POST /reserves`), aplicant les validacions en l'ordre de RF-11. (Requisits RF-07, RF-11 · GS-07)
- [x] Tasca 1.8: Mostrar «Les meves reserves» a la pàgina principal. (Requisits RF-12 · GS-14)
- [x] Tasca 1.9: Mostrar la graella d'ocupació del dia amb selector de data a la pàgina principal. (Requisits RF-13 · GS-15)
- [x] Tasca 1.10: Validació final de l'increment: executar tota la suite, comprovar que cada GS-01 a GS-16 té el seu test i provar l'aplicació al navegador. (Requisits RNF-04)

## Increment 2: Gestió avançada i estadístiques

**Objectiu:** els estudiants poden cancel·lar reserves i cercar sales lliures, s'apliquen els límits d'ús i el personal disposa d'un panell d'estadístiques. (US-06 a US-09)

### Tasques d'Execució:
- [x] Tasca 2.1: Afegir la validació de durada màxima de 2 hores a `crear_reserva()`. (Requisits RF-18, RF-11 · GS-20)
- [x] Tasca 2.2: Afegir la validació del màxim de 3 reserves actives per estudiant. (Requisits RF-19, RF-11 · GS-21)
- [x] Tasca 2.3: Implementar `cancellar_reserva()` i el botó «Cancel·lar» a «Les meves reserves» (`POST /reserves/<id>/cancellar`). (Requisits RF-16, RF-17 · GS-17, GS-18, GS-19, GS-22)
- [ ] Tasca 2.4: Implementar `cercar_sales_lliures()` i la pàgina `/sales-lliures` amb el formulari de cerca i el botó de reserva directa. (Requisits RF-20, RF-21 · GS-23, GS-24, GS-25)
- [ ] Tasca 2.5: Implementar a `app/estadistiques.py` les consultes del panell (totals, reserves i hores per sala, franges més demandades). (Requisits RF-22, RF-23 · GS-26, GS-27)
- [ ] Tasca 2.6: Crear la pàgina `/estadistiques` amb targetes de resum, barres horitzontals per sala i el missatge sense dades. (Requisits RF-22, RF-23, RF-24 · GS-28)
- [ ] Tasca 2.7: Validació final de l'increment: executar tota la suite, comprovar que cada GS-01 a GS-28 té el seu test i provar l'aplicació al navegador. (Requisits RNF-04)
