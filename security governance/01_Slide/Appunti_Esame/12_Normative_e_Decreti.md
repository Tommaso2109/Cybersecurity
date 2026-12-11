# Capitolo 12 — Normative e Decreti: NIS2, FISMA, Cybersecurity Act, D.Lgs. 138/2024

> **Fonte:** `20_5-regulations-short.pdf` (37 pag.; tabelle NIS vs NIS2 e settori lette dalle immagini)
> **Docente:** Alessandro Palma
> Collegamento: il capitolo 07 ha introdotto le **scadenze di notifica NIS2** e il ruolo di **ACN/CSIRT Italia**; il capitolo 08 i **framework** (ISO 27001, NIST CSF, SP 800-53, CIS); il capitolo 11 l'**AI Act**. Qui si chiude il cerchio: **da dove nasce l'obbligo** e come si traduce in framework e controlli.

---

## 🎯 Panoramica dell'argomento

Finora abbiamo trattato framework e standard come scelte dell'organizzazione. Ma molte organizzazioni **non sono libere** di scegliere: le **normative** (regolamenti e direttive UE, leggi USA) stabiliscono **cosa deve** essere protetto, quali rischi gestire, quali incidenti notificare e quali **sanzioni** si rischiano; i **decreti** e gli atti di esecuzione le rendono operative in una giurisdizione con tempi, soglie e "stato dell'arte". I framework diventano **strumenti** per soddisfare questi obblighi, non fonti di autorità. Il capitolo presenta la **stratificazione della governance** (regolamento → decreto → framework → controlli), la **NIS2** in dettaglio, **FISMA** (USA), il **Cybersecurity Act** (certificazione UE, EUCC) e gli esempi italiani di decreti (**D.Lgs. 138/2024**, D.Lgs. 65/2018).

---

## 1. ⭐ Definizioni

| Termine | Definizione | Obbligatorio? |
|---|---|---|
| **Regulation** (regolamento/normativa) | Norma giuridica adottata da un'autorità pubblica con **forza di legge** nella sua giurisdizione. I regolatori possono **monitorare** e far rispettare con **sanzioni**, penali o misure correttive | ✅ **Sì** |
| **Framework / Norm** | Modello di riferimento condiviso che fissa caratteristiche, criteri o pratiche concordate in un campo, sviluppato di solito per **consenso** tra gli stakeholder, **non imposto per legge**. Le *norme* sono standard che codificano best practice **legalmente riconosciute** e forniscono un linguaggio comune per valutare qualità, sicurezza, interoperabilità | ❌ (volontario, salvo richiamo di legge) |
| **Decree** (decreto) | Atto ufficiale emesso da un organo con **potere giuridico** (governo, capo di Stato, autorità pubblica, tribunale). A seconda del sistema giuridico può essere una regola vincolante con forza di legge, una decisione amministrativa o una sentenza | ✅ (se vincolante) |

**Perché se ne parla:**
- framework e standard danno una roadmap per valutare, migliorare e comunicare la postura (già visto);
- → le **normative** definiscono **cosa** va protetto, **quali rischi** vanno gestiti e le **conseguenze legali** del fallimento, ma **raramente prescrivono** un set dettagliato di controlli tecnici;
- → i **decreti** specificano i requisiti concordati in un governo o giurisdizione;
- → le organizzazioni adottano **framework e standard riconosciuti** per **tradurre** gli obblighi legali in policy, processi e controlli tecnici **verificabili e migliorabili**.

## 2. ⭐ La governance a strati

| Livello | Domanda | Esempi |
|---|---|---|
| **Regulation** | ***Cosa deve essere raggiunto?*** (obblighi giuridicamente vincolanti) | NIS2, FISMA, DORA, GDPR, Cybersecurity Act, AI Act |
| **Decree** | ***Come l'atto giuridico diventa operativo in una giurisdizione?*** (livello di operativizzazione legale) | D.Lgs. 138/2024, misure d'urgenza del governo, atti ministeriali |
| **Framework** | ***Come organizziamo e gestiamo il lavoro?*** | ISO 27001, ISO 15408, ETSI EN 303 645, NIST CSF, Framework Nazionale |
| **Controls** | ***Cosa implementiamo concretamente?*** | ISO 27002, NIST SP 800-53, CIS Controls |

**⭐ Mappa completa normativa → implementazione:**
| Normativa | Decreto di attuazione | Norma/standard | Framework | Implementazione |
|---|---|---|---|---|
| **GDPR** (Reg. UE 2016/679) | **Nessun recepimento**: il regolamento si applica **direttamente** (in Italia c'è comunque il D.Lgs. 101/2018 di adeguamento) | ISO/IEC 27701 | NIST Privacy Framework | Controlli privacy di NIST SP 800-53 rev.5 |
| **NIS2** (Dir. UE 2022/2555) | **Italia: D.Lgs. 138/2024**; ogni Stato membro ha la sua legge di recepimento | ISO/IEC 27001 | NIST CSF 2.0 | CIS Controls v8.1 |
| **DORA** (Reg. UE 2022/2554) | Nessun recepimento (si applica direttamente) | ISO 27001, ISO 27005 | NIST CSF 2.0 | CIS Controls + processi specifici DORA (incident reporting, **resilience testing**, rischio ICT di terze parti) |
| **Cybersecurity Act** (Reg. UE 2019/881) | Nessun recepimento | **ISO/IEC 15408** (Common Criteria) | CCRA e metodologia Common Criteria | SFR (*Security Functional Requirements*) e SAR (*Security Assurance Requirements*) |
| **Cyber Resilience Act – CRA** (Reg. UE 2024/2847) | Nessun recepimento | **ETSI EN 303 645** (baseline IoT consumer) | NIST SSDF | OWASP ASVS, processi di gestione delle vulnerabilità |
| **AI Act** (Reg. UE 2024/1689) | Nessun recepimento | ISO/IEC 42001, ISO/IEC 23894 | NIST AI RMF | OWASP Top 10 for LLM… |

> 💡 **Regolamento vs Direttiva UE (chiave per capire la tabella):** un **regolamento** (GDPR, DORA, Cybersecurity Act, CRA, AI Act) è **direttamente applicabile** in tutti gli Stati membri; una **direttiva** (NIS, NIS2) fissa obiettivi che ogni Stato deve **recepire** con una propria legge nazionale (in Italia un **decreto legislativo**). Per questo NIS2 ha un decreto di attuazione e gli altri no.

> 💡 **In parole semplici:** la normativa è il "cosa" scritto dal legislatore ("proteggi i servizi essenziali e notifica gli incidenti gravi"); il decreto è il "come, qui da noi" ("entro queste scadenze, registrandoti presso ACN"); il framework è "come organizzarsi" (NIST CSF); i controlli sono il "con cosa" (MFA, backup, patch).

---

## 3. Perché le normative contano

- Trasformano la sicurezza da **scelta tecnica** a **obbligo legale e di governance**.
- Definiscono **chi è responsabile**, **quali entità** sono coperte, **quali controlli** ci si aspetta, **come notificare** gli incidenti.
- Sono **vincolanti**: creano obblighi, enforcement e possibili **sanzioni**.
- Spingono a passare da pratiche **ad hoc** a programmi strutturati di **risk management e resilienza**.

**Normative principali del corso:**
- **NIS2** — regime di cybersecurity UE ampio, su **18 settori** critici;
- **FISMA** — programmi di sicurezza delle **agenzie federali USA**, fortemente basato sugli standard **NIST**;
- **DORA** (specifica di dominio) — **resilienza operativa digitale** del **settore finanziario** UE.

---

## 4. ⭐ NIS2 — Direttiva (UE) 2022/2555

### 4.1 Da NIS a NIS2
- La **Direttiva NIS (UE) 2016/1148** è stata la **prima** legislazione UE sulla cybersecurity: mirava a un livello comune elevato di sicurezza di reti e sistemi informativi, migliorando le capacità degli Stati, la cooperazione e gli obblighi per **operatori di servizi essenziali** e **fornitori di servizi digitali**.
- La sua attuazione si è rivelata **frammentata** tra gli Stati (scope, vigilanza, requisiti, enforcement diversi).
- Con minacce crescenti, digitalizzazione e dipendenze dalla **supply chain**, l'UE ha introdotto la **NIS2**: più settori, obblighi di sicurezza e notifica più forti, enforcement più armonizzato.

### 4.2 ⭐ NIS vs NIS2
| Dimensione | **NIS** | **NIS2** |
|---|---|---|
| **Scope** | Limitata a servizi essenziali e fornitori di servizi digitali | **Estesa** ad altri settori industriali |
| **Classificazione delle entità** | Operatori di servizi essenziali | **Entità essenziali** e **entità importanti** |
| **Requisiti di sicurezza** | Generici | **Ampliati** |
| **Supply chain** ⚠️ | **Nessun** requisito specifico | Requisiti **specifici** sulla supply chain |
| **Notifica degli incidenti** | Generica, per incidenti con impatto sostanziale | **Dettagliata**, entro **scadenze precise** |
| **Sanzioni** | Variabili, a discrezione degli Stati | Enforcement **uniforme** tramite ordini e sanzioni |
| **Responsabilità del top management** ⚠️ | Gli organi di gestione **non** sono responsabili | Gli organi di gestione **sono responsabili**; i manager hanno **responsabilità personale** |
| **Collaborazione** | Generica tra Stati e CSIRT | **Obbligo** di condivisione delle informazioni con **ENISA** ed **EU-CyCLONe** |

*(Le due righe evidenziate nella slide sono **supply chain** e **responsabilità del management**: le novità più importanti.)*

### 4.3 Caratteristiche
- È la legislazione UE di cybersecurity **più completa** finora: **18 settori**, **oltre 180.000 aziende**.
- Scopo: stabilire una **baseline** di misure di sicurezza, mitigare il rischio di attacchi, migliorare la cybersecurity complessiva dell'UE.
- Collega **resilienza, governance, sicurezza della supply chain e incident response** in un unico modello.
- Riflette l'idea che la cybersecurity è un tema **strategico** per servizi essenziali, supply chain ed economia digitale.

### 4.4 ⭐ Settori
| **Settori ad alta criticità** (Annex I) | **Altri settori critici** (Annex II) |
|---|---|
| Energia · Trasporti · Banche · Infrastrutture dei mercati finanziari · Sanità · Acqua potabile · Acque reflue · Infrastrutture digitali · Gestione dei servizi ICT (B2B) · **Pubblica amministrazione** · **Spazio** | Servizi postali e di corriere · Gestione dei rifiuti · Sostanze chimiche · Alimentare · Fabbricazione (incl. **dispositivi medici**) · **Fornitori digitali** · **Organizzazioni di ricerca** |

### 4.5 ⭐ Entità essenziali e importanti
NIS2 distingue due categorie con **conseguenze di vigilanza diverse** ma obblighi di sicurezza **sostanzialmente simili**:

| | **Entità essenziali** | **Entità importanti** |
|---|---|---|
| Chi | **Grandi** imprese ad **alta criticità** (almeno **250 dipendenti**) | Imprese **medie** (almeno **50 dipendenti**) nei settori ad alta criticità, o grandi imprese che non rientrano tra le essenziali (es. settori Annex II) |
| Vigilanza | Più intensa (anche **ex ante**) | Più leggera (tipicamente **ex post**) |
| **Sanzioni massime** | **10 milioni €** o **2%** del fatturato annuo mondiale (il maggiore) | **7 milioni €** o **1,4%** del fatturato annuo mondiale (il maggiore) |

> ⚠️ Nella slide la sanzione per le entità importanti è scritta "1,7 milioni €": nel testo della Direttiva (art. 34) il massimo è **7 milioni €** o 1,4%. All'esame cita il valore della Direttiva, segnalando la differenza se necessario.

La classificazione conta perché determina **l'intensità della vigilanza** e l'**approccio di enforcement**.

### 4.6 ⭐ Responsabilità del management
- NIS2 rende gli **organi di gestione responsabili** di **approvare e supervisionare** le misure di gestione del rischio cyber.
- La cybersecurity **non è più solo una questione IT**: è una responsabilità **del board e del vertice esecutivo** *(→ collegamento diretto con il "tone at the top" di COSO e la Leadership della clausola 5 di ISO 27001)*.

### 4.7 ⭐ Cosa significa NIS2 per le organizzazioni
**A) Misure di gestione del rischio cyber** — tecniche, operative e organizzative, **appropriate e proporzionate**:
- **analisi dei rischi** e **policy di sicurezza** dei sistemi informativi;
- **gestione degli incidenti** (prevenzione, rilevamento, risposta);
- **business continuity** e gestione delle crisi (backup, disaster recovery);
- **sicurezza della supply chain** (considerare le vulnerabilità dei fornitori);
- sicurezza nell'acquisizione, sviluppo e manutenzione; **gestione e divulgazione delle vulnerabilità**;
- **valutazioni periodiche dell'efficacia** delle misure (es. postura "stato dell'arte");
- **crittografia** e cifratura dove opportuno;
- **igiene informatica di base** e **formazione**;
- **MFA** o autenticazione continua.

> ⭐ *NIS2 si aspetta un **programma completo di gestione del rischio**, non controlli di sicurezza isolati.*

**B) Obblighi di notifica degli incidenti significativi:**
| Scadenza | Documento |
|---|---|
| **Entro 24 ore** | **Early warning** (preallarme) |
| **Entro 72 ore** | **Incident notification** (notifica con prima valutazione) |
| **Entro 1 mese** | **Final report** (o report sui progressi se l'incidente è ancora in corso) |

Destinatari: **CSIRT** o **autorità competente**, e se necessario i **destinatari dei servizi**.

> **Incidente significativo:** se causa o può causare **grave interruzione operativa** o **perdita finanziaria**, oppure **danni materiali o immateriali considerevoli** ad altri.

*(Dettaglio del contenuto di ciascuna notifica nel capitolo 07, §10.2.)*

---

## 5. ⭐ FISMA (USA)

**Federal Information Security Management Act** (oggi *Modernization Act*): Titolo III dell'**E-Government Act** firmato dal Presidente USA (2002). Richiede che:
> *ogni agenzia federale sviluppi, documenti e implementi un **programma di sicurezza a livello di agenzia** per tutte le informazioni e i sistemi che supportano asset e processi dell'agenzia, **inclusi quelli forniti o gestiti da altre agenzie, contractor o terze parti**.*

**Progetto di implementazione:** Step 1 — sviluppo di **standard e linee guida** (2003–2012+); Step 2 — **strumenti** di implementazione e valutazione.

**Le 7 fasi chiave:**
1. **Risk assessment & planning**
2. **Selezione dei controlli** di sicurezza
3. **Implementazione** dei controlli
4. **Monitoraggio continuo**
5. **Certification & Accreditation**
6. **Incident response**
7. **Reporting e documentazione** continui

**L'ecosistema documentale NIST per FISMA:**
| Documento | Contenuto |
|---|---|
| SP 800-18 | Guida ai **piani di sicurezza** dei sistemi federali |
| **SP 800-30** | Guida al **risk management** / risk assessment |
| **SP 800-37** | Applicare il **Risk Management Framework (RMF)** ai sistemi federali (approccio di ciclo di vita) |
| SP 800-39 | Gestire il rischio a livello di organizzazione, missione e sistema |
| **SP 800-53** | **Controlli di sicurezza e privacy** (cap. 08) |
| SP 800-53A | Guida alla **valutazione** dei controlli |
| SP 800-59 | Identificare un sistema come **National Security System** |
| SP 800-60 | Mappare tipi di informazioni e sistemi sulle **categorie di sicurezza** |
| SP 800-128 | **Configuration management** orientato alla sicurezza |
| SP 800-137 | **Monitoraggio continuo** della sicurezza |

**⭐ Gli standard FIPS (due documenti di meno di 10 pagine):**
| Standard | Contenuto |
|---|---|
| **FIPS 199** | *Standards for Security Categorization*: definisce l'**impatto potenziale** su organizzazioni e persone in caso di perdita di **C, I o A**, su **3 livelli** (**low, moderate, high**) |
| **FIPS 200** | *Minimum Security Requirements*: tutte le agenzie con dati federali devono avere sistemi certificati secondo **SP 800-53**, con i profili **low, moderate, high** rispetto alle baseline |

> 💡 **La catena FISMA:** FIPS 199 **categorizza** il sistema (low/moderate/high) → FIPS 200 impone i **requisiti minimi** → SP 800-53B fornisce la **baseline** di controlli corrispondente → SP 800-53A li **valuta** → SP 800-137 li **monitora** nel tempo. *(Esempio del cap. 08: web app "Moderate" → baseline Moderate di ~287 controlli.)*

---

## 6. ⭐ Cybersecurity Act — Regolamento (UE) 2019/881

### 6.1 Cos'è
- Regolamento UE che stabilisce un **mandato rafforzato per ENISA** e un **quadro europeo di certificazione della cybersecurity** per **prodotti, servizi e processi ICT**.
- Obiettivi: migliorare il mercato interno aumentando **cybersecurity, resilienza e fiducia**, ed evitare la **frammentazione** dovuta a schemi di certificazione nazionali divergenti.
- Non pregiudica le competenze degli Stati su sicurezza pubblica, difesa, sicurezza nazionale e diritto penale.
- **Direttamente applicabile**; in vigore dal **27 giugno 2019**, alcune disposizioni sulla certificazione dal **giugno 2021**.

### 6.2 I due pilastri
| Pilastro | Contenuto |
|---|---|
| **1. Mandato e compiti di ENISA** | ENISA riceve un **mandato permanente** e un ruolo ampliato come **centro di competenza UE** per la cybersecurity: supporto agli Stati e alle istituzioni, capacity building, awareness, consulenza tecnica, supporto all'attuazione delle politiche UE (NIS, certificazione…); prepara il terreno tecnico per gli schemi, mantiene un **registro pubblico dei certificati** |
| **2. Quadro europeo di certificazione** | Requisiti, procedure, ruoli delle **autorità nazionali di certificazione**, **livelli di assurance** |

### 6.3 Il quadro di certificazione
- Attesta che prodotti, servizi e processi ICT rispettino requisiti di sicurezza che proteggono **disponibilità, autenticità, integrità e riservatezza** lungo il ciclo di vita.
- Gli schemi sono adottati **a livello UE** e **riconosciuti in tutti gli Stati** → si **certifica una volta** e si usa il certificato in tutta l'Unione (meno frammentazione e audit duplicati).
- ⚠️ La certificazione è, di base, **volontaria**, salvo che una legge UE o nazionale renda **obbligatorio** uno schema per certi prodotti o settori.
- Leggi future e settoriali (es. **Cyber Resilience Act**) richiamano gli schemi del Cybersecurity Act per dare **presunzione di conformità** o imporre la certificazione.

**Ogni schema definisce:** categorie di prodotti/servizi · requisiti applicabili (standard/specifiche) · tipo di valutazione (**autovalutazione** vs **terza parte**) · **livelli di assurance**.

**⭐ Livelli di assurance:** **basic**, **substantial**, **high** → indicano **profondità e rigore** della valutazione; livelli più alti = test più severi e maggiore fiducia.

**Primo schema adottato: EUCC** (*European Common Criteria-based scheme*), basato su **ISO/IEC 15408** (Common Criteria) e **ISO/IEC 18045** (metodologia di valutazione); si applica a molti prodotti ICT: sistemi operativi, firewall, router, IDS/IPS, storage cifrati, smart card…

### 6.4 Implicazioni per la governance
- Introduce un **vocabolario armonizzato di assurance** e una "cassetta degli attrezzi" di certificazione che board, CISO e regolatori possono usare per valutare i prodotti ICT nei sistemi critici.
- Chi progetta o acquista soluzioni ICT deve **monitorare gli schemi UE** esistenti per il proprio stack (EUCC, futuri schemi cloud, 5G, servizi di sicurezza gestiti) e allineare **procurement e risk management**.
- La certificazione diventa uno strumento in più per dimostrare che controlli tecnici e sviluppo sicuro non sono solo implementati ma **valutati in modo indipendente** secondo uno standard UE *(→ collegamento con l'assurance del capitolo 09)*.

---

## 7. Dai regolamenti ai decreti

### 7.1 ⭐ La nozione di decreto
> Un **decreto** è un atto **formale e autoritativo** di un'autorità competente (governo, ministro, presidente, tribunale, agenzia) con **effetto giuridico vincolante**, che **attua o specifica** come applicare leggi di livello superiore. Fa parte del livello delle **norme secondarie**: traduce principi astratti (costituzione, leggi, regolamenti, direttive) in **regole operative dettagliate**.

**⭐ Tipi di decreto (ordinamento italiano):**
| Tipo | Caratteristiche | Esempi |
|---|---|---|
| **Decreto legislativo** (D.Lgs.) | Atto del Governo **con forza di legge**, emanato su **delega del Parlamento** (**art. 76 Cost.**); usato per **recepire le direttive UE** | NIS → **D.Lgs. 65/2018**; NIS2 → **D.Lgs. 138/2024**; adeguamento GDPR → **D.Lgs. 101/2018** |
| **Decreto-legge** (D.L.) | Atto d'**urgenza** con forza di legge, in casi straordinari di necessità e urgenza (**art. 77 Cost.**); va **convertito in legge** dal Parlamento **entro 60 giorni**, altrimenti perde efficacia | — |
| **Decreto presidenziale** (DPR / regolamenti) | Norme **immediatamente sotto la legge**, adottate da Governo o ministri per regole attuative di dettaglio, requisiti tecnici, procedure, modulistica | — |
| **Atti UE "simili a decreti"** | **Regolamenti di esecuzione** e **atti delegati** che specificano nel dettaglio tecnico come applicare i regolamenti UE | **Reg. di esecuzione (UE) 2024/482** (EUCC); RTS/ITS di DORA; atti delegati del CRA |

### 7.2 Perché conta
- Regolamenti e direttive fissano **obblighi di alto livello** → decreti, regolamenti di esecuzione e standard tecnici li traducono in **requisiti concreti e vincolanti** per paesi o settori.
- ⚠️ *La governance non può semplicemente scegliere ISO/NIST/CIS e considerarsi a posto*: board e CISO devono garantire che i framework scelti siano **allineati ai decreti nazionali vincolanti**, ai regolamenti di esecuzione e alle linee guida dei supervisori.

### 7.3 ⭐ Esempio 1: NIS2 → D.Lgs. 4 settembre 2024, n. 138
- NIS2 è una **direttiva**: ciò che **vincola davvero** le entità italiane è il **D.Lgs. 138/2024**, che la recepisce.
- Il decreto:
  - definisce **entità essenziali vs importanti**, procedure di **registrazione**, **scadenze** per adottare misure di gestione del rischio e notifica, **vigilanza e sanzioni**;
  - conferma **ACN** come **autorità competente** e **punto di contatto unico**, e **CSIRT Italia** (dentro ACN) come CSIRT nazionale.
- ACN emana poi **"determinazioni"** e linee guida **vincolanti** che dettagliano misure e attuazione, e che si possono **aggiornare senza modificare il decreto**.
- ⭐ *In Italia non basta dire "seguiamo ISO 27001": bisogna implementare lo **specifico regime** di gestione del rischio e di notifica prescritto da ACN, e **mappare il proprio framework** su quei requisiti legali.*

### 7.4 Esempio storico: D.Lgs. 18 maggio 2018, n. 65 (vecchia NIS)
- Ha recepito la prima **Direttiva NIS (UE) 2016/1148**, creando l'architettura iniziale: autorità nazionali competenti, obblighi di notifica degli incidenti, vigilanza settoriale.
- NIS2 e il D.Lgs. 138/2024 l'hanno **sostituito ed esteso** → mostra come i decreti **evolvono e inaspriscono** i requisiti nel tempo.
- *La governance è **path-dependent**: i decreti evolvono, ma restano la **lente** attraverso cui si applicano i framework.*

### 7.5 Esempio 3: Cybersecurity Act → Reg. di esecuzione (UE) 2024/482 (EUCC)
- Il Cybersecurity Act diventa operativo tramite il **Regolamento di esecuzione (UE) 2024/482** della Commissione, che fissa le regole dello schema **EUCC**.
- Definisce: **scope** (prodotti ICT, documentazione, protection profile), **livelli di assurance**, ruoli e obblighi di autorità nazionali, organismi di certificazione e laboratori.
- Stabilisce che gli **schemi nazionali** nello stesso ambito **cessano di produrre effetti 12 mesi** dopo la sua entrata in vigore.
- ⭐ *Chi si basa sulla certificazione di prodotto non può restare indefinitamente sugli schemi nazionali: architettura e procurement devono passare a prodotti e processi **allineati a EUCC**.*

### 7.6 ⭐ Implicazioni: la libertà è "strutturata"
Board e CISO **non possono scegliere liberamente** framework e baseline: devono **partire dai decreti vincolanti** e usare i framework come **strumenti** per adempiere agli obblighi. Gli strumenti giuridici vincolano:
- **quali entità** sono nello scope e come si **registrano** (decreti NIS2);
- **quali incidenti/vulnerabilità** vanno notificati, **con che rapidità** e in che **formato** (RTS/ITS di DORA, **art. 14 CRA**, linee guida FISMA);
- come si definiscono **certificazione** e **"stato dell'arte"** (atti di esecuzione del Cybersecurity Act/EUCC).

> 💡 **In parole semplici:** prima della normativa, il CISO sceglie il framework che preferisce come si sceglie una dieta. Con la normativa, è come avere una prescrizione medica: i framework restano gli "strumenti di cucina", ma il menu minimo e gli orari dei pasti (scadenze di notifica, misure obbligatorie) li decide il medico (legislatore e ACN).

---

## 8. Nota su GDPR e DORA
Lo schema della lezione cita **GDPR** e **DORA** tra le normative principali (nella versione "short" delle slide non c'è una sezione dedicata). Da ricordare almeno quanto riportato nelle slide:
- **GDPR** (Reg. UE 2016/679): **direttamente applicabile**; riferimenti: ISO/IEC 27701, NIST Privacy Framework, controlli privacy di SP 800-53; in Italia adeguamento con **D.Lgs. 101/2018**. Il **Framework Nazionale** italiano ha una **contestualizzazione GDPR** (cap. 08).
- **DORA** (Reg. UE 2022/2554): **resilienza operativa digitale** del settore **finanziario**; direttamente applicabile; specificato da **RTS/ITS** (norme tecniche di regolamentazione e attuazione); richiede processi specifici per **incident reporting**, **resilience testing** e **rischio ICT di terze parti**.

---

## 📐 Schemi chiave

```
REGULATION  (cosa deve essere raggiunto)      NIS2 · FISMA · DORA · GDPR · CSA · CRA · AI Act
     ▼
DECREE      (come diventa operativo qui)      D.Lgs. 138/2024 · determinazioni ACN · Reg. esec. 2024/482
     ▼
FRAMEWORK   (come organizziamo il lavoro)     ISO 27001 · NIST CSF · Framework Nazionale · ISO 15408
     ▼
CONTROLS    (cosa implementiamo)              ISO 27002 · NIST SP 800-53 · CIS Controls
```

| Concetto | Da ricordare |
|---|---|
| Regulation / Framework / Decree | Forza di legge e sanzioni / consenso volontario / atto vincolante che rende operativa la legge |
| Regolamento vs Direttiva UE | Direttamente applicabile vs da **recepire** (in Italia con D.Lgs.) |
| NIS2 | Dir. 2022/2555; 18 settori; >180k aziende; essenziali (≥250 dip.) vs importanti (≥50 dip.) |
| Novità NIS2 | **Supply chain** + **responsabilità personale del management** + scadenze di notifica + enforcement uniforme |
| Sanzioni NIS2 | Essenziali: 10 M€ o 2% · Importanti: 7 M€ o 1,4% (slide: "1,7 M€") |
| Notifica NIS2 | **24h** early warning · **72h** notification · **1 mese** final report |
| FISMA | E-Government Act Tit. III; programma di sicurezza per ogni agenzia federale (anche fornitori); 7 fasi; SP 800-x |
| FIPS 199 / 200 | Categorizzazione low/moderate/high / requisiti minimi → baseline SP 800-53 |
| Cybersecurity Act | Reg. 2019/881; mandato permanente ENISA + certificazione UE (volontaria di base); livelli basic/substantial/high; **EUCC** (ISO 15408/18045) |
| Decreti italiani | D.Lgs. (art. 76 Cost., recepimento), D.L. (art. 77, conversione in 60 giorni), DPR |
| Esempi | D.Lgs. 65/2018 (NIS) → **D.Lgs. 138/2024** (NIS2, ACN); D.Lgs. 101/2018 (GDPR); Reg. 2024/482 (EUCC, schemi nazionali stop dopo 12 mesi) |
| Takeaway | I framework sono **strumenti**, non fonti di autorità: si adattano ai decreti, non viceversa |

---

## ❓ Domande di autoverifica

1. Distingui **regulation**, **framework/norm** e **decree**. Descrivi la governance a strati (regolamento → decreto → framework → controlli) con la domanda a cui risponde ciascun livello e un esempio per livello. Perché NIS2 ha un decreto di recepimento e il GDPR no?
2. Quali sono le principali differenze tra **NIS** e **NIS2**? Spiega in particolare le novità su supply chain e responsabilità del management, e perché la NIS2 si aspetta un "programma completo" e non controlli isolati.
3. Come distingue NIS2 tra **entità essenziali** e **importanti** (dimensioni, settori, vigilanza, sanzioni)? Elenca le misure di gestione del rischio richieste e le scadenze di notifica di un incidente significativo. Quando un incidente è "significativo"?
4. Cos'è **FISMA** e a chi si applica? Descrivi le sue fasi e il ruolo di **FIPS 199**, **FIPS 200** e della serie **NIST SP 800** (in particolare 800-30, 800-37, 800-53, 800-137).
5. Descrivi i due pilastri del **Cybersecurity Act**, i livelli di assurance e lo schema **EUCC**. Poi spiega, con gli esempi del **D.Lgs. 138/2024** e del **Reg. di esecuzione 2024/482**, perché *"in Italia non basta dire che seguiamo ISO 27001"*.
