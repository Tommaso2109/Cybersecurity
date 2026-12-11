# Capitolo 08 — Cybersecurity Frameworks, Standards e Best Practices

> **Fonti:** `14_1-frameworks.pdf` (92 pag.) · Homework `01_1-frameworks-HW.pdf` · **commenti del docente agli homework** `02_1-frameworks-HW-comments.pdf` (preziosi: dicono cosa il docente considera un errore)
> **Docente:** Alessandro Palma (seconda parte del corso)
> Collegamento: nel capitolo 01 abbiamo visto le *best practice* come strumento dell'ISG (ISO 27001/27002). Qui il panorama si allarga e si aggiorna (ISO 27001:2022, NIST CSF 2.0, Framework Nazionale, NIST SP 800-53 rev.5, CIS Controls v8.1).

---

## 🎯 Panoramica dell'argomento

Il filo conduttore della lezione è una domanda: ***perché un'organizzazione non era pronta a gestire un rischio cyber già noto?*** Nel maggio 2017 **WannaCry** colpì gli ospedali britannici sfruttando una vulnerabilità di Windows per cui **la patch esisteva già**. Framework, standard e best practice servono proprio a evitare questo: danno una **struttura** per governare la sicurezza (framework), **requisiti verificabili** (standard) e **azioni concrete e prioritizzate** (best practice/controlli). Il capitolo li organizza in due livelli: **framework di governance** (ISO 27001, NIST CSF, Framework Nazionale) e **cataloghi di implementazione** (ISO 27002, NIST SP 800-53, CIS Controls). Il modulo si chiude con un esercizio (e un homework) proprio su WannaCry.

---

## 1. Il caso d'apertura: WannaCry (maggio 2017)

- Negli ospedali del Regno Unito i computer mostrano all'improvviso un **messaggio di riscatto**.
- I pazienti vengono dirottati, gli appuntamenti cancellati, alcuni servizi medici interrotti.
- Il malware era **WannaCry**; la vulnerabilità Windows sfruttata era **già stata divulgata** e Microsoft aveva **già rilasciato la patch** (MS17-010) prima dell'attacco.

> ❓ *Perché l'organizzazione non era preparata a gestire un rischio di cybersecurity **noto**?* Questa domanda torna in tutto il capitolo e nell'homework.

---

## 2. ⭐ Definizioni: framework, standard, best practice

| Termine | Definizione | In una parola |
|---|---|---|
| **Cybersecurity framework** | Approccio **strutturato e risk-based** che aiuta un'organizzazione a **organizzare, valutare e migliorare** attività e risultati di cybersecurity | **Guida** per gestire il rischio |
| **Cybersecurity standard** | Insieme **formale** di requisiti o specifiche che un'organizzazione può implementare e rispetto ai quali può essere **verificata (audit)** per dimostrare e **certificare** la conformità | **Requisiti** verificabili |
| **Best practice** | Procedura o metodo **dimostrato da ricerca ed esperienza** per produrre risultati efficaci/ottimali, adatto all'adozione diffusa. In cybersecurity è di solito **più azionabile e meno formale** di uno standard | **Azioni** comprovate |

> **Sintesi della slide:** *un framework fornisce una guida per gestire il rischio cyber, uno standard fornisce requisiti specifici implementabili e verificabili, una best practice fornisce azioni comprovate da implementare.*

**Perché se ne parla:** forniscono una **roadmap** per valutare, migliorare e comunicare la security posture → sono **le fondamenta per governare la sicurezza**. Aspetti chiave: approcci **standardizzati**, **risk-based e adattabili**, **miglioramento continuo**. Esempi: NIST CSF, ISO/IEC 27001 e 27002, CIS Controls, COBIT…

> 💡 **In parole semplici:** il **framework** è la mappa della città (come orientarsi), lo **standard** è il codice della strada (regole su cui ti possono controllare e multare), la **best practice** è il consiglio dell'automobilista esperto (mai parcheggiare lì il venerdì sera).

## 3. Storia: dagli standard ai framework

| Anno | Evento |
|---|---|
| **anni '90** | Il britannico **BS 7799** introduce uno dei primi approcci strutturati alla gestione della sicurezza → base di ISO 17799 e poi ISO 27001 |
| **1995** | **BS 7799-1**: code of practice per i controlli di sicurezza |
| **1998** | **BS 7799-2**: aggiunge il **sistema di gestione** → nasce l'idea di **ISMS** |
| **2000** | **ISO/IEC 17799** adotta il lavoro a livello internazionale |
| **2005** | **ISO/IEC 27001** diventa lo standard formale di requisiti per gli ISMS; **27002** si evolve come guida ai controlli |
| **2013** | **Executive Order 13636** (Obama): NIST deve sviluppare un framework **volontario** per ridurre il rischio cyber delle **infrastrutture critiche** |
| **2014** | **NIST CSF v1.0** (*Framework for Improving Critical Infrastructure Cybersecurity*), sviluppato con ampio contributo del settore privato; volontario, basato su standard esistenti → adottabile **ben oltre** le infrastrutture critiche |
| **2014** | **Cybersecurity Enhancement Act**: formalizza il ruolo del NIST e collega esplicitamente **standard, framework e best practice** |
| **2018** | **NIST CSF v1.1**: aggiunge supply chain risk management, self-assessment, chiarimenti sull'identità |
| **2024** | **NIST CSF 2.0** (aggiunge la funzione **Govern**) |

- Le **best practice** sono nate come procedure applicabili anche **prima** di una certificazione (es. patch management, MFA, vulnerability disclosure, access control, awareness training) e spesso **vengono poi incorporate** negli standard.
- **NIST** (National Institute of Standards and Technology): agenzia USA fondata nel **1901**.

## 4. Il panorama dei framework
Ne esistono moltissimi. Alcuni esempi per categoria (non vanno imparati tutti, ma conviene saperli collocare):
- **Settoriali/normativi:** DORA (finanza UE), NIS2 (UE), FISMA, FedRAMP (cloud governo USA), CMMC (difesa USA), HIPAA (sanità USA), **PCI DSS** (carte di pagamento), **IEC 62443** (industriale/OT), TISAX (automotive), NERC CIP (energia), SWIFT CSP, EU Cybersecurity Act.
- **Nazionali:** **Framework Nazionale per la Cybersecurity e la Data Protection** (Italia), linee guida ACN, BSI IT-Grundschutz (Germania), ANSSI (Francia), NCSC CAF e Cyber Essentials (UK), Essential Eight (Australia).
- **Sicurezza del software:** OWASP SAMM, OWASP Top 10, BSIMM, NIST SSDF (SP 800-218), SLSA.
- **Cloud:** CSA CCM/STAR, ISO 27017, NIST SP 800-144/210.
- **Zero Trust:** NIST SP 800-207, CISA ZTMM, Google BeyondCorp.
- **Maturity model / threat intel / threat modelling:** C2M2, COBIT, FAIR, MITRE ATT&CK/D3FEND, Cyber Kill Chain, Diamond Model, CAPEC, CWE, STIX/TAXII, STRIDE, PASTA…

### 4.1 ⭐ Organizzazione dei framework "core" del corso

| Livello | Domanda | Strumenti |
|---|---|---|
| **Framework** (governance) | *Cosa devo considerare e come organizzo la sicurezza?* | ISO 27001, NIST CSF, Framework Nazionale (NCF) |
| **Implementation** | *Come applico la strategia?* (salvaguardie e misure specifiche) | ISO 27002, NIST SP 800-53, CIS Controls |

**Più nel dettaglio:**
| Layer | Domanda principale | Strumento |
|---|---|---|
| **Management system** | Come gestire la sicurezza **in modo continuo**? | ISO/IEC 27001 |
| **Control guidance** | Quali controlli si possono implementare? | ISO/IEC 27002 |
| **Risk framework** | Come organizzare e **comunicare** il rischio? | NIST CSF, Italian NCF |
| **Detailed controls** | Quali salvaguardie selezionare, adattare e valutare? | NIST SP 800-53 |
| **Practical safeguards** | Cosa **prioritizzare** e implementare **per primo**? | CIS Controls |

---

# PARTE A — FRAMEWORK

## 5. ISO/IEC 27001

### 5.1 La famiglia ISO 27000 (le più importanti)
| Standard | Contenuto |
|---|---|
| **27000** | Panoramica e **vocabolario** degli ISMS |
| **27001** | **Requisiti** dell'ISMS (certificabile) |
| **27002** | **Code of practice**: guida ai controlli |
| 27003 | Guida all'implementazione dell'ISMS |
| 27004 | **Misurazione** |
| **27005** | **Risk management** della sicurezza |
| 27006 | Requisiti per gli enti di **audit e certificazione** |
| 27007 | Linee guida per l'**audit dell'ISMS** (sistema di gestione) |
| TR 27008 | Guida per gli auditor sui **controlli** |
| 27014 | **Governance** della sicurezza |
| 27017 / 27018 | Cloud / protezione delle PII nel cloud pubblico |
| 27031 | Prontezza ICT per la business continuity |
| 27032 | Linee guida per la cybersecurity |
| 27033 | Sicurezza di rete (parti 1–5, incluse VPN) |
| 27034 | Sicurezza applicativa |
| **27035** | Gestione degli **incidenti** |
| 27036-3 | Sicurezza della supply chain ICT |
| **27037** | Identificazione, raccolta e conservazione delle **evidenze digitali** |
| 27799 | Sicurezza in **sanità** usando 27002 |

### 5.2 Caratteristiche
- È il framework **più internazionale**, riconosciuto in **oltre 60 paesi**; lo standard più noto per gli **ISMS**.
- Segue un approccio di **management system**: la sicurezza è un **processo organizzativo continuo**, non un progetto tecnico una tantum.
- Specifica i requisiti per **stabilire, implementare, mantenere e migliorare continuamente** un ISMS.
- L'organizzazione deve: definire lo **scope**, assegnare **responsabilità**, **valutare e trattare i rischi**, **misurare** le prestazioni, **migliorare** continuamente.

### 5.3 ⭐ Il ciclo di Deming (PDCA)
Metodo di **miglioramento continuo** (reso popolare da W. Edwards Deming), usato per testare cambiamenti in modo strutturato:

| Fase | Cosa si fa |
|---|---|
| **Plan** | Identificare il problema, definire l'obiettivo e **come si misurerà il successo** |
| **Do** | Implementare il cambiamento, di solito **su piccola scala** |
| **Check** | Rivedere i risultati e **confrontarli** con quelli attesi |
| **Act** | **Standardizzare** il miglioramento se funziona, altrimenti rivedere il piano e **ripetere** |

### 5.4 ⭐ Le clausole di ISO 27001
Le clausole **1–3** danno contesto e definizioni; i **requisiti obbligatori** sono nelle clausole **4–10**:

| Clausola | Tema | Contenuto | PDCA |
|---|---|---|---|
| **4** | **Context of the organization** | Capire l'organizzazione, le parti interessate e lo **scope dell'ISMS** | Plan |
| **5** | **Leadership** | 5.1 **impegno** del top management (allinea l'ISMS alla strategia, dà risorse); 5.2 **policy** di sicurezza; 5.3 **ruoli, responsabilità, autorità**. → La sicurezza è una **responsabilità della leadership**, non solo tecnica | Plan |
| **6** | **Planning** | 6.1 azioni su **rischi e opportunità**; 6.2 **obiettivi misurabili** (chi fa cosa, entro quando, con quali risorse); 6.3 pianificazione **controllata dei cambiamenti** (manuale o automatica → sistemi auto-adattivi) | Plan |
| **7** | **Support** | 7.1 **risorse**; 7.2 **competenza**; 7.3 **awareness**; 7.4 **comunicazione** (cosa, a chi, quando, con quali canali); 7.5 **informazioni documentate** | Do |
| **8** | **Operation** | 8.1 pianificazione e controllo operativo; 8.2 **risk assessment** con metodo coerente; 8.3 **risk treatment**. → Qui l'ISMS diventa **operativo** | Do |
| **9** | **Performance evaluation** | 9.1 **monitoraggio e misurazione** (indicatori, metriche); 9.2 **audit interno**; 9.3 **management review** | Check |
| **10** | **Improvement** | 10.1 **non conformità e azioni correttive** (cause radice, prevenire il ripetersi); 10.2 **miglioramento continuo** | Act |

> 💡 **Trucco:** 4-5-6 = **Plan** (contesto, leader, piano), 7-8 = **Do** (supporto, operazioni), 9 = **Check** (valutazione), 10 = **Act** (miglioramento).

### 5.5 ⭐ Annex A e Statement of Applicability (SoA)
- ISO 27001 include l'**Annex A**: un set di riferimento di controlli di sicurezza.
- Nella revisione **2022** l'Annex A contiene **93 controlli**; l'organizzazione deve valutarne l'**applicabilità** in base alle decisioni di risk treatment.
- Queste decisioni si documentano nello **Statement of Applicability (SoA)**, che collega **rischi, controlli selezionati e giustificazione** di inclusione/esclusione.

**Un buon SoA contiene:** ID e nome del controllo Annex A · se è **applicabile** o no · **giustificazione** di inclusione/esclusione · **stato di implementazione** dei controlli applicabili · spesso **riferimenti** a policy, procedure o evidenze.

### 5.6 Esercizio d'aula: ISO 27001 avrebbe evitato WannaCry?
*Sei il CISO di un'organizzazione con 2.000 PC Windows. La patch MS17-010 esisteva, ma hai centinaia di macchine non patchate. Hai implementato ISO 27001: com'è potuto succedere?*

- ❌ Un **certificato ISO 27001 non prova** che ogni computer fosse patchato: certifica che esiste un **sistema di gestione**, non che ogni controllo sia perfettamente eseguito.
- ✅ Le attività ISO 27001 che **avrebbero dovuto** aiutare: **asset inventory**, **risk assessment**, **vulnerability management**, **monitoring**, **incident response**, **security awareness**.

---

## 6. NIST Cybersecurity Framework (CSF) 2.0

### 6.1 Caratteristiche
- È il framework di security governance **più usato**.
- Usa i **business driver** per guidare le attività di cybersecurity e considera il rischio cyber come parte dei **processi di risk management** dell'organizzazione.
- Nato per le **infrastrutture critiche**, ma usabile da organizzazioni di **qualsiasi settore**.
- Fornisce una **struttura organizzativa comune** che raccoglie standard, linee guida e pratiche efficaci.
- Applicabile a IT, **ICS** (sistemi di controllo industriale), **CPS** (cyber-fisici), **IoT**.
- È **technology neutral**: resta efficace e supporta l'innovazione; fa riferimento a standard che evolvono con la tecnologia.

**Tassonomia e meccanismo comune per:**
1. descrivere la **postura attuale**;
2. descrivere lo **stato target**;
3. identificare e prioritizzare le **opportunità di miglioramento** in un processo continuo e ripetibile;
4. valutare i **progressi** verso il target;
5. **comunicare** il rischio cyber tra stakeholder interni ed esterni.

**Tre parti:** **Core** · **Implementation Tiers** · **Profiles**.

### 6.2 ⭐ Il Core
Insieme di attività per raggiungere specifici **risultati** di cybersecurity, con esempi di guida. ⚠️ **Il Core NON è una checklist** di azioni: presenta i **risultati chiave** (outcome).

Quattro elementi gerarchici:
| Elemento | Descrizione | Esempio |
|---|---|---|
| **Functions** | Organizzano le attività al livello **più alto** | IDENTIFY |
| **Categories** | Suddivisioni di una funzione in gruppi di risultati | "Asset Management", "Identity Management and Access Control", "Detection Processes" |
| **Subcategories** | Risultati **specifici** di attività tecniche e/o gestionali | "External information systems are catalogued", "Data-at-rest is protected", "Notifications from detection systems are investigated" |
| **Informative References** | Sezioni specifiche di standard e linee guida che illustrano **come** raggiungere il risultato | ISO 27001 A.x, NIST SP 800-53 CM-8, CIS Control 1 |

### 6.3 ⭐ Le 6 Functions del CSF 2.0

```
                ┌───────────── GOVERN (GV) ─────────────┐
                │  IDENTIFY → PROTECT → DETECT →        │
                │              RESPOND → RECOVER        │
                └───────────────────────────────────────┘
```

| Function | Scopo | Categories |
|---|---|---|
| **GOVERN (GV)** 🆕 | Stabilire e monitorare **strategia, aspettative e policy** di gestione del rischio cyber per guidare tutte le altre funzioni. *Crea le condizioni strategiche perché le altre 5 funzionino* | **GV.OC** Organizational Context · **GV.RM** Risk Management Strategy (priorità, vincoli, **risk appetite e tolerance**) · **GV.RR** Roles, Responsibilities, Authorities · **GV.PO** Policy · **GV.OV** Oversight · **GV.SC** Supply Chain Risk Management |
| **IDENTIFY (ID)** | Capire l'organizzazione per gestire il rischio su sistemi, persone, asset, dati. *"Non puoi proteggere ciò che non hai identificato"* | **ID.AM** Asset Management · **ID.RA** Risk Assessment · **ID.IM** Improvement |
| **PROTECT (PR)** | Salvaguardie per garantire i servizi critici. *Riduce likelihood e impatto* | **PR.AA** Identity Mgmt, Authentication & Access Control · **PR.AT** Awareness & Training · **PR.DS** Data Security · **PR.PS** Platform Security · **PR.IR** Technology Infrastructure Resilience |
| **DETECT (DE)** | Identificare il verificarsi di un evento cyber. *Rilevare prima = rispondere prima = meno danni* | **DE.AE** Adverse Event Analysis · **DE.CM** Continuous Monitoring |
| **RESPOND (RS)** | Agire su un incidente rilevato. *Riduce l'impatto operativo e reputazionale* | **RS.MA** Incident Management · **RS.AN** Analysis · **RS.CO** Communications · **RS.MI** Mitigation |
| **RECOVER (RC)** | Mantenere piani di resilienza e ripristinare i servizi. *Non solo ripristino, ma anche miglioramento* | **RC.RP** Recovery Plan Execution · **RC.CO** Recovery Communications |

> 💡 **Collegamento:** Detect / Respond / Recover ricalcano il ciclo di incident management del capitolo 07; Identify è il risk assessment dei capitoli 02–03; Govern è il modello di governance del capitolo 01.

### 6.4 ⭐ Implementation Tiers
- Danno contesto su **come l'organizzazione vede il rischio cyber** e sui processi per gestirlo.
- Vanno da **Partial (Tier 1)** a **Adaptive (Tier 4)**: grado crescente di **rigore e sofisticazione**.
- ⚠️ **I Tier NON sono livelli di maturità!** Servono a supportare le **decisioni** su come gestire il rischio e su quali aree prioritizzare.
- Il passaggio a un Tier superiore è incoraggiato **quando una cost-benefit analysis** indica una riduzione del rischio fattibile ed economicamente sensata.

| Tier | Risk Management Process | Integrated Risk Management Program | External Participation |
|---|---|---|---|
| **1 — Partial** | **Non formalizzato**; gestione **ad hoc** e talvolta reattiva; priorità non basate sugli obiettivi di rischio | Consapevolezza **limitata**; gestione caso per caso; nessun processo di condivisione delle informazioni | **Nessuna** collaborazione |
| **2 — Risk Informed** | **Approvato dal management**, ma senza policy chiare per tutta l'organizzazione | Consapevolezza a livello organizzativo ma **nessun approccio organization-wide**; condivisione **informale**; non tutti i livelli coinvolti; risk assessment **non ripetibile** | Collaborazione **bassa** |
| **3 — Repeatable** | **Approvazione formale** e policy definite; **aggiornate regolarmente** | Approccio **organization-wide** alla gestione del rischio | Collaborazione **alta** |
| **4 — Adaptive** | Standard e best practice applicati; **miglioramento continuo** | Approccio organization-wide con policy, processi e procedure **risk-informed** per affrontare eventi potenziali | Collaborazione **piena** |

### 6.5 Profiles
- Un **Profile** è l'allineamento di Functions, Categories e Subcategories con **requisiti di business, tolleranza al rischio e risorse** dell'organizzazione.
- **Current Profile:** i risultati raggiunti **oggi** ("as is").
- **Target Profile:** i risultati **necessari** per gli obiettivi ("to be").
- Supportano la **gap analysis**; il framework **non prescrive template** di profilo.

**Usi del CSF:** revisione di base delle pratiche · creare o migliorare un programma di sicurezza · comunicare requisiti agli stakeholder · decisioni di acquisto · identificare nuove informative reference · protezione della privacy · **self-assessment**.

### 6.6 Esempio d'aula: dipartimento di ricerca universitario (NIST CSWP 29)
**Scope:** server di ricerca e sistemi di laboratorio, cloud e piattaforme di collaborazione, dati di ricerca e personali, staff/ricercatori/studenti/fornitori/partner, requisiti legali e contrattuali.

| Categoria | Current | Target | Priorità |
|---|---|---|---|
| GV.OC | Servizi critici e dipendenze **non documentati** | Documentare servizi, stakeholder, dipendenze, requisiti | High |
| GV.RR | Responsabilità assegnate **informalmente** all'IT | Responsabilità chiare per management, IT, ricercatori, fornitori, IR | High |
| GV.SC | Fornitori cloud/software rivisti **in modo incoerente** | Requisiti, due diligence, monitoraggio e obblighi per i fornitori | High |
| ID.AM | Hardware inventariato, **cloud e dataset no** | Inventario aggiornato con owner, classificazione, dipendenze, criticità | High |
| ID.RA | RA solo **dopo** incidenti o progetti | RA **periodici e event-driven** con metodo documentato | High |
| PR.AA | **MFA solo per gli admin** | MFA per **tutti**, revisione periodica degli accessi privilegiati | High |
| PR.DS | Backup sì, ma cifratura e test di restore **variabili** | Cifrare, definire retention, **testare il restore** | High |
| DE.CM | Log da alcuni sistemi, revisione **manuale** | **Centralizzare** i log e generare alert | Medium |
| RS.MA | Procedure IT generiche, **nessun playbook** di ricerca | Procedure di IR testate e percorsi di escalation | High |
| RC.RP | Ripristino possibile ma **priorità non chiare** | Priorità, responsabilità, **RTO, RPO**, esercitazioni | Medium |

- **Tier attuale: 2 — Risk Informed** (rischi discussi nelle riunioni, MFA/backup/log solo su alcuni sistemi, RA solo per alcuni progetti, fornitori non gestiti con un processo, comunicazione informale, procedure diverse tra laboratori).
- **Tier target: 3 — Repeatable.** Per arrivarci: policy organization-wide approvata · ruoli formali · inventari completi · stesso metodo di RA per tutti i sistemi · MFA e access review periodiche · requisiti standard per i fornitori · monitoraggio e reporting centralizzati · test dei piani di IR e DR · **metriche e management review**.

### 6.7 Esercizio d'aula: che Tier durante WannaCry?
*L'IT sapeva che alcune macchine non erano patchate; nessun inventario completo dei sistemi Windows; patching **manuale** "quando gli admin hanno tempo"; il team di sicurezza **aveva avvisato** il management; nessun processo organization-wide per prioritizzare le vulnerabilità. Il management chiede: "Come facevamo a non saperlo?"*

**Risposta ragionata:** il rischio era **noto** e comunicato al management (c'è consapevolezza → non è Tier 1 puro), ma **manca un approccio organization-wide**, formale e ripetibile → il profilo è quello del **Tier 2 – Risk Informed** (con tratti da Tier 1: patching ad hoc). Per migliorare, verso il Tier 3: policy formale di vulnerability/patch management, inventario completo, prioritizzazione organization-wide, ruoli definiti, metriche.

---

## 7. Framework Nazionale per la Cybersecurity e la Data Protection (Italia)

### 7.1 Obiettivi
- Portare la consapevolezza del rischio cyber **ai livelli più alti** del business, non più solo dei tecnici;
- far includere il rischio cyber nel risk management come **rischio economico**…
- …tenendo conto del **tessuto economico italiano**: il **69% del PIL** è prodotto dalle **PMI**, pochissime grandi imprese (~**0,1%**);
- creare qualcosa di **riconosciuto a livello internazionale**; migliorare la **condivisione di informazioni**; aumentare il **duty of care** nazionale;
- ***"non reinventare la ruota"*** → si parte da un framework riconosciuto: **NIST CSF**.

*(Sviluppato da **CIS-Sapienza** e **CINI Cybersecurity National Lab**.)*

### 7.2 ⭐ Cosa è e cosa non è
- ❌ **Non è uno standard** → **non è certificabile**!
- ✅ È uno strumento di **self-assessment**: permette di valutare la postura attuale (**current profile**) e definire quella desiderata (**target profile**);
- ✅ supporta la **gap analysis** e la definizione di una **roadmap** per colmare il gap.

### 7.3 Contestualizzazione
Il Framework si "personalizza" per un contesto specifico tramite una **contestualizzazione**:
1. **selezione delle Subcategory**;
2. definizione del **livello di priorità** per ogni subcategory selezionata;
3. definizione dei **livelli di maturità**…
4. …e dei **controlli** per raggiungerli.

Data una contestualizzazione si definiscono il **Current Profile** ("as is") e il **Target Profile** ("to be").

**Può essere definita per:** una singola organizzazione · un intero settore economico · gruppi per dimensione (**PMI**, grandi imprese) · settori regolati (PA, banche…) · infrastrutture critiche.

**Contestualizzazione per il GDPR:** il Framework integra **cybersecurity e data protection** (da qui il nome).

**Framework 2.0 — integrare nuovi requisiti (4 casi):**
1. **Perfect placement** — il requisito si colloca perfettamente su una o più subcategory;
2. **Partial placement** — si colloca parzialmente su una o più subcategory;
3. **Not possible placement** — serve una **nuova subcategory**;
4. **Not needed placement** — non serve collocarlo.

---

# PARTE B — IMPLEMENTAZIONE

## 8. ISO/IEC 27002:2022

- È lo standard **"compagno"** sui **controlli** di sicurezza: un set di riferimento di controlli generici con **guida all'implementazione**.
- Usabile all'interno di un ISMS ISO 27001, per implementare controlli comunemente accettati, o per sviluppare linee guida proprie.
- ⭐ *Se ISO 27001 dice **cosa** va gestito, ISO 27002 spiega **come** i controlli si possono capire e implementare.*
- ⚠️ **Non è certificabile**: la certificazione è su **27001**, non su 27002.

**Struttura 2022: 93 controlli in 4 temi** (riorganizzazione per semplificare):
| Tema | Contenuto | N° controlli* |
|---|---|---|
| **Organizational** | Governance, policy, fornitori, incident management, pratiche di gestione | 37 |
| **People** | Screening, awareness, formazione, responsabilità del personale | 8 |
| **Physical** | Protezione di strutture, apparecchiature e ambienti fisici | 14 |
| **Technological** | Controllo accessi, logging, malware, sviluppo sicuro, sicurezza di rete | 34 |

*\*Conteggi per tema: integrazione (le slide li mostrano solo in figura).* Confronta con la versione **2013** vista nel capitolo 01: 14 clausole, 35 categorie, **114** controlli.

### ⭐ Annex A di ISO 27001 vs ISO 27002
| **ISO 27001 Annex A** | **ISO 27002:2022** |
|---|---|
| **Catalogo** di obiettivi e controlli selezionabili nell'ISMS | **Guida dettagliata** all'implementazione, scopo e attributi degli **stessi 93 controlli** |
| **Normativo**, legato al processo di **risk treatment** | Traduce l'Annex A in **misure operative** |

## 9. NIST SP 800-53 rev. 5

### 9.1 Caratteristiche
- Le **Special Publications (SP)** sono report tecnici del NIST; la serie **SP 800** è il canale principale per le linee guida di sicurezza informatica.
- **SP 800-53** fornisce un **catalogo completo di controlli di sicurezza e privacy** per sistemi informativi e organizzazioni.
- Controlli **flessibili e personalizzabili** (*tailoring*) in base a missione, esigenze, tolleranza al rischio, ambiente.
- È un **catalogo di controlli e riferimento implementativo**, **non** uno standard di certificazione come ISO 27001.

**Obiettivi:**
1. catalogo di controlli per le **organizzazioni federali** USA;
2. processo per selezionare i controlli per proteggere missione, funzioni, immagine, reputazione, asset, persone, Stato da **attacchi, disastri, malfunzionamenti ed errori umani**;
3. metodologia per selezionare i controlli critici (**baseline**).

### 9.2 Concetti chiave
| Concetto | Significato |
|---|---|
| **Security controls** | Salvaguardie e contromisure per CIA |
| **Privacy controls** | Salvaguardie amministrative, tecniche e fisiche per i rischi privacy |
| **Control families** | Gruppi di controlli per tema |
| **Control enhancements** | Requisiti aggiuntivi che **rafforzano o estendono** un controllo base per ambienti a rischio più alto |
| **Tailoring** | Adattare i controlli a organizzazione, sistema, missione, tecnologia, profilo di rischio |

**Rev. 5:** integra security e privacy in **un unico catalogo**, organizzato in **20 famiglie**. Controlli **orientati ai risultati** e adattabili, non una checklist identica per tutti.

> 🔎 **Integrazione — le 20 famiglie di SP 800-53 rev.5:** AC Access Control · AT Awareness & Training · AU Audit & Accountability · CA Assessment, Authorization & Monitoring · CM Configuration Management · CP Contingency Planning · IA Identification & Authentication · IR Incident Response · MA Maintenance · MP Media Protection · PE Physical & Environmental · PL Planning · PM Program Management · PS Personnel Security · PT PII Processing & Transparency · RA Risk Assessment · SA System & Services Acquisition · SC System & Communications Protection · SI System & Information Integrity · SR Supply Chain Risk Management.

### 9.3 Struttura di un controllo
| Sezione | Descrizione |
|---|---|
| **Control** | Prescrive attività/azioni specifiche da parte dell'organizzazione o del sistema |
| **Supplemental guidance** (in rev.5 *Discussion*) | Informazioni aggiuntive **non prescrittive** |
| **Control enhancements** | Aggiungono funzionalità/specificità e/o **aumentano la forza** del controllo |
| **References** | Leggi, Executive Order, direttive, standard rilevanti |
| (Related controls, Priority & baseline allocation) | Controlli correlati; baseline in cui è incluso |

**Esempio — AU-3 Content of Audit Records:** il sistema genera record di audit che stabiliscono **che tipo** di evento, **quando**, **dove**, la **sorgente**, l'**esito** e l'**identità** dei soggetti coinvolti. Enhancement (1): informazioni aggiuntive; (2): gestione **centralizzata** del contenuto. Baseline: **LOW** AU-3 · **MOD** AU-3(1) · **HIGH** AU-3(1)(2).

### 9.4 Baseline (SP 800-53B)
- Documento compagno **SP 800-53B**: aiuta a **selezionare** i controlli appropriati.
- Le baseline sono il **punto di partenza** della selezione, scelte in base alla **categoria di sicurezza e livello di impatto** del sistema.
- **Tre baseline**: **low-impact**, **moderate-impact**, **high-impact**.
- **Limiti:** legate ai sistemi **federali** e alla legislazione USA (oltre 50 riferimenti); **molto complesse** e orientate agli operativi.

**Esempio:** web app interna di un'agenzia federale con dati sensibili non classificati; una violazione avrebbe impatto **serio ma non catastrofico** → categoria **Moderate** secondo **FIPS 199** → si sceglie la **baseline Moderate** (~**287** controlli ed enhancement).

## 10. CIS Controls v8.1

### 10.1 Il CIS
Il **Center for Internet Security** è una **non-profit** USA che sviluppa best practice con esperti di industria, governo e accademia. I **CIS Controls** sono:
- un insieme **prioritizzato** di azioni per rafforzare la postura;
- sviluppati da una **comunità globale**; passi **chiari e azionabili** contro le minacce più diffuse;
- ordinati per **efficacia e facilità di implementazione** → pratici per organizzazioni di **ogni dimensione**.

### 10.2 Principi di design
- **Offense informs defense** — controlli scelti e prioritizzati in base alla conoscenza **empirica** del comportamento degli attaccanti;
- **Focus and feasibility** — ogni salvaguardia è specifica e pratica, niente requisiti "nice-to-have" o teorici;
- **Measurable and aligned** — misurabili e allineati ad altri framework (NIST CSF, ISO 27001, OWASP, MITRE ATT&CK).

### 10.3 Struttura
- **18 controlli** di primo livello → **153 safeguard**, ognuna un **singolo requisito azionabile**;
- **Basic** (1–6): misure fondamentali · **Foundational** (7–16): pratiche più avanzate · **Organizational** (17–18): policy e processi;
- i controlli sono **numerati per priorità**.

> 🔎 **Integrazione — i 18 CIS Controls v8:** 1 Inventory of Enterprise Assets · 2 Inventory of Software Assets · 3 Data Protection · 4 Secure Configuration · 5 Account Management · 6 Access Control Management · 7 Continuous Vulnerability Management · 8 Audit Log Management · 9 Email & Web Browser Protections · 10 Malware Defenses · 11 Data Recovery · 12 Network Infrastructure Management · 13 Network Monitoring & Defense · 14 Security Awareness & Skills Training · 15 Service Provider Management · 16 Application Software Security · 17 Incident Response Management · 18 Penetration Testing.

### 10.4 ⭐ Implementation Groups (IG)
Le safeguard sono assegnate a gruppi in base a **dimensione, rischio e risorse**:
| IG | Per chi | Contenuto |
|---|---|---|
| **IG1** — *basic cyber hygiene* | **Tutte** le organizzazioni | ~**56** safeguard contro i vettori più comuni: inventario dispositivi e software (1–2), configurazione sicura (4), **MFA e least privilege** (5–6), **patch e vulnerability management** (7), backup e restore testati, logging di base, anti-malware, awareness (8–14) |
| **IG2** | Rischio più alto, ambienti più complessi | Aggiunge safeguard più avanzate |
| **IG3** | Rischio elevato, obblighi normativi | Set completo |

→ Principio **"start with IG1"**: sono i primi controlli da implementare.

### 10.5 Mapping e workflow
- I CIS Controls v8.1 sono **mappati** su NIST CSF 2.0, ISO 27001, PCI DSS, SOC 2, CMMC; la v8.1 aggiunge la funzione **Govern** per coerenza con CSF 2.0.
- Si implementano **una volta** e si usano i mapping per dimostrare l'allineamento a **più regimi**.

**Workflow consigliato:**
1. usare i CIS come **roadmap prioritizzata**: IG1 → IG2/IG3 secondo rischio e obblighi;
2. trattare ogni safeguard come **requisito misurabile con evidenza** (design + operatività), non come generica "buona pratica";
3. usare i Controls per **strutturare** la governance, poi "agganciare" NIST CSF, ISO 27001, NCF come **overlay** per il reporting.

**Benefici:** passi prioritizzati e azionabili · riduzione dell'attack surface · baseline minima di **cyber hygiene** · uso efficiente di risorse limitate · allineamento multi-framework · standard **"ragionevole"** riconosciuto, sempre più citato da **regolatori e assicuratori** come prova di **due diligence**.

## 11. ⭐ Esercizio: fermare WannaCry

**Rischio:** *"I sistemi Windows non patchati potrebbero essere sfruttati e causare una compromissione diffusa."* Un mese di tempo.

**Quali misure?**
| Misura | Sì/No | Perché |
|---|---|---|
| Processo **formale di patch management** | ✅ | Attacca direttamente la causa |
| **Asset inventory** | ✅ | Non puoi patchare ciò che non sai di avere |
| **Network segmentation** | ✅ | Limita la propagazione (WannaCry era un worm via SMB) |
| **Vulnerability scanning** | ✅ | Trova le macchine esposte |
| Nuovo logo aziendale | ❌ | Irrilevante |
| Presentazione annuale di sicurezza | ❌ (da sola) | Troppo generica e poco frequente per questo rischio |

**Cosa convincerebbe un auditor che il vulnerability scanning è davvero implementato?**
| Evidenza | Convincente? |
|---|---|
| "Abbiamo una policy di vulnerability management" | ❌ Prova il **design**, non l'operatività |
| "Il CISO dice che lo scanning viene fatto" | ❌ Dichiarazione, non evidenza |
| "Uno scanner è installato" | ❌ Installato ≠ usato |
| **"Report di scansione degli ultimi sei mesi"** | ✅ Prova l'**esecuzione** nel tempo |
| **"Evidenza che alcune vulnerabilità trovate sono state assegnate e risolte"** | ✅ Prova l'**efficacia** (il ciclo si chiude) |
| "Il vendor dice che lo scanner funziona" | ❌ Fonte non indipendente sull'uso effettivo |

> 💡 **Lezione chiave (anticipa il capitolo sull'audit):** un controllo esiste davvero solo se ci sono **evidenze operative** nel tempo, non documenti, dichiarazioni o strumenti installati.

**Template di valutazione di un controllo (esempio CM-8 *System Component Inventory*):**
| Campo | Esempio |
|---|---|
| **Control ID / Name / Text** | CM-8 — inventario dei componenti che rifletta accuratamente il sistema, includa tutti i componenti, senza duplicati, alla granularità necessaria |
| **Related controls** | CM-2, CM-7, SI-2, … |
| **Risk** | Sistemi Windows vulnerabili o non gestiti possono essere **sconosciuti** e quindi esclusi da patching e monitoraggio |
| **Security objective** | Inventario accurato, completo e aggiornato |
| **Implementation** | Inventario centralizzato di endpoint e server (hostname, IP, OS/versione, owner, location, criticità, **stato patch**); **discovery automatica** e riconciliazione con scansioni di rete e sistemi di endpoint management |
| **Responsible role** | IT Asset Manager, Infrastructure Team |
| **Priority** | High |
| **Evidence** | Inventario, report di discovery e di riconciliazione, record di endpoint management, verbali di revisione |
| **Coverage** | Partially covered |

## 12. E l'AI?
- I sistemi di AI introducono **nuovi asset e attack surface**: dati di training, modelli, prompt, interfacce di inferenza, plugin, supply chain dei modelli.
- I fallimenti dell'AI colpiscono non solo CIA ma anche **safety, fairness, privacy, trasparenza, diritti fondamentali**.
- I controlli tradizionali restano necessari ma **non bastano** contro **data poisoning, model extraction, prompt injection, adversarial examples**, comportamenti non sicuri.
- I framework di AI security combinano cybersecurity, privacy, safety, affidabilità, governance e principi di **responsible AI**. *(→ capitolo AI Governance)*

---

## 📝 Homework 1 e cosa il docente considera un ERRORE

**Scenario dell'homework:** maggio 2017, grande struttura sanitaria con 2.000 endpoint Windows, 80 server, sistemi clinici e amministrativi; IT centralizzato ma alcuni reparti gestiscono i propri sistemi; **nessun inventario completo**; patching **largamente manuale**; alcuni sistemi **non patchabili subito** per compatibilità/disponibilità; procedura di IR **mai testata** su larga scala. Arriva WannaCry. Il CIO chiede: *"Come è potuto succedere se abbiamo già policy e controlli di sicurezza?"*

**Consegna:** compilare un sottoinsieme (5–10) di controlli **CIS** *oppure* **NIST SP 800-53**, e un profilo **CSF 2.0** *oppure* **Framework Nazionale**, con un report: scenario + **assunzioni** → metodologia (controlli scelti, scale, evidenze) → valutazione dei controlli → valutazione del profilo → **key findings e raccomandazioni** (focus sui gap) → **risposta finale** alla domanda del CIO. Le cose più importanti: **assunzioni, rationale, risposta finale**.

### ⭐ Errori comuni segnalati dal docente (da evitare anche all'esame!)

| # | Errore | ❌ Esempio sbagliato | ✅ Come farlo bene |
|---|---|---|---|
| 1 | **Assunzioni troppo vaghe** | "La governance di sicurezza è incompleta"; "Il piano di IR è inefficace" | Assunzione precisa e verificabile: *"I sistemi dei reparti non sono nell'inventario centrale e vengono patchati in modo indipendente, senza reporting centrale di compliance"* |
| 2 | **Elencare controlli senza spiegare la scelta** | "Abbiamo scelto inventario, patch, backup e IR" | Spiegare la strategia: *"Le salvaguardie seguono la catena dell'incidente: identificare gli asset esposti, correggere le vulnerabilità, limitare la propagazione, supportare risposta e ripristino"* |
| 3 | **Il voto segue un'osservazione generica, non il requisito** | "I backup esistono → recupero isolato parzialmente implementato" | Spiegare: cosa **chiede** il requisito · cosa **esiste** nello scenario · quali elementi sono **soddisfatti** · quali **no** |
| 4 | **Scale usate senza definirle** | High/Medium/Low, Partial/Largely/Full, percentuali… senza criteri | Definire: *"Partially implemented = alcune attività richieste funzionano, ma copertura o esecuzione sono incomplete"*; *"High priority = affronta un'esposizione immediata o abilita altri miglioramenti urgenti"* |
| 5 | **Priorità senza sequenza** | Tutto "High", nessun ordine | Dire cosa **parte subito**, cosa **dipende** dall'inventario/ownership, cosa richiede **validazione clinica**, cosa va **in parallelo**, cosa richiede **risorse aggiuntive**. *"Tutti i gap sono importanti" ≠ "tutte le azioni partono insieme"* |
| 6 | ⚠️ **Tier trattati come livelli di maturità** | "Siamo al livello di maturità 2" | I Tier descrivono **rigore e integrazione** della gestione del rischio, **non** sono maturity score (errore definito *"wrong understanding of the course contents"*) |
| 7 | ⚠️⚠️ **Raccomandazioni troppo generiche** (errore fatto da **TUTTI**) | "Migliorare la governance", "Automatizzare il patching", "Segmentare la rete", "Testare l'IR" | Specificare **Azione · Scope · Ruolo responsabile · Scadenza · Evidenza di completamento**: *"Entro 90 giorni, IT Operations e i responsabili di reparto devono istituire un **registro condiviso delle eccezioni di patch**, con autorità di approvazione, misure compensative, date di scadenza e revisione mensile"* |

> 🎯 **Risposta modello alla domanda del CIO** ("come è potuto succedere se abbiamo policy e controlli?"): *avere policy e controlli non significa che siano **implementati, completi ed efficaci**. Mancava un inventario completo (non si sapeva quali macchine patchare), il patching era manuale e senza prioritizzazione organization-wide, le eccezioni (sistemi non patchabili) non erano gestite con misure compensative (es. segmentazione), e la risposta agli incidenti non era mai stata testata. La governance esisteva sulla carta (design) ma non nell'operatività (evidenze).*

---

## 📐 Schemi chiave

| Strumento | Tipo | Certificabile? | Struttura | Parola chiave |
|---|---|---|---|---|
| **ISO 27001:2022** | Standard / framework (management system) | ✅ **Sì** | Clausole 4–10 (PDCA) + **Annex A (93 controlli)** + SoA | ISMS |
| **ISO 27002:2022** | Guida ai controlli | ❌ | 93 controlli in 4 temi (Org/People/Physical/Tech) | *Come* |
| **NIST CSF 2.0** | Framework volontario | ❌ | Core (6 Functions → Categories → Subcategories → Informative Ref.) + Tiers (1–4) + Profiles | Govern + outcome |
| **Framework Nazionale (IT)** | Framework di self-assessment | ❌ | Basato su NIST CSF + contestualizzazione (priorità, maturità, controlli) | PMI, GDPR |
| **NIST SP 800-53 rev.5** | Catalogo di controlli | ❌ | 20 famiglie; baseline Low/Moderate/High (800-53B) | Tailoring |
| **CIS Controls v8.1** | Best practice prioritizzate | ❌ | 18 controlli, 153 safeguard, IG1/IG2/IG3 | Start with IG1 |

| Concetto | Da ricordare |
|---|---|
| Framework / standard / best practice | Guida / requisiti verificabili / azioni comprovate |
| PDCA | Plan (4-5-6) · Do (7-8) · Check (9) · Act (10) |
| SoA | Collega rischi ↔ controlli Annex A ↔ giustificazione ↔ stato di implementazione |
| CSF Functions | **GV**, ID, PR, DE, RS, RC |
| CSF Tiers | Partial → Risk Informed → Repeatable → Adaptive; **non sono maturità** |
| Profiles | Current vs Target → gap analysis |
| Evidenza di un controllo | Report operativi nel tempo + remediation effettiva (non policy, non dichiarazioni) |
| Raccomandazione corretta | Azione + scope + ruolo + scadenza + evidenza |

---

## ❓ Domande di autoverifica

1. Definisci *framework*, *standard* e *best practice* e colloca ISO 27001, ISO 27002, NIST CSF, Framework Nazionale, NIST SP 800-53 e CIS Controls nei livelli "framework" e "implementation". Quali sono certificabili?
2. Descrivi la struttura di ISO 27001:2022 (clausole 4–10 e relazione con il ciclo PDCA). Cos'è lo **Statement of Applicability** e cosa deve contenere? Un certificato ISO 27001 garantisce che tutti i sistemi siano patchati?
3. Elenca le **6 funzioni** del NIST CSF 2.0 con almeno due categorie ciascuna. Cosa sono **Profiles** e **Implementation Tiers**? Perché è sbagliato considerare i Tier come livelli di maturità?
4. In cosa il Framework Nazionale italiano differisce dal NIST CSF? Cos'è una **contestualizzazione** e per quali soggetti si può definire? Perché è stato pensato per le PMI?
5. Confronta NIST SP 800-53 (famiglie, enhancement, baseline) e CIS Controls (safeguard, Implementation Groups). Nel caso WannaCry, scegli 3 controlli, giustifica la scelta seguendo la "catena dell'incidente" e scrivi una raccomandazione **non generica** (azione, scope, ruolo, scadenza, evidenza).
