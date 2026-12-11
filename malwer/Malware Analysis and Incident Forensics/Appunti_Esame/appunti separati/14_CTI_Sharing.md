# Capitolo 14 — Condivisione della Cyber Threat Intelligence *(solo MAIF)*

<p class="footer-src">Fonti: slide <em>MAIF-04-CTI_sharing</em> · Lezione del 26/11 (CTI Sharing) · Prof. L. Querzoni</p>

## Panoramica dell'argomento

Un'organizzazione da sola vede solo gli attacchi che ha subito. Condividendo intelligence con altre (aziende dello stesso settore, ISAC, CSIRT nazionali) può **anticipare** attacchi già visti altrove. La condivisione però si scontra con **incentivi** sfavorevoli (ammettere un incidente danneggia la reputazione, e i concorrenti non vogliono aiutarsi), che leggi come la **direttiva NIS** cercano di superare. Inoltre servono **standard** comuni per rappresentare (**STIX**) e trasportare (**TAXII**) l'intelligence in modo automatizzabile, e **tassonomie** condivise (**CAPEC**, **MITRE ATT&CK**). Questo capitolo copre modelli di condivisione, STIX 2.x, TAXII 2.x e le tassonomie.

---

## 1. Perché e come condividere

### 1.1 Definizione e obiettivi

La **condivisione dell'intelligence** è la pratica di condividere CTI, vulnerabilità, configurazioni, best practice, conoscenze e suggerimenti con una **comunità esterna** più ampia.

- **Obiettivo**: migliorare la sicurezza della **singola organizzazione** e quella **dell'intera comunità**.
- **Per le aziende**: un grande flusso di informazioni che può essere **molto mirato** sulla propria infrastruttura, sui sistemi e sul software.
- **Per la comunità**: l'intelligence, le conoscenze e l'esperienza messe in comune permettono una difesa **molto più efficace**.

```
     (1) l'attaccante colpisce B   (2) B condivide con l'ISAC/CSIRT   (3) l'ISAC elabora e distribuisce
 👹 ──► Company B ──────────────► [ ISAC / CSIRT ] ──────────────► Company A, C, D, E
                                                     (4) C, se attaccata, è già 🛡 pronta
```

### 1.2 Fonti di intelligence esterna e problema degli incentivi

- Un'organizzazione **simile** alla tua (stesso settore, stessa tecnologia) sarebbe la fonte migliore: le stesse minacce la colpiscono. Ma spesso è un **concorrente**, e l'incentivo a condividere informazioni utili con lui è debole.
- I **fornitori commerciali** di CTI fanno questo di mestiere, ma i loro dati sono **generici**.
- Le fonti **giornalistiche** sono gratuite, ma non sai quanto un'informazione ti serva finché non la usi.
- **Condividere un incidente equivale ad ammettere di non essersi saputi proteggere**: danno reputazionale, possibili conseguenze legali, valori sensibili (IP interni, utenti, diritti di accesso) da **sanificare**. Le aziende hanno come missione primaria fare profitto, quindi condividere spontaneamente non conviene.
- **Soluzione**: **obblighi legislativi** e **comunità di fiducia**. Esempio: il settore bancario. Le banche sono concorrenti sul mercato, ma vittime delle **stesse organizzazioni criminali**, quindi non hanno motivo di non cooperare. Da collaborazioni "fatte in casa" sono nati i **CERT di settore** e gli **ISAC**.

### 1.3 Obblighi legislativi: la direttiva NIS

- La **direttiva europea NIS** (*Network and Information Security*, oggi **NIS2**) obbliga gli **Operatori di Servizi Essenziali** e i **Fornitori di Servizi Digitali** a **notificare** gli incidenti significativi all'**Autorità Competente** o al **CSIRT** nazionale. In Italia il CSIRT Italia fa capo all'**ACN** (Agenzia per la Cybersicurezza Nazionale), e la notifica è poco più che compilare un modulo, per abbattere le barriere.
- Gli altri soggetti possono fare **notifiche volontarie**.
- In cambio, autorità e CSIRT condividono con la comunità informazioni **sanificate e anonimizzate** (misure difensive, rischi, incidenti) e coordinano la risposta. Va garantito il **trattamento dei dati personali** (privacy).

### 1.4 Modelli di condivisione

| | **Centralizzato** (Hub & Spoke / Subscriber) | **Diretto** (Peer-to-Peer) |
|---|---|---|
| Funzionamento | Un **hub centrale** (ISAC, CSIRT nazionale) raccoglie, analizza e redistribuisce | Accordi **punto a punto** tra organizzazioni |
| Vantaggi | **Arricchimento** dei dati e analisi aggiuntiva; analisi dei **macro-trend**; applicazione di regole e accordi; **anonimizzazione e pulizia dei dati**; **bassi costi tecnici** per i nuovi partecipanti | Progettato per **efficienza e velocità**; **requisiti di fiducia minori** (solo verso il partner) |
| Svantaggi | Richiede **fiducia diffusa** verso l'hub: per un CSIRT nazionale è la fiducia "di default" nel proprio governo, per le comunità di settore è già esistente | Richiede **operazioni di sharing mature e sofisticate**. **Difficile da scalare**, adatto alla condivisione ad hoc |
| Uso tipico | Comunità nazionali o di settore | Le organizzazioni mature preferiscono **partnership private e personalizzate**, soprattutto nello stesso settore o con la propria **supply chain** (clausole cyber nei contratti con i fornitori) |

I due modelli sono **ortogonali ma compatibili**.

### 1.5 Tecnologie

Condividere pone due problemi: **come rappresentare** l'informazione, in modo non ambiguo e leggibile dalle macchine, e **come trasportarla**.

| Linguaggi per l'informazione sulle minacce | Protocolli di condivisione |
|---|---|
| **STIX** (*Structured Threat Information Expression*) | **TAXII** (*Trusted Automated eXchange of Intelligence Information*) |
| IODEF (*Incident Object Description Exchange Format*) | RID (*Real-time Inter-network Defense*) |
| OpenIOC | |
| MAEC (*Malware Attribute Enumeration and Characterization*) | |

Ci sono poi convertitori di formato, plugin e API, di solito **incapsulati nelle piattaforme CTI** (ad esempio MISP, OpenCTI). Nessuna piattaforma domina nettamente: spesso ognuna ha un modello dati interno e un **connettore** che traduce verso lo standard.

---

## 2. STIX (Structured Threat Information Expression)

### 2.1 Caratteristiche

- **Linguaggio e formato di serializzazione** per scambiare CTI: facile da usare, molto diffuso e noto, **leggibile dalle macchine** (supporta l'automazione), ma anche dagli umani, perché i processi CTI sono ancora guidati da persone.
- Guidato dalla comunità tramite **OASIS**: vendor, utenti, governi, privati, accademia, open source.
- **Modello a grafo**: **oggetti di dominio** collegati da **oggetti di relazione**, per cui è facile aggiungere informazioni. **Indipendente dagli strumenti**.
- **Versione 2.x**: semplificata e più comprensibile, **usa JSON** (la 1.x usava XML).
- Casi d'uso: analisi delle minacce, specifica di pattern di indicatori, gestione della risposta, condivisione. Gli stessi oggetti servono a persone diverse (SOC, hunter, IR, management) in modo coerente.

### 2.2 Oggetti

**12 STIX Domain Objects (SDO):**

| SDO | Descrizione |
|---|---|
| **Attack Pattern** | Un tipo di **TTP**: modi in cui gli attori cercano di compromettere i bersagli |
| **Campaign** | Insieme di comportamenti avversari nel tempo contro un insieme specifico di bersagli |
| **Course of Action** | Azione per **prevenire** un attacco o **rispondere** |
| **Identity** | Individui, organizzazioni, gruppi (o classi di essi) |
| **Indicator** | Contiene un **pattern** per rilevare attività sospette o malevole |
| **Intrusion Set** | Insieme di comportamenti e risorse con proprietà comuni, ritenuti orchestrati da **un solo attore** |
| **Malware** | Tipo di TTP: codice malevolo che compromette C, I o A |
| **Observed Data** | Informazioni osservate su un sistema o una rete (ad esempio un IP) |
| **Report** | Raccolta di intelligence su uno o più temi, con contesto |
| **Threat Actor** | Individui, gruppi, organizzazioni ritenuti operare con intento malevolo |
| **Tool** | Software **legittimo** che può essere usato dagli attori: il **"living off the land"**, l'uso di utilità già presenti sulla macchina per non farsi notare |
| **Vulnerability** | Un errore nel software sfruttabile direttamente per accedere a un sistema |

**2 STIX Relationship Objects (SRO):**

- **Relationship**: collega due SDO e descrive **come** sono collegati (`uses`, `indicates`, `attributed-to`, `targets`…);
- **Sighting**: indica la convinzione che un elemento di CTI (indicatore, malware…) **sia stato visto**.

Relazioni **comuni a tutti gli oggetti**: `derived-from` (il target si basa sulla sorgente), `duplicate-of` (semanticamente duplicati), `related-to` (relazione arbitraria). Ogni SDO ha poi **relazioni specifiche** (ad esempio `indicates` per Indicator).

!!! esempio "Scenario: Adversary Bravo (slide)"
    *"Adversary Bravo usa attacchi di phishing per consegnare malware di accesso remoto, una variante di Poison Ivy."*

    - **Threat Actor** "Adversary Bravo": `labels: [spy, criminal]` (vocabolario aperto *threat-actor-label-ov*);
    - **Identity** "Adversary Bravo Identity" (`identity_class: unknown`, oppure *crime-syndicate*), collegata con **Relationship `attributed-to`**;
    - **Malware** "PoisonIvy Variant C6": `labels: [remote-access-trojan]`, `kill_chain_phases: initial-compromise`, con **Relationship `uses`** dal Threat Actor;
    - **Attack Pattern** "Phishing", con `external_references` verso **CAPEC-98**, e **`uses`** dal Threat Actor;
    - la fase della kill chain si può indicare sia sul Malware sia sull'Attack Pattern.

    Altri esempi delle slide: un **Indicator** (MD5) che `indicates` un **Tool** "nmap" (*"usato dagli avversari per mappare le reti locali"*); una **Campaign** "Blue Group Attacks on Small Banks" `attributed-to` un Intrusion Set e che `targets` una Identity (`sectors: financial-services`).

### 2.3 Rappresentazione JSON e proprietà comuni

```json
{
  "type": "indicator",
  "spec_version": "2.0",
  "id": "indicator--8e2e2d2b-17d4-4cbf-938f-98ee46b3cd3f",
  "created": "2016-04-06T20:03:48.000Z",
  "modified": "2016-04-06T20:03:48.000Z",
  "created_by_ref": "identity--3abeab36-4ac0-…",
  "labels": ["malicious-activity"],
  "pattern": "[file:hashes.'SHA-256' = '4bac27393bdd9777ce02453256c5577cd02275510b2227f473d03f533924f877']",
  "valid_from": "2016-01-01T00:00:00Z"
}
```

- **Proprietà comuni** a tutti gli oggetti (obbligatorie in grassetto): **`type`**, **`id`**, **`spec_version`**, `created_by_ref`, **`created`**, **`modified`**, `revoked`, `labels`, `external_references`, `object_marking_refs`, `granular_markings`.
- **`id`**: identifica **univocamente e universalmente** SDO, SRO, Bundle o Marking Definition, con sintassi **`tipo--UUIDv4`**.
- Le proprietà che finiscono in **`_ref`** sono **riferimenti** ad altri oggetti tramite il loro id. La risoluzione dei riferimenti non è definita dallo standard: possono puntare a oggetti che il consumatore non ha.
- **Creare un oggetto valido** = popolare le proprietà comuni obbligatorie **+** quelle obbligatorie specifiche dell'oggetto (per Indicator: `labels`, `pattern`, `valid_from`).

### 2.4 Versioning

- **Solo l'Object Creator** (l'entità, rappresentata da una Identity, che ha generato l'`id`) può creare **nuove versioni** di un oggetto. Gli altri producer devono creare un **nuovo oggetto** con un nuovo id.
- Motivi per una nuova versione: aggiornare, aggiungere o rimuovere informazioni.
- La versione è identificata da **`id` (immutabile) + `modified` (mutabile)**. Nella **prima** versione `created == modified`.
- Se la modifica è **sostanziale** (cambia il significato dell'oggetto), si raccomanda un **nuovo oggetto** con nuovo id.
- **Revoca**: `revoked: true` è **permanente**, e non si possono più creare versioni successive.
- Vantaggio di versioning e relazioni: **più utenti possono referenziare un oggetto senza crearne nuove versioni**. Joe Analyst può collegare il "suo" Cryptolocker al PoisonIvy di Foo Org con una Relationship propria.

### 2.5 Data marking

- L'oggetto **`marking-definition`** rappresenta un requisito di **gestione o condivisione** dei dati. Si applica tramite **`object_marking_refs`** (all'**oggetto intero**) o **`granular_markings`** (a **singole proprietà**: ad esempio `name` marcato diversamente da `description`).
- Le marking definition **non sono versionabili**: altrimenti cambierebbero indirettamente le marcature degli oggetti. Non si possono creare SRO da o verso un marking.
- **Tipi:**
    - **statement**: testo libero, ad esempio un copyright;
    - **TLP** (*Traffic Light Protocol*), predefiniti nello standard:

| TLP | Significato |
|---|---|
| **RED** | Solo per i destinatari diretti, **non divulgabile** oltre |
| **AMBER** | Condivisibile **solo all'interno dell'organizzazione** del destinatario (e clienti, se necessario: *AMBER+STRICT* = solo l'organizzazione) |
| **GREEN** | Condivisibile con la **comunità** (peer, partner), ma non pubblicamente |
| **WHITE** (dal TLP 2.0: **CLEAR**) | **Pubblico**, senza restrizioni |

### 2.6 STIX Patterning

- Linguaggio standard per descrivere **cosa cercare**. In STIX 2.x è un **linguaggio separato** con grammatica propria, usato nell'Indicator.
- **A differenza di YARA o Snort**, permette pattern su dati **host e di rete insieme**. Ad esempio: *"un malware che corrisponde alla firma X farà beacon con traffico Y prima di depositare Z"*.
- Gli **STIX Cyber Observable (SCO)** sono i "sostantivi" (ciò che hai visto: file, ip-addr, url, windows-registry-key, network-traffic…), il **patterning** è il "linguaggio" per descrivere ciò che potresti vedere.

```
[ipv4-addr:value = '198.51.100.1']
[url:value MATCHES '^(?:https?:\/\/)?(?:www\.)?example\.com\/.*']
[windows-registry-key:key = 'HKEY_CURRENT_USER\\Software\\CryptoLocker\\Files'
 OR windows-registry-key:key = 'HKEY_CURRENT_USER\\…\\Run\\CryptoLocker_0388']

// Necurs botnet: payload SEGUITO DA beacon HTTP
[file:name = 'rekakva32.exe' AND
 file:parent_directory_ref.path MATCHES 'C:\\Users\\[\\w\\s]+\\AppData\\Local\\Temp']
FOLLOWEDBY
[network-traffic:protocols[*] = 'http' AND
 network-traffic:extensions.'http-request-ext'.request_method = 'post' AND
 network-traffic:extensions.'http-request-ext'.request_header.'User-Agent' = 'Windows-Update-Agent']
```

- Se lo strumento non supporta STIX Patterning, il pattern va **convertito** nella sintassi nativa, ad esempio da un **TIG** (*Threat Intelligence Gateway*).
- Strumenti con **visibilità parziale** (un **HIDS** vede i file, non il traffico) richiedono di **spezzare** il pattern in sottoinsiemi. Un **SIEM**, che ha tutti i tipi di osservabili, può valutarlo per intero.

---

## 3. TAXII (Trusted Automated eXchange of Intelligence Information)

- **Protocollo applicativo** per scambiare CTI **su HTTPS** (TLS 1.2 o superiore), pensato soprattutto per **STIX**. Esistono implementazioni open source in più linguaggi.
- Definisce un'**API RESTful** (servizi e scambi di messaggi) e requisiti per client e server. Usa **JSON**.

**Due servizi principali:**

| Servizio | Modello | Descrizione |
|---|---|---|
| **Collection** | **Request-response** (client ↔ server) | Interfaccia verso un **repository logico** di oggetti CTI ospitato dal server. Il producer pubblica un insieme di dati che i consumatori **richiedono** |
| **Channel** | **Publish-subscribe** (client ↔ client tramite server) | Il server mantiene un canale su cui i producer **pubblicano** (push) verso molti consumatori e i consumatori **ricevono** da molti producer |

I modelli si possono **combinare** tra server in confini di fiducia separati. Scenari: comunicazione tra dispositivi interni, tra analisti nella stessa rete, pubblicazione da organizzazione a organizzazione, gruppi di lavoro di analisti esterni (*circle of trust*).

**Endpoint principali (TAXII 2.x):**

| Richiesta | Scopo |
|---|---|
| `GET /taxii2/` | **Server discovery**: informazioni sul server e lista delle **API Root** |
| `GET /{api-root}/` | Informazioni su un'API Root (titolo, versioni supportate, `max_content_length`) |
| `GET /{api-root}/collections/` | Lista delle collection disponibili |
| `GET /{api-root}/collections/{id}/` | Dettagli di una collection (`can_read`, `can_write`, `media_types`) |
| `GET …/collections/{id}/manifest/` | **Manifest**: riepilogo degli oggetti (id, date_added, version). Filtri: `?added_after=`, `?match[id]=`, `?match[type]=`, `?match[version]=` |
| `GET …/collections/{id}/objects/` | Oggetti della collection (un **bundle** STIX) |
| `GET …/collections/{id}/objects/{object-id}/` | Un oggetto specifico per id |
| `POST …/collections/{id}/objects/` | **Pubblica** oggetti nella collection. Risposta: uno **status** (`complete`, `success_count`, `failure_count`, `pending_count`) |

---

## 4. Tassonomie: CAPEC e MITRE ATT&CK

Le tassonomie servono a descrivere in modo condiviso **motivazioni, comportamenti (TTP) e capacità** dell'attaccante, la **superficie colpita**, l'**impatto potenziale**, e **come rilevare e mitigare** la minaccia. Esempi: **CAPEC** (pattern di attacco), **MAEC** (caratterizzazione del malware), **CybOX** (osservabili, alla base di CAPEC e MAEC, oggi confluito in STIX).

### 4.1 Attack pattern e CAPEC

Un **attack pattern** è un **progetto** (*blueprint*) per realizzare un certo tipo di attacco: un'astrazione degli approcci comuni ricavata dagli exploit noti, che cattura il **punto di vista dell'attaccante** per aiutare sviluppatori, acquirenti e operatori a migliorare la sicurezza dei sistemi.

**Usi nel ciclo di sviluppo (SDLC):**

- definire **policy** e **requisiti di sicurezza** (positivi e negativi);
- dare contesto all'**analisi architetturale del rischio**;
- guidare la **code review** basata sul rischio e i **test di sicurezza**;
- caratterizzare i TTP per il **red teaming**;
- **fare da ponte tra SecDev e SecOps**: gli sviluppatori imparano dalle operazioni la frequenza e il successo reali degli attacchi e quali debolezze evitare per prime; le operazioni ricevono dal mondo dello sviluppo il contesto per interpretare enormi quantità di dati.

**CAPEC** (*Common Attack Pattern Enumeration and Classification*, capec.mitre.org) è uno sforzo comunitario per **standardizzare** la descrizione degli attack pattern e **raccoglierli** in un'enumerazione integrata (secondo le slide: 519 pattern, 49 categorie, 9 viste). Usi: abuse case, analisi di resistenza architetturale, penetration testing, test white e black box, correlazione operativa.

- **Schema di un pattern**: identificazione (ID, nome); descrizione (debolezze e vulnerabilità correlate, metodo, esempi); mitigazioni; ambito (severità tipica, probabilità di sfruttamento, prerequisiti, **competenze e risorse richieste**, motivazioni e conseguenze); vettore di iniezione, payload, impatto; diagnosi (tecniche di probing, **indicatori e allarmi**, offuscamento); pattern e requisiti correlati.
- **Organizzazione**: per **dominio** (software, hardware, comunicazioni, supply chain, social engineering, sicurezza fisica) e per **meccanismo** (interazioni ingannevoli, abuso di funzionalità esistenti, manipolazione di strutture dati o risorse, iniezione di elementi inattesi, tecniche probabilistiche, timing e stato, raccolta e analisi di informazioni, aggiramento del controllo degli accessi).

### 4.2 MITRE ATT&CK

**MITRE ATT&CK™** è una **base di conoscenza globale** di **tattiche e tecniche** degli avversari, basata su **osservazioni reali**. Ha maggiore fedeltà sulle fasi **post-exploit** (a destra dell'exploit) e descrive i comportamenti indipendentemente dagli strumenti.

**Quattro livelli di astrazione:**

| Livello | Domanda | Esempio |
|---|---|---|
| **Tactic** | il **perché**: l'obiettivo tattico del momento | *Persistence* |
| **Technique** | il **come**: il metodo generale | *Scheduled Task/Job* (**T1053**) |
| **Sub-technique** | il come, **specializzato** | *Scheduled Task* (**T1053.005**) e *Cron* (T1053.003) |
| **Procedure** | **questo avversario, questa volta**: l'implementazione concreta osservata (riga di comando, nome del task) | È **ciò contro cui si scrivono i rilevamenti** |

**Le 15 tattiche della matrice Enterprise** (versione delle slide):

Reconnaissance (TA0043) · Resource Development (TA0042) · Initial Access (TA0001) · Execution (TA0002) · Persistence (TA0003) · Privilege Escalation (TA0004) · Stealth (TA0005, ex *Defense Evasion*) · Defense Impairment (TA0112) · Credential Access (TA0006) · Discovery (TA0007) · Lateral Movement (TA0008) · Collection (TA0009) · **Command and Control (TA0011)** · Exfiltration (TA0010) · Impact (TA0040).

**Oggetti di ATT&CK e uso nella CTI:**

| Oggetto | Contenuto | Uso nella CTI |
|---|---|---|
| **Group** | Cluster di attività con nome e tecniche attribuite | Profilo di minaccia, emulazione |
| **Software** | Malware e strumenti legittimi con le tecniche che implementano | Dal campione al **comportamento atteso** |
| **Campaign** | Attività delimitata nel tempo con un obiettivo | Cosa ha fatto un attore **di recente** |
| **Data Source / Component** | La telemetria necessaria per osservare una tecnica | **Gap analysis**: *ciò che non vedi non lo puoi rilevare* |
| **Mitigation** | Configurazione o controllo che impedisce una tecnica | Decisioni di **hardening**, non solo rilevamento |
| **Detection Strategy / Analytic** | Come rilevare una tecnica (oggetto di prima classe dalla v18) | Input diretto alla **detection engineering** |

### 4.3 CAPEC e ATT&CK a confronto

| | **CAPEC** | **ATT&CK** |
|---|---|---|
| Focus | **Sicurezza applicativa** | Difesa di **rete e sistemi** |
| Astrazione | Attack pattern: **come si sfrutta una debolezza** | Comportamento avversario: **cosa fa un operatore** |
| Posizione nel ciclo di vita | Soprattutto **pre-exploit** | Pre e, soprattutto, **post-exploit** |
| Pubblico | Sviluppatori, architetti, threat modeller | Difensori, hunter, detection engineer |
| Collegato a | **CWE** (debolezze) | Gruppi, software, campagne, rilevamenti |
| Uso tipico | Secure design, abuse case, requisiti di sicurezza | Copertura dei rilevamenti, emulazione, reporting |

---

## Formule, sintassi e schemi chiave

| Concetto | Da ricordare |
|---|---|
| Perché condividere | difesa più efficace per singolo e comunità. Ostacoli: reputazione, concorrenza, sanificazione. Leve: **NIS/NIS2** (notifica a CSIRT/ACN) e comunità di settore (ISAC) |
| Modelli | **Hub & spoke** (arricchimento, anonimizzazione, bassi costi, richiede fiducia diffusa) e **P2P** (veloce, meno fiducia richiesta, poco scalabile, richiede maturità) |
| Linguaggi e protocolli | STIX, IODEF, OpenIOC, MAEC · TAXII, RID |
| STIX | grafo JSON; **12 SDO** + **2 SRO** (Relationship, Sighting); id = `tipo--UUIDv4`; `_ref`; versioning con id + modified, solo dal creator; `revoked` permanente; marking object e granular, statement e **TLP** (RED/AMBER/GREEN/WHITE→CLEAR); Patterning host+rete, `FOLLOWEDBY` |
| TAXII | REST su HTTPS e JSON; **Collection** (request-response) e **Channel** (publish-subscribe); discovery → api-root → collections → manifest/objects; POST per pubblicare |
| CAPEC | attack pattern (pre-exploit, sicurezza applicativa, CWE), ponte SecDev–SecOps |
| ATT&CK | Tactic (perché) → Technique (come, T1053) → Sub-technique (T1053.005) → Procedure (rilevamenti). 15 tattiche Enterprise, C2 = **TA0011** |

---

## Domande di autoverifica

1. Quali sono i vantaggi della condivisione della CTI, e perché le aziende sono spesso restie a condividere i propri incidenti? Come interviene la **direttiva NIS** e quale ruolo hanno CSIRT e ISAC?
2. Confronta il modello di condivisione **centralizzato (hub & spoke)** con quello **peer-to-peer**: vantaggi, svantaggi, requisiti di fiducia e scenari tipici d'uso.
3. Cos'è **STIX**? Elenca almeno 8 dei 12 SDO e i 2 SRO, e rappresenta lo scenario "Adversary Bravo usa phishing per consegnare una variante di Poison Ivy" con oggetti e relazioni STIX.
4. Spiega le regole di **versioning** in STIX (chi può versionare, id e modified, revoca) e i **data marking** (object e granular, statement e TLP). Cosa significano TLP:RED, AMBER, GREEN e WHITE/CLEAR?
5. Cos'è **TAXII**, quali sono i suoi due servizi e i rispettivi modelli di comunicazione? Che differenza c'è tra **CAPEC** e **MITRE ATT&CK**, e quali sono i quattro livelli di astrazione di ATT&CK?
