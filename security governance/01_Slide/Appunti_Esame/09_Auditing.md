# Capitolo 09 — Auditing: processo, principi, risk-based auditing, COSO, ISAE 3402 e SOC

> **Fonti:** `15_2-audit.pdf` (98 pag.) · Homework `03_2-audit-HW.pdf` + `04_PHP2Shell_Fact_Sheets.pdf`
> **Docente:** Alessandro Palma
> Collegamento: nel capitolo 01 la parte *Control* del modello ISG si basava su **compliance check e audit** (ISO 27002, clausola 18). Nel capitolo 08 l'esercizio WannaCry chiedeva *"cosa convincerebbe un auditor?"*. Qui l'audit diventa protagonista.

---

## 🎯 Panoramica dell'argomento

Avere controlli **sulla carta** non basta: bisogna **dimostrare** che funzionano. L'**audit** è la valutazione **indipendente e basata su evidenze** che trasforma la compliance tecnica in **assurance** credibile per board, regolatori, clienti. Il capitolo copre: definizioni e ruoli (**modello delle tre linee**), il **processo di audit** in 7 fasi (ISO 19011), i **principi** (indipendenza, evidenze, scetticismo…), l'**audit risk-based** (AR = IR × CR × DR, materialità, asserzioni), il **modello COSO** e la classificazione dei controlli, e gli **audit report** per i fornitori (**ISAE 3402, SOC 1/2/3**). Tutto è illustrato con un caso costruito ad hoc: **PHP2Shell**, una vulnerabilità critica di PHP, con il caso **MediStore/HealthCloud** e un caso su un **Student Information System**.

---

## 1. Il caso d'apertura: PHP2Shell (scenario didattico)

- **20 ottobre 2026:** ricercatori scoprono, con l'aiuto di un modello AI, due vulnerabilità critiche di PHP: **CVE-2026-109618** e **CVE-2026-109619** ("PHP2Shell").
- Permettono **remote code execution non autenticata** con i privilegi del web server; l'exploit scatta **prima che giri qualsiasi codice applicativo** → WordPress, Drupal, Magento o codice custom sono **tutti esposti**. CVSS **9.2**.
- **21 ottobre:** fix rilasciati: PHP **8.5.12, 8.4.27, 8.3.36, 8.2.35**; **non installati automaticamente**; i branch più vecchi (es. **8.1**) **non ricevono fix** → serve **upgrade o isolamento**.
- Un honeypot ha registrato RCE confermate su PHP 8.4.26; un altro vendor non ha visto sfruttamenti reali.
- La tua organizzazione ha decine di applicazioni PHP, alcune **ospitate da vendor**.

> ❓ *Cosa testerebbe un auditor per sapere se potete rispondere **entro poche ore** a "siamo esposti, e abbiamo risolto?"* — *Cosa potrebbe dirti il **report SOC** di un vendor?*

---

## 2. ⭐ Definizioni

| Termine | Definizione |
|---|---|
| **Audit** | Valutazione **indipendente e oggettiva** del fatto che controlli, processi o attività soddisfino **criteri definiti** |
| **Compliance** | Il **grado** in cui un'organizzazione segue regole, standard o policy interne applicabili |
| **Assurance** | **Fiducia indipendente** che informazioni, controlli o processi siano affidabili ed efficaci |
| **Auditing** | Valutazione **sistematica e indipendente** di processi, sistemi e controlli per garantire che gli obiettivi siano raggiunti in modo efficace e sicuro |

**Motivazione:**
- la **fiducia digitale** dipende dall'integrità **dimostrabile** di sistemi e dati;
- l'audit **trasforma la compliance tecnica in assurance credibile** → trasparenza, accountability, fiducia degli stakeholder;
- è un processo **basato su evidenze e focalizzato sul rischio** che valuta **design ed efficacia** dei controlli;
- ⭐ **audit ≠ ispezione:** l'ispezione è **basata su regole e punitiva**; l'audit mira a **capire** se governance, risk management e controlli supportano adeguatamente gli obiettivi strategici.

**Storia in breve:** nasce per verificare registri e ridurre errori/frodi; l'internal audit moderno emerge all'inizio del '900; **1941**: nasce l'**Institute of Internal Auditors (IIA)** (associazione professionale globale e organismo che definisce gli standard dell'internal audit) → l'internal audit diventa una **professione** riconosciuta.

## 3. ⭐ Ruoli e responsabilità: il modello delle tre linee

> **Idea chiave:** il **management possiede i controlli**; l'**audit fornisce assurance indipendente** sul fatto che funzionino.

| Linea | Chi | Ruolo |
|---|---|---|
| **Prima linea** | **Management e team operativi** | **Possiedono e gestiscono i rischi**; progettano ed eseguono i controlli; rispondono ai finding, definiscono e completano le azioni correttive. Sono i **primi responsabili** quando emergono debolezze |
| **Seconda linea** | Funzioni di **risk, compliance, legal** e simili | **Supportano, monitorano e sfidano** (challenge) la prima linea |
| **Terza linea** | **Internal audit** (ed **external audit**) | Danno **assurance indipendente e oggettiva** all'organo di governo e al senior management |

**Altri attori:**
- **Board e Audit Committee** — il board fissa la direzione, **approva il mandato di audit** e supervisiona il sistema di assurance; l'**audit committee** riceve i report di internal audit, monitora i finding e segue la remediation. Ruolo di **supervisione, non di esecuzione**: devono sfidare il management e usare l'audit per decidere. *(Nelle slide il board compare sotto la "seconda linea"; nel modello IIA classico è l'**organo di governo** a cui le tre linee riferiscono.)*
- **Internal auditors** — indipendenti, oggettivi, risk-based; valutano governance, risk management, controlli e compliance e riferiscono a board e management. Possono **consigliare** miglioramenti ma ⚠️ **non devono diventare responsabili dei controlli che sottopongono ad audit**.
- **External auditors** — opinione indipendente, di solito su **financial reporting** e assurance obbligatoria per legge; possono coordinarsi con l'internal audit ma **non lo sostituiscono**.

### 3.1 ⭐ Internal vs External audit
| | **External** | **Internal** |
|---|---|---|
| Chi | Auditor o società **esterne** indipendenti | Funzione indipendente **interna**, che riferisce al board/audit committee |
| Standard | **ISA** (International Standards on Auditing), **ISAE 3402**, **SSAE 18** | **COSO** Internal Control, **COBIT**, **NIST CSF** |
| Per chi | Investitori, regolatori, stakeholder esterni | Management e governance interna |
| Frequenza | **Periodico**, con obblighi formali di reporting | **Continuo**, orientato al miglioramento |
| Focus | Accountability esterna, compliance normativa, **fiducia pubblica** | Creazione di valore interno, maturità dei controlli, miglioramento dei processi |

**Certificazioni professionali:** **CISA**, **ISO 27001 Lead Auditor**, framework ISACA → validano conoscenze tecniche, capacità di pianificare audit, raccogliere e valutare evidenze, riportare e seguire la remediation, etica professionale (indipendenza, obiettività, due care, riservatezza, accountability); richiedono **formazione continua**.

## 4. Tipi di audit

**Per oggetto:** **Financial** (bilanci) · **Operational** (efficienza ed efficacia dei processi) · **Compliance** (leggi, regolamenti, standard) · **Performance** (raggiungimento obiettivi) · **IT Audit** (infrastruttura tecnologica e ambiente di controllo). → *Metodologia comune, focus diverso.*

**Per approccio:**
| Approccio | Domanda principale | Focus tipico |
|---|---|---|
| **Compliance-based** | Rispettiamo standard e regolamenti? | ISO 27001, NIST, GDPR, NIS2, DORA |
| **Controls-based** | I controlli sono progettati e implementati bene? | Access control, logging, IR, cifratura |
| **Risk-based** | I rischi **più significativi** sono affrontati adeguatamente? | Esposizione, likelihood, impatto, priorità |
| **Process-based** | I processi sono definiti ed eseguiti in modo coerente? | Change mgmt, vulnerability mgmt, incident handling |
| **Performance-based** | Le misure raggiungono i risultati attesi? | KPI, efficacia, tasso di incidenti, tempi di remediation |
| **Continuous** | Si possono rilevare deviazioni in (quasi) tempo reale? | Check automatici, telemetria, configuration drift, alert |
| **Technical** | I sistemi soddisfano i requisiti tecnici? | Review di configurazioni, vulnerability scan, pen test |
| **Forensic** | Cosa è successo, come, chi è responsabile? | Ricostruzione incidenti, evidenze digitali, attribuzione |

---

## 5. ⭐ Il processo di audit (ISO 19011)

> **ISO 19011:** un audit è un processo **sistematico, indipendente e documentato** per **ottenere evidenze** e **valutarle oggettivamente** rispetto a **criteri stabiliti**. Anche l'audit segue il **ciclo di Deming (PDCA)**.

| Fase | Cosa si fa | 🐘 Esempio PHP2Shell |
|---|---|---|
| **1. Planning** | Definire **obiettivi, scope e criteri** prima del fieldwork; risorse, tempi, evidenze necessarie | **Obiettivo:** verificare che le vulnerabilità critiche PHP siano identificate, prioritizzate e corrette entro la scadenza della policy. **Scope:** tutte le app PHP esposte su Internet, la piattaforma di patch management, i sistemi PHP ospitati da vendor; periodo dal 20/10/2026 alla data dell'audit. **Criteri:** policy interna (fix critici **entro 7 giorni**), procedura di asset inventory, **SLA** dei contratti con i vendor |
| **2. Understanding the system** | Raccogliere il contesto, identificare attività, responsabilità e **controlli esistenti**. Evita di testare controlli senza capire come funziona il sistema | Come arrivano gli alert (advisory dei vendor, avvisi CERT), chi fa il triage, chi deploya. Flusso: security team riceve l'advisory → IT controlla l'inventario → i system owner approvano il change → operations deploya. **I branch 8.1 e precedenti non hanno fix → serve upgrade, non patch.** Control point: inventario, triage, approvazione dei change d'emergenza, regole FW, rilevamento web shell |
| **3. Risk assessment** | Valutare **inherent risk** e **control risk** per concentrare l'audit dove conta | Rischio 1: un server non patchato compromesso con **una sola richiesta** non autenticata (CVSS 9.2, colpisce l'interprete). Rischio 2: sistemi **sconosciuti o ospitati da vendor** fuori inventario e mai patchati. Rischio 3: branch **non supportati** senza fix. → **Area critica**, inherent risk alto |
| **4. Designing tests** | Tradurre gli obiettivi in **procedure e campionamento**: come testare ogni controllo, quali evidenze, come scegliere il campione | Testare 3 cose: (1) l'**inventario è completo**? (2) le patch sono state applicate **entro la scadenza**? (3) il **rilevamento** avrebbe intercettato lo sfruttamento? Campione: **20 host su 120 scelti per rischio** (internet-facing, mod_php, branch non supportato, gestiti da vendor) **+ 5 casuali**; 3 ticket di change d'emergenza; log di triage. Procedure: **ri-eseguire** il controllo della versione PHP sugli host campionati; rivedere le regole FW e di rilevamento web shell |
| **5. Collecting evidence** | Fieldwork: raccogliere evidenze **sufficienti, appropriate e pertinenti** (documenti, log, interviste, osservazioni, test) e documentare tutto | Export del patch management con le versioni, ticket di change, log di triage, **dichiarazioni scritte di esposizione dei vendor**; version check eseguito o osservato; alert di file integrity per nuove web shell. Es.: un host ha ancora **8.4.26**; un altro **non compare in nessun inventario** |
| **6. Evaluating results** | **Confrontare evidenze e criteri**; identificare i gap tra ciò che dovrebbe accadere e ciò che accade | La maggior parte degli host è patchata entro 7 giorni, ma **3 su 25 no**, incluso **un server internet-facing**; 2 sistemi dei vendor **senza dichiarazione di esposizione**; un'app su **PHP 8.1** senza fix. → *Il processo esiste ma **non opera in modo coerente**, soprattutto per gli asset fuori dall'inventario centrale* |
| **7. Reporting** | Report chiaro su cosa si è esaminato, cosa si è trovato, perché conta, cosa migliorare; trasforma l'audit in **azione** | Struttura **Criterion → Condition → Cause → Effect → Recommendation**. Raccomandazione: completare l'inventario PHP, **aggiornare o isolare** i branch non supportati, ottenere **attestazioni dai vendor**, aggiungere **scansione automatica delle versioni**; assegnare **owner e scadenze** (es. 30 giorni per il sistema non supportato) |

### 5.1 ⭐ La struttura di un finding (da usare SEMPRE all'esame)
| Elemento | Domanda | Esempio |
|---|---|---|
| **Criterion** | Cosa **dovrebbe** succedere? (la regola) | Le vulnerabilità critiche PHP vanno corrette entro 7 giorni dal rilascio del fix |
| **Condition** | Cosa succede **davvero**? (il fatto osservato) | 3 host su 25 non patchati, uno internet-facing |
| **Cause** | **Perché** c'è il gap? | Asset fuori dall'inventario centrale; nessuna riconciliazione |
| **Effect** | Che **conseguenza/rischio** comporta? | Esposizione a RCE non autenticata su dati dei clienti |
| **Recommendation** | Cosa **fare** (con owner e scadenza) | Completare l'inventario, scansione automatica delle versioni, upgrade o isolamento dell'8.1 entro 30 giorni |

### 5.2 Metodi di audit (ISO 19011)
| Coinvolgimento | **On-site** | **Remote** |
|---|---|---|
| **Con interazione umana** | Interviste; checklist e questionari con l'auditee; review documentale con l'auditee; campionamento | Le stesse attività tramite mezzi di comunicazione interattivi (interviste, osservazione guidata da remoto, checklist, review documentale) |
| **Senza interazione umana** | Review documentale (record, analisi dati); osservazione del lavoro; visita in loco; checklist; campionamento (es. prodotti) | Review documentale; osservazione tramite sistemi di sorveglianza (nel rispetto dei requisiti legali); **analisi dei dati** |

*On-site* = presso la sede dell'auditee; *remote* = altrove. ISO 19011 elenca anche i metodi per **valutare gli auditor** stessi (review dei record, feedback, interviste, osservazione, test, post-audit review).

---

## 6. ⭐ Principi di audit

1. **Integrity and ethical conduct** (→ assurance)
2. **Independence and objectivity**
3. **Due professional care and competence**
4. **Evidence-based approach**
5. **Confidentiality and discretion**
6. **Professional skepticism and judgment**

### 6.1 Assurance
> Valutazione **indipendente e oggettiva** che dà agli stakeholder **fiducia** sull'affidabilità, integrità ed efficacia di processi, controlli o informazioni. È sia un **incarico** sia il suo **risultato**.

Caratteristiche: **indipendente** (non coinvolto nelle operazioni) · **oggettiva** (basata su evidenze, senza bias) · **evidence-driven** · scopo: **aumentare la fiducia** nelle asserzioni del management.

**Risk management vs Assurance** — *il risk management **crea** fiducia, l'assurance la **convalida**:*
| | **Risk Management** | **Assurance (Internal Audit)** |
|---|---|---|
| Obiettivo | Identificare, valutare, mitigare le minacce | Valutare in modo indipendente come rischi e controlli sono gestiti |
| Responsabile | Management e staff operativo | Internal audit e altri assurance provider |
| Natura | **Proattivo e continuo** | **Reattivo e periodico** |
| Focus | Gestire l'esposizione, implementare controlli | Testare, verificare, riportare l'efficacia dei controlli |
| Output | Risk register, piani di mitigazione, risk appetite | Audit report, opinioni di assurance, raccomandazioni |
| Domanda | *"Gestiamo bene i nostri rischi?"* | *"Il nostro risk management è efficace?"* |

**⭐ Livelli di assurance:**
| Livello | Significato |
|---|---|
| **Reasonable assurance** | Fiducia **alta ma non assoluta**, basata su campionamento e test sufficienti |
| **Limited assurance** | Fiducia **moderata**, tipica delle *review* |
| **No assurance** | Osservazioni puramente descrittive o di consulenza |

> ⚠️ **Assurance non significa esito positivo!** È fiducia basata sulle evidenze, **che i risultati siano buoni o cattivi**. Un audit che trova debolezze **dà comunque assurance**: assicura che i controlli **non** rispettano gli standard. Il valore sta nella **trasparenza e affidabilità**, non nel risultato favorevole.

**Etica e qualità:** riservatezza, obiettività, competenza; le mancanze etiche **invalidano** l'incarico; meccanismi di quality assurance (review interne, peer review, valutazioni esterne).

### 6.2 Gli altri principi
| Principio | Significato |
|---|---|
| **Independence & objectivity** | Indipendenti **di fatto e in apparenza**; nessun conflitto d'interessi; giudizi basati sui fatti, non su lealtà o preferenze. **Impedisce di sottoporre ad audit il proprio lavoro** |
| **Professional care** | Atteggiamento **interrogativo**; corroborare con **più fonti**; non basarsi solo sulle dichiarazioni del management; diligenza, metodi giusti, attenzione a errori/omissioni/**frodi**; competenze aggiornate |
| **Confidentiality & discretion** | Proteggere le informazioni sensibili; non divulgarle senza autorizzazione (salvo obblighi legali); la discrezione crea fiducia e facilita la raccolta di evidenze |
| **Professional skepticism & judgment** | Mente interrogativa, soprattutto quando qualcosa sembra **incompleto, incoerente o "troppo comodo"**; il giudizio decide **cosa è materiale** e cosa no |
| **Evidence-based** | Evidenze **sufficienti** (quantità) e **appropriate** (qualità); conclusioni basate su evidenze, non su intuizione o dichiarazioni |

**⭐ Tipi di evidenza:**
| Tipo | Esempi |
|---|---|
| **Documentation & records** | Policy, log, report, file di configurazione |
| **Observation** | Osservare **in tempo reale** l'esecuzione del controllo |
| **Interviews & inquiries** | Colloqui con i process owner per **corroborare** |
| **Analytical procedures** | Confronti di dati, trend analysis, correlazioni |
| **Re-performance** | **Ripetere in modo indipendente** il controllo → evidenza **più forte** |

> *Ogni conclusione di audit si basa su evidenze **credibili, verificabili e tracciabili**.*

**Sfide moderne:** volumi enormi di dati e automazione, cloud e minacce in evoluzione, AI e analytics nei test → risposta: **continuous auditing**, test data-driven, risk intelligence.

### 6.3 Esercizio d'aula: auditing PHP2Shell (con risposte ragionate)
*120 host PHP, policy: fix critici entro 7 giorni.*
1. **Planning — quale scope?** → **(b)** inventario, triage degli advisory, patching, sistemi dei vendor, rilevamento. Solo le regole FW (a) o solo il testo della policy (c) non permettono di verificare l'obiettivo.
2. **Understanding — perché sapere che l'8.1 non ha fix?** Perché per quei sistemi il criterio "patch entro 7 giorni" **non è applicabile**: il controllo atteso è **upgrade o isolamento**. Senza saperlo, l'auditor testerebbe la cosa sbagliata.
3. **Designing tests — come scegli 25 host su 120?** Campionamento **misto**: la maggior parte **per rischio** (internet-facing, mod_php, branch non supportati, gestiti da vendor) più alcuni **casuali** per verificare la rappresentatività.
4. **Evaluating — 3 su 25 non patchati, di cui uno internet-facing: efficace?** → **Parzialmente efficace** (il processo esiste e funziona per la maggior parte), ma il caso internet-facing è **materiale** e va escalato.
5. **Skepticism — le fonti sono in disaccordo sullo sfruttamento reale. Cambia il rating?** Lo scetticismo porta a **non abbassare** il rischio: un honeypot ha visto shell funzionanti, esiste un PoC, l'attacco è non autenticato. L'assenza di prove di sfruttamento **non è prova di assenza**.
6. **Independence — il team che patcha produce anche il report di compliance.** Problema: **auto-valutazione / conflitto d'interessi** (prima linea che si certifica da sola). Il controllo va **ri-eseguito dalla terza linea** (internal audit).

---

## 7. ⭐ Risk-based Auditing

Concentra lo sforzo di audit dove **probabilità e impatto** di un fallimento sono **maggiori** → uso efficiente delle risorse, finding più rilevanti, **assurance proattiva** invece di verifica reattiva.

### 7.1 Il modello dell'Audit Risk
$$
\boxed{AR = IR \times CR \times DR}
$$

| Componente | Definizione | Chi lo controlla |
|---|---|---|
| **Inherent Risk (IR)** | Rischio che un errore/irregolarità si verifichi **in assenza di controlli interni** (vulnerabilità intrinseca del processo) | Nessuno: è una caratteristica del contesto |
| **Control Risk (CR)** | Rischio che i controlli esistenti **non prevengano né rilevino** l'errore (dipende da **design ed efficacia operativa**) | L'organizzazione |
| **Detection Risk (DR)** | Rischio che le **procedure di audit non individuino** l'errore residuo | **L'auditor** |

**Detection Risk:**
- **inversamente** legato al livello di assurance: DR basso → fiducia alta;
- si gestisce con **campioni più ampi**, **test più profondi**, **evidenze corroboranti**;
- dipende da competenza dell'auditor, strumenti di automazione, vincoli di tempo.

> ⚠️ **Regola chiave:** se **IR e CR sono alti**, il **DR deve essere ridotto** applicando procedure di audit **più estese e rigorose**, per mantenere AR a un livello accettabile.

> 💡 **In parole semplici:** l'auditor non può cambiare quanto è rischioso il processo (IR) né quanto funzionano i controlli (CR); può solo decidere **quanto cercare** (DR). Più il terreno è pericoloso, più deve scavare a fondo.

### 7.2 Materialità
> **Materiality:** la **soglia** oltre la quale un errore o una debolezza diventa abbastanza significativa da **influenzare decisioni** o conclusioni di audit.

Dimensioni: **quantitativa** (entità dell'errore) · **qualitativa** (natura/sensibilità) · **contestuale** (risk appetite, aspettative normative).
- Anche **una sola vulnerabilità critica** può essere materiale se minaccia sistemi core o dati sensibili.
- Anche un evento **a bassa probabilità** (es. violazione di accessi privilegiati) può essere materiale se l'impatto è critico.
- Interazione con AR: IR o CR più alti, o capacità di rilevamento limitata → **soglia di materialità più bassa** e test estesi.

| Giudizio | Impatto quantitativo | Fattori qualitativi | Risposta di audit |
|---|---|---|---|
| Likely immaterial | Piccolo | Sistema non di produzione, nessun dato sensibile | Documentare e monitorare la remediation |
| Usually immaterial | Basso | Effetto limitato sul rilevamento | Raccomandare la correzione |
| Material with significant deficiency | Moderato | Indica una **carenza sistemica** | Testare il processo (es. access governance) |
| **Material** | Potenzialmente alto | Sistema core, debolezza sfruttabile, implicazioni normative | **Escalation immediata** e test estesi |
| Potentially material | Difficile da quantificare | Può impedire rilevamento e notifica tempestivi | Rivedere la prontezza dell'IR, test di scenario |

**Esempio PHP2Shell — server internet-facing ancora su 8.4.26:**
- *Quantitativo:* il server contiene i dati di ~**50.000 clienti**.
- *Qualitativo:* RCE **non autenticata** su server raggiungibile da chiunque; tentativi visti già prima della divulgazione.
- *Likelihood:* moderata-alta. *Impatto:* critico.
- **Giudizio: MATERIAL** — anche senza prova di compromissione, basta **una richiesta anonima** per prendere il controllo di un server con dati dei clienti → abbastanza grave da cambiare le decisioni di management e regolatori.
- **Risposta:** escalation; verifica con log e file integrity; **estendere i test** su patching, inventario e rilevamento.
- *(Contro-esempio: lo stesso PHP non patchato su un **server di test isolato senza dati** sarebbe probabilmente immateriale.)*

### 7.3 Asserzioni del management
Le **asserzioni** sono **affermazioni del management** su dati, processi o sistemi; l'auditor progetta test per verificarle una per una:
| Asserzione | Significato | Esempio di test |
|---|---|---|
| **Existence** | L'elemento o controllo **esiste davvero** | Lo scanner gira davvero? |
| **Completeness** | **Tutti** gli elementi rilevanti sono inclusi | L'inventario contiene tutti gli host? |
| **Accuracy** | L'informazione è registrata **correttamente** | La versione PHP nell'inventario è quella reale? |
| **Authorization** | Le azioni sono **approvate** | Il change d'emergenza ha l'approvazione? |
| **Presentation** | I dati sono **esposti/formattati** in modo appropriato | Il report rappresenta correttamente lo stato? |

### 7.4 Campionamento
Testare ogni transazione è impraticabile → **campionamento statistico** o **giudizioso (non statistico)**. Bisogna bilanciare efficienza e assurance. Sufficienza e appropriatezza delle evidenze dipendono da **rischio e criticità**: le aree ad **alto rischio** richiedono corroborazione da **più tipi di evidenza** (documenti, log, interviste, re-performance).

---

## 8. ⭐ Il modello COSO

### 8.1 Cos'è
- **COSO** (*Committee of Sponsoring Organizations of the Treadway Commission*): iniziativa privata USA nata nel **1985** per migliorare la qualità del financial reporting e del controllo interno.
- **1992:** *Internal Control – Integrated Framework*; poi esteso all'**Enterprise Risk Management** (2004, 2017).
- Definisce processi, policy e procedure per raggiungere gli obiettivi in modo **efficace, efficiente ed etico**; protegge gli asset, garantisce report affidabili, supporta la compliance; deve essere **continuo**, integrato nelle attività quotidiane.
- È considerato il **fondamento globale** di ogni sistema di audit, risk management e governance; base concettuale di **COBIT**.

> **Visione COSO del controllo interno:** *un processo attuato da board, management e staff per fornire **reasonable assurance** su **operations, reporting e compliance**.*

### 8.2 ⭐ Le 5 componenti del controllo interno
| # | Componente | Contenuto | Esempio |
|---|---|---|---|
| 1 | **Control Environment** | **Fondamento** del modello: valori etici, struttura di governance, filosofia del management, assegnazione di autorità e responsabilità. Stabilisce il **"tone at the top"** | Codice di condotta chiaro, supervisione attiva del board, accountability definita per sicurezza e compliance |
| 2 | **Risk Assessment** | Identificare e analizzare i rischi agli obiettivi; **dinamico** (cambiamenti di business, tecnologia, minacce) | Rischio di accesso non autorizzato a un sistema sensibile, con likelihood e impatto |
| 3 | **Control Activities** | Policy e procedure che garantiscono l'esecuzione delle direttive: approvazioni, autorizzazioni, riconciliazioni, **segregation of duties**, misure preventive e detective | Approvazione del manager prima di concedere accessi privilegiati e revisione periodica |
| 4 | **Information & Communication** | Informazioni rilevanti identificate, raccolte e comunicate in modo **tempestivo e utile**; ognuno capisce le proprie responsabilità | Report di incidenti, dashboard di rischio, aggiornamenti di policy |
| 5 | **Monitoring Activities** | Verificare che i controlli **continuino a funzionare nel tempo** (monitoraggio continuo, valutazioni separate o entrambi) | Audit interni periodici, self-assessment, follow-up della remediation |

- Le 5 componenti sono un **sistema integrato**: una debolezza in una può **compromettere le altre**. *Es.: se il risk assessment non identifica il ransomware come minaccia, il management non implementerà backup, controllo accessi e procedure di recovery adeguati.*
- **Prospettiva dell'auditor:** valutare che ogni componente sia **presente, funzionante e operante insieme** alle altre.

### 8.3 Obiettivi COSO e triade CIA
| Obiettivo COSO | Focus | Proprietà CIA a supporto | Controlli d'esempio |
|---|---|---|---|
| **Operations** | Efficienza, efficacia, **continuità** dei processi | **Availability** | Backup, failover, monitoraggio dell'uptime |
| **Reporting** | **Affidabilità e integrità** dei dati finanziari e non | **Integrity** | Validazione dell'input, audit trail, checksum |
| **Compliance** | Rispetto di leggi, regolamenti, policy | **Confidentiality** | Controllo accessi, cifratura, segregation of duties |

> *COSO definisce **cosa** l'organizzazione deve raggiungere; la triade CIA definisce **come** i controlli IT lo rendono possibile.*

### 8.4 ⭐ Classificazione dei controlli
**Per scopo:**
| Tipo | Quando agisce | Esempi |
|---|---|---|
| **Preventive** | **Prima** dell'evento, ne riduce la probabilità | Least privilege, **MFA**, firewall, segmentazione, validazione dell'input |
| **Detective** | **Durante o dopo** l'evento, lo identifica | Monitoraggio dei log, **alert SIEM**, IDS, vulnerability scan, access review periodiche |
| **Corrective** | **Dopo**: contiene l'impatto, elimina la causa, ripristina | **Deploy delle patch**, revoca di account, quarantena del malware, procedure di IR, ripristino da backup |

**Per esecuzione:**
| Tipo | Chi lo esegue | Esempi |
|---|---|---|
| **Manual** | Persone | Approvazione manageriale, revisione manuale dei log, self-assessment |
| **Automated** | Sistemi, in modo coerente | Blocco automatico dell'account, enforcement delle regole FW, alert in tempo reale, patch automatiche |
| **Hybrid** | Automazione + giudizio umano | Il SIEM rileva l'anomalia, l'analista valida e indaga |

| Controllo | Scopo | Esecuzione |
|---|---|---|
| RBAC | Preventive | Automated |
| Approvazione del manager per l'accesso admin | Preventive | Manual |
| Alert SIEM su attività admin insolita | Detective | Automated |
| Indagine dell'analista sull'alert | Detective | Manual |
| Disabilitare l'account e ruotare le credenziali | Corrective | Hybrid |

### 8.5 Esercizio: COSO e PHP2Shell (con risposte)
**1. Quale componente COSO ha fallito se…**
| Situazione | Componente |
|---|---|
| Nessuno sapeva quali sistemi usassero PHP | **Risk Assessment** (gli asset a rischio non erano identificati) |
| Il patching d'emergenza non richiedeva approvazione né registrazione dei test | **Control Activities** |
| L'advisory è arrivato all'IT ma non ai business owner | **Information & Communication** |
| La compliance delle patch non è mai stata verificata dopo aver scritto la policy | **Monitoring Activities** |

**2. Classificazione dei controlli:**
| Controllo | Scopo | Esecuzione |
|---|---|---|
| Aggiornamenti PHP automatici | Corrective (rimuove la vulnerabilità; ha anche effetto preventivo) | Automated |
| Regola FW che blocca il pattern dell'exploit | Preventive | Automated |
| Alert su un nuovo file web shell | Detective | Automated |
| Isolare e ricostruire un server compromesso | Corrective | Manual/Hybrid |

**3. Obiettivo e proprietà più minacciati:** una RCE dà controllo completo del server → minaccia soprattutto **Confidentiality** (dati dei clienti → obiettivo **Compliance**, es. GDPR) e **Integrity**; ma anche Availability (Operations).

---

## 9. Audit report e framework di assurance

### 9.1 Framework di riferimento
- **ISO 19011:2018** — linee guida per l'audit dei sistemi di gestione (lo standard per progettare il sistema di audit).
- **Control frameworks** (COSO, COBIT, ISO 27001, NIST CSF) — traducono i principi di governance in set strutturati di controlli; promuovono coerenza, confrontabilità, accountability; permettono il **benchmarking**.
- **Mapping tra framework:** gli auditor collegano i controlli tra framework (es. NIST CSF ↔ ISO 27001 Annex A ↔ COBIT) per copertura completa e meno ridondanza.
- **Strumenti dell'auditor moderno:** review di policy e documenti · walkthrough e interviste · campionamento e **re-performance** · ispezione delle configurazioni · data analytics e query automatiche · osservazione dei controlli in esecuzione.

### 9.2 ISAE — International Standard on Assurance Engagements
Standard emessi dall'**IAASB** (*International Auditing and Assurance Standards Board*), parte dell'**IFAC**. Supportano una conclusione strutturata e basata su evidenze sul fatto che un oggetto soddisfi criteri definiti; si applicano anche ad assurance **non finanziaria** (controlli interni, servizi in outsourcing, cybersecurity, sostenibilità).
- **ISAE 3000** — standard **generale**, basato su principi, per incarichi di assurance diversi da audit/review di informazioni finanziarie storiche.
- **ISAE 3402** — assurance sui **controlli di un'organizzazione di servizi terza** rilevanti per il controllo interno sul **financial reporting** dei clienti.

### 9.3 ⭐ ISAE 3402
- Definisce come un auditor indipendente valuta e riporta su **design ed efficacia operativa** dei controlli di una **service organization**.
- **Scopo:** dare assurance alle **user entity** (i clienti) e ai loro auditor che i processi esternalizzati siano affidabili e ben controllati.
- Si applica a servizi che impattano il **financial reporting**: payroll, contabilità, hosting di ERP, cloud provider, payment processor, data centre.

**Contenuto del report:** descrizione del sistema · **asserzione scritta del management** · **opinione di reasonable assurance** dell'auditor · (solo Type 2) **test eseguiti e risultati, incluse le eccezioni**.

| | **Type 1** | **Type 2** |
|---|---|---|
| Scope | Descrizione e **design** dei controlli | Descrizione, design ed **efficacia operativa** |
| Tempo | **Un momento specifico** (point in time) | **Un periodo** di tempo |
| Domanda | I controlli sono progettati e implementati adeguatamente **alla data** del report? | …e hanno **operato efficacemente per tutto il periodo**? |
| Test operativi | **No** | **Sì**, di solito a campione |
| Assurance per gli utenti | Mostra che il framework di controllo **esiste ed è ben progettato** | Evidenza **più forte** che i controlli hanno **funzionato davvero** |
| Uso tipico | Nuovo servizio, controlli appena implementati, readiness iniziale | Assurance **continuativa** richiesta da clienti e loro auditor |

### 9.4 ⭐ SOC Reports (AICPA)
- **AICPA** (*American Institute of Certified Public Accountants*, fondato nel **1887**): definisce l'etica e gli standard di audit USA.
- **SOC** = *System and Organization Controls*: servizi dei CPA sui controlli di una service organization.

**A cosa servono:** evidenza indipendente che i controlli sono stati valutati · supportano **third-party risk management** e due diligence sui vendor · evitano che **ogni cliente** debba fare un audit completo del fornitore · aiutano a capire responsabilità, eccezioni e rischi residui.
⚠️ **Non certificano** che l'organizzazione sia completamente sicura: l'assurance è limitata a **sistema, criteri, periodo e controlli** inclusi nel report.

| Report | Cosa copre | Pubblico |
|---|---|---|
| **SOC 1** | Controlli rilevanti per il **financial reporting** = **equivalente USA di ISAE 3402** | Clienti e loro auditor |
| **SOC 2** | Controlli su **security, availability, processing integrity, confidentiality, privacy** (*Trust Services Criteria*) | Uso ristretto (clienti, partner) |
| **SOC 3** | Report **generale e di alto livello** basato sui Trust Services Criteria | **Pubblico** (uso generale) |

> *ISAE 3402 e SOC 1 rispondono a una domanda **finanziaria**; SOC 2 e SOC 3 a una domanda di **tecnologia e fiducia**.* Il report giusto dipende dai rischi e dalle decisioni di chi lo usa.

**⭐ CUEC — Complementary User Entity Controls:** controlli che il **fornitore si aspetta che il cliente implementi** perché i controlli del fornitore funzionino come progettato. *Es.: "il cliente deve applicare gli aggiornamenti di sicurezza"* → se il cliente non lo fa, il report del fornitore non lo protegge.

**Perché contano:** sempre più processi critici sono esternalizzati → ISAE 3402 e SOC danno fiducia che i fornitori abbiano controlli documentati ed efficaci, mantengano CIA e supportino la compliance → **trasparenza, meno audit duplicati, outsourcing affidabile**.

### 9.5 Esercizio: report di audit e PHP2Shell (con risposte)
1. **Un report Type 1 datato 30 giugno 2026 dice qualcosa su PHP2Shell?** → **No.** È un'istantanea **precedente** alla vulnerabilità (ottobre 2026) e non testa l'operatività nel tempo.
2. **Il SOC 2 copre "la piattaforma di hosting". Copre il runtime PHP?** → **Non necessariamente:** l'assurance vale solo per il **sistema e i controlli descritti**; va verificato se il runtime PHP è nello scope.
3. **Il report elenca "il cliente deve applicare gli aggiornamenti di sicurezza" come CUEC. Cosa significa?** → La responsabilità del patching (almeno in parte) è **tua**: se non lo fai, i controlli del fornitore non garantiscono nulla.
4. **Il report riporta due eccezioni nel change management. Puoi ancora fidarti?** → In parte: bisogna **valutarne la natura e la materialità** (riguardano le patch d'emergenza?) e le risposte del management; le eccezioni non invalidano automaticamente il report, ma vanno considerate.
5. **Un SOC 2 Type 2 pulito del mese scorso; PHP2Shell viene divulgato oggi. Cosa fai?** → Il report dice che i controlli (es. change e vulnerability management) **funzionavano nel periodo**, ma **non può dire nulla** su una vulnerabilità nuova. Serve chiedere al fornitore una **dichiarazione di esposizione specifica con evidenze** (versioni in esecuzione, date di remediation).

---

## 10. Caso di studio 1: MediStore e HealthCloud

**Contesto:** MediStore (farmacia online) ha 8 server PHP propri (3 internet-facing con prescrizioni e pagamenti) e usa un portale ospitato da **HealthCloud** (provider IT sanitario). HealthCloud dichiara: *"Tutti i sistemi ospitati usati da MediStore sono patchati e non più vulnerabili a PHP2Shell"*, allegando un export del patch management con i 5 sistemi marcati "patched". **Obiettivo:** MediStore può fidarsi?

**Lavoro per linee:**
- **Prima linea:** inventario dei sistemi propri e dei 5 di HealthCloud; piano di remediation per i propri.
- **Seconda linea:** compliance assessment (i sistemi ospitati dipendono dalla remediation di HealthCloud).
- **Terza linea:** audit report basato su un **version check indipendente** (simulato).
- **Stakeholder esterno:** richiesta di assurance a HealthCloud.

**Messaggio di richiesta (formato tipico):** *To / From / Subject / Request* (confermare versione e stato di patch dei 5 sistemi) */ Evidence requested* (patch record e date di remediation) */ Deadline*.

**Test dell'auditor:**
| Sistema | Dichiarazione | Fact sheet | Check indipendente | Conclusione |
|---|---|---|---|---|
| RX-CART-01 | Patched | 8.4.26 (fix 8.4.27 disponibile) | 8.4.26 | ❌ **Not patched** |
| RX-CART-02 | Patched | 8.4.27 | 8.4.27 | ✅ Patched |
| RX-SEARCH-01 | Patched | 8.3.35 (fix 8.3.36) | 8.3.35 | ❌ **Not patched** |
| RX-API-01 | Patched | 8.2.34 (fix 8.2.35) | 8.2.34 | ❌ **Not patched** |
| RX-REPORT-01 | Patched | 8.1.9 (nessun fix) | 8.1.9 | ⚠️ **Unsupported version** (nessuna evidenza di upgrade o isolamento) |

> L'export dice "patched", ma la versione **in esecuzione** è vecchia → l'etichetta nello strumento **non è evidenza**: lo è la **re-performance**.

**Conclusione (Criterion → Condition → Cause → Effect → Recommendation):**
- **Criterion:** le vulnerabilità PHP critiche vanno corrette entro 7 giorni dal rilascio del fix.
- **Condition:** HealthCloud dichiara tutto patchato, ma **3 sistemi** (RX-CART-01, RX-SEARCH-01, RX-API-01) girano su versioni vulnerabili.
- **Cause:** la dichiarazione **non è stata riconciliata** con le versioni PHP effettive.
- **Effect:** MediStore **non può fare affidamento** sull'assurance di HealthCloud; sistemi internet-facing restano esposti a RCE non autenticata.
- **Recommendation:** HealthCloud corregga la dichiarazione, completi la remediation e fornisca **evidenze con timestamp** delle versioni in esecuzione.

**Risposta di MediStore:** contesta la dichiarazione citando i 3 sistemi, chiede una dichiarazione corretta, date di remediation ed evidenze con timestamp; *"fino ad allora non possiamo fare affidamento sulla dichiarazione"*.

## 11. Caso di studio 2: Student Information System (IT General Controls)

**Contesto:** un'università usa un SIS per esami, voti, carriere e accessi dei docenti (utenti: amministrativi, professori, IT, vendor esterni). **Obiettivo:** valutare se gli **IT General Controls** chiave sono progettati e operano efficacemente per la CIA del SIS. **Scope:** access management, change management, IT operations, evidenze degli ultimi 6 mesi.

**Eventi recenti → area di debolezza:**
| Evento | Area |
|---|---|
| Account di un ex contractor ancora attivo **2 mesi** dopo la fine del contratto | **Access management** |
| Un voto modificato **senza tracciabilità** chiara | **Change management** / access (integrità) |
| Backup fallito due volte, **nessun ticket di escalation** | **IT operations** |
| Due fix urgenti deployati **direttamente in produzione** il venerdì sera | **Change management** |

**Controlli da testare:**
- *Access:* processo **Joiner–Mover–Leaver**, admin e least privilege, MFA per gli accessi privilegiati, revisione periodica degli account admin.
- *Change:* approvazione prima del deploy, evidenza di test, piano di rollback, tracciabilità nel version control.
- *IT operations:* monitoraggio dei backup, escalation degli incidenti, tracking di patch e vulnerabilità, logging e alerting.

**Valutare le evidenze (forte o debole?):**
| Evidenza | Controllo | Forza | Domanda di follow-up |
|---|---|---|---|
| Screenshot della lista admin (14 account privilegiati) | Least privilege / access review | Media (istantanea, modificabile) | Servono davvero 14 admin? Chi ne è owner? |
| Modulo HR di uscita del contractor (aprile) | JML (leaver) | Forte se confrontata con il log | Quando è stato disabilitato l'account? |
| Spreadsheet di access review trimestrale con **3 owner vuoti** | Access review | Forte (mostra una carenza) | Chi è responsabile di quegli account? |
| **Git log** con due commit diretti in produzione | Change management | **Forte** (sistemico, timestampato) | Erano autorizzati? Esiste un ticket? |
| Registro dei change con un fix d'emergenza **senza approvazione** | Change management | Forte | Esiste una procedura d'emergenza? È stata seguita? |
| Dashboard backup con 2 job falliti in "warning" | Backup monitoring | Media | Perché "warning" e non "critical"? Chi riceve l'alert? |
| **Estratto SIEM con login dall'account dell'ex contractor** | JML + monitoring | **Molto forte** (prova dell'uso effettivo) | Chi ha usato l'account? Cosa ha fatto? |

**Finding possibili:**
1. **Access management:** un ex contractor ha mantenuto accessi privilegiati dopo la cessazione; le access review mostrano owner mancanti → **JML e privileged access review non operano efficacemente**. *(Probabilmente il più **materiale**: c'è evidenza SIEM di login dopo l'uscita.)*
2. **Change management:** due change in produzione senza approvazione e test completi → tracciabilità debole, rischio di change non autorizzati o instabili.
3. **IT operations:** fallimenti dei backup rilevati ma **non escalati** → debolezza di monitoraggio, ridotta recuperabilità.

**Esempio di report:**
- **Criterion:** gli account privilegiati vanno revisionati trimestralmente e disattivati tempestivamente dopo la cessazione.
- **Condition:** un account di contractor è rimasto attivo dopo l'uscita; 3 account privilegiati senza owner registrato.
- **Cause:** access review e offboarding non applicati in modo coerente.
- **Effect:** maggior rischio di accessi non autorizzati e mancanza di accountability.
- **Recommendation:** trigger di **deprovisioning automatico**, assegnare un owner a ogni account, richiedere evidenza documentata delle review trimestrali.

→ L'ambiente di controllo complessivo è al più **parzialmente efficace**; la priorità di remediation va all'**access management**.

---

## 📝 Homework 2: simulazione di audit PHP2Shell (struttura e lezioni)

- **18 gruppi** = organizzazioni interconnesse (clienti, provider, un **regolatore/CERT**), es. WebShop ↔ CloudHost, FinTrust Bank ↔ UniPay, HealthInsure ↔ MediCare, Fintech App ↔ Chronis.
- Ogni persona ha un **ruolo**: **prima linea** (sistemi, inventario, remediation), **seconda linea** (compliance alla policy), **terza linea** (audit indipendente su controlli ed evidenze), **stakeholder esterno** (richiede, fornisce o valuta assurance).
- **Step 1:** inventario illustrativo, piano di remediation, compliance assessment, audit report con **almeno un check ri-eseguito in modo indipendente**, un messaggio alla controparte. **Step 2:** ricevere il messaggio, aggiornare piano e report, rispondere.
- **Fact sheet (fatti globali):** CVSS v4.0 **9.2**; fix 8.5.12 / 8.4.27 / 8.3.36 / 8.2.35; **8.1 e precedenti: upgrade o isolamento**; tentativi di sfruttamento **prima** della divulgazione, PoC pubblico; **policy: fix critici entro 7 giorni**; *internet-facing* = raggiungibile da Internet senza VPN, **indipendentemente dal WAF**. Il provider deve dichiarare nello Step 1 che **tutto è patchato**; il cliente nello Step 2 deve **trovare la discrepanza** (il finding atteso).
- **Control split e CUEC (es. CloudHost/WebShop):** CloudHost possiede patching di OS e PHP, perimetro di rete, backup; WebShop possiede codice applicativo, regole WAF, gestione utenti, rilevamento sulle proprie app. **CUEC:** WebShop deve verificare la compatibilità delle sue applicazioni con la versione PHP patchata **prima** che CloudHost aggiorni; evidenza: **record datato del test di compatibilità** citato nel deployment record del provider.
- **Formato delle comunicazioni:** To / From / Subject / Request or finding / Evidence requested / Deadline (max mezza pagina).
- **Domanda finale:** *"Come può la tua organizzazione **dimostrare** di essere protetta? Come può fare affidamento sull'assurance dei partner?"* → risposta modello: con **evidenze operative ri-eseguite in modo indipendente** (versioni in esecuzione, non etichette), **separazione dei ruoli** tra chi patcha e chi verifica, e **non fidandosi delle dichiarazioni** dei partner senza evidenze verificabili, con timestamp e coerenti con lo scope dei loro report di assurance (SOC 2 Type 2, CUEC).
- ⚠️ **"Ruoli e responsabilità devono essere SEMPRE ben definiti."**

---

## 📐 Formule / Schemi chiave

$$
AR = IR \times CR \times DR \qquad (\uparrow IR,\ \uparrow CR \Rightarrow \downarrow DR \text{ con test più estesi})
$$

| Concetto | Da ricordare |
|---|---|
| Audit vs ispezione | Capire e dare assurance vs regole e sanzioni |
| Tre linee | 1ª management (possiede rischi e controlli) · 2ª risk/compliance (monitora e sfida) · 3ª audit (assurance indipendente) |
| Processo ISO 19011 | Planning → Understanding → Risk assessment → Designing tests → Collecting evidence → Evaluating → Reporting |
| Finding | **Criterion → Condition → Cause → Effect → Recommendation** |
| Principi | Integrità, indipendenza, due care, evidenze, riservatezza, scetticismo |
| Evidenze | Documenti · osservazione · interviste · analisi · **re-performance** (la più forte) |
| Livelli di assurance | Reasonable · limited · none; assurance ≠ esito positivo |
| Materialità | Quantitativa + qualitativa + contestuale; una sola vulnerabilità critica può essere materiale |
| Asserzioni | Existence, Completeness, Accuracy, Authorization, Presentation |
| COSO (1985/1992) | Control Environment · Risk Assessment · Control Activities · Info & Communication · Monitoring |
| Obiettivi COSO ↔ CIA | Operations↔Availability · Reporting↔Integrity · Compliance↔Confidentiality |
| Controlli | Preventive / Detective / Corrective × Manual / Automated / Hybrid |
| ISAE 3402 | Controlli di service organization per il financial reporting; Type 1 (design, momento) vs Type 2 (operatività, periodo) |
| SOC | SOC 1 ≈ ISAE 3402 · SOC 2 (Trust Services Criteria, uso ristretto) · SOC 3 (pubblico) · **CUEC** |

---

## ❓ Domande di autoverifica

1. Definisci *audit*, *compliance* e *assurance*. Descrivi il **modello delle tre linee** e spiega perché l'internal audit non deve mai diventare responsabile dei controlli che verifica. Che differenze ci sono tra internal ed external audit?
2. Descrivi le 7 fasi del processo di audit secondo ISO 19011 applicandole a una vulnerabilità critica (es. PHP2Shell). Perché in fase di *understanding* è importante sapere che alcuni branch non hanno fix?
3. Spiega il modello $AR = IR \times CR \times DR$: chi controlla ciascun fattore e cosa fa l'auditor quando IR e CR sono alti? Cos'è la **materialità** e perché un singolo server non patchato può essere materiale?
4. Descrivi le **5 componenti di COSO** e associa ciascuna a un possibile fallimento nel caso PHP2Shell. Classifica (per scopo ed esecuzione): MFA, alert SIEM, revoca di un account dopo un incidente.
5. Confronta ISAE 3402 Type 1 e Type 2, e SOC 1/2/3. Cos'è un **CUEC**? Un fornitore ti invia un SOC 2 Type 2 pulito del mese scorso e oggi viene divulgata una vulnerabilità critica: cosa ti dice il report e cosa devi chiedere? Scrivi il finding del caso MediStore nel formato Criterion → Condition → Cause → Effect → Recommendation.
