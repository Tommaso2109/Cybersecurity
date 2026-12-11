# Capitolo 02 — Risk Management (ISO 31000) e Cyber-Risk Management

> **Fonti:** `12_SG-Lecture 5-2026-2027.pdf` (30 pag.), `13_SG-Lecture 6-2026-2027.pdf` (44 pag.)
> **Docente:** Silvia Bonomi
> Collegamento: il capitolo 01 ha mostrato che senza Risk Management non si può fare ISG (*cost-effectiveness*). Qui vediamo **come** si fa.

---

## 🎯 Panoramica dell'argomento

Il Risk Management è il motore dell'intero ciclo di governance: decide *dove* spendere i soldi della sicurezza. Il capitolo introduce il vocabolario rigoroso del rischio (asset, incidente, likelihood, consequence), lo standard **ISO 31000** con i suoi principi, framework e processo, e i **5 step del Risk Assessment**. Poi specializza tutto al mondo **cyber**: cosa cambia quando le minacce arrivano dal cyberspazio, come si identificano i rischi **malicious** e **non-malicious**, e quali repository pubblici aiutano (CAPEC, CWE, CVE/NVD) insieme ai sistemi di punteggio **CVSS** e **CWSS**.

---

## PARTE A — Introduzione al Risk Management (Lecture 5)

## 1. Il vocabolario del rischio

Informalmente un rischio è *la possibilità che qualcosa vada storto causando danno o perdita*. Formalmente, il corso usa queste definizioni (stile CORAS) — **da saper riportare esattamente**:

| Termine | Definizione |
|---|---|
| **Risk** | La *likelihood* di un **incidente** e la sua *consequence* per un **asset** |
| **Incident** | Un evento che **danneggia o riduce il valore** di un asset |
| **Asset** | Qualunque cosa abbia **valore** per una *party* |
| **Party** | Organizzazione, azienda, persona, gruppo… **per conto della quale** si conduce il risk assessment |
| **Likelihood** | La **probabilità** (chance) che qualcosa accada |
| **Consequence** | L'**impatto** di un incidente su un asset, in termini di danno o di valore ridotto |

```
Party ──valorizza──▶ Asset ◀──danneggia── Incident
                                  │
               Risk = Likelihood(Incident) combinata con Consequence(Incident, Asset)
```

> 💡 **In parole semplici:** il rischio non esiste "nel vuoto": esiste sempre **per qualcuno** (party) e **su qualcosa** (asset). Lo stesso incidente — es. il furto di un laptop — è un rischio altissimo per un'azienda se il disco contiene i dati dei clienti, e quasi nullo per chi lo usa solo per Netflix.

## 2. Cos'è il Risk Management

> **Definizione:** il Risk Management comprende le **attività coordinate per dirigere e controllare un'organizzazione rispetto al rischio**.
> **Requisito:** il processo deve essere **adeguato, efficiente ed efficace**.

Il RM si articola in tre componenti, ispirate da uno **standard** e dall'**esperienza (lessons learnt)**:
- **Principi** → *perché* e con quale filosofia;
- **Framework** → *come integrarlo* nell'organizzazione;
- **Processo** → *cosa fare concretamente*, passo per passo.

## 3. Lo standard ISO 31000 (ultima release: 2018)

Caratteristiche chiave (domanda frequente "cos'è ISO 31000?"):
- fornisce **linee guida** per gestire il rischio, **personalizzabili** su qualsiasi organizzazione e contesto;
- approccio comune per **qualsiasi tipo di rischio**: **non** è specifico di un settore;
- usabile per tutta la vita dell'organizzazione e per **qualsiasi attività**, incluse decisioni a tutti i livelli;
- ⚠️ **NON è certificabile**, ma fornisce una guida per programmi di **audit** interni/esterni → permette di confrontarsi con un **benchmark internazionale**.

### 3.1 I Principi di ISO 31000
Il RM deve essere:

| Principio | Significato |
|---|---|
| **Integrated** | Parte integrante di *tutte* le attività organizzative |
| **Structured and comprehensive** | Un approccio strutturato dà risultati **coerenti e confrontabili** |
| **Customized** | Framework e processo **proporzionati** al contesto interno ed esterno |
| **Inclusive** | Coinvolgere gli stakeholder aumenta consapevolezza e decisioni informate |
| **Dynamic** | I cambiamenti vanno considerati e gestiti in modo tempestivo |
| **Best available information** | Informazioni (e incertezza) sono la base: devono essere tempestive, chiare, disponibili |
| **Human and cultural factors** | Influenzano tutti gli aspetti del RM |
| **Continual improvement** | Miglioramento attraverso apprendimento ed esperienza |

### 3.2 Il Framework
- **Scopo:** aiutare l'organizzazione a **integrare** il RM nelle attività e funzioni significative.
- **Efficacia:** dipende da quanto il framework è **integrato nella governance**, incluso il *decision-making*.
- Serve sempre **personalizzazione**.

### 3.3 Il Processo
Suggerisce come strutturare le attività di RM. Si compone di **3 sotto-processi**:

| Sotto-processo | Scopo |
|---|---|
| **Communication & Consultation** | Fornire, condividere, ottenere informazioni e **interagire con gli stakeholder** |
| **Risk Assessment** | Capire e **documentare il quadro del rischio** (risk picture) per parti/aspetti di un sistema |
| **Monitoring & Review** | Verificare lo stato attuale, individuare **deviazioni** e valutare l'**efficacia** di processo, framework, rischi e trattamenti |

> Communication e Monitoring "avvolgono" il Risk Assessment: lo accompagnano dall'inizio alla fine.

## 4. Communication & Consultation (4 attività)

1. **Establish a Consultative Team**
   - può riguardare qualsiasi parte del processo; una buona comunicazione **sostiene l'awareness**;
   - un team consultivo (o un singolo responsabile nelle piccole aziende) con responsabilità definite;
   - include stakeholder interni: decision maker, risk manager, dipendenti esperti, membri del board, clienti;
   - ruoli e responsabilità **chiaramente definiti**.
2. **Define a Plan for Communication and Consultation**
   - il team partecipa alla definizione del piano e delle procedure, che devono garantire che: si riuniscano **competenze diverse** durante l'assessment; si considerino gli **interessi di tutti gli stakeholder**; i **criteri di valutazione** siano appropriati; le decisioni siano **informate**.
3. **Ensure Endorsement of the RM Process**
   - buone procedure garantiscono **sostegno** al processo; serve un **accordo comune** su come gestire il rischio.
4. **Communicate Risk Assessment Results**
   - i risultati servono a **dimostrare compliance** a policy/direttive/regolamenti e a **giustificare i piani di trattamento** (e le risorse necessarie);
   - comunicarli fa capire *perché* si prendono certe decisioni → **endorsement** dei piani di trattamento.

## 5. ⭐ Risk Assessment — i 5 step (cuore del capitolo)

```
Step 1  Context Establishment
Step 2  Risk Identification   ┐
Step 3  Risk Analysis         ├── (spesso chiamati insieme "risk assessment" in senso stretto)
Step 4  Risk Evaluation       ┘
Step 5  Risk Treatment
```

### Step 1 — Context Establishment
**Obiettivo:** identificare e descrivere il contesto del processo di assessment.
- **Contesto esterno:** ambiente sociale, legale, regolatorio, finanziario; relazioni con stakeholder esterni.
- **Contesto interno:** obiettivi, policy, capacità che determinano *come* valutare il rischio.
- Poi si definiscono **goal e obiettivi** dell'assessment → serve la **partecipazione dei decision maker**.

Quattro concetti annidati (target ⊃ scope ⊃ focus):

| Concetto | Definizione |
|---|---|
| **Target of assessment** | Le parti/aspetti del sistema oggetto dell'assessment; definisce cosa sta **dentro** e cosa sta **fuori** |
| **Scope** | L'estensione/ampiezza dell'assessment: identificazione e documentazione degli **asset** rispetto ai quali si conduce |
| **Focus** | Il tema principale, l'**area centrale** di attenzione |
| **Assumptions** | Ciò che si dà **per scontato/vero** sul sistema |

**Output — la Context Description** (input del resto del processo) deve contenere:
1. le **party** coinvolte;
2. le **assunzioni**;
3. gli **asset rilevanti** (focus);
4. le **scale di rischio** per *consequence* e *likelihood* — quantitative o qualitative, continue, discrete o a intervalli;
5. i **risk evaluation criteria** — i termini di riferimento per giudicare se un rischio è significativo.

### Step 2 — Risk Identification
> Insieme di attività per **identificare, descrivere e documentare** i rischi e le loro cause.

- **Osservazione 1:** un rischio è **sempre associato a un incidente**.
- **Osservazione 2 (⭐ molto importante):** ci sono **tre elementi senza i quali non c'è rischio**:

| Elemento | Senza di esso… |
|---|---|
| **Asset** | …non c'è **nulla da danneggiare** |
| **Vulnerability** | …non c'è **modo di causare danno** |
| **Threat** | …non ci sono **cause di danno** |

Si procede rispetto agli asset identificati: (1) identificare le **minacce**; (2) capire **come** le minacce possono portare a incidenti **sfruttando vulnerabilità**.

**Terminologia:**

| Termine | Definizione |
|---|---|
| **Vulnerability** | Debolezza, difetto o carenza che può essere **sfruttata** da una minaccia per danneggiare un asset |
| **Threat** | Un'**azione o evento**, causato da una threat source, che **può portare a un incidente** |
| **Threat source** | La **causa potenziale** di un incidente |

```
Threat source ──origina──▶ Threat ──exploit──▶ Vulnerability ──lead──▶ Incident ──danneggia──▶ Asset
```

### Step 3 — Risk Analysis
> Stimare e determinare il **livello** dei rischi identificati. Il livello deriva dalla **combinazione di likelihood e consequence**.

**Likelihood estimation**
- determinare **frequenza o probabilità** degli incidenti usando la scala definita;
- servono tecniche di raccolta di **dati empirici**;
- molte tecniche di risk modelling aiutano: **reti bayesiane, attack tree, diagrammi CORAS**;
- spesso si stima a due stadi: (a) probabilità che la *threat source* avvii la minaccia; (b) probabilità che la minaccia porti all'incidente.

**Consequence estimation**
- ⚠️ un incidente rappresenta **un rischio per ciascun asset che danneggia** → stimare la consequence **per ogni asset**;
- si fa con un **walk-through** di tutti gli incidenti, coinvolgendo persone che rappresentano la party (o che possano giudicare per conto suo).

$$
\text{Risk Level} = f(\text{Likelihood}, \text{Consequence}) \quad\text{tipicamente}\quad \text{Risk} = L \times C
$$

### Step 4 — Risk Evaluation
> Confrontare i risultati dell'analisi con i **risk evaluation criteria** per decidere **quali rischi trattare**.

Passaggi:
1. **Consolidamento** dei risultati: concentrarsi sulle stime **incerte**, dove l'incertezza fa dubitare del livello reale.
2. **Valutazione** del livello di rischio.
3. **Risk aggregation:** verificare se un insieme di rischi va valutato **come un unico rischio**.
   - evitare di accettare rischi che **singolarmente** sono non critici ma **inaccettabili in combinazione**;
   - indagare i casi in cui **più incidenti colpiscono lo stesso asset** o sono causati **dalla stessa minaccia**.
4. **Risk grouping:** raggruppare rischi con **elementi in comune** (utile per scegliere trattamenti comuni).

> 💡 **In parole semplici (aggregazione):** dieci piccole perdite d'acqua, ognuna "accettabile", possono insieme allagare la casa. Valutarle una per una porterebbe ad accettarle tutte.

### Step 5 — Risk Treatment
> Identificare e selezionare i mezzi per **mitigare e ridurre** il rischio.

- In principio si trattano tutti i rischi **inaccettabili**, ma alla fine è questione di **costi/benefici**, indipendentemente dal livello:
  - un rischio **basso** ma **molto economico** da eliminare → si può eliminare anche se accettabile;
  - un rischio **altissimo** con trattamento **insostenibile** → può non esserci altra scelta che **accettarlo**.
- Occorre sia **identificare** sia **analizzare** i trattamenti, considerando che:
  - alcuni trattamenti **creano nuovi rischi**;
  - alcuni gruppi di trattamenti **riducono l'effetto** l'uno dell'altro.

**⭐ Le 4 opzioni di trattamento** (domanda classicissima):

| Opzione | Cosa significa | Esempio |
|---|---|---|
| **Risk Reduction** | Ridurre likelihood e/o consequence | Installare patch, firewall, MFA |
| **Risk Retention** | **Accettare** il rischio con decisione **informata** | Rischio residuo basso e costoso da eliminare |
| **Risk Avoidance** | **Evitare l'attività** che genera il rischio (a volte unica opzione per rischi inaccettabili) | Dismettere un servizio esposto non essenziale |
| **Risk Sharing** | **Trasferire** il rischio (o parte) a un'altra parte | **Assicurazione**, **subappalto**/outsourcing |

## 6. Monitoring & Review

- **Monitoring:** controllo, supervisione e osservazione **continua** dello stato attuale per individuare **deviazioni** dallo stato atteso/richiesto.
- **Review:** determinare **idoneità, adeguatezza ed efficacia** di processo, framework, rischi e trattamenti.

Si applica a 4 oggetti: il **framework**, il **processo**, i **rischi identificati**, le **misure di trattamento**.

**Scopi principali:**
- garantire che i controlli siano **efficaci ed efficienti**;
- ottenere informazioni per **migliorare l'assessment**;
- imparare da incidenti, cambiamenti, trend, successi e fallimenti;
- **rilevare cambiamenti**;
- identificare **rischi emergenti**.

**Monitoraggio dei rischi** — i rischi non sono statici; si osservano i tre elementi:

| Asset | Threat | Vulnerability |
|---|---|---|
| Cambiamenti nel **valore o priorità** nel tempo; cambiamenti di contesto interno/esterno | Cambiamenti interni/esterni; a volte le nuove minacce si vedono direttamente, a volte serve un nuovo assessment | Vulnerabilità che potrebbero essere esposte a **nuove minacce**; parametri (es. **exploitability**, **diffusione**) |

**Monitoraggio del processo di RM** — perché? Per garantire che framework, processo, attività, ruoli e responsabilità restino **rilevanti, appropriati e adeguati**. Cosa monitorare: contesto **legale e ambientale**, **concorrenza**, **asset e loro valore**, **criteri di valutazione**, **risorse** necessarie.

---

## PARTE B — Cyber-Risk Management (Lecture 6)

## 7. Definizioni del mondo "cyber"

| Termine | Definizione |
|---|---|
| **Cyberspace** | Insieme di reti computerizzate interconnesse — servizi, sistemi, processori embedded, controller — più le informazioni memorizzate o in transito |
| **Cyber-system** | Un sistema che **fa uso** di un cyberspace |
| **Cyber-physical system** | Cyber-system che **controlla e risponde a entità fisiche** tramite attuatori e sensori |
| **Cybersecurity** | Protezione dei cyber-system contro le **cyber-threat** |
| **Cyber-threat** | Minaccia che **sfrutta un cyberspace** |
| **Cyber-risk** | Rischio **causato da una cyber-threat** |

Le cyber-threat (e quindi i cyber-risk) sono di due tipi:

| **Malicious** (intenzionali) | **Non-malicious** (accidentali) |
|---|---|
| Causate da **intenzione** | Nessun intento |
| Es. **DoS**, **injection attack** | Es. crash per **errori di programmazione**, perdita di connessione per **usura dei cavi** |

> 📌 **Esempio d'aula:** un accesso non autorizzato a dati sensibili può derivare da un **hacker** (malicious cyber-risk) oppure dalla **pubblicazione accidentale** dei dati su un sito aperto (non-malicious cyber-risk). Stesso incidente, natura diversa → trattamento diverso.

### ⭐ Information Security vs Cybersecurity (domanda tipica)
| **Information Security** | **Cybersecurity** |
|---|---|
| Preservazione delle proprietà **CIA dell'informazione** | Protezione da minacce che **usano un cyberspace** |
| Include informazioni le cui minacce **non** vengono dal cyberspazio (es. documento cartaceo rubato) | Include asset **diversi dall'informazione** (es. **infrastrutture** fisiche) minacciati via cyberspazio |

Sono due insiemi **parzialmente sovrapposti**: nessuno contiene interamente l'altro.

## 8. Cosa cambia nel processo per i cyber-risk

**Communication & Consultation** — due sfide in più:
1. i cyber-system possono avere **stakeholder ovunque**;
2. possono esserci **avversari ovunque**.

Aiuto: **repository aggiornati** su minacce, vulnerabilità, incidenti, profili di avversari, strategie di mitigazione.

**Perché il cyber-risk assessment è diverso?**
1. l'estensione del cyberspazio rende l'**origine delle minacce diffusa, potenzialmente globale**;
2. il **numero** di threat source e minacce (malicious e non) è **enorme**.
→ Servono **procedure e tecniche** che diano guida e direzione.

Il processo resta in **5 step**, ma lo **Step 2 (Risk Identification)** si sdoppia in:
- **identificazione dei malicious cyber-risk**;
- **identificazione dei non-malicious cyber-risk**.

### Context Establishment per il cyber
- è fondamentale documentare l'**interfaccia verso il cyberspazio**;
- asset tipici: **informazione** e **infrastrutture informative** (software, servizi, reti);
- > **Attack surface:** tutti i punti in cui un attaccante (o altra threat source) può **entrare** nel cyber-system, e da cui informazioni/dati possono **uscire**.

## 9. ⭐ Identificazione dei rischi MALICIOUS

Tre attori: **Attacker**, **Defender** (target + asset), **Risk Assessor**.
Ciò che ci si può aspettare dall'avversario dipende da: **(i) motivazioni, (ii) capacità, (iii) aiutanti, (iv) risorse**.

**Ordine delle attività** (si parte dall'**attaccante**):
```
Assets & Target Description
        ▼
1. Malicious threat source identification
2. Malicious threat identification
3. Malicious vulnerability identification
4. Malicious incident identification
        ▼
     Risk Model
```

| Attività | Cosa fare |
|---|---|
| **1. Threat source** | Capire **chi** vuole attaccare, **cosa lo motiva**, **capacità e intenzioni**, **come** può lanciare attacchi. ⚠️ Le minacce **non sono solo esterne**: possono essere **interne** (insider) |
| **2. Threat** | Concentrarsi sull'**interfaccia verso il cyberspazio** e sull'**attack surface**; usare la descrizione del target per capire *dove e come* si può attaccare; usare cataloghi **MITRE, OWASP, NIST** |
| **3. Vulnerability** | Focus sull'attack surface; valutare **forza e adeguatezza** dei controlli esistenti; fare **security testing** (penetration test, vulnerability scanning) per verificare quanto facilmente si può attaccare, la severità di vulnerabilità note, cercarne di nuove e i possibili incidenti |
| **4. Incident** | Capire **come** le minacce danneggiano gli asset date le vulnerabilità; aiutano i **log** di incidenti passati e i risultati dei **pen test** |

## 10. ⭐ Identificazione dei rischi NON-MALICIOUS

Non c'è intento né motivo → **non conviene partire dalle threat source**. Si parte dagli **asset da difendere** (ordine **inverso**!).

**Procedura:**
1. Rispondere a: *"In quale modo l'asset può essere **direttamente danneggiato**?"* → ogni possibilità = un **incidente**;
2. Identificare **vulnerabilità e minacce** che possono causare quegli incidenti (solo le parti del target rilevanti);
3. Identificare le **threat source non-malicious** che causano le minacce.

```
Assets & Target Description
        ▼
1. Incident identification
2. Vulnerability identification
3. Threat identification
4. Threat source identification
        ▼
     Risk Model
```

| Attività | Cosa fare |
|---|---|
| **Incident** | Studiare come gli asset sono rappresentati e collegati al target. Incidenti e atti non intenzionali sono spesso **ricorrenti e noti** → usare **log, dati di monitoraggio, storico** |
| **Vulnerability** | Analizzare parti tecniche **e** cultura, routine, awareness del personale. Fonti: **ISO 27005, Annex D** (lista di vulnerabilità tipiche con minacce associate, es. *"No logout when leaving the workstation" → Abuse of rights*; *"Lack of documentation" → Error in use*) |
| **Threat** | *Quali eventi non intenzionali portano agli incidenti, sfruttando quali vulnerabilità, e come?* Considerare anche minacce **esterne** via interfaccia cyber. Fonti: **ISO 27005 Annex C** (minacce tipiche classificate **D** = deliberate, **A** = accidental, **E** = environmental) e **NIST risk assessment guide** |
| **Threat source** | *Chi sono gli utenti e come possono causare eventi accidentali?* Considerare anche fonti **non umane**: guasti hardware, usura, eventi naturali. Aiutano log, storico, ISO 27005, NIST |

> 💡 **In parole semplici — perché l'ordine è invertito?**
> Con un **ladro** (malicious) ha senso chiedersi *"chi è, cosa vuole, come entra?"*: il suo obiettivo guida tutto.
> Con un **tubo che perde** (non-malicious) non c'è nessun "chi": ha più senso guardare la cosa preziosa (il server) e chiedersi *"come può rompersi?"*, poi risalire alle cause (umidità, cavo usurato, utente distratto).

## 11. Analisi, Valutazione e Trattamento dei cyber-risk

**Analisi — due differenze rispetto al caso generale:**
1. per le minacce **malicious** (con intento umano) è **difficile stimare la likelihood**;
2. i cyber-system offrono molte opzioni di **logging, monitoraggio e testing** che facilitano l'analisi.

→ Usare tecniche di **threat modelling** per descrivere: prerequisiti dell'attacco, **skill/conoscenze** dell'attaccante, **risorse**, **motivazione**, **opportunità**. Per le vulnerabilità: **ease of discovery**, **ease of exploit**. Combinando si derivano le likelihood.

**Valutazione — 4 step come nel caso generale**, con la distinzione malicious/non-malicious:
| Step | Specificità cyber |
|---|---|
| Consolidamento | Focus sulle stime incerte; **distinguere malicious e non-malicious** |
| Valutazione livello | Si possono valutare **separatamente** malicious e non-malicious |
| Aggregazione | Come nel caso generale |
| Grouping | Raggruppare per malicious/non-malicious per scegliere i **trattamenti più adatti** |

**Trattamento — due peculiarità:**
1. la natura **molto tecnica** dei cyber-system rende tecniche anche le opzioni di trattamento — ma vanno considerati gli aspetti **socio-tecnici** e il **fattore umano**;
2. la distinzione **malicious/non-malicious** influenza il trattamento più adeguato (es. contro un attaccante: controlli d'accesso, IDS; contro un guasto: ridondanza, backup).

## 12. Repository e cataloghi pubblici

| Repository | Gestito da | Cosa contiene | Prospettiva |
|---|---|---|---|
| **CAPEC** (*Common Attack Pattern Enumeration and Classification*) | MITRE | Catalogo di **attack pattern** con schema e tassonomia; nato per aiutare a costruire software sicuro | **Attaccante** (come si sfrutta una debolezza) + come mitigare |
| **CWE** (*Common Weakness Enumeration*) | MITRE (community) | Lista di **debolezze** software comuni; linguaggio comune e "metro" per i tool | **Tipo di difetto** (classe) |
| **CVE** (*Common Vulnerabilities and Exposures*) | MITRE | Lista di **vulnerabilità divulgate** in prodotti specifici | **Istanza concreta** |
| **NVD** (*National Vulnerability Database*) | NIST | Le CVE **con punteggio CVSS** | Severità |

Le vulnerabilità possono colpire livelli diversi: **hardware, software, rete, personale, organizzazione**.

> 💡 **In parole semplici:** **CWE** = il *tipo* di errore ("non validare l'input"); **CVE** = *quel* errore in *quel* prodotto ("SQL injection nella versione 2.3 di X"); **CAPEC** = la *ricetta* dell'attaccante per sfruttarlo; **CVSS** = il *voto* di gravità.

## 13. ⭐ CVSS — Common Vulnerability Scoring System

Cattura le **caratteristiche tecniche principali** delle vulnerabilità di software, hardware e firmware e produce un **punteggio numerico** di severità **relativa** (0.0–10.0). Vantaggi: metodologia **standard, vendor- e platform-agnostic**, **aperta e trasparente**.

**Tre gruppi di metriche:**

| Gruppo | Cosa rappresenta | Cambia nel tempo? | Cambia per ambiente? |
|---|---|---|---|
| **Base** | Caratteristiche **intrinseche**; assume il **ragionevole caso peggiore** | No | No |
| **Temporal** | Fattori che cambiano nel tempo: es. disponibilità di **exploit code** (↑), **patch ufficiale** (↓) | **Sì** | No |
| **Environmental** | Adatta Base + Temporal a uno **specifico ambiente**: presenza di **mitigazioni**, importanza del sistema | — | **Sì** |

- La **Base** è divisa in **Exploitability metrics** (facilità/mezzi tecnici per sfruttare la vulnerabilità → riguardano il *vulnerable component*) e **Impact metrics** (conseguenza diretta → riguardano l'*impacted component*).
- Il **Base score** è calcolato da due sotto-equazioni: **Exploitability sub-score** e **Impact sub-score**.
- Novità chiave di **CVSS v3.0**: la metrica **Scope**, che permette di misurare l'impatto su un componente **diverso** da quello vulnerabile.
- Di solito si pubblica solo il **Base score** (prodotto dal vendor o da terzi); chi usa CVSS dovrebbe **integrarlo** con Temporal ed Environmental.
- Fattori **fuori dallo scope** di CVSS (da considerare nel vulnerability management): numero di clienti, perdite economiche, vite/proprietà minacciate, sentimento pubblico.

> 🔎 **Integrazione (non dettagliata nelle slide, utile per gli esercizi):** metriche Base di CVSS 3.1
> - Exploitability: **AV** Attack Vector (N/A/L/P), **AC** Attack Complexity (L/H), **PR** Privileges Required (N/L/H), **UI** User Interaction (N/R)
> - **S** Scope (U/C)
> - Impact: **C**, **I**, **A** (H/L/N)
> - Fasce di severità: None 0.0 · Low 0.1–3.9 · Medium 4.0–6.9 · High 7.0–8.9 · Critical 9.0–10.0
> - Esempio di vettore: `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H` = 9.8 Critical

## 14. CWSS — Common Weakness Scoring System

Meccanismo per **prioritizzare le debolezze** software (CWE) in modo coerente, flessibile e aperto; sforzo **community-based** (governo, accademia, industria). È **distinto ma non in competizione** con CVSS: ruoli diversi, si possono usare insieme.

Offre: misure **quantitative** delle debolezze non corrette · framework comune di **prioritizzazione** · prioritizzazione **personalizzata**.

**Tre gruppi di metriche:**
| Gruppo | Cosa cattura | Range sub-score |
|---|---|---|
| **Base Finding** | Rischio intrinseco della debolezza, **confidenza** nell'accuratezza del finding, **forza dei controlli** | 0 – 100 |
| **Attack Surface** | Le **barriere** che l'attaccante deve superare | 0 – 1 |
| **Environmental** | Caratteristiche specifiche di un ambiente/contesto operativo | 0 – 1 |

$$
\text{CWSS} = \text{BaseFinding} \times \text{AttackSurface} \times \text{Environmental} \in [0, 100]
$$

**CVSS vs CWSS:** CVSS valuta **vulnerabilità note** (CVE) in prodotti rilasciati; CWSS valuta **debolezze** (CWE) trovate in un'applicazione, tipicamente **durante lo sviluppo/analisi del codice**, per decidere cosa correggere prima.

---

## 📐 Formule / Schemi chiave

$$
\text{Risk} = \text{Likelihood} \times \text{Consequence}
\qquad
\text{CWSS} = BF \times AS \times Env
$$

| Concetto | Da ricordare |
|---|---|
| Risk (def.) | Likelihood di un incidente + sua consequence per un asset |
| Triade del rischio | **Asset + Vulnerability + Threat** (manca uno → nessun rischio) |
| Catena | Threat source → Threat → *exploit* Vulnerability → *lead* Incident → Asset |
| ISO 31000 | Principi + Framework + Processo; generico; **non certificabile**; 2018 |
| Processo RM | Communication & Consultation · **Risk Assessment** · Monitoring & Review |
| Risk Assessment | **Context → Identification → Analysis → Evaluation → Treatment** |
| Context | Target ⊃ Scope ⊃ Focus + Assumptions; scale + criteri di valutazione |
| Evaluation | Consolidamento · Livello · **Aggregazione** · Grouping |
| Treatment | **Reduction · Retention · Avoidance · Sharing** |
| Cyber malicious | Parti dall'**attaccante**: source → threat → vuln → incident |
| Cyber non-malicious | Parti dall'**asset**: incident → vuln → threat → source |
| Attack surface | Punti dove si **entra** e da dove i dati **escono** |
| CVSS | Base (intrinseca) · Temporal (tempo) · Environmental (contesto); 0–10 |
| CAPEC/CWE/CVE/NVD | Attack pattern / Tipo di debolezza / Vulnerabilità specifica / CVE+CVSS (NIST) |

---

## ❓ Domande di autoverifica

1. Definisci *risk*, *incident*, *asset*, *party*, *likelihood* e *consequence*. Perché si dice che asset, vulnerability e threat sono i tre elementi "senza i quali non c'è rischio"?
2. Descrivi i 5 step del Risk Assessment secondo ISO 31000. Cosa deve contenere la *context description*, e qual è la differenza tra *target*, *scope* e *focus*?
3. Cos'è la **risk aggregation** e perché è necessaria? Fai un esempio in cui rischi singolarmente accettabili diventano inaccettabili insieme.
4. Elenca e spiega le 4 opzioni di risk treatment con un esempio ciascuna. Perché un rischio alto può finire per essere *accettato* e uno basso *eliminato*?
5. Confronta l'identificazione dei cyber-risk **malicious** e **non-malicious**: da dove si parte in ciascun caso e perché? Quali fonti (ISO 27005 Annex C/D, CAPEC, CVE…) usi? Infine spiega i tre gruppi di metriche CVSS e in cosa CWSS differisce da CVSS.
