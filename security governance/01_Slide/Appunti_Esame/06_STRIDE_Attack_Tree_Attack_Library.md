# Capitolo 06 — STRIDE in dettaglio, Attack Tree e Attack Library (CAPEC, OWASP Top 10)

> **Fonti:** `06_SG-Lecture 12-2026-2027.pdf` (70 pag.) + `07_SG-Lecture 12-2026-2027.pptx` (73 slide). Gli alberi d'attacco erano immagini: li ho letti dalle slide renderizzate.
> **Docente:** Silvia Bonomi
> Prerequisito: capitolo 05 (4 domande, DFD, STRIDE base).

---

## 🎯 Panoramica dell'argomento

Il capitolo 05 ha dato gli strumenti per rispondere a *"cosa sto costruendo?"* (DFD). Questo capitolo approfondisce la seconda domanda, *"cosa può andare storto?"*, con **tre famiglie di strumenti complementari**:
1. **STRIDE**, con le varianti **per-element** e **per-interaction**, per enumerare sistematicamente le minacce su un DFD;
2. **Attack tree**, per scomporre un obiettivo d'attacco in sotto-obiettivi (AND/OR) e calcolare costi, fattibilità e contromisure;
3. **Attack library** (**CAPEC**, **OWASP Top 10**), cataloghi di attacchi noti da usare come checklist.

Esercizi tipici d'esame: applicare **STRIDE-per-element** a un DFD, oppure **calcolare l'attacco più economico** su un attack tree.

**Recap dei passi base del threat modelling:**
| Passo | Domanda |
|---|---|
| Identify your Context | *What are you building?* |
| **Find your Threats** | *What can go wrong?* ← **questo capitolo** |
| Identify Countermeasures | *What should you do about it?* |
| Check your Model | *Did you do a decent job?* |

---

## 1. STRIDE in dettaglio

### 1.1 Origine e natura
- Inventato da **Loren Kohnfelder e Praerit Garg** nel **1999** (Microsoft).
- Rientra nella categoria del threat modelling **software-centric**.
- Pensato per aiutare chi **sviluppa software** a identificare i **tipi di attacco** che il software tende a subire.
- È una **tecnica di threat elicitation** (fa *emergere* le minacce).

### 1.2 ⭐ Tabella STRIDE completa (da sapere a memoria)

| Minaccia | Proprietà violata | Definizione | Vittime tipiche (elementi DFD) | Esempi |
|---|---|---|---|---|
| **Spoofing** | **Authentication** | Fingersi qualcosa o qualcuno diverso da sé | **Processi, entità esterne** | Fingersi Acme.com, winsock.dll, Barack Obama, un poliziotto, il "Nigerian Anti-Fraud Group" |
| **Tampering** | **Integrity** | Modifica non autorizzata di dati su disco, in rete o in memoria | **Data store, data flow, processi** | Modificare un foglio di calcolo, il binario di un programma, un DB; aggiungere/togliere/modificare pacchetti; cambiare i dati usati da un programma o il programma in esecuzione |
| **Repudiation** | **Non-Repudiation** | Sostenere di non aver fatto qualcosa o di non esserne responsabili (in buona o cattiva fede) | **Processi** | *"Non ho premuto il grande bottone rosso"*, *"Non ho ordinato quella Ferrari"* |
| **Information Disclosure** | **Confidentiality** | Fornire informazioni a chi non è autorizzato a vederle | **Processi, data store, data flow** | Accesso a file, email, DB; ma anche nomi di file, pacchetti in rete, memoria di un programma |
| **Denial of Service** | **Availability** | Consumare le risorse necessarie a fornire il servizio | **Processi, data store, data flow** | Programma indotto a esaurire la memoria, file che riempie il disco, tante connessioni che bloccano il traffico reale |
| **Elevation of Privilege** | **Authorization** | Permettere a qualcuno di fare ciò che non è autorizzato a fare | **Processi** | Utente normale che esegue codice come admin; utente remoto senza privilegi che esegue codice |

> ⚠️ **Repudiation è "l'intrusa"**: va oltre la natura tecnica delle altre minacce e arriva al **livello di business**. La domanda chiave per il progettista è: ***"che evidenze hai?"*** (log, firme, ricevute).

### 1.3 Esempi dettagliati per categoria

**Spoofing**
| Minaccia | Cosa fa l'attaccante | Note |
|---|---|---|
| Spoofing di un **processo** sulla stessa macchina | Crea un file prima del processo vero; rinomina/linka; crea un **"su" trojan** e modifica il PATH; chiama il proprio processo **"sshd"** | |
| Spoofing di un **file** | Crea un file nella directory locale (libreria, eseguibile, config); crea un link e lo cambia; crea molti file nella directory attesa | Il cambio deve avvenire **tra il controllo del link e il suo uso** (race condition **TOCTOU**); con l'automazione è facile creare 10.000 file in /tmp |
| Spoofing di una **macchina** | **ARP / IP / DNS spoofing**; compromissione DNS (forward/reverse, TLD, registrar, operatore DNS); **IP redirection** a livello di switch/router | |
| Spoofing di una **persona** | Imposta il **display name** dell'email; **prende il controllo** di un account reale | |
| Spoofing di un **ruolo** | **Si dichiara** di quel ruolo | |

**Tampering**
| Minaccia | Cosa fa l'attaccante | Note |
|---|---|---|
| Su un **file** | Modifica un file suo da cui tu dipendi; un file tuo; un file su un file server tuo o suo; modifica link o redirect | Attenzione ai file inclusi da domini remoti (es. **schemi XML remoti**) |
| Sulla **memoria** | Modifica il tuo codice; modifica i dati forniti alla tua API | Difficile difendersi se l'attaccante esegue codice come lo stesso utente. **Passa per valore, non per riferimento, quando attraversi un trust boundary** |
| Sulla **rete** | Redirige il flusso di dati verso la sua macchina; modifica i dati in transito | Spesso è lo **stadio 1** del tampering; ancora più facile in **wireless**; **potenzia lo spoofing** |

**Repudiation**
| Minaccia | Cosa fa l'attaccante | Note |
|---|---|---|
| Ripudiare un'**azione** | Dice di non aver cliccato; di non aver ricevuto; di essere vittima di frode; usa l'account o il mezzo di pagamento di un altro | Forse ha cliccato davvero. La "ricezione" è ambigua: se il telefono scarica una mail, l'hai letta? Un proxy ha pre-caricato le immagini? |
| Attaccare i **log** | Nota che **non hai log**; **inserisce attacchi nei log** per confondere i log, il codice che li legge o chi li legge | |

**Information Disclosure**
| Contro | Cosa fa l'attaccante |
|---|---|
| un **processo** | Estrae segreti dai **messaggi d'errore** (da username/password a intere tabelle); estrae segreti della macchina dai casi d'errore (rende meno efficace l'**ASLR**); estrae segreti di business/personali |
| un **data store** | Sfrutta **ACL** mancanti o sbagliate e permessi DB errati; trova file protetti solo dall'**oscurità**; trova **chiavi crittografiche** su disco o in memoria; legge info nei **nomi dei file**; legge file in transito; prende dati da **log, file temporanei, swap**; ottiene il dispositivo e cambia OS |
| un **data flow** | Legge i dati in rete; redirige il traffico per leggerlo; **analizza il traffico**; capisce **chi parla con chi** guardando il DNS o i social network |

**Denial of Service**
| Contro | Cosa fa l'attaccante |
|---|---|
| un **processo** | Consuma memoria (RAM o disco); consuma CPU; usa il processo come **amplificatore** |
| un **data store** | Lo riempie; fa abbastanza richieste da rallentare il sistema |
| un **data flow** | Consuma le risorse di rete |

**Elevation of Privilege**
| Minaccia | Cosa fa l'attaccante | Note |
|---|---|---|
| **Corrompendo il processo** | Invia input che il codice non gestisce bene; ottiene accesso in lettura/scrittura alla memoria | Errori molto comuni e di solito ad **alto impatto**; anche *leggere* la memoria permette altri attacchi |
| Tramite controlli di autorizzazione **mancanti** o **buggati** | | **Centralizzare** i controlli rende i bug più gestibili |
| Tramite **data tampering** | Modifica bit su disco per fare cose diverse da quelle volute dall'utente autorizzato | |

---

## 2. ⭐ Varianti di STRIDE

### 2.1 STRIDE-per-Element (Microsoft)
**Osservazione:** certe minacce sono più frequenti con certi elementi del diagramma (es. è improbabile che un data store faccia spoofing di un altro data store).

| Vittima (elemento DFD) | S | T | R | I | D | E |
|---|---|---|---|---|---|---|
| **External Entity** | ✕ | | ✕ | | | |
| **Process** | ✕ | ✕ | ✕ | ✕ | ✕ | ✕ |
| **Data Flow** | | ✕ | | ✕ | ✕ | |
| **Data Store** | | ✕ | **?** | ✕ | ✕ | |

> Il **"?"** sulla Repudiation dei data store: è rilevante quando il data store **contiene log** (attaccare i log è una minaccia di repudiation).

> 💡 **Trucco per ricordarla:** il **processo** è vulnerabile a **tutto** (è codice che esegue). Le **entità esterne** possono solo *fingersi altro* (S) o *negare* (R). **Flussi e store** sono "dati": si possono **modificare** (T), **leggere** (I), **bloccare** (D).

### 2.2 STRIDE-per-Interaction
Approccio di enumerazione che considera **tuple (origine, destinazione, interazione)** e per ciascuna elenca le minacce possibili nelle categorie pertinenti.

**Esempio del corso** — sistema e-commerce:
```
Browser ──Commands──▶ [Shopping Cart Management] ──Write──▶ ═ Data Base ═
        ◀─Responses──          │    ▲
                    Create_Payment  Payment_Result
                               ▼    │
                        [Payment Management]
```

| # | Elemento | Interazione | Minacce STRIDE |
|---|---|---|---|
| 1 | Shopping Cart Management | Processo con flusso in uscita verso data store (**write**) | **S, I** — il **database è spoofed** e il processo scrive nel posto sbagliato; il processo scrive nel DB informazioni che **non dovrebbero esserci** (es. password) |
| 2 | Shopping Cart Management | Processo che invia output a un altro processo | S, T, R, I, D (5 categorie) |
| i | Data Flow (Payment/Result) | **Attraversa un confine di macchina** | **T, I, D** — flusso modificato da **MITM**; contenuto **sniffato** sul cavo; flusso **interrotto** da un'entità esterna (es. manipolando i numeri di sequenza TCP) |
| j | Data Base | Processo con flusso in uscita verso data store | **T, R, I, D** — DB **corrotto**; il processo **nega di aver scritto**; il DB **rivela informazioni**; il DB **non è scrivibile** |
| k | Browser | Entità esterna che passa input a un processo | **S, R, E** — il processo è **confuso sull'identità** del browser; il processo **nega di aver ricevuto** i dati; il processo **non è autorizzato** a ricevere i dati |

### 2.3 DESIST
Variante di STRIDE con lettere diverse:
- **D**ispute (sostituisce *Repudiation*)
- **E**levation of privilege
- **S**poofing
- **I**nformation disclosure
- **S**ervice denial (sostituisce *Denial of Service*)
- **T**ampering

### 2.4 Come verificare il modello STRIDE (Check your model)
Tre criteri, in ordine crescente di completezza:
1. verificare di avere **almeno una minaccia per ogni tipo** STRIDE;
2. (più difficile) verificare di avere **una minaccia per ogni elemento** del diagramma;
3. (più completo) usare **STRIDE-per-element** e assicurarsi di avere **una minaccia per ogni casella** della tabella.

> ⚠️ Non soddisfare questi criteri indica che **non hai finito**; soddisfarli **non garantisce** la completezza.

### 2.5 Osservazioni importanti su STRIDE
- Con STRIDE si **enumera** soltanto ciò che può andare storto; i **meccanismi esatti** si analizzano dopo.
- Conviene **registrare tutti gli attacchi possibili, anche se esiste già una mitigazione**. Es.: annoti *"qualcuno potrebbe modificare le tabelle di gestione"*, qualcuno obietta *"No, non può perché…"*: quella mitigazione è una **funzionalità testabile** → serve un **test case**.
- ⭐ **STRIDE non è una tassonomia né un meccanismo di classificazione**: è facile trovare minacce difficili da far rientrare in **una sola** categoria. È uno strumento per **far emergere** minacce.

---

## 3. ⭐ Attack Tree

### 3.1 Cos'è
(Basato su **B. Schneier, "Attack Trees"**.) Un attack tree è:
- un modo di **pensare e descrivere** la sicurezza di sistemi e sottosistemi;
- un modo di costruire un **database automatico** che descrive la sicurezza di un sistema;
- un modo di **catturare e riusare l'esperienza**;
- un modo di **decidere** come migliorare la sicurezza o valutare l'effetto di un nuovo attacco.

**Struttura:**
- rappresenta attacchi e contromisure come un **albero**;
- la **radice** è l'**obiettivo** dell'attacco;
- in un sistema complesso ci sono **più alberi**, uno per obiettivo;
- le **foglie** sono gli **attacchi specifici** usati per raggiungere l'obiettivo.

### 3.2 Nodi AND e OR
| Tipo | Il nodo è vero se… | Rappresenta | Esempio |
|---|---|---|---|
| **OR** | **almeno uno** dei figli è vero | **Modi diversi** di raggiungere lo stesso obiettivo | Entrare in casa: forzare la serratura **OR** rompere una finestra |
| **AND** | **tutti** i figli sono veri | **Passi diversi** necessari per un obiettivo | Entrare dalla finestra: rompere la finestra **AND** arrampicarsi dentro |

### 3.3 Esempio classico: "Open Safe" (aprire una cassaforte)
```
Open Safe (OR)
├── Pick Lock
├── Learn Combo (OR)
│   ├── Find Written Combo
│   └── Get Combo From Target (OR)
│       ├── Threaten
│       ├── Blackmail
│       ├── Eavesdrop (AND)
│       │   ├── Listen to Conversation
│       │   └── Get Target to State Combo
│       └── Bribe
├── Cut Open Safe
└── Install Improperly
```

### 3.4 Usi degli attack tree per enumerare minacce
Tre modi:
1. **usare un albero creato da altri** per trovare minacce;
2. **creare un albero** per ragionare sulle minacce del tuo progetto (un albero *project-specific* è un modo di **organizzare il pensiero**);
3. creare alberi **perché altri li usino** (creare alberi di uso generale è **difficile, anche per esperti**).

**Usare un albero esistente:** dato il **DFD** del sistema e gli **attack tree** esistenti, si **itera su ogni nodo** chiedendosi se quel problema (o una sua variante) riguarda il tuo sistema → si identificano le minacce specifiche.

### 3.5 Creare la radice
La radice può essere:
| Tipo di radice | I figli rappresentano |
|---|---|
| Il **componente** che motiva l'analisi | Cosa può andare storto per quel componente |
| Un **obiettivo dell'avversario** | I modi per raggiungerlo |
| Uno **stato problematico** | Come ci si arriva |

**Suggerimenti:** radice = **obiettivo dell'attaccante** o **azione ad alto impatto**; usare **alberi OR**; disegnarli in una **griglia** che l'occhio segue linearmente.

### 3.6 ⭐ Assegnare valori alle foglie e propagarli
I valori caratterizzano gli attacchi. Il **valore di un nodo è funzione dei figli**, con regole diverse per AND e OR; si calcola **partendo dalle foglie e salendo verso la radice**.

**Valori booleani** (es. Possible / Impossible):
| Nodo | Regola |
|---|---|
| **OR** | Possibile se **almeno un** figlio è possibile |
| **AND** | Possibile solo se **tutti** i figli sono possibili |

*Esempio "Open Safe":* Pick Lock **I**, Find Written Combo **I**, Threaten **I**, Blackmail **I**, Listen to Conversation **P** AND Get Target to State Combo **I** → Eavesdrop **I**, Bribe **P** → Get Combo From Target **P** → Learn Combo **P**; Cut Open Safe **P**; Install Improperly **I** → **Open Safe P**. Gli attacchi possibili (linee tratteggiate) sono: **Cut Open Safe** e **Bribe**.

Altri booleani usabili per **potare** (prune) l'albero: facile/complesso · costoso/economico · intrusivo/non intrusivo · legale/illegale · **attrezzatura speciale** richiesta o no.

**Valori continui**: costo dell'attacco · costo della difesa · tempo · risorse necessarie · probabilità di successo · probabilità che l'attaccante ci provi.

| Nodo | Regola per il **costo** dell'attacco (l'attaccante sceglie il più economico) |
|---|---|
| **OR** | $\text{cost}(n) = \min_i \text{cost}(c_i)$ |
| **AND** | $\text{cost}(n) = \sum_i \text{cost}(c_i)$ |

**Esempio svolto — attacco più economico:**
| Nodo | Calcolo | Costo |
|---|---|---|
| Eavesdrop (AND) | Listen $20K + Get Target to State Combo $40K | **$60K** |
| Get Combo From Target (OR) | min(Threaten $60K, Blackmail $100K, Eavesdrop $60K, Bribe **$20K**) | **$20K** |
| Learn Combo (OR) | min(Find Written $75K, Get Combo **$20K**) | **$20K** |
| **Open Safe (OR)** | min(Pick Lock $30K, Learn Combo $20K, Cut Open Safe **$10K**, Install Improperly $100K) | **$10K** |

→ L'attacco più economico è **Cut Open Safe ($10K)**.

**Domande che puoi fare all'albero:**
- *Quali attacchi costano meno di $100?* → filtra le foglie e propaga.
- *Qual è l'attacco più economico **senza attrezzatura speciale**?* → combina booleano + continuo.

**Contestualizzare le contromisure (slide 51):** con le etichette NSE (*No Special Equipment*) / SE (*Special Equipment*):
- Pick Lock **SE**/$30K, Cut Open Safe **SE**/$10K, Eavesdrop **SE** → esclusi se l'attaccante non ha attrezzatura speciale;
- senza contromisure il più economico NSE sarebbe **Bribe ($20K)**;
- si applica una **contromisura su Bribe** → il suo costo sale a **$80K**;
- ora l'attacco NSE più economico è **Threaten ($60K)** → Get Combo $60K → Learn Combo $60K → **Open Safe NSE/$60K**.

> 💡 **In parole semplici:** l'attack tree ti dice *dove investire*. Se il punto debole è la corruzione del dipendente, una contromisura che la rende costosa (controlli, rotazione, doppia firma) **sposta** l'attaccante sulla strada successiva più economica. Il "costo minimo dell'attacco" alla radice è una misura di quanto è robusto il sistema.

### 3.7 Rappresentazioni leggibili
- Gli attack tree si disegnano **graficamente** o in **forma testuale indentata** (outline);
- in ogni caso devono essere **compatti** (**max 1 pagina**): se troppo grandi, **dividerli** in più alberi;
- le rappresentazioni grafiche devono essere **ricche di informazione e comunicative** (fonte: A. Shostack, *Threat Modeling: Designing for Security*, Wiley 2014).

---

## 4. Attack Library

Una **libreria di attacchi** è utile per trovare minacce contro il sistema. Librerie diverse hanno obiettivi diversi in base a **pubblico**, **scope** e **livello di dettaglio/astrazione**:

```
Astratto ◀──────────────────────────────────────▶ Dettagliato
 STRIDE ······ OWASP Top 10 ······ Checklist ······ CAPEC
```

### 4.1 MITRE CAPEC (recap e uso)
Catalogo pubblico di **attack pattern** con schema e tassonomia, nato per aiutare a costruire **software sicuro**.

**Contenuto di una entry CAPEC:** severità tipica · descrizione (summary, **attack execution flow**, **prerequisiti**, metodi, esempi, **skill/conoscenze richieste**, **risorse richieste**, tecniche di probing, **indicatori di attacco**, **soluzioni e mitigazioni**, motivazioni/conseguenze, vettore, payload) · requisiti/principi di sicurezza rilevanti · contesto tecnico · campi di gestione (ID, pattern e vulnerabilità correlate, change history).

**Come usarlo nel threat modelling:**
1. **revisionare il sistema** rispetto a ogni entry CAPEC o rispetto alle **15 categorie** → con ~5 minuti per ognuna delle **475 entry** servono circa **40 ore**;
2. **formare le persone** sull'ampiezza delle minacce (un corso di un giorno o più).

**Le 15 categorie CAPEC:** Abuse of Functionality · Architectural Manipulation · Authentication Attacks · Code Inclusion · Data Leakage · Data Structure Attacks · Elevation of Privilege · File Manipulation · Flow Manipulation · Injection · Manipulating User Interface · Networking Attacks · Probabilistic Techniques · Resource Depletion · Social Engineering.

### 4.2 ⭐ CAPEC vs STRIDE
> **CAPEC** è una **classificazione di attacchi comuni**; **STRIDE** è un insieme di **proprietà di sicurezza** (violate).

| | **STRIDE** | **CAPEC** |
|---|---|---|
| Cosa elenca | 6 categorie di minaccia legate a proprietà di sicurezza | ~475 attack pattern concreti in 15 categorie |
| Astrazione | **Alta** | **Bassa** (molto dettagliato) |
| Sforzo | Basso, si applica a un DFD | Alto (~40 ore per una revisione completa) |
| Uso tipico | Elicitation in fase di design | Revisione approfondita, formazione |

### 4.3 OWASP Top 10
- **Documento di awareness** sulla sicurezza delle **applicazioni web**;
- rappresenta un **ampio consenso** sui rischi più critici, prodotto da esperti di tutto il mondo;
- nato solo per sensibilizzare sviluppatori e manager, è diventato lo **standard de facto** per la sicurezza applicativa.

**Evoluzione delle classifiche:**
| # | **2021** | **2017** | **2013** |
|---|---|---|---|
| 1 | **Broken Access Control** | Injection | Injection |
| 2 | Cryptographic Failures | Broken Authentication | Broken Authentication |
| 3 | Injection | Sensitive Data Exposure | Cross-Site Scripting (XSS) |
| 4 | **Insecure Design** (new) | XML External Entities (XXE) (new) | Insecure Direct Object References |
| 5 | Security Misconfiguration | Broken Access Control (merge) | Security Misconfiguration |
| 6 | Vulnerable and Outdated Components | Security Misconfiguration | Sensitive Data Exposure |
| 7 | Identification and Authentication Failures | Cross-Site Scripting (XSS) | Missing Function Level Access Control |
| 8 | Software and Data Integrity Failures (new) | Insecure Deserialization (new) | Cross-Site Request Forgery (CSRF) |
| 9 | Security Logging and Monitoring Failures | Using Components with Known Vulnerabilities | Using Components with Known Vulnerabilities |
| 10 | **Server-Side Request Forgery** (new) | Insufficient Logging & Monitoring (new) | Unvalidated Redirects and Forwards |

Nel passaggio 2013→2017: *Insecure Direct Object References* e *Missing Function Level Access Control* vengono **fusi (merge)** in *Broken Access Control*; entrano XXE, Insecure Deserialization e Insufficient Logging & Monitoring.

### 4.4 Come OWASP costruisce la classifica (2017)
- **40+ contributi di dati** da aziende specializzate in application security;
- un **sondaggio di settore** con **oltre 500** partecipanti;
- dati da centinaia di organizzazioni e **oltre 100.000 applicazioni e API** reali;
- elementi selezionati e prioritizzati in base alla **prevalenza**, combinata con stime di consenso su **exploitability, detectability e impact**.

**Osservazione:** gli attaccanti possono usare **molti percorsi diversi** nell'applicazione per danneggiare l'organizzazione; ogni percorso è un **rischio** che può o meno meritare attenzione. Per ogni minaccia OWASP fornisce informazioni generiche su **likelihood** e **technical impact** secondo la **OWASP Risk Rating Methodology** (già usata nel capitolo 03).

**Fattori per l'OWASP Top 10 – 2017** (scala 1–3, 3 = peggiore/più facile):
| Rischio | Exploitability | Weakness Prevalence | Weakness Detectability | Technical Impact |
|---|---|---|---|---|
| 1 Injection | 3 | 2 | 3 | 3 |
| 2 Broken Authentication | 3 | 2 | 2 | 3 |
| 3 Sensitive Data Exposure | 2 | 3 | 2 | 3 |
| 4 XXE | 2 | 2 | 3 | 3 |
| 5 Broken Access Control | 2 | 2 | 2 | 3 |
| 6 Security Misconfiguration | 3 | 3 | 3 | 2 |
| 7 XSS | 3 | 3 | 3 | 2 |
| 8 Insecure Deserialization | 1 | 2 | 2 | 3 |
| 9 Components with Known Vulns | 2 | 3 | 2 | 2 |
| 10 Insufficient Logging & Monitoring | 2 | 3 | **1** | 2 |

> 🔎 **Integrazione (metodo OWASP 2017, non nelle slide):** il punteggio di rischio si ottiene come media dei tre fattori di likelihood (exploitability, prevalence, detectability) moltiplicata per l'impatto tecnico. Es. Injection: $\frac{3+2+3}{3} \times 3 = 8.0$.

---

## 📐 Formule / Schemi chiave

| Nodo dell'attack tree | Booleano (Possible) | Costo (attaccante razionale) |
|---|---|---|
| **OR** | $\bigvee_i c_i$ (basta un figlio) | $\min_i \text{cost}(c_i)$ |
| **AND** | $\bigwedge_i c_i$ (servono tutti) | $\sum_i \text{cost}(c_i)$ |

| STRIDE | Proprietà | Vittime |
|---|---|---|
| S | Authentication | Processi, entità esterne |
| T | Integrity | Data store, data flow, processi |
| R | Non-repudiation | Processi (e store con log) |
| I | Confidentiality | Processi, data store, data flow |
| D | Availability | Processi, data store, data flow |
| E | Authorization | Processi |

| Concetto | Da ricordare |
|---|---|
| STRIDE | Kohnfelder & Garg 1999; software-centric; threat elicitation; **non è una tassonomia** |
| Varianti | Per-element (minacce per tipo di elemento) · per-interaction (origine, destinazione, interazione) · DESIST |
| Check | ≥1 minaccia per tipo → per elemento → per casella STRIDE-per-element |
| Attack tree | Radice = obiettivo; foglie = attacchi; AND = passi, OR = alternative; max 1 pagina |
| Attack library | STRIDE (astratto) → OWASP Top 10 → checklist → CAPEC (dettagliato) |
| CAPEC vs STRIDE | Classificazione di attacchi vs insieme di proprietà di sicurezza |
| OWASP Top 10 | Awareness → standard de facto; 2021 al n°1 Broken Access Control |

---

## ❓ Domande di autoverifica

1. Per ogni lettera di STRIDE indica la proprietà violata, le vittime tipiche negli elementi DFD e un esempio di attacco. Perché Repudiation è considerata "la minaccia intrusa"?
2. Costruisci la tabella **STRIDE-per-element** e applicala a un DFD con browser, web server, database e un flusso che attraversa Internet. Che differenza c'è con **STRIDE-per-interaction**?
3. Quali sono i tre criteri per verificare un modello STRIDE? Perché anche soddisfarli non garantisce la completezza, e perché conviene registrare una minaccia anche se è già mitigata?
4. Dato l'albero "Open Safe" con i costi delle foglie, calcola l'attacco più economico spiegando le regole per i nodi AND e OR. Cosa succede se si applica una contromisura che porta Bribe a $80K e l'attaccante non ha attrezzatura speciale?
5. Confronta STRIDE, CAPEC e OWASP Top 10 come attack library (astrazione, sforzo, uso). Come costruisce OWASP la sua classifica e quali fattori usa per valutare ogni rischio?
