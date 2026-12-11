# TASKS.md — BiblioReserva

Llegenda: `[ ]` pendent · `[/]` en curs · `[x]` completada.
Cada tasca s'implementa amb els seus tests (escenaris GS indicats) i acaba amb `python3 -m pytest test -q` en verd.

## Increment 1: MVP de reserves

**Objectiu:** un estudiant identificat pot reservar una sala sense solapaments, veure les seves reserves i la graella d'ocupació del dia. El personal pot donar d'alta sales. (US-01 a US-05)

### Tasques d'Execució:
- [ ] Tasca 1.1: Crear l'estructura del projecte (`app/__init__.py` amb `create_app(config)`, `app/rellotge.py` amb `avui()` i `ara()`, `test/conftest.py` amb les fixtures `app`, `client` i BD temporal) i una ruta `/` provisional. (Requisits RNF-02, RNF-04)
- [ ] Tasca 1.2: Crear `app/db.py` amb l'esquema de les taules `sala`, `estudiant` i `reserva` segons el model de dades 3.1, les funcions `get_db()` / `close_db()` i la comanda `flask --app app init-db` amb les sales d'exemple. (Requisits RF-14, RF-15, RNF-03 · GS-16)
- [ ] Tasca 1.3: Crear la plantilla `base.html` (capçalera, menú de navegació, zona de missatges flash) i el full d'estils `style.css` adaptable. (Requisits RNF-01, RNF-05)
- [ ] Tasca 1.4: Implementar `app/sales.py` i la pàgina `/sales` per llistar i donar d'alta sales amb les seves validacions. (Requisits RF-01, RF-02, RF-03 · GS-01, GS-02, GS-03)
- [ ] Tasca 1.5: Implementar `app/estudiants.py` i les rutes `/login` i `/logout`, i protegir les pàgines d'estudiant perquè redirigeixin a `/login`. (Requisits RF-04, RF-05, RF-06 · GS-04, GS-05, GS-06)
- [ ] Tasca 1.6: Implementar a `app/reserves.py` les funcions de validació d'horari, data passada i solapament, sense dependre de Flask. (Requisits RF-08, RF-09, RF-10 · GS-08 a GS-13)
- [ ] Tasca 1.7: Implementar `crear_reserva()` i el formulari «Nova reserva» a la pàgina principal (`POST /reserves`), aplicant les validacions en l'ordre de RF-11. (Requisits RF-07, RF-11 · GS-07)
- [ ] Tasca 1.8: Mostrar «Les meves reserves» a la pàgina principal. (Requisits RF-12 · GS-14)
- [ ] Tasca 1.9: Mostrar la graella d'ocupació del dia amb selector de data a la pàgina principal. (Requisits RF-13 · GS-15)
- [ ] Tasca 1.10: Validació final de l'increment: executar tota la suite, comprovar que cada GS-01 a GS-16 té el seu test i provar l'aplicació al navegador. (Requisits RNF-04)
