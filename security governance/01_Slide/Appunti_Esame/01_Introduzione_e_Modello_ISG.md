# Capitolo 01 — Introduzione alla Security Governance e Modello ISG di Von Solms

> **Fonti:** `10_SG-Introduction-2026-2027.pdf` (23 pag.), `11_SG-Lecture 1-2-2026-2027.pdf` (62 pag.)
> **Docente:** Silvia Bonomi — Esame: **prova scritta**

---

## 🎯 Panoramica dell'argomento

Prima di parlare di rischi, framework o incidenti, bisogna capire **chi decide cosa** in materia di sicurezza dentro un'azienda e **come quelle decisioni scendono** dal Consiglio di Amministrazione fino al tecnico che configura il firewall (e come i dati di controllo risalgono). Questo capitolo colloca la *Security Governance* dentro la *Enterprise Governance* e introduce il **modello di Von Solms (2006)**, che è lo scheletro concettuale di tutto il corso: livelli strategico/tattico/operativo, ciclo **Direct/Control**, architettura delle policy (ISPA), compliance, organizzazione, awareness e una metodologia in 13 step per costruire un ambiente ISG da zero.

---

## 1. Dal concetto di Governance alla Security Governance

### 1.1 Governance in generale
Due definizioni citate a lezione:

- **Mark Bevir**: la governance è l'insieme dei *processi di governo* — svolti da un governo, un mercato o una rete — su un sistema sociale, attraverso leggi, norme, potere o linguaggio.
- **Marc Hufty**: la governance è il processo di *interazione e decisione* tra gli attori coinvolti in un problema collettivo, che porta a creare, rafforzare o riprodurre norme sociali e istituzioni.

👉 Parole chiave da ricordare: **Processi** e **Norme**.

### 1.2 Enterprise Governance
> **Definizione (Wilson, 2009):** *"Enterprise governance is the structure and relationships that control, direct, or regulate the performance of an enterprise [and its] projects, portfolios, infrastructure, and processes."*

L'Enterprise Governance si divide in due componenti:

| | **Corporate Governance** | **Business Governance** |
|---|---|---|
| Cos'è | Sistema di regole, pratiche e processi con cui l'impresa è **diretta e controllata** | Insieme di policy e processi che stabiliscono **come si svolge il business** |
| Tipo di processi | **Compliance processes** (conformità) | **Performance processes** (prestazioni) |
| Domanda guida | "Stiamo rispettando le regole?" | "Stiamo raggiungendo gli obiettivi?" |

### 1.3 Il ciclo Direct/Control della Corporate Governance
La Corporate Governance opera su **tre livelli di management**, collegati da un ciclo che scende (Direct) e risale (Control):

| Livello | Chi | Cosa fa | Documenti prodotti |
|---|---|---|---|
| **Strategico** | Board of Directors, Executive Management | **WHAT** – fissa gli obiettivi | Directives |
| **Tattico** | Senior e Middle Management | **HOW** – definisce le procedure | Policies, Company Standards |
| **Operativo** | Lower Management, Amministrazione | **WHO** – applica le procedure | Procedures → **EXECUTE** |

### 1.4 Il legame con il rischio
Le aziende (energia, manifatture, banche…) hanno una *missione*, ma sono esposte a **minacce e vulnerabilità** (bug, errori, backdoor…). Per questo l'IT Governance Institute ridefinisce l'Enterprise Governance includendo esplicitamente il rischio:

> **Definizione (IT Governance Institute, 2003):** *"Enterprise governance is a set of responsibilities and practices exercised by the board and executive management with the goal of providing strategic direction, ensuring that objectives are achieved, **ascertaining that risks are managed appropriately** and verifying that the enterprise's resources are used responsibly."*

⚠️ **Concetto chiave:** *il ciclo Direct/Control è guidato dai rischi.*
- Obiettivo del **Direct** → **ridurre i rischi**
- Obiettivo del **Control** → **misurare la riduzione del rischio**

### 1.5 IT Governance e Security Governance
L'Enterprise Governance si scompone in sotto-sistemi: **IT Governance**, HR Governance, Financial Governance, ecc.

> **IT Governance (Gartner):** *i processi che assicurano un uso efficace ed efficiente dell'IT per permettere all'organizzazione di raggiungere i propri obiettivi.*

I sistemi IT creano rischi seri perché custodiscono gli **asset elettronici**: dati memorizzati, dati trasmessi in rete, e tutti i sistemi/applicazioni che li gestiscono. Questi asset sono esposti a minacce contro le proprietà **CIA** (*Confidentiality, Integrity, Availability*).

> **Security Governance (UK NCSC):** *"the means by which you control and direct your organisation's approach to security."*

Se fatta bene, **coordina** le attività di sicurezza e fa **circolare informazioni e decisioni** di sicurezza nell'organizzazione.

**Posizionamento (schema da ricordare):**
```
Enterprise Governance
├── Corporate Governance ──┐
├── Business Governance  ──┤
                           └── IT Governance
                                  └── Security Governance  (a cavallo tra Corporate e Business)
```

### 1.6 Quale approccio scegliere? Non esiste "one size fits all"
C'è uno **spettro** tra:
- un **framework formalizzato**, con ruoli e processi ben definiti;
- un approccio **informale** alle decisioni di sicurezza.

Dove posizionarsi? Dipende dalle risposte a 4 domande:
1. Quanto è **grande e complessa** l'organizzazione?
2. Quante **risorse** sono disponibili per la security governance?
3. **Cosa fa** l'organizzazione e quanto conta la sicurezza per i suoi obiettivi?
4. Ci sono **vincoli esterni** (contrattuali, legali, regolatori, di settore)?

In pratica bisogna identificare tre cose: **WHO** (i *decisori*), **WHAT** (le *decisioni di sicurezza*), **DATA** (le *informazioni* necessarie per decidere in modo informato).

### 1.7 Perché interessa la Security Governance?
1. Offre un approccio **strutturato** alla gestione/mitigazione dei rischi cyber.
2. Protegge i dati sensibili, garantisce la **compliance normativa**, aumenta la **fiducia** degli stakeholder.
3. Riduce **probabilità e impatto** degli incidenti, proteggendo reputazione e operatività.

> 💡 **In parole semplici**
> Pensa all'azienda come a un'orchestra. Il **Board** è il compositore: decide *che musica* suonare (obiettivi). Il **management tattico** è il direttore: decide *come* eseguirla (spartiti = policy, standard). Gli **operativi** sono i musicisti: *suonano* davvero (procedure). La **governance** è l'insieme delle regole che garantiscono che la musica eseguita sia quella scritta — e il **Control** è il direttore che *ascolta* e riferisce al compositore se qualcosa stona. Il rischio è la ragione per cui serve tutto questo: senza stonature possibili, non servirebbe un direttore.

---

## 2. Information Security Governance (ISG)

### 2.1 Definizione formale
> **ISG (NIST SP 800-100):** *"The process of establishing and maintaining a framework and supporting management structure and processes to provide assurance that information security strategies are **aligned with and support business objectives**, are **consistent with applicable laws and regulations** through adherence to policies and internal controls, and provide **assignment of responsibility**, all in an effort to **manage risk**."*

In parole più semplici: l'ISG è lo **sforzo globale per garantire il benessere delle risorse elettroniche** dell'azienda.

Quattro elementi da saper citare all'esame: **allineamento al business**, **conformità a leggi/regolamenti**, **assegnazione di responsabilità**, **gestione del rischio**.

### 2.2 Il principio di cost-effectiveness
L'ISG deve bilanciare **costo della protezione** e **rischio** a cui gli asset sono esposti:
- ❌ **NO overprotection** → spese inutili;
- ❌ **NO underprotection** → il rischio si materializza e colpisce l'azienda.

➡️ Conseguenza: **una buona strategia di (IT) Risk Management è obbligatoria** per una buona ISG.

---

## 3. Il modello ISG di Von Solms (2006)

Il modello ha **due dimensioni**:
- **Front Dimension (Core Part)** — l'esecuzione dei processi e l'influenza del ciclo Direct/Control;
- **Depth Dimension (Expanded Part)** — gli elementi di supporto che "danno profondità": Best Practice, Policy (ISPA), Compliance, Risk Management, Organizzazione, Awareness.

### 3.1 Front Dimension: due principi cardine

**Core Principle 1** – Il modello copre i **3 livelli di management**:
- Strategico → **WHAT**
- Tattico → **HOW**
- Operativo → *dove le cose vengono effettivamente fatte* (**EXECUTE**)

**Core Principle 2** – Ai tre livelli corrispondono **azioni molto diverse**, e soprattutto **livelli di dettaglio diversi**.

> 📌 **Esempio citato a lezione (da ricordare!)**
> Al Board **non interessa** sapere che la settimana scorsa ci sono stati *321 attacchi virus*, *27 patch* e *7 aggiornamenti antivirus*: troppi dettagli per pianificare.
> Il Board vuole sapere **se l'accesso a Internet espone l'azienda a rischi non mitigati**: se no, è contento ☺; se sì, vuole sapere *quali*.

### 3.2 La parte DIRECT (top-down)

| | **Strategico** | **Tattico** | **Operativo** |
|---|---|---|---|
| Cosa significa "dirigere" | Identificare gli **asset**, la loro rilevanza e il **livello di protezione** richiesto | Le Directive vengono "espanse" in **policy, company standard e procedure** di sicurezza | Gli input diventano **linee guida e procedure amministrative**; le **misure tecniche** vengono implementate fisicamente |
| Input | **Fattori esterni** (leggi, regolamenti, rischi esterni) + **fattori interni** (visione strategica, ruolo dell'IT, competitività) | Le Directive | Policy, standard, procedure |
| Output | **Directives**: cosa il Board si aspetta per proteggere gli asset informativi (alto livello) | **Policies, procedures, standards** | **Operating procedures**: *come* fare le cose; base dell'esecuzione |

### 3.3 La parte CONTROL (bottom-up)

> **Principio:** *"You can only manage what you can measure."*
> Per controllare bisogna **misurare**; per misurare bisogna sapere **quali dati raccogliere**. Quindi la **misurabilità** deve essere al centro di *tutte* le directive, policy, standard e procedure prodotte nella fase Direct.

| | **Operativo** | **Tattico** | **Strategico** |
|---|---|---|---|
| Cosa significa "controllare" | Estrarre **dati di misura** da molte entità (automaticamente o manualmente) | **Misurare e monitorare** rispetto ai requisiti di policy, procedure e standard | **Situational Awareness** |
| Input | Measurements | Report operativi | Report tattici |
| Output | **Report specializzati** con dati operativi | **Report di management** sui livelli di *compliance* e *conformance* | **Report** di compliance alle directive, **incluse considerazioni sul rischio** |

> 💡 **In parole semplici**
> **Direct** è un imbuto rovesciato: una frase del Board ("proteggete i dati dei clienti") si allarga in decine di policy e centinaia di procedure tecniche.
> **Control** è un imbuto dritto: migliaia di log e misure tecniche vengono *aggregati* e *riassunti* salendo, finché al Board arriva una sola informazione utile ("rischio residuo accettabile? sì/no").
> Se una policy non è misurabile, l'imbuto del Control si "tappa": nessuno saprà mai se è rispettata.

---

## 4. Depth Dimension — Best Practice

### 4.1 "Doing the right things right"
Ogni **Information Security Manager (ISM)** deve saper rispondere a due domande:
1. *Come so quali sono le cose giuste da fare?*
2. *Supponendo di saperlo, come so che le sto facendo bene?*

Risposta: **guardare alle Best Practice**.

> **Best Practice** (o Standard, o Guideline): documenti che raccolgono esperienze e soluzioni di esperti di ISM; rappresentano il **consenso degli esperti** e forniscono un framework **internazionalmente accettato** usabile come mattone per l'ISG.

Esempi: famiglia **ISO 27000**, **COBIT**, **NIST SP 800-\***, **CSC** (CIS Controls), **NIST CSF**.

### 4.2 ISO 27002
Standard internazionale pensato per organizzazioni che vogliono:
- a) **selezionare controlli** nell'implementazione di un ISMS basato su ISO 27001;
- b) **implementare controlli** di sicurezza comunemente accettati;
- c) **sviluppare proprie linee guida** di gestione della sicurezza.

**Struttura (versione 2013):** **14 clausole** di controllo, **35 categorie** principali, **114 controlli**.

Ogni categoria contiene:
- un **control objective** (cosa va raggiunto);
- uno o più **controlli** per raggiungerlo.

Ogni controllo è descritto con:

| Sezione | Contenuto |
|---|---|
| **Control** | L'enunciato specifico del controllo |
| **Implementation Guidance** | Info dettagliate per implementarlo (può non essere sufficiente in tutti i casi) |
| **Other Information** | Ulteriori note, es. aspetti legali, riferimenti ad altri standard (opzionale) |

Clausole principali (indice 2013): 5 Policy di sicurezza · 6 Organizzazione della sicurezza · 7 Sicurezza delle risorse umane · 8 Gestione degli asset · 9 Controllo accessi · 10 Crittografia · 11 Sicurezza fisica e ambientale · 12 Sicurezza delle operazioni · 13 Sicurezza delle comunicazioni · 14 Acquisizione/sviluppo/manutenzione dei sistemi · 15 Relazioni con i fornitori · (16 Gestione incidenti · 17 Business continuity · 18 **Compliance**).

### 4.3 ISO 27001
Specifica i **requisiti** per **stabilire, implementare, mantenere e migliorare continuamente** un **ISMS** (*Information Security Management System*), inclusi i requisiti per **valutare e trattare i rischi**. È generico: applicabile a qualsiasi organizzazione.

### 4.4 ⭐ ISO 27001 vs ISO 27002 (domanda tipica)

| **ISO 27001** | **ISO 27002** |
|---|---|
| Molto **specifico e rigoroso** | È una **guideline** |
| Dice cosa un'azienda **deve** avere per essere **certificata formalmente** | Consiglia cosa un'azienda **dovrebbe** avere per seguire la Best Practice |
| Requisiti ("shall") → **certificabile** | Raccomandazioni ("should") → **non certificabile** |
| | Struttura la gestione della sicurezza sull'**esperienza di altre aziende** |
| | Piuttosto **ad alto livello**, non scende nei dettagli |

> 💡 **In parole semplici:** 27001 è *l'esame per la patente* (cosa devi dimostrare per essere promosso); 27002 è *il manuale di guida* (come si guida bene, con consigli pratici).

---

## 5. Depth Dimension — Policy: l'ISPA

### 5.1 Information Security Policy Architecture
Per avere un processo Direct **documentato** serve una metodologia per creare, gestire e distribuire i documenti di policy. L'**ISPA** è composta da (in ordine gerarchico):

1. **Board Directive** sull'ISG — documento iniziato dal Board; deve contenere *l'insieme degli asset IT* identificati e *il mandato* a proteggerli;
2. **CISP** (*Corporate Information Security Policy*) — documento di alto livello che deriva dalla Directive ed è la base per tutti i documenti inferiori;
3. **Sub-policy** dettagliate — derivano dalla CISP; variano da azienda ad azienda; approfondiscono aspetti specifici;
4. **Company standards** — basati su CISP e sub-policy;
5. **Procedure** amministrative e operative — specificano *come* una sub-policy va implementata.

```
Board Directive  (WHAT, Strategico)
     └── CISP
          └── Sub-policies
               ├── Company Standards
               └── Procedures  (HOW → EXECUTE, Operativo)
```

### 5.2 ⭐ Le 10 linee guida per una buona CISP (domanda tipica)
1. Deve mostrare **supporto e commitment del Board** e derivare chiaramente da una Directive di livello superiore.
2. Deve essere **accettata e firmata dal CEO** (o equivalente).
3. **Breve** (circa **4–5 pagine**) e **non tecnica**: solo enunciati di alto livello.
4. **Stabile**: non deve cambiare spesso al cambiare della tecnologia.
5. Quindi **technology neutral**: nessun riferimento a tecnologie specifiche.
6. Deve indicare l'**owner** della policy e le **responsabilità** delle altre persone rilevanti.
7. Deve indicare chiaramente lo **scope**: chi è soggetto alla policy.
8. Deve prevedere **azioni (disciplinari)** in caso di non conformità (a essa e alle policy inferiori).
9. Deve essere **distribuita** il più possibile e trattata in tutti i corsi di **awareness**.
10. Deve avere una **Compliance Clause**.

### 5.3 Sub-policy tipiche
Presenti praticamente ovunque:
- Malicious Software Control Policy (Anti-Virus)
- Acceptable Internet Usage Policy
- Acceptable Email Usage Policy
- Logical Access Control Policy
- Disaster Recovery (Backup) Policy
- Remote Access Control Policy
- Third Party Access Control Policy

⚠️ Ogni sub-policy deve essere **tracciabile** ("traced back") fino alla CISP: l'ISPA deve indicare chiaramente da dove ogni policy origina.

> 💡 **In parole semplici:** l'ISPA è come l'ordinamento giuridico di uno Stato. La **Directive** è la Costituzione voluta dal "Parlamento" (Board); la **CISP** è una legge quadro; le **sub-policy** sono le leggi di settore; **standard e procedure** sono i regolamenti attuativi. Ogni norma inferiore deve poter citare quella superiore da cui discende.

---

## 6. Depth Dimension — Compliance (Control)

### 6.1 La compliance in ISO 27002
Il **compliance check** è lo scopo principale della parte Control. ISO 27002 lo prevede alla **clausola 18**:
- **18.1 Compliance with legal and contractual requirements** — identificare e documentare tutti i requisiti legislativi, regolatori e contrattuali applicabili (es. 18.1.1 legislazione applicabile, 18.1.2 diritti di proprietà intellettuale, restrizioni sulla crittografia…);
- **18.2 Information security reviews**:
  - **18.2.1 Independent review** — l'approccio alla sicurezza va rivisto *da persone indipendenti* dall'area esaminata (internal audit, manager indipendente, terza parte) a intervalli pianificati o dopo cambiamenti significativi; risultati registrati e riportati al management;
  - **18.2.2 Compliance with security policies and standards** — i manager verificano regolarmente la conformità nella propria area.

**Problema:** *come si scrivono le compliance clause dei documenti ISPA?*

### 6.2 Compliance Clauses
- Principio: *si può valutare solo ciò che si può misurare* → la clausola deve fornire una **metrica chiara**, valutabile.
- **Approccio tradizionale:** **audit ICT periodici** → si valutano i rischi, si produce un audit report e lo si confronta con le compliance clause.
- **Problemi:** il **timing** è cruciale; il mondo è dinamico, il monitoraggio dovrebbe essere **quasi in tempo reale**.

Scrivere compliance clause **non è una scienza esatta**; poche linee guida:
- devono essere **chiare e precise** — ❌ *"Employees must take Information Security seriously"* è vaga: cosa vuol dire "seriously"?
- devono **esprimere un modo per misurarne il soddisfacimento**.

### 6.3 Esempi (da saper confrontare)

**Clausola per la Board Directive** — dato un estratto in cui il Board riconosce l'importanza dell'infrastruttura IT e chiede un ambiente che la protegga:

| Opzione 1 | Opzione 2 |
|---|---|
| *"The Board requires a proper feedback, every three months, of the **level of compliance** with this Directive."* | *"The Board requires a detailed feedback, every three months, of any **serious risks** which may compromise the protection of XXX's ICT infrastructure."* |

Entrambe hanno una **periodicità** (3 mesi), ma la seconda è orientata al **rischio**, coerente con ciò che interessa al Board (cfr. esempio dei 321 virus).

**Clausola per la CISP** (preferibilmente una per ogni *statement* della CISP):

| Opzione 1 | Opzione 2 |
|---|---|
| L'**efficacia** della struttura organizzativa di sicurezza nel gestire e far rispettare l'ISPA sarà valutata **ogni 6 mesi**, con risultati nei report di livello superiore. | L'**organizzazione** della funzione di sicurezza e le sue linee di reporting saranno valutate **ogni 12 mesi** per verificare che resti adeguata a proteggere tutti gli asset elettronici; i risultati confluiscono nella valutazione annuale delle strutture organizzative. |

> 📝 **Tip d'esame:** una buona compliance clause risponde a **cosa** si misura, **ogni quanto**, **chi riceve** il risultato e **dove confluisce** nel reporting.

---

## 7. Depth Dimension — Risk Management

> **Definizione:** il Risk Management è il processo per **identificare e valutare** tutti i rischi potenziali e **introdurre controlli** che li mitighino fino a livelli **accettabilmente bassi**.

Un rischio ha due fattori:
- una **probabilità** (o frequenza);
- una **magnitudo** di perdite/guadagni (**impatto**).

**Esempi citati a lezione:**
1. 🔥 Un **incendio** che distrugge il data center: impatto **serio**, probabilità **bassa**.
2. 🦠 Un **virus** che infetta alcuni dati di business: probabilità **alta**, impatto normalmente **non serio**.

### Formula fondamentale
$$
\text{Risk} = \text{Likelihood} \times \text{Impact} = (\text{Threat} \times \text{Probability}) \times \text{Impact}
$$

**Come si riduce il rischio?**
1. riducendo l'**impatto** potenziale;
2. riducendo la **probabilità/frequenza**;
3. una **combinazione** delle due.

**Collegamento con ISO 27002 (Introduzione, §0.2):** tre fonti dei requisiti di sicurezza:
- a) la **valutazione dei rischi** (minacce agli asset, vulnerabilità, probabilità, impatto);
- b) i requisiti **legali, statutari, regolatori e contrattuali**;
- c) i **principi e requisiti di business** per la gestione delle informazioni.

Le risorse per i controlli vanno **bilanciate** con il danno atteso in loro assenza. Riferimento per la gestione del rischio: **ISO/IEC 27005**.

**Risk Management e Governance:**
- tutti i rischi che possono danneggiare l'organizzazione sono **responsabilità del management**;
- **tutti i livelli** di management devono essere coinvolti;
- i rischi IT vanno gestiti in modo **integrato con i rischi di business**.

*(Il Risk Management verrà approfondito nei capitoli 02–04.)*

---

## 8. Depth Dimension — Organizzazione

Tutte le best practice sottolineano l'importanza di **come è organizzata** la sicurezza (ISO 27002 ha la clausola *"Organization of Information Security"*). Approccio consigliato: almeno **due componenti distinte**.

| **Operational Management** (il giorno per giorno) | **Compliance Management** (il monitoraggio) |
|---|---|
| Gestione del **controllo accessi logici** (aggiungere/modificare/togliere diritti nelle ACL) | Livello di gestione/mitigazione dei **rischi IT** identificati |
| Gestione di **identificazione e autenticazione** (DB utenti, file password) | Livello di **awareness** degli utenti |
| Gestione dei **firewall** | Disponibilità e completezza di **policy, procedure, standard** |
| Gestione **antivirus/malware** | Livello di **conformità** a policy/procedure/standard |
| Gestione degli **incidenti** da virus e simili | **Impatto sul rischio** quando le policy non sono rispettate |
| Configurazioni di sicurezza di workstation e server | Compliance a requisiti **regolatori, legali, statutari** |
| Disponibilità tramite **UPS** | Questioni di **licenze software** |
| **Backup** e loro conservazione sicura | … |

> 💡 **In parole semplici:** chi *fa* le cose non dovrebbe essere anche chi *controlla* se sono fatte bene — è il principio della **separazione dei compiti** (come in un'azienda il contabile non fa anche il revisore dei conti).

---

## 9. Depth Dimension — Awareness (SETA)

Tutti i livelli sono coinvolti nell'ISG → procedure e linee guida vanno comunicate a **TUTTI** gli utenti di informazioni e IT, che devono essere **consapevoli e formati**.

### 9.1 Programma SETA (*Security Education, Training and Awareness*)
È un'**estensione** delle conoscenze che i dipendenti già hanno: obiettivo è insegnare a ciascuno a **fare il proprio lavoro in modo sicuro**.

Obiettivi del programma SETA:
1. **Aumentare la consapevolezza** dell'importanza di proteggere le risorse informative;
2. **Acquisire competenze** per lavorare in modo più sicuro;
3. **Creare comprensione** del *perché* è importante proteggere gli asset.

### 9.2 ⭐ Conscious Competence Learning Model (4 stadi)

| Stadio | Situazione | Cosa fare |
|---|---|---|
| 1. **Unconscious Incompetence** | Non sa di non sapere | Renderlo **consapevole** → esercizi di *awareness* |
| 2. **Conscious Incompetence** | Sa di non sapere | **Formazione** (training) a lavorare in modo sicuro |
| 3. **Conscious Competence** | Sa cosa fare e come, ma deve **concentrarsi** | Pratica |
| 4. **Unconscious Competence** | La sicurezza è **automatica**, parte delle abitudini quotidiane | Obiettivo finale, raggiunto con pratica ed esperienza |

> 💡 **In parole semplici:** è come imparare a guidare. (1) Da bambino pensi sia facile; (2) alla prima lezione scopri che non sai coordinare frizione e marcia; (3) da neopatentato ci riesci ma ci pensi a ogni cambio; (4) dopo anni guidi senza pensarci. L'obiettivo è che "bloccare il PC quando ti alzi" diventi come mettere la cintura.

### 9.3 Pilastri della formazione
**Temi generali:** perché l'informazione è un asset importante · la policy e le procedure · ruolo e responsabilità di ciascuno · conseguenze della non conformità.

**Temi pratici:** identificazione/autenticazione e scelta delle password · non condividere ID e password · controllo virus · backup · condivisione e memorizzazione di informazioni riservate · uso sicuro di email e Internet · **social engineering** · dispositivi mobili · uso legale del software · **clean desk** · cosa fare se si sospetta un **incidente**.

---

## 10. ⭐ Metodologia per costruire un ambiente ISG

Metodologia **completa**: assume che non esista nulla e si parta da zero. Nella realtà spesso qualcosa esiste già → **riusare** il più possibile, confrontare la situazione attuale con gli step e **sincronizzare/integrare**.

> ⚠️ Nota: le slide annunciano "14 step (9 di setup + 5 continui)", ma ne elencano **13** (9 di setup + 4 continui, step 10–13). Studia i 13 elencati.

### Fase di Setup (Step 1–9)
| Step | Cosa | Note chiave |
|---|---|---|
| **1** | Ottenere il **buy-in del Board** su IT Risk Management e protezione delle informazioni | Punto di partenza fondamentale. Una Directive formale non serve subito: basta il *commitment*; la Directive arriverà dopo — *"but be sure to get it!"* |
| **2** | Scegliere alcune **Best Practice** guida | L'essenziale è **averne una** come fondamento e direzione |
| **3** | Fare una **Risk Analysis di base** e determinare i controlli necessari | Serve a identificare gli asset critici e non sprecare soldi; coinvolgere molte persone (Board, line management, utenti, system owner) |
| **4** | Creare la **CISP** e farla **firmare da Chairman/CEO** | Bozza circolata tra gli stakeholder → top management → firmata = policy ufficiale; base di tutto il resto |
| **5** | Creare il **resto dell'ISPA** | Input: risk analysis (step 3) + CISP (step 4) |
| **6** | Creare la **struttura organizzativa** per l'ISG | Attenzione a Operational e Compliance management; **in parallelo allo step 7** |
| **7** | Creare un primo set di **misure di Compliance/Control** e produrre report su tutti e 3 i livelli | Coinvolgere **Internal/External IT Audit** e **Legal**; le misure si raffinano nel tempo |
| **8** | Creare un **programma di Awareness** (incluse le responsabilità) | Cruciale e **continuo**; tutti i documenti ISPA ne fanno parte |
| **9** | **Avviare il ciclo** (kick-start) | Se esiste già un programma, integrarlo con quello rivisto |

### Fase Continua (Step 10–13)
| Step | Cosa | Note chiave |
|---|---|---|
| **10** | **Ripetere periodicamente la Risk Analysis** | I rischi sono **dinamici**: alcuni scompaiono (patch, porte chiuse, controlli accessi), altri nascono (nuovo software, nuove configurazioni), altri cambiano impatto (una mitigazione può ridurre l'impatto di altre minacce) |
| **11** | **Aggiornare l'ISPA** ai nuovi rischi | Modificare contenuti e Compliance Clause se necessario |
| **12** | **Raffinare ed estendere le misure di Compliance**, far rispettare la compliance e continuare a riportare al top management | Il processo non si ferma mai: l'esperienza accumulata serve a migliorare le misure |
| **13** | Continuare a rendere gli utenti **più consapevoli** | Processo che non può mai fermarsi |

---

## 📐 Formule / Schemi chiave (riepilogo rapido)

$$
\text{Risk} = \text{Likelihood} \times \text{Impact} = (\text{Threat} \times \text{Probability}) \times \text{Impact}
$$

| Concetto | Da ricordare in una riga |
|---|---|
| Enterprise Gov. | Corporate (compliance) + Business (performance) |
| Ciclo Direct/Control | Guidato dai rischi: Direct riduce, Control misura |
| 3 livelli | Strategico = WHAT · Tattico = HOW · Operativo = EXECUTE/WHO |
| ISG (NIST 800-100) | Allineamento al business + leggi + responsabilità + gestione rischio |
| Cost-effectiveness | No over-, no under-protection |
| Von Solms | Front dimension (core) + Depth dimension (best practice, policy, compliance, RM, organizzazione, awareness) |
| Control | *"You can only manage what you can measure"* |
| ISO 27001 vs 27002 | Requisiti certificabili vs linee guida (14 clausole, 35 categorie, 114 controlli — ed. 2013) |
| ISPA | Directive → CISP → Sub-policy → Standard → Procedure |
| CISP | 4–5 pagine, firmata dal CEO, technology neutral, owner, scope, sanzioni, compliance clause |
| Organizzazione | Operational Mgmt ≠ Compliance Mgmt |
| SETA | Unconscious Inc. → Conscious Inc. → Conscious Comp. → Unconscious Comp. |
| Metodologia ISG | 9 step di setup + step continui (10–13) |

---

## ❓ Domande di autoverifica

1. Definisci l'Information Security Governance secondo NIST SP 800-100 e spiega perché il principio di **cost-effectiveness** rende il Risk Management indispensabile.
2. Descrivi il modello di Von Solms: quali sono i tre livelli, cosa significa *Direct* e *Control* a ciascun livello, e perché la **misurabilità** deve essere presente già nella fase Direct?
3. Quali sono le differenze tra **ISO 27001** e **ISO 27002**? Quale delle due permette una certificazione e perché?
4. Elenca i documenti che compongono l'**ISPA** e almeno 6 delle 10 linee guida per scrivere una buona **CISP**. Perché la CISP deve essere *technology neutral*?
5. Data la clausola *"Employees must take Information Security seriously"*, spiega perché è una cattiva compliance clause e riscrivila in modo misurabile. Poi descrivi gli step della **fase continua** della metodologia ISG e perché la risk analysis va ripetuta.
