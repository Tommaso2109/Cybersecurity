# Capitolo 03 — Cyber-Risk Assessment: caso di studio AMI nella Smart Grid

> **Fonte:** `03_SG-Lecture 7-2026-2027.pdf` (94 pag., molte tabelle in forma di immagine, lette una per una)
> **Docente:** Silvia Bonomi
> Prerequisito: Capitolo 02 (i 5 step del Risk Assessment, malicious vs non-malicious).

---

## 🎯 Panoramica dell'argomento

Questa lezione è l'**applicazione completa**, dall'inizio alla fine, del processo di cyber-risk assessment visto nel capitolo 02, su un sistema reale: l'**Advanced Metering Infrastructure (AMI)** di una smart grid. È probabilmente il capitolo **più utile per l'esame scritto**: mostra *come* si costruiscono scale, matrici di rischio, tabelle di threat source, come si stima la likelihood con un metodo ispirato a **OWASP Risk Rating**, come si consolida, aggrega e raggruppa, e come si fa un'**analisi costi-benefici** dei trattamenti. Se sai rifare questo esempio su un sistema diverso, sai fare l'esercizio d'esame.

---

## 0. Il sistema: Smart Grid e AMI

- **Smart grid:** rete di distribuzione elettrica capace di **monitorare** il flusso di elettricità al proprio interno e di **adattarsi automaticamente** alle condizioni.
- **AMI (Advanced Metering Infrastructure):** contatori elettrici con **comunicazione bidirezionale**, che raccolgono i dati di consumo dai clienti e forniscono informazioni ai clienti stessi.
- **Obiettivo dell'assessment:** valutare i rischi di questa infrastruttura, che include componenti per **accendere/spegnere** la fornitura a un cliente o **limitarne la potenza** (*choking*).
- **Party:** il **distribution system operator** (DSO), cioè il distributore di energia.

**Architettura (Target of Assessment, slide 9):**
```
 DISTRIBUTION SYSTEM OPERATOR                     ELECTRICITY CUSTOMER
 ┌───────────────────────┐                        ┌──────────── Metering node ───────────┐
 │  Central system  ●────┼──── Internet ─────●────┤  Power meter                         │
 │        │         ●────┼──── GPRS ─────────●────┤  Metering terminal ── Separate display│
 │  Distribution         │                        │  Choke              ── Controlled unit│
 │  management system    │                        │                     ── External meter │
 └───────────────────────┘                        └──────────────────────────────────────┘
        ● = interfacce tra il sistema e il cyberspazio (l'attack surface)
```
Nella slide sono disegnati dei "diavoletti" (attaccanti) **sia lato operatore sia lato cliente sia su Internet**: le minacce possono essere interne ed esterne.

---

## STEP 1 — Context Establishment

Le 8 sotto-attività da seguire (**schema riutilizzabile all'esame**):
1. Identificare e descrivere il contesto (**esterno** e **interno**)
2. Definire **goal e obiettivi** dell'assessment
3. Definire **target, scope e focus**
4. **Assunzioni**
5. Identificare gli **asset**
6. Definire la **scala di likelihood**
7. Definire le **scale di consequence**
8. Definire i **risk evaluation criteria**

### 1.1 Contesto esterno
- La smart grid è un **sistema cyber-fisico** che fa parte di un'**infrastruttura critica**.
- Il DSO è soggetto a leggi e regolamenti nazionali (es. **NIS** in Europa) → vanno **identificati e documentati**. La non conformità può avere conseguenze legali e finanziarie gravi, **nel caso peggiore la chiusura dell'attività**.
- Blackout o incidenti (es. **addebitare l'importo sbagliato** o **divulgare dati dei clienti**) danneggiano **reputazione e fiducia pubblica**.

### 1.2 Contesto interno
- **Missione:** distribuire energia elettrica ai clienti.
- **Obiettivi generali:**
  1. fornire energia in modo **affidabile**, senza interruzioni non volute;
  2. scambiare **informazioni corrette e tempestive** con i clienti, per fatturare l'importo giusto;
  3. proteggere la **privacy** dei clienti.
- **Capacità:** la maggior parte dei dipendenti ha forti competenze tecniche; **pochi** hanno una formazione specifica in risk assessment.

### 1.3 Goal dell'assessment
1. Valutare i rischi rispetto alla **business continuity**: ridurre il rischio di incidenti che impattano il business, identificando trattamenti per i rischi importanti.
2. **Compliance** a leggi e regolamenti.
3. Migliorare la **situation awareness**: documentare in modo comprensibile a molti stakeholder, anche **non esperti** → evitare il più possibile i dettagli tecnici.

### 1.4 Target, Scope, Focus
- **Target:** il sistema AMI della figura, con le sue **interfacce verso il cyberspazio**.
- **Scope:** solo i rischi dovuti ad attacchi **sul o tramite** il target.
  - ❌ fuori scope: attacchi tramite i sistemi di **back-end**;
  - ❌ fuori scope: la comunicazione **GPRS** tra central system e metering node (sarà oggetto di un **assessment separato**).
- **Focus:**
  1. scambio di **dati di misura e di controllo via Internet** e come questo può influire sulla **fornitura di energia** (preoccupazione principale del DSO);
  2. gli attacchi tramite **accesso fisico** ai componenti sono in scope ma **non** sono il focus principale;
  3. vanno considerate minacce **sia malicious sia non-malicious**;
  4. funzionalità: solo le **funzioni AMI di base** → registrazione dei dati del contatore; trasferimento dati cliente ↔ DSO; accensione/spegnimento o choking della fornitura.

### 1.5 Assunzioni
1. le threat source possono essere **interne ed esterne**;
2. le minacce malicious e non-malicious possono essere **interne ed esterne**;
3. il target può essere attaccato non solo da chi ha motivazioni economiche/personali, ma anche da attori che vogliono **destabilizzare la società**;
4. tutti i dati di misura e controllo tra central system e metering node sono **cifrati**.

### 1.6 Asset
> ⚠️ Il DSO è **l'unica party** → tutte le consequence e i criteri di valutazione sono definiti **dal suo punto di vista**.

| Asset | Descrizione |
|---|---|
| **Integrity of meter data** | L'integrità dei dati va protetta lungo tutto il percorso, dal **power meter** al **DSO** |
| **Availability of meter data** | I dati del metering node devono essere disponibili per il DSO **in ogni momento** |
| **Provisioning of power to electricity customers** | La corrente va spenta o limitata **solo** a seguito di **segnali di controllo legittimi** dal central system |

> 💡 Nota come gli asset non siano "oggetti" (il server, il contatore) ma **proprietà di sicurezza** di qualcosa di valore (integrità *dei dati*, disponibilità *dei dati*, *fornitura corretta*). È una scelta tipica e molto efficace all'esame.

### 1.7 Scala di likelihood (frequenze)
| Likelihood | Descrizione |
|---|---|
| **Rare** | Meno di una volta ogni **10 anni** |
| **Unlikely** | Meno di una volta ogni **2 anni** |
| **Possible** | Meno di **2 volte all'anno** |
| **Likely** | Da **2 a 5 volte** all'anno |
| **Certain** | **5 o più volte** all'anno |

- Scala a **5 intervalli**: basta stabilire *in quale intervallo* cade la likelihood, non un valore esatto → modo semplice per **esprimere l'incertezza**.
- La **granularità** dipende dalla disponibilità di dati e dalle preferenze dei decision maker.

### 1.8 Scale di consequence — una per asset!
> Le consequence sono legate agli asset → **serve una scala per ogni asset**, sempre dal punto di vista del DSO (impatto complessivo sul business).

**Integrity of meter data** (n° clienti con dati errati)
| Valore | Descrizione |
|---|---|
| Insignificant | ≤ 100 clienti |
| Minor | 101 – 2.000 |
| Moderate | 2.001 – 20.000 |
| Major | 20.001 – 50.000 |
| Critical | > 50.000 |

**Availability of meter data** (n° clienti × durata indisponibilità)
| Valore | Descrizione |
|---|---|
| Insignificant | ≤ 1.000 clienti per 1–24 h |
| Minor | ≤ 1.000 clienti per > 1 giorno, **oppure** 1.001–10.000 per 1–24 h |
| Moderate | 1.001–10.000 per > 1 giorno, **oppure** > 10.000 per 1–24 h |
| Major | > 10.000 clienti per 25 h – 7 giorni |
| Critical | > 10.000 clienti per > 7 giorni |

**Provisioning of power** (n° clienti × durata blackout)
| Valore | Descrizione |
|---|---|
| Insignificant | ≤ 100 clienti per 1–24 h |
| Minor | ≤ 100 per > 24 h, **oppure** 101–1.000 per 1–24 h |
| Moderate | 101–1.000 per > 24 h, **oppure** 1.001–10.000 per 1–24 h |
| Major | 1.001–10.000 per 25–72 h, **oppure** > 10.000 per 1–24 h |
| Critical | 1.001–10.000 per > 72 h, **oppure** > 10.000 per > 24 h |

> 💡 Le scale combinano **due dimensioni** (quanti clienti × per quanto tempo). Nota che per la fornitura di energia le soglie sono **più severe** (bastano 100 clienti) che per la disponibilità dei dati (1.000): togliere la corrente è più grave che non leggere un contatore.

### 1.9 ⭐ Risk Evaluation Criteria — la matrice di rischio
Legenda: 🟩 **Low** (accettabile) · 🟨 **Medium** · 🟥 **High**

| Consequence ↓ / Likelihood → | Rare | Unlikely | Possible | Likely | Certain |
|---|---|---|---|---|---|
| **Critical** | 🟨 | 🟥 | 🟥 | 🟥 | 🟥 |
| **Major** | 🟩 | 🟨 | 🟥 | 🟥 | 🟥 |
| **Moderate** | 🟩 | 🟩 | 🟨 | 🟥 | 🟥 |
| **Minor** | 🟩 | 🟩 | 🟩 | 🟨 | 🟥 |
| **Insignificant** | 🟩 | 🟩 | 🟩 | 🟩 | 🟨 |

> 💡 **Trucco per ricordarla:** la diagonale "gialla" va da (Critical, Rare) a (Insignificant, Certain). Sopra/destra della diagonale = rosso, sotto/sinistra = verde.

---

## STEP 2 — Risk Identification

**Obiettivo:** ottenere una raccolta di **threat source, threat, vulnerability, incident, risk** il più possibile **corretta e completa** per il target e gli asset.

**Tecniche / fonti informative:**
- dati dall'ambiente: **log, IDS**, strumenti di monitoraggio, **vulnerability scanner**, risultati di **penetration test**, **code review**;
- **repository esterni** di vulnerabilità e minacce;
- **interviste** a persone che conoscono bene il target da diversi punti di vista.

> ⚠️ **Trappola citata a lezione:** con i dati storici (log), non credere che *"domani sarà come ieri"*.

### 2.1 Rischi MALICIOUS (si parte dalla threat source)

**Threat source** — per ognuna documentare **motivazione e intenzione**, **capacità** e **risorse** (Table 7.2):
| Threat source | Motivazione | Capacità/risorse |
|---|---|---|
| **Script kiddie** | Motivazione generalmente debole (divertimento, sfida) | Poco competente, non sa fare attacchi complessi; ma ha risorse sufficienti per attacchi a **basso costo**; può trovarsi **ovunque nel mondo** |
| **Cyber-terrorist** | Destabilizzare la società | Risorse e competenze significative, a volte **supporto di stati nazionali**; pianificazione a lungo termine; **molto meno numerosi** |
| **Hacktivist** | Agenda politica, ideologica o religiosa; rispetto ai cyber-terroristi sono considerati **meno inclini agli estremi** e mirano a gruppi, politici o individui, non alla società intera | Molto variabili; per lo più agiscono da soli o in piccoli gruppi poco organizzati, ma se ben organizzati possono avere molte risorse |
| (+ altre fonti interne, es. operatori del central system) | | |

**Threat** — per ogni threat source, le minacce che può avviare, concentrandosi su **come sfrutta l'attack surface**.

**Vulnerability** — per ogni minaccia, le vulnerabilità che può sfruttare. Fonti: **NISTIR 7628** (linee guida per la cybersecurity delle smart grid), **ISO 27005** (vulnerabilità di hardware, software, rete, personale, sito, organizzazione), **OWASP**, **MITRE CWE**, scanner e test.

**Incident** — Table 7.5, incidenti causati da minacce malicious:
| Threat | Incident | Asset |
|---|---|---|
| DDoS attack on the central system | I dati dei metering node non arrivano al central system per il DDoS | Availability of meter data |
| Tampering with all/most control data in transit central system → choke | Dati di controllo **falsi** ricevuti da tutti/molti choke | Provisioning of power |
| Tampering with data in transit metering terminal → central system | Dati di misura falsi per un numero limitato di clienti | Integrity of meter data |
| Malware installed on metering terminal via external meter | (stesso incidente della riga sopra) | Integrity of meter data |
| Metering node infected by malware | Malware compromette i dati di misura | Integrity of meter data |
| Metering node infected by malware | Malware interrompe la trasmissione dei dati | Availability of meter data |
| Metering node infected by malware | Malware compromette la funzionalità del choke | Provisioning of power |
| Tampering with control data for selected customers | Dati di controllo falsi per alcuni clienti | Provisioning of power |
| Illegitimate control data sent to choke from central system | Fornitura **spenta senza motivo legittimo** | Provisioning of power |

> 📌 Nota che **la stessa minaccia** (malware sul metering node) genera **tre incidenti diversi** su **tre asset diversi** → tre rischi distinti.

### 2.2 Rischi NON-MALICIOUS (si parte dall'asset/incidente)

Table 7.7, incidenti causati da minacce non-malicious:
| Asset | Incident | Descrizione |
|---|---|---|
| Provisioning + Availability | **Comunicazione persa** tra central system e metering terminal | La fornitura dipende dai segnali di controllo dal central system; la disponibilità dei dati dipende dall'invio nella direzione opposta |
| Integrity of meter data | **Bug software** sul metering terminal compromette i dati | Il software del terminale registra e trasmette i dati; un bug può comprometterli |
| Availability of meter data | Bug software interrompe la trasmissione dei dati | Analogo |
| Provisioning of power | Bug software compromette la funzionalità del choke | I segnali di controllo passano dal terminale; un bug può non inoltrarli correttamente |
| Provisioning of power | **Errori di manutenzione** del central system interrompono i segnali di controllo verso il choke | Es. configurazione errata dei parametri di comunicazione |
| Availability of meter data | Errori di manutenzione impediscono la ricezione dei dati dai metering node | Analogo |
| Provisioning + Availability | Il metering terminal si guasta per un **fulmine** | Danno fisico che impedisce il funzionamento |

---

## STEP 3 — Risk Analysis

**Obiettivo:** stimare la **likelihood** degli incidenti e la loro **consequence** per ogni asset colpito.
Rispetto all'identificazione ora bisogna considerare anche: **severità delle vulnerabilità**, **likelihood di minacce e incidenti**, **consequence**.

Il processo risponde, in ordine, a 4 domande:
1. Quanto sono **probabili le minacce**?
2. Quanto sono **gravi le vulnerabilità**?
3. Quanto sono **probabili gli incidenti** (combinando 1 e 2)?
4. Quali sono le **consequence** degli incidenti per ogni asset?

### 3.1 ⭐ Likelihood delle minacce MALICIOUS — metodo ispirato a OWASP Risk Rating
Fonti: **event log** del DSO + **giudizio esperto** dei partecipanti. Fattori valutati su scala **0–9**:

| Fattore | Domanda | Valori |
|---|---|---|
| **Skill Level** | Quanto è tecnicamente capace questo gruppo? | nessuna skill (1), qualche skill (3), utente avanzato (5), skill di rete/programmazione (6), skill di penetration (9) |
| **Motive** | Quanto è motivato a trovare e sfruttare la vulnerabilità? | ricompensa nulla/bassa (1), possibile (4), alta (9) |
| **Opportunity** | Quali risorse/opportunità servono? | accesso completo o risorse costose (0), accesso/risorse speciali (4), qualche accesso/risorsa (7), nessuno (9) |
| **Size** | Quanto è grande il gruppo? | sviluppatori (2), sysadmin (2), utenti intranet (4), partner (5), utenti autenticati (6), utenti Internet anonimi (9) |

$$
\text{Threat Likelihood Score} = \frac{\text{Skill} + \text{Motive} + \text{Opportunity} + \text{Size}}{4}
$$

**Esempio svolto — Threat: DDoS sul central system**

| Fattore | Script kiddie | Motivazione | Cyber-terrorist | Motivazione |
|---|---|---|---|---|
| Skill | 3 | poco esperto | 7 | risorse e skill notevoli, a volte supporto statale |
| Motive | 1 | motivazione debole | 8 | |
| Opportunity | 7 | risorse sufficienti, attacco economico | 7 | |
| Size | 7 | possono essere ovunque nel mondo | 3 | molti meno degli script kiddie |
| **Media** | **4,5** | | **6,25** | |

**Conversione punteggio → scala di likelihood:**
| Punteggio | 0–1,8 | 1,8–3,6 | 3,6–5,4 | 5,4–7,2 | 7,2–9 |
|---|---|---|---|---|---|
| Likelihood | Rare | Unlikely | Possible | **Likely** | Certain |

→ Si considera il **caso peggiore** (6,25) → **Likely**. Poi si **verifica** che la stima sia supportata dai log e confermata dai partecipanti del DSO.

> 💡 **In parole semplici:** quando più attaccanti possono avviare la stessa minaccia, la sua probabilità è quella del **peggiore** tra loro, perché basta che *uno* ci provi.

**Risultato per tutte le minacce malicious:**
| Threat | Likelihood |
|---|---|
| DDoS sul central system | **Likely** |
| Tampering di tutti/molti dati di controllo verso i choke | Possible |
| Tampering dei dati dal metering terminal al central system | Possible |
| Malware sul metering terminal via external meter | Possible |
| Metering node infettato da malware | Rare |
| Tampering dei dati di controllo per clienti selezionati | Unlikely |
| Dati di controllo illegittimi inviati dal central system | Unlikely |

### 3.2 Likelihood delle minacce NON-MALICIOUS
Si parte dalla threat source di ogni minaccia. Fonti: event log, giudizio esperto, **interviste/questionari**, **statistiche** sulla frequenza tipica di minacce simili in altre organizzazioni. (Es.: *"Errori durante update/manutenzione del central system"* → **Certain**.)

### 3.3 Severità delle vulnerabilità
Scala semplice a 3 livelli: **0–3 Low · 3–6 Medium · 6–9 High**.

**Vulnerabilità malicious** — ancora ispirato a OWASP (scala 1–9):
| Fattore | Domanda | Valori |
|---|---|---|
| **Ease of discovery** | Quanto è facile scoprirla? | praticamente impossibile (1), difficile (3), facile (7), tool automatici (9) |
| **Ease of exploit** | Quanto è facile sfruttarla? | teorica (1), difficile (3), facile (5), tool automatici (9) |
| **Awareness** | Quanto è nota? | sconosciuta (1), nascosta (4), ovvia (6), di pubblico dominio (9) |
| **Intrusion detection** | Quanto è probabile che l'exploit venga rilevato? | rilevamento attivo (1), loggato e rivisto (3), loggato senza revisione (8), non loggato (9) |

> ⚠️ Attenzione al verso di *intrusion detection*: **punteggio alto = rilevamento scarso** = vulnerabilità più grave.

**Esempio svolto — "Inadequate attack detection and response on central system"**
| Fattore | Punteggio | Motivazione |
|---|---|---|
| Ease of discovery | 7 | verificare se un sistema è vulnerabile al DDoS è spesso semplice |
| Ease of exploit | 5 | dai test risulta sfruttabile |
| Awareness | 6 | l'esistenza di queste vulnerabilità è nota a tutti |
| Intrusion detection | 7 | dai test le intrusioni di solito **non vengono rilevate** |
| **Media** | **6,25** → **High** | |

**Risultato — vulnerabilità malicious:**
| Vulnerability | Severity |
|---|---|
| Rilevamento e risposta agli attacchi inadeguati sul central system | **High** |
| Cifratura e integrity check deboli | Medium |
| Rete locale non protetta, nessuna sanificazione dell'input dall'external meter | Medium |
| Antivirus non aggiornato sul metering node | **High** |
| **Principio dei quattro occhi** non implementato, nessun log delle azioni dei singoli operatori | **High** |

**Vulnerabilità non-malicious** — non c'è intento di scoprire/sfruttare: si valuta quanto **mancano le barriere** che impedirebbero alla minaccia di diventare incidente, analizzando ambiente e processi (Table 8.4):
| Vulnerability | Severity | Spiegazione |
|---|---|---|
| **Canale di comunicazione unico** central system ↔ metering terminal | **High** | Internet è l'unico canale per molti clienti |
| **Testing scarso** | Medium | Dai log di manutenzione emergono vari bug; il fornitore esterno testa male e il DSO non testa gli aggiornamenti prima del deploy |
| **Formazione scarsa e carico di lavoro elevato** | Medium | Awareness bassa, persone chiave sovraccariche; però le routine di review e test prima del deploy sul central system sono **forti** |
| **Protezione da sovratensione inadeguata** | **High** | L'hardware dei terminali non regge sovratensioni transitorie |

### 3.4 Likelihood degli incidenti
Si combina la likelihood della **minaccia** con la severità della **vulnerabilità** che sfrutta, **più ragionamento sui dati**.

**Esempio malicious — DDoS:**
- Threat: DDoS → **Likely**; Vulnerability: detection inadeguata → **High**
- Considerazioni: i log mostrano solo **2 incidenti in 3 anni** (→ sarebbe *Possible*), **ma** il trend è **in crescita**; anche se gli attacchi riusciti saranno meno dei tentativi, si stima l'incidente comunque **Likely**.

**Esempio non-malicious — errori di manutenzione (ragionamento molto istruttivo):**
| Incidente | Threat (likelihood) | Vulnerability (severity) | Prima stima | **Stima finale** |
|---|---|---|---|---|
| Errori di manutenzione interrompono i **segnali di controllo** verso il choke | Errori di update/manutenzione (**Certain**) | Formazione scarsa/carico (**Medium**) | Likely | **Unlikely** |
| Errori di manutenzione impediscono la **ricezione dei dati** | idem | idem | Likely | **Possible** |

Perché sono diverse? A prima vista hanno la stessa frequenza, **ma** esistono routine di review e test prima dei cambiamenti, e poiché la **fornitura di energia è più critica** della lettura continua dei dati, le routine sono **più forti** per gli aggiornamenti che toccano i **dati di controllo**. Combinato con i log → *Unlikely* per il controllo, *Possible* per i dati.

> 💡 **Lezione d'esame:** stessa minaccia + stessa vulnerabilità **non** implica stessa likelihood dell'incidente: contano le **barriere** (controlli) specifiche lungo ciascun percorso.

### 3.5 Consequence degli incidenti
- La consequence va giudicata **per ogni asset** colpito, usando la **scala di quell'asset**.
- Serve stimare il **tempo atteso di rilevamento e risposta** e il **numero di clienti coinvolti**.

**Esempio — DDoS (Availability of meter data):** secondo il DSO (e i report interni) i DDoS passati **non hanno mai** causato indisponibilità **> 1 giorno**; però il numero di clienti coinvolti può essere maggiore perché la **base clienti è cresciuta** → **Moderate** (> 10.000 clienti per 1–24 h).

### 3.6 Risultati dell'analisi
**Malicious (Table 8.5):**
| N° | Incidente | Asset | Likelihood | Consequence | **Livello** |
|---|---|---|---|---|---|
| 1 | Dati non ricevuti per DDoS | Availability | Likely | Moderate | 🟥 High |
| 2 | Dati di controllo falsi a tutti/molti choke | Provisioning | Unlikely | Critical | 🟥 High |
| 3 | Dati di misura falsi per pochi clienti | Integrity | Likely | Minor | 🟨 Medium |
| 4 | Malware compromette i dati di misura | Integrity | Rare | Moderate | 🟩 Low |
| 5 | Malware interrompe la trasmissione | Availability | Rare | Moderate | 🟩 Low |
| 6 | Malware compromette il choke | Provisioning | Rare | Major | 🟩 Low |
| 7 | Dati di controllo falsi per alcuni clienti | Provisioning | Rare | Insignificant | 🟩 Low |
| 8 | Fornitura spenta senza motivo legittimo | Provisioning | Unlikely | Moderate | 🟩 Low |

**Non-malicious (Table 8.6):**
| N° | Incidente | Asset | Likelihood | Consequence | **Livello** |
|---|---|---|---|---|---|
| 9 | Comunicazione persa | Provisioning | Certain | Minor | 🟥 High |
| 10 | (stesso incidente) | Availability | Certain | Insignificant | 🟨 Medium |
| 11 | Bug compromette i dati di misura | Integrity | Unlikely | Moderate | 🟩 Low |
| 12 | Bug interrompe la trasmissione | Availability | Unlikely | Moderate | 🟩 Low |
| 13 | Bug compromette il choke | Provisioning | Rare | Major | 🟩 Low |
| 14 | Errori di manutenzione → segnali di controllo | Provisioning | Unlikely | Moderate | 🟩 Low |
| 15 | Errori di manutenzione → ricezione dati | Availability | Possible | Minor | 🟩 Low |
| 16 | Guasto da fulmine | Provisioning | Likely | Insignificant | 🟩 Low |
| 17 | (stesso incidente) | Availability | Likely | Insignificant | 🟩 Low |

> Nota: gli incidenti 9/10 e 16/17 colpiscono **due asset** → **due rischi distinti** ciascuno (un incidente = un rischio per ogni asset colpito).

---

## STEP 4 — Risk Evaluation

### 4.1 Consolidamento dei risultati
> La domanda centrale **non** è se ogni stima di likelihood e consequence sia corretta, ma se il **livello di rischio risultante** sia corretto.

**Esempi d'aula:**
- **Rischio 4** (*Malware compromette i dati*): Rare × Moderate = **Low**. Anche passando a *Unlikely* resterebbe **Low** → l'incertezza tra Rare e Unlikely **non conta**, inutile approfondire.
- **Rischio 15** (*Errori di manutenzione impediscono la ricezione*): Possible × Minor = **Low**; se la consequence fosse **Moderate** diventerebbe **Medium** → qui l'incertezza **conta** e **va indagata**.

Va anche verificato se ci sono rischi **sia malicious sia non-malicious** (lo stesso incidente compare in entrambe le tabelle): bisogna controllare che le stime siano **coerenti** e che la likelihood consideri **entrambe le cause**. È facile dimenticarlo, perché le due famiglie si trattano separatamente per gran parte del processo.

### 4.2 Valutazione del livello
Si posiziona ogni rischio nella **matrice** definita allo Step 1 (risultati nelle tabelle di 3.6).

### 4.3 ⭐ Risk Aggregation — i due casi
Alcuni rischi "**tirano nella stessa direzione**" al punto da dover essere valutati come **un unico rischio**.

| | **Caso 1** | **Caso 2** |
|---|---|---|
| Situazione | **Un incidente X** colpisce **due asset A e B** | **Più incidenti X1, X2** colpiscono **lo stesso asset C** |
| Perché aggregare | Ogni rischio è basso, ma il **danno congiunto** ad A e B giustifica un livello più alto | Ogni rischio è basso, ma l'**effetto combinato** sull'asset è più alto |
| Effetto | **Likelihood invariata**; consequence = **consequence congiunta** | Tipicamente quando gli incidenti sono **della stessa natura** o **innescati dalla stessa minaccia** → la likelihood **sale** |

**Nel caso AMI:**
- **Caso 1 non si applica** (nelle tabelle d'incidenti nessun incidente viene trattato come danno a più asset da aggregare).
- **Caso 2 si applica:** il rischio **4** (*Malware compromette i dati*) e l'**11** (*Bug compromette i dati*) riguardano entrambi il **software del metering node** e l'**integrità dei dati** → si generalizzano in *"Software on the metering node compromises meter data"*:

| Rischio | Likelihood | Consequence | Livello |
|---|---|---|---|
| (4) Malware compromette i dati | Rare | Moderate | 🟩 Low |
| (11) Bug compromette i dati | Unlikely | Moderate | 🟩 Low |
| **(4+11) Il software del metering node compromette i dati** | **Possible** | Moderate | 🟨 **Medium** |

Analogamente si aggregano **5+12** (Possible, Moderate → Medium) e **6+13** (Unlikely, Major → Medium). Gli altri restano separati.

**Matrice dopo l'aggregazione:**
| Cons. ↓ / Lik. → | Rare | Unlikely | Possible | Likely | Certain |
|---|---|---|---|---|---|
| Critical | | 🟥 2 | | | |
| Major | 🟩 6, 13 | 🟨 (6+13) | | | |
| Moderate | | 🟩 8, 11, 12, 14 | 🟨 (4+11), (5+12) | 🟥 1 | |
| Minor | | | 🟩 15 | 🟨 3 | 🟥 9 |
| Insignificant | | | | 🟩 16, 17 | 🟨 10 |

> 💡 **In parole semplici:** il malware e il bug sono due modi diversi in cui "il software del contatore sbaglia". Separati sembrano rari; insieme, "il software del contatore sbaglia" capita abbastanza spesso da meritare attenzione.

### 4.4 Risk Grouping
**Osservazione:** più rischi possono beneficiare **dello stesso trattamento**. Si scorre sistematicamente l'identificazione chiedendosi: *"Questi rischi hanno qualcosa in comune che indica che beneficeranno dello stesso trattamento?"*

**Esempio:** i rischi **14** e **15** (errori di manutenzione del central system, stessa minaccia e stessa vulnerabilità *poor training and heavy workload*) sono entrambi **Low**, ma **basta un solo passo** in likelihood o consequence per portarli a **Medium**. Un trattamento che li copre entrambi ha quindi buone probabilità di **valere il costo**; raggrupparli rende più facile tenerne conto.

---

## STEP 5 — Risk Treatment

### 5.1 Il ciclo di trattamento
1. **Identificare** i trattamenti per i rischi selezionati;
2. valutarne l'**effetto** e verificare se il **rischio residuo** è accettabile;
3. se sì → si finalizza la documentazione e si termina; altrimenti → **nuova iterazione**.

### 5.2 Selezione dei rischi
Idealmente si trattano tutti, ma tempo e risorse sono limitati → si parte dai **più importanti** secondo la valutazione (High e Medium, più quelli "a un passo" dal Medium come 14 e 15).

### 5.3 Scheda di trattamento (template da riusare!)
| Elemento | Rischio n. 1 |
|---|---|
| **Incident** | I dati dei metering node non arrivano al central system per un DDoS |
| **Asset** | Availability of meter data |
| **Threat Source** | Script kiddie; Cyber-terrorist |
| **Threat** | DDoS attack on the central system |
| **Attack Point** | Connessione Internet del central system |
| **Vulnerability** | Rilevamento e risposta inadeguati sul central system |
| **Treatment** | Implementare un meccanismo **state-of-the-art** di rilevamento e risposta ai DDoS sul central system |

### 5.4 Risk Acceptance e Cost-Benefit Analysis
Ogni trattamento **ha un costo** → per ognuno si confronta l'**effetto** (riduzione del livello di rischio) con il **costo**. Si può fare in modo **quantitativo** o **qualitativo**.

**Esempio svolto — Rischio 1 (High)** con trattamento *"DDoS detection & response state-of-the-art"*:
- **Effetto sulla minaccia:** nessuno, perché non impedirà a script kiddie e terroristi di *lanciare* DDoS.
- **Effetto sulla likelihood:** il rilevamento precoce riduce la probabilità che l'attacco diventi incidente → **Likely → Possible**.
- **Effetto sulla consequence:** la risposta rapida riduce clienti coinvolti e durata → **Moderate → Minor**.
- **Risultato:** livello di rischio **High → Low** (Possible × Minor).
- **Costo:** investimento significativo in hardware e rete; trovare un buon set di detector (meglio se **anomaly-based + signature-based**) richiede tempo e impegno → **costo High**.

**Tabella finale degli effetti (Table 10.7):**
| Trattamento | Rischi | Effetto | Costo |
|---|---|---|---|
| DDoS detection & response state-of-the-art sul central system | 1 | High → **Low** | High |
| Integrity check più forte sui dati ricevuti dal central system | 4 / 11 / (4+11) | Low→Low / Low→Low / **Medium → Low** | High |
| Assumere più personale | 14, 15 | Low → Low | High |
| Script eseguibili per le attività di manutenzione di routine | 14, 15 | Low → Low | **Low** |

> 💡 **Lettura della tabella:** per 14 e 15 due trattamenti hanno lo **stesso effetto**, ma gli **script di manutenzione** costano poco → sono la scelta ovvia. Assumere personale avrebbe lo stesso beneficio a costo alto. Questo è il senso del raggruppamento (4.4) e della cost-benefit analysis.

---

## 📐 Formule / Schemi chiave

$$
L_{threat} = \frac{Skill + Motive + Opportunity + Size}{4}
\qquad
S_{vuln} = \frac{Discovery + Exploit + Awareness + Detection}{4}
$$

| Punteggio (0–9) | 0–1,8 | 1,8–3,6 | 3,6–5,4 | 5,4–7,2 | 7,2–9 |
|---|---|---|---|---|---|
| Likelihood minaccia | Rare | Unlikely | Possible | Likely | Certain |

| Punteggio (0–9) | 0–3 | 3–6 | 6–9 |
|---|---|---|---|
| Severità vulnerabilità | Low | Medium | High |

**Checklist per un esercizio d'esame di risk assessment:**
1. Party, contesto esterno/interno, goal
2. Target (disegno con interfacce cyber), scope (cosa è **fuori**), focus, assunzioni
3. Asset come **proprietà** (integrità/disponibilità di…)
4. Scala di likelihood (frequenze) + **una scala di consequence per asset** + matrice di rischio
5. Tabelle: threat source (motivo, capacità) → threat → vulnerability → incident → asset
6. Likelihood minacce (OWASP: skill, motive, opportunity, size; caso peggiore)
7. Severità vulnerabilità (discovery, exploit, awareness, detection)
8. Likelihood incidenti (minaccia + vulnerabilità + barriere + log/trend)
9. Consequence per asset (n° clienti × durata)
10. Consolidamento (l'incertezza cambia il livello?) → aggregazione (caso 1 / caso 2) → grouping
11. Scheda di trattamento + effetto su likelihood/consequence + costo → rischio residuo accettabile?

---

## ❓ Domande di autoverifica

1. Nel caso AMI, perché gli asset sono definiti come *"integrità dei dati"*, *"disponibilità dei dati"* e *"fornitura di energia"* invece che come componenti fisici? Perché serve una scala di consequence **diversa per ciascuno**?
2. Calcola con il metodo ispirato a OWASP la likelihood di una minaccia avviata da un *insider* con Skill 6, Motive 4, Opportunity 9, Size 2, e confrontala con il caso script kiddie/cyber-terrorist. Perché per una minaccia con più threat source si prende il caso peggiore?
3. Spiega con l'esempio degli errori di manutenzione perché stessa minaccia e stessa vulnerabilità possono dare **likelihood diverse** per due incidenti.
4. Cos'è il **consolidamento**? Usa i rischi 4 e 15 per spiegare quando un'incertezza su una stima va approfondita e quando no.
5. Descrivi i due casi di **risk aggregation** e applica il caso 2 ai rischi 4 e 11. Poi spiega, con la Table 10.7, come la cost-benefit analysis porta a preferire gli script di manutenzione all'assunzione di nuovo personale.
