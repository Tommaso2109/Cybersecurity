# Capitolo 13 — Esercizi d'esame svolti

> **Fonti:** `17_3-exercises-1.pdf` (Ex1–Ex4) e `21_Exercises.pdf` (Ex1–Ex6), entrambi intitolati *"(Exam) Exercises"* → sono il modello della **prova scritta**. Le tabelle di Ex4 ed Ex6 erano immagini e sono state trascritte.
> ⚠️ **Le soluzioni sono mie**, costruite applicando i metodi del corso (le slide contengono solo i testi). Dove l'esercizio lascia spazio alle assunzioni (lo dice esplicitamente il docente), le assunzioni sono dichiarate. Confrontale con eventuali correzioni date a lezione.

**Mappa degli esercizi → capitoli:**
| Esercizio | Tema | Capitolo di riferimento |
|---|---|---|
| Ex1 | STRIDE + contromisure | 05, 06 |
| Ex2 | Threat modelling + **attack tree** con costi e contromisure | 06 |
| Ex3 | **Attack graph** e rischio di un percorso | 10 (svolto lì in dettaglio) |
| Ex4 | **Risk treatment** con budget | 02, 03, 04 |
| Ex5 | **Evidenze** (evidence vs not evidence) | 09, 07 |
| Ex6 | Selezione e pianificazione di **controlli ISO 27001** | 01, 08 |

> 🎯 **Regole generali per lo scritto (dai commenti del docente agli homework, cap. 08):** dichiara **assunzioni precise**; spiega il **perché** di ogni scelta; definisci le **scale** che usi; dai **priorità con una sequenza**; scrivi raccomandazioni **non generiche** (azione · scope · ruolo · scadenza · evidenza).

---

## Ex1 — STRIDE su un portale web di una telco

> *Una compagnia di telecomunicazioni offre un portale web dove i clienti vedono i propri dati personali. Il portale recupera i record da un database clienti. Modella le minacce con STRIDE e proponi contromisure.*

### Passo 1 — Assunzioni
- I clienti accedono dal browser via **Internet** con username e password.
- Portale (web server + logica applicativa) in **DMZ**; database clienti in una **rete interna**.
- Il portale usa un **account di servizio** per interrogare il DB.
- Esistono **log** applicativi.

### Passo 2 — DFD (level 1) e trust boundary
```
              TB1 (Internet | DMZ)                 TB2 (DMZ | rete interna)
[Cliente] ──credenziali/richiesta──▶ (1 Web Portal) ──query──▶ ═ DB clienti ═
          ◀──pagina dati personali──              ◀──record──
                                     │
                                     └──eventi──▶ ═ Log ═
```
- **External entity:** Cliente
- **Process:** Web Portal
- **Data store:** DB clienti, Log
- **Data flow:** richieste/risposte (attraversano **TB1**), query/record (attraversano **TB2**)

### Passo 3 — STRIDE-per-element
| # | Elemento | STRIDE | Minaccia | Contromisura |
|---|---|---|---|---|
| 1 | Cliente | **S** | Un attaccante si finge un cliente (credential stuffing, phishing, furto di sessione) | **MFA**, rate limiting/lockout, rilevamento di login anomali, cookie di sessione sicuri (HttpOnly, Secure, scadenza) |
| 2 | Cliente | **R** | Il cliente nega di aver modificato i propri dati | Log firmati/timestampati delle azioni, notifica email/SMS a ogni modifica |
| 3 | Web Portal | **S** | Sito clone di phishing che imita il portale | TLS con certificato valido, HSTS, awareness dei clienti, monitoraggio dei domini simili |
| 4 | Web Portal | **T** | Manipolazione dei parametri (es. `?id=` di un altro cliente) | Validazione lato server, controllo d'autorizzazione su ogni record |
| 5 | Web Portal | **I** | **IDOR / Broken Access Control**: un cliente legge i dati di altri; messaggi d'errore verbosi | Controllo che il record appartenga all'utente autenticato (lato server), errori generici |
| 6 | Web Portal | **D** | Flood di richieste o DDoS rende il portale indisponibile | WAF/anti-DDoS, rate limiting, autoscaling |
| 7 | Web Portal | **E** | **SQL injection** o RCE → privilegi oltre quelli del cliente | Query parametrizzate, patch management, least privilege dell'account di servizio |
| 8 | Flusso Cliente↔Portale (TB1) | **T, I** | MITM: lettura o modifica dei dati in transito | **TLS 1.2+**, HSTS |
| 9 | Flusso Portale↔DB (TB2) | **T, I** | Sniffing o modifica delle query sulla rete interna | TLS anche verso il DB, segmentazione, firewall che permette solo il portale |
| 10 | DB clienti | **T** | Modifica non autorizzata dei record | Least privilege (account di servizio con sola lettura, se il portale mostra soltanto i dati), integrity monitoring, backup |
| 11 | DB clienti | **I** | Furto del DB (dump, backup non cifrati) | **Cifratura at rest**, accesso al DB solo dal portale, protezione dei backup |
| 12 | DB clienti | **D** | DB saturato da query costose | Limiti di risorse, query ottimizzate, monitoraggio |
| 13 | Log | **T / R** | L'attaccante cancella o altera i log per coprire le tracce | Log centralizzati (SIEM), scrittura append-only, accesso separato |

### Passo 4 — Le minacce più gravi (da discutere)
1. **Broken Access Control / IDOR (I)** → violazione dei dati personali di tutti i clienti, con implicazioni **GDPR**;
2. **SQL injection (E/I/T)** → accesso all'intero DB;
3. **Account takeover (S)** → accesso ai dati di singoli clienti su larga scala.

> ✔️ **Verifica di completezza** (cap. 06): almeno una minaccia per ogni lettera STRIDE ✓; una per ogni elemento ✓; caselle di STRIDE-per-element coperte (entità esterna S, R; processo S, T, R, I, D, E; flussi T, I, D; store T, I, D, R per i log) ✓.

---

## Ex2 — E-prescription: threat model e attack tree

> *Un servizio sanitario regionale offre la ricetta elettronica. Il medico fa login dallo studio e crea una ricetta; il sistema la memorizza e restituisce al paziente un **codice** (su carta o via SMS). Il farmacista inserisce il codice, vede la ricetta e la segna come dispensata. Ogni azione è registrata in un audit log. Modella le minacce. Costruisci un attack tree per l'obiettivo **"Ottenere un farmaco controllato senza una ricetta valida"**. Calcola l'attacco più economico e mostra come le contromisure cambiano il risultato.*

### Passo 1 — Threat model sintetico (STRIDE sul flusso)
| Elemento | Minaccia principale |
|---|---|
| Medico (entità esterna) | **S**: furto delle credenziali del medico → ricette false |
| Paziente/SMS | **I/S**: il codice viene intercettato, rubato o indovinato (SMS spoofing, foto del foglio) |
| Sistema e-prescription | **T**: modifica della ricetta (farmaco, quantità); **E**: privilegi da medico ottenuti da un account non medico |
| Farmacista | **S/R**: un farmacista corrotto segna come dispensata una ricetta inesistente o la riusa e poi nega |
| DB ricette | **T**: ricetta "dispensata" riportata a "non dispensata" → riutilizzo |
| Audit log | **R/T**: cancellazione delle tracce |

### Passo 2 — Attack tree (radice = obiettivo dell'attaccante; nodi OR salvo dove indicato)
*Costi in € (stime **assunte** per l'esercizio, da dichiarare):*
```
G: Ottenere un farmaco controllato senza ricetta valida (OR)
├── A. Creare una ricetta falsa nel sistema (OR)
│   ├── A1. Rubare le credenziali di un medico (phishing) ........ 2.000 €
│   ├── A2. Corrompere un medico ................................. 5.000 €
│   └── A3. Sfruttare una vulnerabilità del sistema (EoP) ...... 15.000 €
├── B. Usare il codice di una ricetta valida di altri (AND)
│   ├── B1. Ottenere il codice (OR)
│   │   ├── B1a. Fotografare o rubare il foglio del paziente ...... 300 €
│   │   ├── B1b. Intercettare l'SMS (SIM swap) ................... 1.500 €
│   │   └── B1c. Indovinare il codice (brute force) .............. 500 €
│   └── B2. Presentarsi in farmacia prima del paziente ............. 100 €
├── C. Riutilizzare una ricetta già dispensata (AND)
│   ├── C1. Modificare lo stato nel DB (tampering) ............ 10.000 €
│   └── C2. Cancellare le tracce nell'audit log ................. 5.000 €
└── D. Corrompere un farmacista .................................. 3.000 €
```

### Passo 3 — Calcolo dell'attacco più economico
Regole: **OR = min** dei figli, **AND = somma** dei figli.
| Nodo | Calcolo | Costo |
|---|---|---|
| A (OR) | min(2.000; 5.000; 15.000) | **2.000** |
| B1 (OR) | min(300; 1.500; 500) | **300** |
| B (AND) | 300 + 100 | **400** |
| C (AND) | 10.000 + 5.000 | **15.000** |
| D | | **3.000** |
| **G (OR)** | min(2.000; **400**; 15.000; 3.000) | **400 €** → **B: rubare il codice dal foglio + andare in farmacia** |

### Passo 4 — Effetto delle contromisure
| Contromisura | Effetto sull'albero |
|---|---|
| **CM1:** alla dispensazione il farmacista verifica il **documento d'identità / tessera sanitaria** del paziente (il codice da solo non basta) | B2 diventa "procurarsi un documento falso" → **+2.000 €** → B = 300 + 2.100 = **2.400** |
| **CM2:** codici **lunghi e casuali**, monouso, con lockout dopo pochi tentativi | B1c → 50.000 € (impraticabile); B1 resta min(300; 1.500) |

Dopo CM1 + CM2: G = min(A 2.000; B 2.400; C 15.000; D 3.000) = **2.000 €** → ora conviene **A1: rubare le credenziali di un medico**.

| Contromisura successiva | Nuovo risultato |
|---|---|
| **CM3:** **MFA** per i medici + alert sulle prescrizioni anomale di farmaci controllati | A1 → 12.000 €; A = min(12.000; 5.000; 15.000) = 5.000 → G = min(5.000; 2.400; 15.000; 3.000) = **2.400 €** (torna B, ma a un costo 6 volte più alto rispetto all'inizio) |

> 📝 **Conclusione da scrivere:** l'albero mostra che la difesa più conveniente non era sul sistema informatico ma sul **processo di dispensazione** (CM1): con una misura organizzativa a basso costo l'attacco minimo passa da 400 € a 2.000–2.400 €. L'**audit log** non previene ma rende **rilevabili e attribuibili** gli attacchi C e D (deterrenza, non ripudio).

---

## Ex3 — Rischio di compromissione della disponibilità di M3

**Svolto per intero nel [capitolo 10, §5](10_Attack_Graphs.md).** Riepilogo della soluzione:
- percorso per un attaccante esterno: **H0 → M4** (Heartbleed, CVE-2014-0160) → **root su M4** (CVE-2015-0078, locale) → **root su M3** (CVE-2013-3678; M3 è raggiungibile da M4);
- $\lambda = 0.499;\ 0.197;\ 0.397$ → $MTAO = 9.58$ → $Likelihood \approx 0.96$ (slide: 1.01) → $Impact = 1.98$ → $Risk \approx 2$;
- Alice (M8) e Bob (M1) non raggiungono M3; Charlie (M4, sessione lasciata aperta) apre un percorso **insider** alternativo, che va menzionato come assunzione;
- mitigazione prioritaria: **patch di OpenSSL su M4** (rompe l'unico percorso esterno), più segmentazione M4↔M3.

---

## Ex4 — Risk treatment con vincolo di budget

### Dati (trascritti dalle tabelle)
**Matrice di rischio** (Likelihood: Low / Medium / High; Impact: Low / Medium / High / Critical):
| Impact ↓ / Likelihood → | **Low** | **Medium** | **High** |
|---|---|---|---|
| **Critical** | 🟧 High | 🟥 Critical | 🟥 Critical |
| **High** | 🟨 Medium | 🟧 High | 🟥 Critical |
| **Medium** | 🟩 Low | 🟨 Medium | 🟧 High |
| **Low** | 🟩 Low | 🟩 Low | 🟨 Medium |

*(Livelli dedotti dai colori e confermati dalla tabella dei rischi: es. R1 High/Critical = Critical, R6 Low/Critical = High.)*

**Rischi e vulnerabilità:**
| Rischio | Likelihood | Impact | Livello | Vulnerabilità |
|---|---|---|---|---|
| R1 | High | Critical | 🟥 **Critical** | V1, V7 |
| R2 | High | Medium | 🟧 **High** | V2, V9 |
| R3 | Medium | High | 🟧 **High** | V3 |
| R4 | Medium | Medium | 🟨 Medium | V4 |
| R5 | Low | Medium | 🟩 Low | V5, V8 |
| R6 | Low | Critical | 🟧 **High** | V6 |

**Mitigazioni:**
| Mitigazione | Costo | Effetto |
|---|---|---|
| M1 | 100K | V7: likelihood High → Medium; **patch completa** di V5 e V8 |
| M2 | 50K | V3: impact High → Low |
| M3 | 50K | V6: impact Critical → High |
| M4 | 80K | V1: impact Critical → High |
| M5 | 20K | V2: likelihood High → Medium; V9: impact Medium → Low |
| M6 | 10K | V2: impact Medium → Low |

### 1) Approccio alla fase di risk treatment
1. **Partire dalla valutazione** (capp. 02–03): ordinare i rischi per livello (R1 Critical; R2, R3, R6 High; R4 Medium; R5 Low) e confrontarli con i **criteri di accettazione** (assunzione: Low accettabile, Medium accettabile con monitoraggio, High e Critical da trattare).
2. Per ogni mitigazione calcolare il **livello di rischio residuo**, tenendo conto che un rischio con più vulnerabilità scende solo se si agisce su **quelle che ne determinano** likelihood e impatto (assunzione: per R1, la likelihood High dipende da V7 e l'impatto Critical da V1).
3. Fare una **cost-benefit analysis**: riduzione di livello per € speso; preferire mitigazioni che coprono **più rischi** (grouping).
4. Scegliere tra le **4 opzioni** (reduction, retention, avoidance, sharing) per ciò che non si riesce a ridurre; far **accettare formalmente** il rischio residuo al management.
5. **Monitoring & review** dopo l'implementazione.

**Effetto di ogni mitigazione sul livello di rischio:**
| Mitigazione | Rischio | Prima → Dopo | Commento |
|---|---|---|---|
| **M5 (20K)** | R2 | High → **Low** (Medium/Low) | Ottimo rapporto costo/beneficio: agisce su **entrambe** le vulnerabilità di R2 |
| M6 (10K) | R2 | High → Medium (High/Low) | Inutile se si sceglie M5 |
| **M2 (50K)** | R3 | High → **Low** (Medium/Low) | Ottimo |
| **M3 (50K)** | R6 | High → **Medium** (Low/High) | Buono |
| M4 (80K) da sola | R1 | Critical → **Critical** (High/High) | ⚠️ Da sola **non cambia il livello** |
| M1 (100K) da sola | R1, R5 | R1 Critical → **Critical** (Medium/Critical); R5 eliminato | ⚠️ Da sola non cambia il livello di R1 |
| **M1 + M4 (180K)** | R1 | Critical → **High** (Medium/High) | L'unico modo per ridurre il rischio Critical |

### 2) Budget di 250K
**Scelta: M5 + M2 + M1 + M4 = 20 + 50 + 100 + 80 = 250K**
| Rischio | Prima | Dopo |
|---|---|---|
| R1 | Critical | **High** (M1 + M4) |
| R2 | High | **Low** (M5) |
| R3 | High | **Low** (M2) |
| R4 | Medium | Medium (nessuna mitigazione → **retention** con monitoraggio) |
| R5 | Low | **Eliminato** (M1 patcha V5 e V8) |
| R6 | High | High (non trattato) → proporre **sharing** (assicurazione) o finanziare M3 nel prossimo ciclo |

**Motivazione:** il rischio **Critical** ha la priorità assoluta e richiede **entrambe** M1 e M4; M5 e M2 hanno il miglior rapporto costo/beneficio (due rischi High che diventano Low per 70K).
**Alternativa da discutere:** M5 + M2 + M3 + M1 (220K) → R6 scende a Medium, ma R1 resta **Critical**: scartata, perché lasciare un rischio Critical non trattato non è accettabile.

### 3) Budget di 150K
M1 + M4 (180K) supera il budget → **R1 non può essere ridotto** con le mitigazioni disponibili.
**Scelta: M5 + M2 + M3 = 120K**
| Rischio | Prima | Dopo |
|---|---|---|
| R1 | Critical | Critical → **escalation al management** |
| R2 | High | **Low** |
| R3 | High | **Low** |
| R6 | High | **Medium** |
| R4 / R5 | Medium / Low | invariati (retention) |

**Motivazione:** spendere 80K in M4 o 100K in M1 per R1 **non cambierebbe il suo livello** (resterebbe Critical), mentre con 120K tre rischi High scendono. I 30K residui **non bastano** per altre riduzioni utili (M6 è ridondante con M5).
**Per R1:** non lo si può semplicemente "accettare" in silenzio → (a) chiedere al management un'**integrazione di budget** (servono 30K in più per M1 + M4, sostituendo M3), (b) **trasferirlo** (cyber insurance), (c) valutarne l'**evitamento** (sospendere l'attività che lo genera) o (d) farne firmare l'**accettazione formale** al management, con monitoraggio rafforzato.

---

## Ex5 — Evidenza o non evidenza?

> *Un account di un dipendente potrebbe essere stato compromesso. Per ogni elemento decidi se è **Evidence** o **Not Evidence**. Poi, data l'affermazione "l'account è stato compromesso e i dati dei clienti sono stati rubati", indica quali elementi la **supportano**, quali la **contraddicono** e quali sono **insufficienti**.*

**Criterio (cap. 09):** un'evidenza è **oggettiva, verificabile, tracciabile, pertinente** (log, record di sistema, risultati forensi). Opinioni, impressioni, voci anonime, dichiarazioni interessate e informazioni non pertinenti all'incidente **non sono evidenze** (al massimo spunti per indagare).

| # | Elemento | Evidence? | Rispetto all'affermazione | Motivazione |
|---|---|---|---|---|
| 1 | Log del server di autenticazione: **login riuscito da IP sconosciuto alle 02:14** | ✅ Evidence | **Supporta** (accesso anomalo) | Record di sistema, con timestamp |
| 2 | Un collega dice che il dipendente sembrava preoccupato | ❌ Not evidence | Insufficiente | Impressione soggettiva, non pertinente |
| 3 | Il dipendente dichiara di non essersi collegato quella notte | ❌ Not evidence (dichiarazione da corroborare) | Insufficiente da sola (coerente con l'affermazione se confermata dai log) | Dichiarazione **interessata**, non verificabile da sola |
| 4 | Log del firewall: **molti tentativi falliti** prima del login riuscito | ✅ Evidence | **Supporta** (brute force / password spraying) | Record di sistema |
| 5 | Post anonimo online: "l'azienda è stata hackerata" | ❌ Not evidence | Insufficiente | Fonte anonima, non verificabile |
| 6 | Screenshot di un'email che chiede la password, **senza mittente né timestamp** | ❌ Not evidence (debole, non attribuibile) | Insufficiente | Né provenienza né integrità verificabili |
| 7 | L'EDR segnala un **eseguibile sospetto avviato** sulla workstation | ✅ Evidence | **Supporta** (possibile malware) | Telemetria di sicurezza |
| 8 | L'admin IT "crede" che il dipendente abbia cliccato un link di phishing | ❌ Not evidence | Insufficiente | Opinione |
| 9 | Log dell'email gateway: **email di phishing consegnata** nella casella | ✅ Evidence | **Supporta** (vettore plausibile) | Record di sistema (prova la consegna, non il click) |
| 10 | Workstation trovata **spenta** durante l'indagine | ✅ Evidence (fatto osservato) | Insufficiente / neutra | Fatto vero ma non indicativo (può anche aver distrutto dati volatili in RAM: rilevante per la forensics) |
| 11 | La forensics identifica un **eseguibile di un malware noto per il furto di credenziali** | ✅ Evidence | **Supporta fortemente** (spiega *come* sono state rubate le credenziali) | Risultato forense riproducibile |
| 12 | Il manager dice che il dipendente è di solito molto attento alle password | ❌ Not evidence | Insufficiente (non contraddice: gli attenti vengono comunque colpiti) | Opinione sul carattere |
| 13 | Log di audit del DB: **export massivo di record clienti** con l'account compromesso | ✅ Evidence | **Supporta fortemente** la seconda parte (furto di dati) | Record di sistema |
| 14 | Report di sicurezza di 6 mesi fa su una vulnerabilità non patchata sullo stesso server | ✅ Evidence (documento reale) ma **non** dell'incidente | Insufficiente | Indica un'esposizione possibile, non che sia stata sfruttata |
| 15 | Un incidente simile due anni fa | ❌ Not evidence per questo caso | Insufficiente | Non pertinente all'evento attuale |

**Sintesi:**
- **Supportano:** 1, 4, 7, 9, 11, **13** → catena coerente: phishing consegnato (9) → malware che ruba credenziali (7, 11) → tentativi e login anomalo (4, 1) → export dei dati (13).
- **Contraddicono:** **nessun elemento** contraddice in modo oggettivo (la 12 è un'opinione, non una prova contraria).
- **Insufficienti:** 2, 3, 5, 6, 8, 10, 12, 14, 15.

> 📝 Per una conclusione robusta (*reasonable assurance*) le evidenze vanno **correlate** (orologi sincronizzati, cap. 07) e conservate con **catena di custodia**.

---

## Ex6 — XYZ: controlli di accesso ISO 27001 (A.9.4)

> *XYZ è passata in un anno da 20 a 50 dipendenti, in gran parte senza competenze tecniche e formati solo all'uso delle applicazioni. Nessun processo di sicurezza strutturato; quasi tutti possono fare tutto; esistono solo **due credenziali condivise da tutti** (una admin, una user). XYZ vuole gestire i rischi da accessi impropri che possono portare a violazioni di **riservatezza e integrità**. Considerando i controlli della Tabella 1: (1) individua i controlli da implementare con motivazione; (2) dai un piano di implementazione per ciascuno; (3) prioritizza tutte le azioni.*

**Tabella 1 — ISO/IEC 27001 A.9.4 *System and application access control*** (obiettivo: prevenire accessi non autorizzati a sistemi e applicazioni):
| ID | Controllo | Testo |
|---|---|---|
| **A.9.4.1** | Information access restriction | L'accesso alle informazioni e alle funzioni applicative va limitato secondo la **policy di controllo accessi** |
| **A.9.4.2** | Secure log-on procedures | Dove richiesto dalla policy, l'accesso va controllato da una **procedura di log-on sicura** |
| **A.9.4.3** | Password management system | I sistemi di gestione delle password devono essere **interattivi** e garantire **password di qualità** |
| **A.9.4.4** | Use of privileged utility programs | Le utility in grado di **scavalcare i controlli** di sistema vanno limitate e controllate rigorosamente |
| **A.9.4.5** | Access control to program source code | L'accesso al **codice sorgente** va limitato |

### Assunzioni
- XYZ ha applicazioni proprie (web/gestionali) usate da tutti; esiste un piccolo team IT (2–3 persone) e qualche sviluppatore che mantiene il codice.
- Ruoli di business identificabili: amministrazione, vendite, operations, IT/sviluppo, direzione.
- Budget limitato (PMI): preferire soluzioni integrate (es. directory centralizzata con SSO/MFA).
- Il problema più grave sono le **credenziali condivise**: non c'è **accountability** (impossibile sapere chi ha fatto cosa) e ogni dipendente ha di fatto **privilegi di admin**.

### 1) Controlli selezionati e motivazione
| Controllo | Selezionato? | Motivazione |
|---|---|---|
| **A.9.4.1** Information access restriction | ✅ **Sì** | Oggi "tutti fanno tutto": serve il **least privilege** basato sui ruoli per proteggere riservatezza e integrità |
| **A.9.4.2** Secure log-on | ✅ **Sì** | Con credenziali condivise non c'è identità né tracciabilità: servono **account individuali**, log-on sicuro (MFA per admin e accessi remoti), blocco dopo tentativi falliti, registrazione degli accessi |
| **A.9.4.3** Password management | ✅ **Sì** | Personale non tecnico → serve un sistema che **imponga** password di qualità e ne gestisca il ciclo di vita, invece di affidarsi alla buona volontà |
| **A.9.4.4** Privileged utility | ✅ **Sì** | La credenziale admin condivisa permette a chiunque di usare strumenti che scavalcano i controlli → limitare a pochi admin nominativi |
| **A.9.4.5** Source code access | ✅ **Sì (se sviluppano in casa)** | Proteggere l'integrità delle applicazioni: solo gli sviluppatori, con tracciabilità delle modifiche. Se non c'è sviluppo interno → escluso, motivandolo nello **Statement of Applicability** |

*(Prerequisito organizzativo, fuori dalla Tabella 1 ma da citare: una **access control policy** approvata dalla direzione, A.9.1.1, e un processo di gestione degli utenti joiner/mover/leaver, A.9.2.)*

### 2) Piani di implementazione
**A.9.4.2 Secure log-on + account individuali**
1. Censire sistemi e applicazioni e chi li usa (2 settimane, IT).
2. Introdurre una **directory centralizzata** (es. AD/Entra ID o LDAP) con **un account per persona**; dismettere le due credenziali condivise.
3. Configurare log-on sicuro: blocco dopo N tentativi, timeout di sessione, nessuna indicazione di quale campo è errato, banner, **log degli accessi** centralizzati.
4. **MFA** obbligatoria per gli account amministrativi e per l'accesso remoto/Internet.
5. *Evidenza:* elenco degli account senza duplicati condivisi, configurazione delle policy di log-on, log degli accessi.

**A.9.4.3 Password management**
1. Definire la policy (lunghezza minima, es. 12+ caratteri; blacklist di password comuni; nessun riuso; cambio al primo accesso).
2. Imporla **tecnicamente** dalla directory; abilitare il **self-service reset** sicuro.
3. Fornire un **password manager** aziendale e una formazione di 1 ora al personale non tecnico.
4. *Evidenza:* GPO/policy configurata, statistiche di adozione, registro della formazione.

**A.9.4.1 Information access restriction**
1. Definire la **matrice ruoli → permessi** con i responsabili di ogni area (owner dei dati).
2. Configurare **RBAC** nelle applicazioni e nelle cartelle condivise secondo il **least privilege**.
3. **Revisione trimestrale** degli accessi da parte degli owner.
4. *Evidenza:* matrice approvata, configurazioni, verbali delle revisioni.

**A.9.4.4 Privileged utility programs**
1. Rimuovere i diritti di amministratore locale agli utenti.
2. Assegnare account admin **separati e nominativi** solo al personale IT (account "normale" per il lavoro quotidiano).
3. Limitare l'esecuzione delle utility di sistema (application allowlisting) e **registrarne l'uso**.
4. *Evidenza:* elenco degli admin, policy di allowlisting, log d'uso.

**A.9.4.5 Source code access**
1. Spostare il codice in un **repository** (es. Git) con accesso solo agli sviluppatori autorizzati.
2. **Branch protection** e code review per le modifiche alla produzione; log degli accessi.
3. *Evidenza:* permessi del repository, cronologia delle modifiche.

### 3) Prioritizzazione (con sequenza e dipendenze)
| Ordine | Azione | Perché in questa posizione | Tempi |
|---|---|---|---|
| **1** | Approvare la **access control policy** e censire utenti e sistemi | Base di tutto: senza policy e inventario non si possono definire ruoli e account | Settimane 1–2 |
| **2** | **Account individuali** in directory centralizzata + dismissione delle credenziali condivise (A.9.4.2) | Rischio più grave (nessuna accountability, tutti admin); prerequisito per RBAC, MFA e log | Settimane 2–6 |
| **3** | **Separare e ridurre gli admin** + controllo delle utility privilegiate (A.9.4.4) | Elimina l'abuso della credenziale admin condivisa; dipende dal passo 2 | Settimane 4–8 (in parallelo con la fine del 2) |
| **4** | Policy password imposta tecnicamente + password manager + formazione (A.9.4.3) + **MFA** per gli admin | Dipende dalla directory (passo 2) | Settimane 6–10 |
| **5** | **RBAC e least privilege** sulle applicazioni (A.9.4.1) | Richiede il coinvolgimento degli owner di business per la matrice ruoli: più lungo | Settimane 6–14 |
| **6** | Protezione del **codice sorgente** (A.9.4.5) | Rischio reale ma limitato a pochi utenti; può procedere **in parallelo** al passo 5 | Settimane 8–12 |
| **7** | **Revisione trimestrale** degli accessi e monitoraggio dei log | Ciclo continuo di Check/Act (PDCA) | Da subito dopo il passo 5, poi ogni trimestre |

> 📝 **Raccomandazione "da manuale" (stile richiesto dal docente):** *"Entro 6 settimane l'IT Manager deve sostituire le due credenziali condivise con account individuali nella directory aziendale, abilitando la MFA per gli account amministrativi; evidenza di completamento: export degli account senza utenze condivise attive e log di accesso nominativi per tutte le applicazioni."*

---

## 🧭 Schema generale per affrontare lo scritto

| Tipo di domanda | Struttura della risposta |
|---|---|
| **STRIDE** | Assunzioni → DFD con **trust boundary** → tabella STRIDE-per-element → minacce prioritarie → contromisure → verifica di completezza |
| **Attack tree** | Radice = obiettivo → nodi OR/AND → valori alle foglie (assunti e dichiarati) → propagazione (OR = min, AND = somma) → attacco più economico → contromisura → ricalcolo |
| **Attack graph** | Reachability → pre/post-condizioni dalle CVE → grafo (TVA/NetSPA/MulVAL) → λ, MTAO, likelihood, impact, risk per percorso → **max** → mitigazione sul percorso |
| **Risk treatment** | Livelli attuali → effetto di ogni mitigazione sul livello (attenzione ai rischi con più vulnerabilità) → costo/beneficio → scelta sotto budget → cosa fare dei rischi residui (4 opzioni + accettazione formale) |
| **Evidenze / audit** | Criterio di evidenza (oggettiva, verificabile, pertinente) → classificazione → catena coerente → finding **Criterion → Condition → Cause → Effect → Recommendation** |
| **Controlli / governance** | Assunzioni → controlli scelti **con motivazione** → piano (passi, ruoli, tempi, evidenze) → **priorità con sequenza e dipendenze** |
| **Domande teoriche** | Definizione precisa → struttura (elenchi, tabelle) → esempio del corso → collegamento con altri argomenti |

---

## ❓ Domande di autoverifica

1. Rifai l'Ex1 per un'app mobile di home banking (app → API gateway → core banking): quali nuovi elementi e trust boundary compaiono e quali minacce STRIDE diventano prioritarie?
2. Nell'Ex2, aggiungi un nodo AND "*il farmacista non controlla il documento* AND *documento falso*" e una contromisura sull'SMS (codice inviato solo all'app autenticata): come cambia l'attacco più economico?
3. Nell'Ex4, quale scelta faresti con un budget di **180K**? Giustifica in termini di rischio residuo e accettazione formale.
4. Nell'Ex5, quali tre elementi sceglieresti per scrivere un finding nel formato *Criterion → Condition → Cause → Effect → Recommendation*, e quale raccomandazione daresti?
5. Nell'Ex6, quali controlli della famiglia A.9 aggiungeresti alla Tabella 1 e perché? Come documenteresti nello **Statement of Applicability** l'eventuale esclusione di A.9.4.5?
