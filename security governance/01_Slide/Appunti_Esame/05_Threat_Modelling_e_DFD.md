# Capitolo 05 — Introduzione al Threat Modelling e Data Flow Diagrams (DFD)

> **Fonti:** `04_SG-Lecture 11-2026-2027.pdf` + `05_SG-Lecture 11-2026-2027.pptx` (45 slide; note del docente presenti ma senza contenuto, solo numeri)
> **Docente:** Silvia Bonomi
> Collegamento: nel capitolo 02 si è detto che per i rischi malicious servono tecniche di *threat modelling* per stimare la likelihood. Qui inizia quel discorso; il capitolo 06 lo completa con STRIDE in dettaglio, attack tree e attack library.

---

## 🎯 Panoramica dell'argomento

Il **threat modelling** è il modo strutturato di rispondere a *"cosa può andare storto nel sistema che sto costruendo?"*. È il ponte tra il risk management "da manager" (capitoli 02–04) e l'analisi tecnica dei sistemi. Il capitolo introduce le **4 domande** del threat modelling, il mnemonico **STRIDE**, le **tre strategie** (asset-centric, attacker-centric, software-centric) e soprattutto i **Data Flow Diagrams**, con regole, livelli e un esempio completo. Saper **disegnare un DFD corretto e metterci sopra i trust boundary** è una competenza da esercizio d'esame.

---

## 1. Cos'è il Threat Modelling

> **Definizione:** il threat modelling è un **approccio strutturato** per **identificare, quantificare e affrontare** le minacce. Permette allo staff di sicurezza di **comunicare il danno potenziale** dei difetti di sicurezza e di **prioritizzare** gli interventi correttivi.

**Obiettivi:**
- **rafforzare** la protezione;
- migliorare la **preparazione** (preparedness);
- aumentare la **consapevolezza** (awareness);
- **supportare il risk management**.

### 1.1 Cos'è una minaccia (visione del threat modelling)
Una **THREAT** nasce dall'incontro tra:
- una **Vulnerability**: difetto (flaw), debolezza (weakness);
- una **THREAT SOURCE**, a sua volta composta da:
  - un **Actor**: persona, organizzazione, governo;
  - una **Motivation**: finanziaria, politica, pubblicità.

```
       THREAT SOURCE
   ┌──────────────────────┐
   │ Actor  +  Motivation │ ──┐
   └──────────────────────┘   ├──▶ THREAT
          Vulnerability ──────┘
```

### 1.2 Minaccia e rischio
$$
\text{RISK} = \text{THREAT} \times \text{PROBABILITY} \times \text{IMPACT}
$$
(è la stessa idea già vista nel capitolo 01: $\text{Risk} = (\text{Threat} \times \text{Probability}) \times \text{Impact}$.)

---

## 2. ⭐ Le 4 domande del Threat Modelling

Si impara il threat modelling partendo da **quattro domande chiave**:

| # | Domanda | Strumento tipico |
|---|---|---|
| 1 | **Cosa stai costruendo?** (*What are you building?*) | **Diagrammi** (DFD), **trust boundary** |
| 2 | **Cosa può andare storto?** (*What can go wrong?*) | **STRIDE**, attack tree, attack library |
| 3 | **Cosa fai per le cose che possono andare storte?** (*What should you do about it?*) | Mitigazioni, contromisure |
| 4 | **Hai fatto un'analisi decente?** (*Did you do a decent job?*) | Verifica, revisione |

### 2.1 Cosa stai costruendo? → Diagrammi e trust boundary
I **diagrammi** sono un ottimo modo per comunicare cosa si sta costruendo. Esempio della slide: un **corporate data centre** (browser → web server → business logic → database) collegato a un **web storage off-site**. Il passo fondamentale è **identificare i trust boundary**: i confini dove cambia il livello di fiducia (es. tra Internet e il data centre, tra il data centre e lo storage esterno).

### 2.2 Cosa può andare storto? → STRIDE
Il modo più semplice per rispondere è il mnemonico **STRIDE**:

| Lettera | Minaccia | Significato | Proprietà violata |
|---|---|---|---|
| **S** | **Spoofing** | **Fingersi** qualcosa o qualcuno che non si è | Autenticazione |
| **T** | **Tampering** | **Modificare** qualcosa che non si dovrebbe: pacchetti in rete (anche wireless), bit su disco, bit in memoria | Integrità |
| **R** | **Repudiation** | **Negare** di aver fatto qualcosa (che lo si sia fatto o no) | Non ripudio |
| **I** | **Information Disclosure** | **Esporre** informazioni a chi non è autorizzato a vederle | Confidenzialità |
| **D** | **Denial of Service** | Attacchi contro la **disponibilità**: far crashare il sistema, renderlo inutilizzabilmente lento, riempirne lo storage | Disponibilità |
| **E** | **Elevation of Privilege** | Un programma o utente è **tecnicamente in grado** di fare cose che **non dovrebbe** poter fare | Autorizzazione |

*(La colonna "proprietà violata" è un'integrazione utile: verrà ripresa nel capitolo 06.)*

**Esempio applicato al data centre (slide 8):**
| Domanda guida | Minaccia STRIDE |
|---|---|
| Come sai che il browser è usato dalla **persona che ti aspetti**? | **Spoofing** (e Information Disclosure) |
| Cosa succede se qualcuno **modifica i dati nel database**? | **Tampering** |
| Va bene che le informazioni passino da un box all'altro **senza cifratura**? | **Information Disclosure** e **Tampering** |

> 💡 **In parole semplici:** STRIDE è una checklist di sei "cattive azioni". Per ogni pezzo del tuo disegno ti chiedi: *qualcuno può fingersi lui? modificarlo? negare di averlo usato? leggerne i segreti? bloccarlo? usarlo per fare più di quanto gli è permesso?*

### 2.3 Consigli per identificare le minacce
1. **Parti dalle entità esterne** (sono il punto di ingresso naturale di un attaccante).
2. **Non ignorare mai una minaccia** solo perché non è quella che stai cercando in questo momento: annotala.
3. **Concentrati sulle minacce realizzabili** (*feasible*).

---

## 3. ⭐ Le tre strategie di Threat Modelling

| Strategia | Punto di partenza | Domanda guida |
|---|---|---|
| **Asset-centric** | Gli **asset** | *Cosa voglio proteggere / cosa vuole l'attaccante?* |
| **Attacker-centric** | Gli **attaccanti** | *Chi mi attacca e come?* |
| **Software-centric** | Il **software/sistema** che si sta costruendo | *Come è fatto il sistema e dove può rompersi?* |

### 3.1 Asset-centric
Gli "asset" possono essere di tre tipi:
- **cose che gli attaccanti vogliono** — di solito **tangibili** (dati, denaro…);
- **cose che vuoi proteggere** — spesso **intangibili** (es. **reputazione** dell'azienda);
- **stepping stone** verso una delle due (es. un server compromesso usato per arrivare al database).

**Come si applica:**
1. fare una **lista degli asset** e chiedersi come un attaccante potrebbe minacciare ciascuno;
2. collegare ogni asset ai **sistemi** (o insiemi di sistemi) specifici;
3. **disegnare i sistemi** (asset, componenti, interconnessioni) finché non si riesce a "**raccontarne una storia**";
4. applicare al modello un **attack set come STRIDE** oppure un **brainstorming centrato sull'attaccante**.

### 3.2 Attacker-centric
- Gli esperti possono usare **liste di attaccanti** (profili/tipologie) per trovare minacce;
- una lista di attaccanti dà **struttura** a un brainstorming;
- fa emergere possibilità **centrate sull'uomo** (motivazioni, comportamenti) che altri approcci trascurano.

*(È l'approccio già usato per i rischi malicious nel caso AMI: script kiddie, cyber-terrorist, hacktivist.)*

### 3.3 Software-centric
**Il problema di fondo:**
- *Mondo ideale:* **requisiti = funzionalità implementate**.
- *Mondo reale:* le funzionalità implementate coprono solo in parte i requisiti, e in più contengono **funzionalità non volute e non documentate** e **bug**. È proprio lì che si annidano le vulnerabilità.

```
Mondo ideale:   [ Requisiti ] == [ Implementazione ]
Mondo reale:    [ Requisiti ]  ∩  [ Implementazione ] + funzionalità non volute/non documentate + bug
```

**Livelli di attacco:**
| Livello | Esempi di attacco |
|---|---|
| **Network** | Packet spoofing, … |
| **Host** | Buffer overflow, percorsi illeciti, … |
| **Application** | SQL injection, XSS, input tampering, … |

**Quando si fa:**
- *idealmente* il threat model si crea **in fase di design**, prima di qualsiasi deployment;
- *in pratica* si fa spesso su **sistemi esistenti**, come parte della **manutenzione**;
- i più adatti a identificare le minacce sono i **progettisti con esperienza di sicurezza**.

**Security nel ciclo di sviluppo (Secure SDLC, slide 20):**
| Fase | Attività core | Attività di **sicurezza** |
|---|---|---|
| Planning | — | — |
| Requirements & Analysis | Requisiti funzionali, non funzionali, tecnici | **Security Objectives** |
| Architecture & Design | Linee guida di design, review dell'architettura | ⭐ **Threat Modeling**, Architectural Risk Analysis |
| Development | Unit test, code review, daily build | **Security Code Review** |
| Testing | Test di integrazione e di sistema | **Security Testing** |
| Deployment | Deployment review | **Penetration Testing** |
| Maintenance | — | **Risk Assessment** |

> 💡 **In parole semplici:** il threat modelling è come controllare il progetto di una casa *prima* di costruirla (dove sono porte e finestre? chi può entrare?). Farlo dopo si può, ma costa di più: è come aggiungere le inferriate a casa finita.

---

## 4. Come modellare il software

| Tecnica | Caratteristiche |
|---|---|
| **Flow chart** | Usato meno; **difficile sovrapporci le minacce** |
| **Data Flow Diagram (DFD)** | **Gerarchico**; centrato sui **dati in ingresso**; è la rappresentazione usata da **Microsoft** |
| **UML** | **Familiare agli sviluppatori**; diagrammi object-oriented e a componenti |

Per il threat modelling si usano soprattutto i **DFD**.

---

## 5. ⭐ Data Flow Diagrams

> **Definizione:** un DFD è una **rappresentazione grafica del flusso di dati** attraverso un sistema informativo.

Un DFD permette di visualizzare: **quali dati entrano**, **quali escono**, i **passi di elaborazione**, le attività di **persistenza** dei dati.
È utile per il threat modelling perché dà una **visione d'insieme di come il sistema gestisce gli asset** da proteggere.

### 5.1 Gli elementi di un DFD

| Elemento | Simbolo | Significato | Esempi |
|---|---|---|---|
| **External entity** | Rettangolo | Persone o codice **fuori dal tuo controllo** | Il cliente, microsoft.com |
| **Data flow** | Freccia | Comunicazione tra processi, o tra processi e data store | Connessioni di rete, HTTP, RPC, LPC |
| **Process** | Cerchio | Qualsiasi **codice in esecuzione** | Codice in C, C#, Python, PHP |
| **Data store** | Due linee parallele | Cose che **memorizzano dati** | File, database, Windows Registry, memoria condivisa |
| **Trust boundary** | Linea tratteggiata | **Limiti di fiducia** tra sotto-parti del sistema | Confine Internet/DMZ, utente/kernel |

**External entity (terminator)**
- può comparire **più volte** nel diagramma;
- **non fa parte** del sistema studiato: può appartenere alla stessa organizzazione ma è **fuori dall'influenza** del sistema → **nessun controllo diretto**;
- può rappresentare un altro sistema/sottosistema della stessa organizzazione;
- **deve** ricevere dati dal sistema o inviarne;
- va posizionata ai **bordi** del DFD.

**Data flow**
- rappresenta dati che si muovono tra elementi; è **sempre orientato**;
- ogni freccia ha un **nome** che indica il dato specifico trasportato;
- un **fork** indica che lo stesso dato va a due destinazioni; dati uguali da più sorgenti possono essere **uniti** (join).

**Process**
- è dove si implementa la **logica di business**;
- si nomina con **verbo + oggetto**: es. *"Calculate (verbo) average income (oggetto)"*;
- ogni processo rappresenta **una sola funzione** o azione;
- **doppio cerchio** = processo **composito**, scomponibile in sotto-processi a un livello inferiore;
- numerazione **univoca**: la scomposizione del processo *x* genera i processi *x.1, x.2, …*

**Data store**
- il nome è di solito il **plurale** del dato che vi entra (es. *Orders*, *Payments*);
- può essere **duplicato** per evitare incroci di linee;
- può essere **condiviso** da più sistemi;
- il contenuto è dettagliato altrove, in un **data dictionary**.

**Trust boundary**
- rappresenta i **limiti di affidabilità** di sotto-parti del sistema. È il punto dove concentrarsi con STRIDE: **le minacce nascono dove i dati attraversano un trust boundary**.

### 5.2 ⭐ Le regole dei DFD (domanda/esercizio tipico: "trova gli errori")

| Regola | Enunciato |
|---|---|
| **Rule 1** | **Mai** flussi diretti **tra due external entity**: sono irrilevanti per il sistema (come una conversazione tra due sconosciuti è irrilevante per te) |
| **Rule 2** | Rappresentare **solo dati**, **non beni materiali** |
| **Rule 3** | **Un solo tipo di dato per freccia** (es. "Orders", "Customer Data") |
| **Rule 4** | Ogni processo deve avere **almeno un flusso in ingresso e uno in uscita** |

**Scelte di design sbagliate:**
- ❌ flusso diretto **da data store a data store** → serve un **processo** in mezzo;
- ❌ flusso diretto **da external entity a data store** → serve un **processo** in mezzo;
- ❌ flusso diretto **tra external entity**.

> 💡 **Regola d'oro:** *i dati si muovono solo se un processo li muove.* Tutto ciò che non è un processo (entità esterne, data store) non può parlare direttamente con un altro elemento "passivo".

### 5.3 Livelli del DFD

| Livello | Contenuto | Scopo |
|---|---|---|
| **Context level** | **Un solo processo composito** ("System" o un nome significativo) + tutte le **entità esterne** + i flussi tra esse e il sistema | Concentrarsi su **chi interagisce** con il sistema. È un DFD **a stella**; si costruisce dai **casi d'uso** |
| **Level 0** | Il sistema scomposto nei **principali processi di business**, collegati dai flussi; può includere data store ad alto livello | Visione dei macro-processi |
| **Level 1, 2, …** | Dettaglio di specifici processi compositi | **Functional decomposition**: scomposizione iterativa in dettagli sempre più fini |

> ⭐ **Balancing:** quando un processo viene scomposto a un livello inferiore, gli **input e output** del processo padre devono essere **conservati** nel DFD figlio (stessi flussi in entrata e in uscita).

### 5.4 Procedura per costruire un DFD
1. Identificare **azioni e attori** con i **casi d'uso**
2. Costruire il **context level DFD** → separare le entità esterne dal sistema
3. Costruire il **level 0 DFD** → identificare i processi del sistema
4. Costruire il **level 1 DFD** → scomporre i processi
5. Identificare i **flussi tra processi**
6. Identificare i **data store**
7. Aggiungere i **trust boundary**

### 5.5 Esempio completo: il chiosco di limonata 🍋

**Step 1 — Elencare le attività**, incluse quelle di back-end:
- *Front-end:* Customer Order · Serve Product · Collect Payment · Produce Product · Store Product
- *Back-end:* Order Raw Materials · Pay for Raw Materials · Pay for Labor

**Step 2 — Context level DFD** (un solo processo "0 LEMONADE SYSTEM", a stella):
| Entità esterna | → verso il sistema | ← dal sistema |
|---|---|---|
| **CUSTOMER** | Order, Payment | Product |
| **VENDOR** | Lemons | Payment, Purchase order |
| **EMPLOYEE** | Production schedule, Time worked | Sales forecast, Payment |

**Step 3 — Level 0 DFD** (4 processi compositi):
| Processo | Flussi principali |
|---|---|
| **1 SALE** | ← Order, Payment (Customer); → Production request (a 2); → Sales forecast (Employee) |
| **2 PRODUCTION** | ← Production request (da 1), Production schedule (Employee), Inventory (da 3); → Product (Customer) |
| **3 PROCUREMENT** | ↔ Vendor (Purchase order, Payment, Lemons); → Inventory (a 2) |
| **4 PAYROLL** | ← Time worked (Employee); → Payment (Employee) |

**Step 4 — Level 1 DFD del processo 1 SALE:**
| Processo | Input | Output |
|---|---|---|
| **1.1 Record order** | Customer order | Customer data → data store **Customers**; Placed order → **Orders** |
| **1.2 Receive payment** | Payment; Served order (da Orders) | → **Payments** |
| **1.3 Produce sales forecast** | Weekly orders report (da Orders); Weekly payment report (da Payments) | Sales forecast |

Nota il **balancing**: gli ingressi del processo 1 (Order, Payment) e l'uscita (Sales forecast) compaiono anche nel level 1.

> 📝 **Spunto critico per l'esame:** nell'esempio compaiono flussi come **"Lemons"** e **"Product"**, che sono **beni materiali** e a rigore violano la **Rule 2** (solo dati). È un buon esempio da citare se ti chiedono di individuare errori in un DFD.

---

## 📐 Formule / Schemi chiave

$$
\text{RISK} = \text{THREAT} \times \text{PROBABILITY} \times \text{IMPACT}
$$

| Concetto | Da ricordare |
|---|---|
| Threat modelling | Identificare, quantificare, affrontare le minacce; comunicare e prioritizzare |
| Threat | Vulnerability + Threat source (Actor + Motivation) |
| 4 domande | Cosa costruisco? · Cosa può andare storto? · Cosa faccio? · Ho fatto bene? |
| STRIDE | Spoofing · Tampering · Repudiation · Info Disclosure · DoS · Elevation of Privilege |
| Tips | Parti dalle entità esterne · non ignorare minacce · minacce realizzabili |
| Strategie | Asset-centric · Attacker-centric · Software-centric |
| Software reale | Requisiti ≠ implementazione: funzionalità non volute + bug |
| SDLC | Threat modelling nella fase di **Architecture & Design** |
| Elementi DFD | External entity (□) · Data flow (→) · Process (○) · Data store (=) · Trust boundary (- - -) |
| Regole DFD | No entità↔entità · solo dati · un dato per freccia · processo con ≥1 in e ≥1 out · no store→store · no entità→store |
| Livelli | Context (stella) → Level 0 → Level 1… con **balancing** |
| Processi | Verbo + oggetto; numerazione x.y; doppio cerchio = composito |

---

## ❓ Domande di autoverifica

1. Definisci il threat modelling, elenca i suoi obiettivi e le **4 domande** chiave. Quale strumento usi per rispondere a ciascuna delle prime due?
2. Spiega ogni lettera di **STRIDE** con un esempio concreto su un'applicazione web con database.
3. Confronta le strategie **asset-centric**, **attacker-centric** e **software-centric**. Perché nel software "reale" requisiti e implementazione non coincidono, e cosa c'entra con la sicurezza?
4. Descrivi gli elementi di un DFD e le **regole** per disegnarlo correttamente. Dato un DFD in cui un utente scrive direttamente su un database, quale regola è violata e come lo correggi?
5. Cosa sono il **context level DFD**, il **level 0** e i livelli inferiori? Cos'è il **balancing**? Perché i **trust boundary** sono il punto in cui applicare STRIDE?
