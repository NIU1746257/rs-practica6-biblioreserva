# SPECIFICATIONS.md — Sistema BiblioReserva (v1.0)

**Equip:** SSD_421_4 — Ivan Tejero (1746257), Alex Cadevall (1744540), Oriol Vila (1748160)
**Opció de projecte:** Opció 1 — Aplicació centrada en dades i persistència (Flask + SQLite)

### Historial d'iteracions
| Versió | Increment | Què s'incorpora |
|---|---|---|
| v1.0 | Increment 1 (MVP) | Alta de sales, identificació per NIU, creació de reserves amb control d'horari, dates i solapaments, llista de reserves pròpies i graella d'ocupació diària. US-01 a US-05, RF-01 a RF-15, GS-01 a GS-16. |

## 1. Visió General
BiblioReserva és una aplicació web per reservar les sales d'estudi en grup de la biblioteca de la facultat. Actualment les reserves es fan presencialment o per correu i és habitual trobar sales ocupades sense saber-ho o reserves duplicades.

**Actors**
- **Estudiant:** s'identifica amb el seu nom i NIU (sense contrasenya), reserva sales i consulta l'ocupació.
- **Personal de la biblioteca:** dona d'alta les sales.

**Regles de negoci generals**
- La biblioteca obre de **08:00 a 21:00**. Les reserves comencen i acaben en hores en punt dins d'aquest horari.
- Dues reserves **actives** de la mateixa sala i el mateix dia no es poden solapar. Dues reserves contigües (una acaba a les 10:00 i l'altra comença a les 10:00) **sí** que són vàlides.

**Dades d'exemple** (creades per `flask --app app init-db` si no hi ha cap sala):

| Sala | Capacitat |
|---|---|
| Sala A1 | 4 |
| Sala A2 | 6 |
| Sala B1 | 8 |
| Sala Gran | 12 |

## 2. User Stories (Històries d'Usuari)

### Increment 1
- **US-01:** Com a *personal de la biblioteca*, vull donar d'alta sales indicant-ne el nom i la capacitat, per tal que els estudiants les puguin reservar.
- **US-02:** Com a *estudiant*, vull identificar-me amb el meu nom i NIU, per tal que les reserves quedin associades a mi sense haver de recordar cap contrasenya.
- **US-03:** Com a *estudiant*, vull reservar una sala per a una data i una franja horària, per tal de tenir garantit un espai per estudiar en grup.
- **US-04:** Com a *estudiant*, vull consultar les meves reserves, per tal de saber quan i on he quedat amb el meu grup.
- **US-05:** Com a *estudiant*, vull veure l'ocupació de totes les sales en un dia, per tal de triar una franja lliure abans de reservar.

## 3. Models (Mermaid)

### 3.1 Model de dades (classDiagram)
Cada classe correspon a una taula SQLite. Els tipus indiquen el tipus SQLite i el format esperat.

```mermaid
classDiagram
    direction LR
    class Sala {
        +INTEGER id  PK
        +TEXT nom  UNIQUE, 1..50 caràcters
        +INTEGER capacitat  1..20
    }
    class Estudiant {
        +TEXT niu  PK, 7 dígits
        +TEXT nom  1..80 caràcters
    }
    class Reserva {
        +INTEGER id  PK
        +INTEGER sala_id  FK → Sala.id
        +TEXT niu  FK → Estudiant.niu
        +TEXT data  AAAA-MM-DD
        +TEXT hora_inici  HH:MM
        +TEXT hora_fi  HH:MM
        +TEXT estat  EstatReserva
        +TEXT creada_el  AAAA-MM-DD HH:MM:SS
        +durada_hores() int
        +se_solapa(altra: Reserva) bool
    }
    class EstatReserva {
        <<enumeration>>
        activa
        cancel·lada
    }
    Sala "1" -- "0..*" Reserva : es reserva en
    Estudiant "1" -- "0..*" Reserva : fa
    Reserva ..> EstatReserva : estat
```

**Restriccions del model**
- `Reserva.hora_inici < Reserva.hora_fi`, totes dues entre `08:00` i `21:00` i en hores en punt.
- Per a dues reserves `r1`, `r2` amb `estat = activa`, mateixa `sala_id` i mateixa `data`: `se_solapa` ⇔ `r1.hora_inici < r2.hora_fi` **i** `r1.hora_fi > r2.hora_inici`.

### 3.2 Seqüència: crear una reserva (sequenceDiagram)
Mostra l'intercanvi d'informació entre els elements del sistema quan un estudiant envia el formulari de nova reserva.

```mermaid
sequenceDiagram
    autonumber
    actor E as Estudiant
    participant N as Navegador
    participant R as routes.py (Flask)
    participant V as reserves.py
    participant DB as SQLite

    E->>N: Omple sala, data, hora d'inici i hora de fi
    N->>R: POST /reserves
    R->>R: Comprova la sessió (NIU identificat)
    R->>V: crear_reserva(niu, sala_id, data, inici, fi)
    V->>V: Valida l'horari (08:00–21:00, inici < fi)
    V->>V: Valida que la data no sigui passada

    V->>DB: SELECT reserves actives de la sala i la data
    DB-->>V: llista de reserves
    alt Hi ha solapament o alguna validació falla
        V-->>R: missatge d'error
        R-->>N: Redirecció a / amb el missatge d'error (flash)
        N-->>E: Mostra l'error i manté la graella
    else Tot correcte
        V->>DB: INSERT INTO reserva (..., estat='activa')
        DB-->>V: id de la reserva
        V-->>R: None (sense error)
        R-->>N: Redirecció a / amb «Reserva creada correctament.»
        N-->>E: Mostra la reserva a «Les meves reserves» i a la graella
    end
```

## 4. Requisits
Redactats amb el patró SOPHIST: *[Condició] el sistema ha de [proporcionar a <actor> la capacitat de | ser capaç de] <procés> <objecte> <complement>*.

### 4.1 Requisits funcionals — Increment 1
| ID | Requisit | US |
|---|---|---|
| RF-01 | El sistema ha de proporcionar al personal de la biblioteca la capacitat de donar d'alta una sala indicant-ne el nom (text d'1 a 50 caràcters) i la capacitat (nombre enter). | US-01 |
| RF-02 | Si ja existeix una sala amb el mateix nom (sense distingir majúscules i minúscules), el sistema ha de rebutjar l'alta i mostrar el missatge «Ja existeix una sala amb aquest nom.». | US-01 |
| RF-03 | Si el nom és buit o la capacitat no és un nombre enter entre 1 i 20, el sistema ha de rebutjar l'alta i mostrar «El nom de la sala és obligatori.» o «La capacitat ha de ser un nombre enter entre 1 i 20.», respectivament. Si l'alta és correcta, ha de mostrar «Sala creada correctament.». | US-01 |
| RF-04 | El sistema ha de proporcionar a l'estudiant la capacitat d'identificar-se indicant el seu nom i el seu NIU. Si el NIU no existeix, el sistema ha de registrar l'estudiant; si ja existeix, ha de recuperar-ne les dades desades. | US-02 |
| RF-05 | Si el nom és buit o el NIU no té exactament 7 dígits, el sistema ha de rebutjar la identificació i mostrar «El nom és obligatori.» o «El NIU ha de tenir exactament 7 dígits.», respectivament. | US-02 |
| RF-06 | Mentre l'estudiant no estigui identificat, el sistema ha de redirigir qualsevol pàgina d'estudiant a la pàgina d'identificació. Quan l'estudiant tanqui la sessió, el sistema ha d'esborrar-ne la identificació. | US-02 |
| RF-07 | El sistema ha de proporcionar a l'estudiant identificat la capacitat de crear una reserva indicant la sala, la data, l'hora d'inici i l'hora de fi. | US-03 |
| RF-08 | Si l'hora d'inici o de fi està fora de l'horari de 08:00 a 21:00 o no és una hora en punt, el sistema ha de rebutjar la reserva i mostrar «Les reserves només es poden fer en hores en punt entre les 08:00 i les 21:00.». Si l'hora de fi no és posterior a la d'inici, ha de mostrar «L'hora de fi ha de ser posterior a l'hora d'inici.». | US-03 |
| RF-09 | Si la data de la reserva és anterior a avui, o és avui i l'hora d'inici ja ha passat, el sistema ha de rebutjar la reserva i mostrar «No es poden fer reserves en el passat.». | US-03 |
| RF-10 | Si existeix una reserva activa de la mateixa sala i data que se solapa amb la franja sol·licitada, el sistema ha de rebutjar la reserva i mostrar «La sala ja està reservada en aquesta franja.». Les franges contigües no es consideren solapades. | US-03 |
| RF-11 | Quan totes les validacions són correctes, el sistema ha de desar la reserva amb l'estat `activa` i mostrar «Reserva creada correctament.». Les validacions s'apliquen en l'ordre RF-08, RF-09 i RF-10, i només es mostra el primer error trobat. | US-03 |
| RF-12 | El sistema ha de mostrar a l'estudiant identificat la llista de les seves reserves (sala, data, franja i estat), ordenades per data i hora d'inici ascendents. Si no en té cap, ha de mostrar «Encara no tens cap reserva.». | US-04 |
| RF-13 | El sistema ha de mostrar una graella d'ocupació per a la data seleccionada (per defecte, avui) amb una fila per sala i una columna per cada hora de 08:00 a 20:00. Cada cel·la ha d'indicar «Lliure», «Ocupada» o «La meva» segons les reserves actives. | US-05 |
| RF-14 | El sistema ha de ser capaç de desar les sales, els estudiants i les reserves en una base de dades SQLite (`instance/biblioreserva.db`), de manera que les dades es conservin quan es reinicia l'aplicació. | — |
| RF-15 | El sistema ha de proporcionar a l'equip de desenvolupament la comanda `flask --app app init-db`, que crea les taules si no existeixen i, si no hi ha cap sala, insereix les quatre sales d'exemple de la secció 1. | US-01 |

### 4.3 Requisits no funcionals
| ID | Requisit |
|---|---|
| RNF-01 | La interfície ha d'estar íntegrament en català i ha de ser usable en pantalles d'ordinador i de mòbil (disseny adaptable amb CSS propi). |
| RNF-02 | El sistema ha de fer servir només les llibreries de `requirements.txt` i el mòdul estàndard `sqlite3`, sense ORM ni frameworks CSS/JS externs. |
| RNF-03 | Totes les consultes SQL han d'estar parametritzades per evitar injeccions SQL. |
| RNF-04 | Cada escenari Gherkin de la secció 5 ha de tenir com a mínim un test automàtic amb pytest, i tots els tests han de passar en finalitzar cada increment. |
| RNF-05 | Les dates s'han de mostrar a l'usuari en format `DD/MM/AAAA` i les hores en format `HH:MM`. |

## 5. Criteris d'acceptació i proves (Gherkin scenarios)
Context comú per a tots els escenaris: la base de dades conté les sales d'exemple de la secció 1 i **avui és 2026-12-14 a les 09:30**.

### Increment 1

```gherkin
Característica: Gestió de sales (RF-01, RF-02, RF-03)

  Escenari: GS-01 Alta d'una sala correcta
    Quan el personal dona d'alta la sala "Sala C1" amb capacitat 5
    Aleshores es mostra el missatge "Sala creada correctament."
    I la llista de sales conté "Sala C1" amb capacitat 5

  Escenari: GS-02 Alta d'una sala amb nom repetit
    Quan el personal dona d'alta la sala "sala a1" amb capacitat 4
    Aleshores es mostra el missatge "Ja existeix una sala amb aquest nom."
    I la llista de sales conté 4 sales

  Escenari: GS-03 Alta d'una sala amb capacitat invàlida
    Quan el personal dona d'alta la sala "Sala C2" amb capacitat 25
    Aleshores es mostra el missatge "La capacitat ha de ser un nombre enter entre 1 i 20."
    I la sala "Sala C2" no existeix
```

```gherkin
Característica: Identificació de l'estudiant (RF-04, RF-05, RF-06)

  Escenari: GS-04 Identificació d'un estudiant nou
    Quan l'estudiant s'identifica amb el nom "Anna Puig" i el NIU "1234567"
    Aleshores es mostra la pàgina principal amb el text "Hola, Anna Puig"
    I l'estudiant amb NIU "1234567" queda registrat

  Escenari: GS-05 NIU amb format incorrecte
    Quan l'estudiant s'identifica amb el nom "Anna Puig" i el NIU "12AB"
    Aleshores es mostra el missatge "El NIU ha de tenir exactament 7 dígits."
    I l'estudiant continua a la pàgina d'identificació

  Escenari: GS-06 Accés sense identificar-se
    Donat que l'estudiant no s'ha identificat
    Quan accedeix a la pàgina principal "/"
    Aleshores és redirigit a la pàgina d'identificació "/login"
```

```gherkin
Característica: Creació de reserves (RF-07 a RF-11)

  Rerefons:
    Donat que l'estudiant "Anna Puig" (NIU "1234567") s'ha identificat

  Escenari: GS-07 Reserva correcta
    Quan reserva la "Sala A1" el 2026-12-15 de 10:00 a 12:00
    Aleshores es mostra el missatge "Reserva creada correctament."
    I la reserva apareix a "Les meves reserves" amb l'estat "activa"

  Escenari: GS-08 Reserva fora de l'horari
    Quan reserva la "Sala A1" el 2026-12-15 de 20:00 a 22:00
    Aleshores es mostra el missatge "Les reserves només es poden fer en hores en punt entre les 08:00 i les 21:00."
    I no es crea cap reserva

  Escenari: GS-09 Hora de fi anterior a la d'inici
    Quan reserva la "Sala A1" el 2026-12-15 de 12:00 a 11:00
    Aleshores es mostra el missatge "L'hora de fi ha de ser posterior a l'hora d'inici."

  Escenari: GS-10 Reserva en una data passada
    Quan reserva la "Sala A1" el 2026-12-13 de 10:00 a 11:00
    Aleshores es mostra el missatge "No es poden fer reserves en el passat."

  Escenari: GS-11 Reserva avui en una hora que ja ha passat
    Quan reserva la "Sala A1" el 2026-12-14 de 09:00 a 10:00
    Aleshores es mostra el missatge "No es poden fer reserves en el passat."

  Escenari: GS-12 Reserva solapada amb una altra
    Donat que existeix una reserva activa de la "Sala A1" el 2026-12-15 de 10:00 a 12:00
    Quan reserva la "Sala A1" el 2026-12-15 d'11:00 a 13:00
    Aleshores es mostra el missatge "La sala ja està reservada en aquesta franja."
    I no es crea cap reserva

  Escenari: GS-13 Reserves contigües
    Donat que existeix una reserva activa de la "Sala A1" el 2026-12-15 de 10:00 a 12:00
    Quan reserva la "Sala A1" el 2026-12-15 de 12:00 a 13:00
    Aleshores es mostra el missatge "Reserva creada correctament."
```

```gherkin
Característica: Consulta de reserves i ocupació (RF-12, RF-13, RF-14, RF-15)

  Escenari: GS-14 Estudiant sense reserves
    Donat que l'estudiant "Anna Puig" s'ha identificat i no té cap reserva
    Quan consulta la pàgina principal
    Aleshores a "Les meves reserves" es mostra "Encara no tens cap reserva."

  Escenari: GS-15 Graella d'ocupació d'un dia
    Donat que "Anna Puig" té una reserva de la "Sala A1" el 2026-12-15 de 10:00 a 12:00
    I que "Marc Soler" té una reserva de la "Sala B1" el 2026-12-15 de 16:00 a 17:00
    Quan "Anna Puig" consulta la graella del 2026-12-15
    Aleshores les cel·les de la "Sala A1" de 10:00 i 11:00 mostren "La meva"
    I la cel·la de la "Sala B1" de 16:00 mostra "Ocupada"
    I la resta de cel·les mostren "Lliure"

  Escenari: GS-16 Persistència i dades d'exemple
    Donat que la base de dades està buida
    Quan s'executa la comanda "flask --app app init-db"
    Aleshores existeixen les sales "Sala A1", "Sala A2", "Sala B1" i "Sala Gran"
    I si es torna a executar la comanda continuen existint només 4 sales
```
