# Capitolo 07 — Incident Management (NIST SP 800-61) e strutture di supporto: SOC, CERT, CSIRT

> **Fonti:** `08_SG-Lecture 15-2026-2027.pdf` + `09_…pptx` (32 slide, con note del docente in italiano 🗣️); `18_SG-Lecture 16-2026-2027.pptx` (42 slide, con note; molti schemi erano SmartArt, ho estratto il testo)
> **Docente:** Silvia Bonomi
> Riferimento principale: **NIST SP 800-61 rev. 2**, *Computer Security Incident Handling Guide*.

---

## 🎯 Panoramica dell'argomento

Il risk management riduce la probabilità degli incidenti, ma non la azzera: prima o poi un incidente **accade**. L'**incident management** è il processo che prepara l'organizzazione a quel momento, lo gestisce mentre accade e ne trae lezioni dopo. Questo capitolo segue il **ciclo di vita NIST SP 800-61** (preparation → detection & analysis → containment, eradication & recovery → post-incident) e poi presenta le **strutture organizzative** che lo realizzano: il **SOC** (monitoraggio continuo), i **CERT/CSIRT** (risposta e coordinamento), fino al livello nazionale ed europeo (**ACN, CSIRT Italia, NIS2**, CSIRTs Network, EU-CyCLONe).

---

# PARTE A — Incident Management (Lecture 15)

## 1. Definizioni

> **Osservazione:** senza un incident management efficace, un incidente può compromettere operatività, sicurezza delle informazioni, sistemi IT, dipendenti, clienti e altre funzioni vitali.

| Termine | Definizione |
|---|---|
| **Incident** | Evento che **potrebbe portare** a perdita o interruzione delle operazioni, dei servizi o delle funzioni di un'organizzazione |
| **Incident management** | Processo volto a **identificare, analizzare e correggere** i pericoli per **prevenirne il ripetersi** |
| **Cyber security incident** (NIST SP 800-61) | **Violazione** di una security policy **esplicita o implicita** |

**Esempi di cyber security incident (NIST):**
- **tentativi** (falliti o riusciti) di ottenere accesso non autorizzato a un sistema o ai suoi dati;
- interruzione indesiderata o **denial of service**;
- **uso non autorizzato** di un sistema per elaborare o memorizzare dati;
- **modifiche** a hardware, firmware o software **senza** conoscenza, istruzione o consenso del proprietario.

Più in generale, qualsiasi atto malevolo (o evento sospetto) che **compromette o tenta di compromettere** il perimetro di sicurezza elettronico o fisico di un *Critical Cyber Asset*, o ne **interrompe o tenta di interromperne** il funzionamento.

> ⚠️ Nota che anche un **tentativo fallito** è un incidente.

### 1.1 Cosa fa l'incident management
- cerca di **prevenire** gli incidenti;
- quando accadono, mira a **contenerli e risolverli**;
- usa le **lezioni apprese** per la volta successiva.

Serve il processo primario e **l'organizzazione nel suo insieme**: il reparto IT può implementarlo, ma riguarda **direttamente il management** dell'organizzazione (→ è una questione di **governance**, non solo tecnica).

### 1.2 Scomposizione dell'Incident Management
L'**Incident Management** comprende diversi servizi: **Incident Handling**, Vulnerability Handling, Artifact Handling, Announcement, Alerts, altri servizi IM.

L'**Incident Handling** è a sua volta un ciclo:
```
   Reporting & Detection ──▶ Triage
            ▲                   │
            │                   ▼
   Incident Response ◀────── Analysis
```

## 2. ⭐ Il ciclo di vita dell'Incident Handling

```
                  ┌─────────────────────────────────────┐
                  │  Detection & Reporting → Triage     │
 Preparation ───▶ │        ▲                  │         │ ───▶ Post-Incident Activity
      ▲           │  Incident Response ◀── Analysis     │              │
      │           └─────────────────────────────────────┘              │
      └──────────────────────── feedback (lessons learned) ────────────┘
```
*(Nella terminologia NIST classica le fasi sono: **Preparation → Detection & Analysis → Containment, Eradication & Recovery → Post-Incident Activity**, con ritorno alla preparazione.)*

---

## 3. Fase 1 — Preparation

Le metodologie di incident response enfatizzano la **preparazione**:
- creare una **capacità di risposta** tempestiva è fondamentale, **ma**…
- …anche **prevenire** gli incidenti rendendo sistemi, reti e applicazioni abbastanza sicuri è **altrettanto importante**.

Due attività: **Preparing to handle incidents** e **Preventing incidents**.

### 3.1 Prepararsi a gestire gli incidenti
| Categoria | Esempi |
|---|---|
| **Comunicazione e strutture** | Contatti, meccanismo di segnalazione incidenti, **issue tracking system**, smartphone, **war room**, archivio sicuro |
| **Hardware e software di analisi** | **Workstation di digital forensics**, laptop, supporti rimovibili |
| **Risorse per l'analisi** | Documentazione, **hash crittografici**, **lista degli asset critici** |
| **Software di mitigazione** | OS e applicazioni **puliti** per il ripristino |

**Il jump kit** 🧳: una **valigetta portatile** con il materiale necessario durante un'indagine, **sempre pronta**. Contiene tipicamente:
- un **laptop** con software adatto (packet sniffer, digital forensics);
- dispositivi di **backup**;
- **supporti vergini**;
- attrezzatura di **rete** di base e cavi.

⚠️ Poiché lo scopo è **rispondere più velocemente**, il team **non deve prendere in prestito** oggetti dal jump kit.

### 3.2 Prevenire gli incidenti
Tenere basso il numero di incidenti è fondamentale: se i controlli sono insufficienti, gli incidenti aumentano e **sommergono il team** → risposte **lente e incomplete** → maggiore impatto sul business (più danni, indisponibilità più lunghe).

Attività fondamentali di prevenzione:
- **Risk Assessment**
- **Host Security**
- **Network Security**
- **Malware Prevention**
- **User Awareness and Training**

---

## 4. Fase 2 — Detection & Analysis

Gli incidenti possono avvenire in infiniti modi → è **impossibile** scrivere istruzioni passo-passo per ognuno. Bisogna essere pronti a gestire qualsiasi incidente, ma **concentrarsi sui vettori d'attacco comuni**. Tipi diversi di incidente richiedono **strategie di risposta diverse**.

### 4.1 Vettori d'attacco comuni (NIST)
- **External / Removable Media** (es. chiavetta USB infetta)
- **Attrition** (es. **brute force**)
- **Web**
- **Email**
- **Impersonation** (spoofing, MITM…)
- **Improper Usage** (violazione delle policy d'uso da parte di utenti autorizzati)
- **Loss or Theft of Equipment**
- …

### 4.2 ⭐ Segnali di un incidente: precursori e indicatori
**Sfide:** il rilevamento si basa su mezzi molto diversi, con livelli diversi di dettaglio e affidabilità; il **volume** di segnali è alto; serve conoscenza tecnica **profonda e specializzata** ed esperienza.

| **Precursor** | **Indicator** |
|---|---|
| Segnale che un incidente **potrebbe verificarsi in futuro** | Segnale che un incidente **potrebbe essersi verificato o essere in corso ora** |
| Es. log di un vulnerability scanner che sonda il web server; annuncio di un nuovo exploit | Es. alert dell'IDS su un buffer overflow; file di configurazione modificato |

🗣️ **Nota del docente:** *i precursori sono **difficili da individuare**; se individuati, possono aiutare a **prevenire e limitare l'impatto**. Gli indicatori invece sono **molto frequenti e di molti tipi**.*

### 4.3 Fonti di precursori e indicatori
| Fonte | Esempi |
|---|---|
| **Alert** | IDPS, **SIEM** (*Security Information and Event Management*), antivirus/antispam, software di **file integrity checking**, servizi di monitoraggio di terze parti |
| **Log** | Log di OS, servizi e applicazioni; log dei dispositivi di rete; **network flow** |
| **Informazioni pubbliche** | Nuove vulnerabilità ed exploit |
| **Persone** | Interne all'organizzazione; di altre organizzazioni |

### 4.4 Analisi degli incidenti
È fortemente influenzata da:
- **accuratezza** (falsi positivi);
- **enorme quantità** di eventi/alert;
- indicatori che possono derivare da **cause diverse**, non necessariamente un incidente;
- molti incidenti **senza sintomi chiari**.

**Suggerimento:** costruire un team di persone **molto esperte** capaci di analizzare precursori e indicatori in modo efficace ed efficiente.

### 4.5 ⭐ Le 10 raccomandazioni per l'analisi degli incidenti
1. **Profilare reti e sistemi** (misurare le caratteristiche dell'attività attesa)
2. **Capire i comportamenti normali**
3. Definire una **policy di conservazione dei log** (log retention)
4. Fare **correlazione degli eventi**
5. Tenere **sincronizzati gli orologi** di tutti gli host
6. Mantenere e usare una **knowledge base**
7. Usare i **motori di ricerca** per approfondire
8. Usare **packet sniffer** per raccogliere dati aggiuntivi
9. **Filtrare i dati**
10. **Chiedere aiuto** ad altri

> 💡 **In parole semplici:** non puoi riconoscere l'anomalo se non conosci il normale (1–2); non puoi ricostruire la storia se i log spariscono (3) o hanno orari incoerenti tra macchine (5); e i singoli alert hanno senso solo messi insieme (4).

### 4.6 Documentazione dell'incidente
Appena si sospetta un incidente in corso bisogna iniziare a **registrare i fatti**:
- costruire una **timeline**;
- usare **strumenti di supporto** (issue tracking);
- preservare **integrità e confidenzialità** dei dati raccolti.

### 4.7 ⭐ Prioritizzazione degli incidenti
La gestione va prioritizzata in base a:
- **Functional Impact** (impatto sulle funzionalità);
- **Information Impact** (impatto sulle informazioni);
- **Recoverability** (recuperabilità).

Insieme determinano il **Business Impact**. L'organizzazione è la più adatta a quantificare l'effetto dei propri incidenti grazie alla sua **situational awareness**; classificarli aiuta ad allocare risorse limitate.

**Functional Impact Categories**
| Categoria | Definizione |
|---|---|
| **None** | Nessun effetto sulla capacità di fornire tutti i servizi a tutti gli utenti |
| **Low** | Effetto minimo: si forniscono ancora tutti i servizi critici a tutti gli utenti, ma con **efficienza ridotta** |
| **Medium** | Persa la capacità di fornire un servizio critico a un **sottoinsieme** di utenti |
| **High** | Non si riesce più a fornire alcuni servizi critici a **nessun** utente |

**Information Impact Categories**
| Categoria | Definizione |
|---|---|
| **None** | Nessuna informazione esfiltrata, modificata, cancellata o compromessa |
| **Privacy Breach** | Accesso o esfiltrazione di **PII** sensibili (contribuenti, dipendenti, beneficiari…) |
| **Proprietary Breach** | Accesso o esfiltrazione di informazioni proprietarie non classificate (es. **PCII**, informazioni protette su infrastrutture critiche) |
| **Integrity Loss** | Informazioni sensibili o proprietarie **modificate o cancellate** |

**Recoverability Effort Categories**
| Categoria | Definizione |
|---|---|
| **Regular** | Tempo di ripristino **prevedibile** con le risorse **esistenti** |
| **Supplemented** | Tempo prevedibile con risorse **aggiuntive** |
| **Extended** | Tempo **imprevedibile**; servono risorse aggiuntive e **aiuto esterno** |
| **Not Recoverable** | Ripristino **impossibile** (es. dati sensibili esfiltrati e pubblicati) → avviare un'**indagine** |

### 4.8 Notifica dell'incidente
- gli incidenti vanno notificati alle **persone giuste**, perché ognuno svolga il proprio ruolo;
- la **lista di notifica** e le procedure vanno specificate nelle **security policy**;
- vanno definite **più strategie di comunicazione** per essere **fault tolerant** (se l'email è compromessa, serve un canale alternativo).

---

## 5. Fase 3 — Containment, Eradication & Recovery

### 5.1 Scegliere una strategia di contenimento
- Il contenimento è importante **prima** che l'incidente sommerga le risorse o aumenti i danni.
- Dà **tempo** per sviluppare una strategia di rimedio su misura.
- Parte essenziale è il **decision-making** (spegnere un sistema? scollegarlo dalla rete? disabilitare funzioni?) → molto più facile se esistono **strategie e procedure predeterminate**.
- L'organizzazione deve definire i **rischi accettabili** nella gestione degli incidenti e sviluppare strategie di conseguenza.

⚠️ **Le strategie di contenimento dipendono dall'incidente!** Criteri di scelta:
1. **danno potenziale** e furto di risorse;
2. necessità di **preservare le evidenze**;
3. **disponibilità del servizio** (connettività, servizi a terzi);
4. **tempo e risorse** per implementare la strategia;
5. **efficacia** (contenimento parziale o totale);
6. **durata** della soluzione (workaround d'emergenza da rimuovere in 4 ore, temporaneo in 2 settimane, soluzione permanente).

🗣️ **Nota del docente:** c'è un **trade-off** tra **quanto aspetto prima di contenere** (per raccogliere più informazioni sull'attaccante) e l'**impatto**, anche **legale**: se l'attaccante usa il mio sistema compromesso per **attaccarne altri**, ne posso rispondere.

> 💡 **In parole semplici:** è come scoprire un ladro in casa. Puoi chiudere subito tutte le porte (contenimento immediato, ma perdi la possibilità di capire chi è e cosa voleva), oppure osservarlo un po' per raccogliere prove, rischiando però che faccia altri danni, magari usando casa tua per entrare dai vicini.

### 5.2 Raccolta e gestione delle evidenze
Raccogliere evidenze ha due scopi:
1. **risolvere** l'incidente;
2. **procedimenti legali** → bisogna documentare chiaramente **come** tutte le evidenze (inclusi i sistemi compromessi) sono state preservate (**catena di custodia**).

### 5.3 Identificare gli host attaccanti
⚠️ **Attenzione:** identificare l'host attaccante può essere un processo **lungo e inutile** che distoglie dall'obiettivo primario: **minimizzare l'impatto sul business**.

Attività più comuni:
- **validare l'indirizzo IP** dell'host attaccante (può essere spoofed);
- fare ricerche sull'host tramite **motori di ricerca**;
- usare **database di incidenti**;
- **monitorare** i possibili canali di comunicazione dell'attaccante.

### 5.4 Eradication e Recovery
**Eradication** — eliminare le componenti dell'incidente:
- cancellare il malware;
- **disabilitare gli account violati**;
- identificare e mitigare **tutte** le vulnerabilità sfruttate.

**Recovery** — gli amministratori:
- **ripristinano** i sistemi al funzionamento normale;
- **confermano** che funzionino normalmente;
- **correggono** le vulnerabilità per prevenire incidenti simili.

Il recovery può comportare: ripristino da **backup puliti** · **ricostruzione da zero** · sostituzione dei file compromessi con versioni pulite · installazione di **patch** · **cambio password** · rafforzamento del perimetro (regole firewall, ACL dei router di confine).

---

## 6. Fase 4 — Post-Incident Activity: Lessons Learned

> Una delle parti **più importanti** dell'incident response è anche la **più spesso omessa**: **imparare e migliorare**.

**⭐ Domande da porsi nella riunione "lessons learned":**
- Cosa è successo **esattamente**, e **quando**?
- Come si sono comportati staff e management?
- Le procedure documentate sono state **seguite**? Erano **adeguate**?
- Quali informazioni sarebbero servite **prima**?
- Ci sono state azioni che hanno **ostacolato** il recovery?
- Cosa farebbero di **diverso** la prossima volta?
- Come si poteva migliorare la **condivisione di informazioni** con altre organizzazioni?
- Quali **azioni correttive** possono prevenire incidenti simili?
- Quali **precursori o indicatori** vanno osservati in futuro?
- Quali **strumenti o risorse** aggiuntivi servono per rilevare, analizzare e mitigare?

---

# PARTE B — SOC, CERT e CSIRT (Lecture 16)

## 7. Security Operations Center (SOC)

> **Definizione:** un **SOC** è un **hub di sicurezza centralizzato** che aiuta le organizzazioni a **rilevare, gestire e mitigare** minacce distribuite.

- Le sue responsabilità possono estendersi alla **gestione dei controlli tecnici**, a seconda delle capacità richieste.
- **Obiettivo primario:** rafforzare la **security posture** rilevando e rispondendo **proattivamente** a minacce e attacchi, minimizzandone l'impatto sul business.

### 7.1 Servizi del SOC
| Livello | Servizio | Descrizione |
|---|---|---|
| **Core** | **Log Management** | Raccogliere, conservare, analizzare e monitorare i log per sicurezza, troubleshooting e compliance |
| **Core** | **Security Monitoring & Alerting** | Osservazione continua dell'ambiente IT e generazione di **alert prioritizzati** |
| **Core** | **Security Incident Management** | Identificare, rispondere e risolvere gli incidenti |
| **Aggiuntivi** | **Security Operation Management** | Coordinare processi, strumenti e team di sicurezza |
| **Aggiuntivi** | **Vulnerability Assessment** | Identificare, valutare e prioritizzare le debolezze |
| **SOC avanzati** | **Service security assessment** | Valutare sicurezza e rischi di un servizio specifico rispetto a standard organizzativi e di compliance |
| **SOC avanzati** | **Security analytics** dai dati del **SIEM** | Trovare pattern, rilevare minacce, migliorare la risposta (spesso **potenziata dall'AI**) |
| **SOC avanzati** | **Threat intelligence** | Raccogliere, analizzare e condividere informazioni sulle minacce (**in parziale sovrapposizione con i CERT**) |

### 7.2 ⭐ La triade People – Process – Technology
| Elemento | Cosa comprende |
|---|---|
| **People** | Personale qualificato. Formazione: **formale** (certificazioni), **interna** (onboarding specifico), **on-the-job** (esperienza quotidiana), **vendor-specific** (competenze sugli strumenti) |
| **Process** | Protocolli strutturati di incident management: **Preparation → Identification → Containment → Eradication → Recovery → Lessons Learned** |
| **Technology** | **Endpoint** (sicurezza dei dispositivi), **Netflow** (anomalie nel traffico), **Network monitoring**, sistemi di **incident detection/management**, **forensics**, **threat intel** |

**Integrazione:** il personale qualificato è **supportato** da processi e tecnologia; i processi robusti **guidano** la gestione degli incidenti; la tecnologia avanzata **abilita** rilevamento e risposta efficienti.

> 💡 **In parole semplici:** il miglior SIEM del mondo è inutile senza analisti che sappiano leggerlo (people) e senza una procedura che dica cosa fare quando suona un allarme (process).

### 7.3 ⭐ Organizzazione del SOC (struttura a livelli)
| Livello | Ruolo | Responsabilità |
|---|---|---|
| **Tier 1 — Frontline** | **Alert Analysts** | **Prima linea di difesa**: monitorano gli alert, fanno il **triage iniziale**, decidono se **escalare**, documentano e categorizzano. Gestiscono **grandi volumi** di alert e incidenti noti a bassa complessità |
| **Tier 2 — Incident Response** | **Incident Responders** | Gestiscono gli incidenti **escalati** dal Tier 1: **indagini approfondite**, coordinamento della risposta agli incidenti confermati, comunicazione verso livelli superiori o stakeholder esterni. Sono il ponte tra frontline e SME |
| **Tier 3 — SME / Hunters** | **Subject Matter Experts** | Esperti specializzati per minacce **complesse e avanzate**: **Threat Intelligence SME**, **Network SME**, **Malware Reverse Engineer**, **Endpoint SME** (EDR) |
| **Centro** | **SOC Manager** | Gestisce il team e i flussi di lavoro, garantisce la gestione tempestiva degli incidenti, coordina con stakeholder esterni e altri reparti, fa **pianificazione strategica** |

Questa struttura garantisce un **approccio stratificato**, dal rilevamento alla risoluzione.

### 7.4 Quando adottare un SOC
- in presenza di **dati o processi critici o "sensibili"** (per il business e/o la compliance normativa);
- quando l'azienda **cresce** e la funzione interna di sicurezza (non strutturata e/o troppo sbilanciata su un outsourcer) **non riesce più a stare al passo** (colli di bottiglia tra outsourcer e referenti interni, outsourcing sottodimensionato…);
- quando servono capacità **"spinte"** di monitoraggio e risposta tecnica agli eventi di sicurezza.

## 8. CERT e CSIRT

### 8.1 CERT — Computer Emergency Response Team
- Termine usato per la prima volta dall'attuale **CERT Coordination Center (CERT/CC)**, ospitato dalla **Carnegie Mellon University** (USA). *(Le slide riportano sia 1988 sia 1989: storicamente il CERT/CC nasce nel **1988**, dopo il worm di Morris.)*
- **CERT** è anche un **marchio registrato** della Carnegie Mellon.
- > Un CERT è un **gruppo di esperti che risponde agli incidenti di cybersecurity**.

**Funzioni** (nel tempo i CERT sono passati da pura forza di **reazione** a veri **fornitori di sicurezza**):
- servizi **preventivi** (alert sugli attacchi);
- **bollettini di sicurezza** (advisory);
- **formazione**;
- **gestione di servizi di sicurezza** (in sovrapposizione con un SOC).

### 8.2 CSIRT — Computer Security Incident Response Team
> Una **capacità** istituita per **assistere nella risposta** agli incidenti di sicurezza informatica.

Chiamato anche **CIRT**, Computer Incident Response Centre, **CIRC**. Oggi **CERT e CSIRT sono usati come sinonimi**.

### 8.3 ⭐ SOC vs CERT vs CSIRT
> La distinzione riguarda soprattutto **missione, constituency e responsabilità**, non una gerarchia fissa.

| | **SOC** | **CERT** | **CSIRT** |
|---|---|---|---|
| Natura | **Operazioni di sicurezza continue** | **Denominazione storica** | **Gestione della risposta agli incidenti** |
| Cosa fa | Monitora sistemi, reti, endpoint e log; **rileva** eventi sospetti, **correla** gli alert, fa il **triage** iniziale; coordina risposte tecniche secondo procedure e **SLA** | Termine nato con il CERT/CC; ancora usato da molti team e comunità; svolge funzioni simili ai CSIRT | **Riceve** segnalazioni, **valuta e analizza** gli incidenti, **coordina** le risposte; dà supporto tecnico, raccomandazioni e comunicazioni di sicurezza |
| Perimetro | Tipicamente il **perimetro tecnologico** di un'organizzazione o cliente | — | Una **constituency definita**: livello organizzativo, **settoriale** o **nazionale** |

### 8.4 Come collaborano SOC e CSIRT — esempio ransomware
1. **Detection** — il SOC **correla** gli alert da EDR, SIEM e network monitoring e fa il triage iniziale.
2. **Escalation** — quando l'evento è **confermato** o supera **soglie predefinite**, il SOC apre o escala l'incidente.
3. **Incident Coordination** — il **CSIRT** coordina gli stakeholder, stabilisce le priorità, supporta contenimento e indagine.
4. **Recovery** — IT, **Business Continuity** e team tecnici eseguono eradication e recovery.
5. **Lessons Learned** — SOC e CSIRT aggiornano **regole di rilevamento, playbook, threat intelligence e procedure**.

**Relazione nel tempo (slide 37):**
| Fase | Chi |
|---|---|
| **Pre-incident** — raccolta di informazioni da fonti interne ed esterne; **prevenzione** (vulnerability e security assessment) | SOC (+ CERT per threat intel) |
| **Event management** (monitoraggio, correlazione) | **SOC** |
| **Incident management** | SOC → **CERT/CSIRT** |
| **Post-incident** | **CERT/CSIRT** (con il SOC) |

## 9. ⭐ Framework per costruire un CERT/CSIRT di successo

Le **fondamenta** di un CERT sono 6:
1. **Mission**
2. **Constituency** — le organizzazioni e/o persone supportate
3. **Responsibility** — cosa ci si aspetta che il CERT faccia secondo la sua missione
4. **Mandate** — il **"potere"** di fare ciò che deve fare
5. **Organisational framework**
6. (Possibili) **Services** disponibili

### 9.1 Mission
Migliorare **sicurezza e resilienza** contro le minacce cyber:
- **Incident Response & Management** — mitigare e contenere gli incidenti;
- **Vulnerability Analysis & Coordination** — identificare e affrontare le vulnerabilità software;
- **Threat Intelligence & Information Sharing** — informazioni **azionabili** sulle minacce;
- **Proactive Security Support** — promuovere best practice e preparazione;
- **Collaboration & Coordination** — partnership con gli stakeholder;
- **Research & Development** — nuovi strumenti e metodi.

**Obiettivo centrale:** permettere alle organizzazioni di **anticipare, resistere e riprendersi** dagli incidenti.

🗣️ **Nota del docente:** *la mission del CERT deve essere "**allineata**" con quella della compagnia.*

### 9.2 Constituency (chi serve il CERT)
| Tipo | Chi serve |
|---|---|
| **National** | Governi e infrastrutture pubbliche |
| **Sector-specific** | Settori come finanza o sanità |
| **Organizational** | Singole organizzazioni o aziende |
| **Regional** | Un'area geografica o più paesi |
| **Academic** | Università e istituti di ricerca |
| **Military** | Difesa e forze armate |
| **Specialized** | Nicchie (malware, threat intelligence) |

### 9.3 Responsibility — domande pratiche
- Quali **tipi di incidente** deve gestire il CERT, e con quali **priorità**?
- Il CERT deve **seguire la risoluzione** dell'incidente fino alla **chiusura**, o basta **notificare** i constituent?
- Il CERT è obbligato a **risolvere attivamente** un incidente (un passo oltre la sorveglianza), o deve solo notificare e consigliare?
- Il CERT deve **escalare** gli incidenti non risolti abbastanza in fretta? Quando e cosa?
- Il CERT deve **informare entità specifiche** su incidenti specifici? (es. se un dipendente ha fatto qualcosa di "sbagliato", va informato il suo management, quello del dipendente, le **risorse umane**?)
- → Verificare la responsabilità **su incidenti concreti**: era abbastanza chiara? Dove migliorarla?

### 9.4 Mandate — domande pratiche
- Il CERT dà **solo consigli** ai constituent, o può aspettarsi una **reazione** (conferme, report di aggiornamento)?
- Può dare **scadenze** per risolvere gli incidenti? E se non vengono rispettate, quali **sanzioni** può imporre? Può **isolarli** da Internet o dalla rete aziendale, imporre filtri di protocollo?
- Può solo **coordinare e consigliare**, o anche **raccogliere dati** attivamente sui computer dei constituent, fare **forensics**?
- Può **escalare**, e verso chi? Solo al proprio management o anche a quello del constituent?
- → Verificare il mandato **su incidenti concreti**: è ben definito?

> 💡 **Responsibility vs Mandate:** la *responsibility* è il **dovere** (cosa il CERT deve fare), il *mandate* è il **potere** (cosa il CERT può imporre). Un CERT con molte responsabilità e nessun mandato è come un vigile senza facoltà di fare multe.

### 9.5 Organisational framework
Aspetti di governance da definire chiaramente:
- **Escalation**;
- relazione con **CISO** e **CIO**;
- relazione con la **gestione delle crisi** interna all'organizzazione.

### 9.6 Ruoli nel CERT
**Obbligatori:**
| Ruolo | Compiti |
|---|---|
| **Duty officer** | Gestisce **tutte le richieste in arrivo** e le attività periodiche o ad hoc del ruolo |
| **Triage officer** | Gestisce tutti gli incidenti segnalati al o dal team: decide **se** il team deve gestirlo, **quando** e **chi** sarà l'incident handler. Deve essere aggiornato su trend, vettori e metodi d'attacco. Spesso coincide con il duty officer |
| **Incident handler** | Ruolo **cruciale**: analizza i dati, crea **workaround**, risolve l'incidente e comunica i progressi all'incident manager e ai constituent |
| **Incident manager** | **Coordina** tutte le attività di gestione degli incidenti e **rappresenta** il team all'esterno |

**Opzionali:** public relations officer · **legal officer** · team manager · hotline operator · … (in molti casi i loro compiti vanno comunque svolti da qualcuno).

Per i workflow operativi di incident management si fa riferimento all'**ENISA – Good Practice Guide for Incident Management**.

## 10. Il quadro italiano ed europeo

### 10.1 Italia: ACN e CSIRT Italia
| Ente | Ruolo |
|---|---|
| **ACN** — Agenzia per la Cybersicurezza Nazionale | Istituita nel **2021**; **coordinamento nazionale** in materia di cybersecurity; **Autorità nazionale competente per NIS2**; coordina il sistema nazionale di risposta agli incidenti e le attività di resilienza |
| **CSIRT Italia** | Il **CSIRT nazionale**, opera **all'interno dell'ACN**; riceve e analizza le **segnalazioni** di incidenti, supporta la gestione, diffonde **alert e raccomandazioni**; coopera con i CSIRT degli altri Stati UE. ⚠️ **Non sostituisce** il team interno di incident response: opera a livello **nazionale e di coordinamento** |

### 10.2 ⭐ NIS2: tempi di notifica (art. 23, Direttiva UE 2022/2555)
| Scadenza | Documento | Contenuto |
|---|---|---|
| **24 ore** | **Early Warning** (preallarme) | Prima segnalazione dell'incidente significativo; indicazione se può essere causato da attività **illecita o malevola**; eventuale impatto **transfrontaliero** |
| **72 ore** | **Incident Notification** | Notifica formale; **valutazione iniziale** di gravità e impatto; **indicatori di compromissione** disponibili |
| **1 mese** | **Final Report** | Descrizione **dettagliata**; probabile **causa radice** (root cause); **misure di mitigazione** adottate; impatto (anche transfrontaliero) |

**Note normative:**
- si applicano agli **incidenti significativi** di entità **nell'ambito della Direttiva**;
- se l'incidente è **ancora in corso** alla scadenza del report finale → **report intermedio** sui progressi, poi report finale **entro un mese dalla gestione** dell'incidente;
- **non tutti** gli incidenti di cybersecurity sono soggetti a queste scadenze.

*(NIS2 viene approfondita nel capitolo sulle normative.)*

### 10.3 Livello europeo
Gli incidenti possono colpire più paesi, fornitori e infrastrutture → la **cooperazione internazionale** è essenziale.

| Organismo | Ruolo | Focus |
|---|---|---|
| **CSIRTs Network** | Istituito dalla **Direttiva NIS** per la cooperazione **operativa** tra CSIRT nazionali; scambio di informazioni su incidenti, rischi, vulnerabilità; risposte coordinate a incidenti su larga scala | **Tecnico-operativo** |
| **ENISA** | Supporta gli Stati membri, promuove buone pratiche ed **esercitazioni**, contribuisce alla cooperazione europea | Supporto e buone pratiche |
| **EU-CyCLONe** | Coordina la **gestione delle crisi cyber su larga scala** a livello operativo | **Gestione delle crisi** |

---

## 📐 Formule / Schemi chiave

$$
\text{Priorità} = f(\text{Functional Impact},\ \text{Information Impact},\ \text{Recoverability}) \;\Rightarrow\; \text{Business Impact}
$$

| Concetto | Da ricordare |
|---|---|
| Incident (NIST) | Violazione di una security policy esplicita o implicita (anche **tentativi falliti**) |
| Ciclo NIST 800-61 | Preparation → Detection & Analysis → Containment, Eradication & Recovery → Post-Incident |
| Preparation | Prepararsi (comunicazioni, tool, **jump kit**) + prevenire (RA, host, rete, malware, awareness) |
| Precursor vs Indicator | Incidente **futuro** (raro, prezioso) vs incidente **in corso o passato** (frequente) |
| Fonti | Alert (IDPS, SIEM, AV, FIM) · log · info pubbliche · persone |
| 10 raccomandazioni | Profilare, normalità, log retention, correlazione, clock sync, KB, search engine, sniffer, filtri, aiuto |
| Containment | Dipende dall'incidente; 6 criteri; trade-off tra raccolta di informazioni e impatto/legale |
| Evidenze | Risolvere + procedimenti legali (catena di custodia) |
| Lessons learned | La fase più importante e più omessa |
| SOC | Hub centralizzato; core: log mgmt, monitoring & alerting, incident mgmt |
| Triade SOC | People · Process · Technology |
| Tier SOC | T1 alert analyst → T2 incident responder → T3 SME/hunter + SOC manager |
| CERT/CSIRT | Sinonimi oggi; CERT/CC (Carnegie Mellon, 1988) |
| Fondamenta CERT | Mission · Constituency · Responsibility (dovere) · Mandate (potere) · Org. framework · Services |
| Ruoli CERT | Duty officer, triage officer, incident handler, incident manager |
| NIS2 art. 23 | **24h** early warning · **72h** notification · **1 mese** final report |
| Italia | ACN (2021, autorità NIS2) + CSIRT Italia (dentro ACN) |
| UE | CSIRTs Network (operativo) · ENISA · EU-CyCLONe (crisi) |

---

## ❓ Domande di autoverifica

1. Definisci *incident*, *incident management* e *cyber security incident* secondo NIST SP 800-61. Descrivi le fasi del ciclo di vita dell'incident handling e cosa comprende la fase di Preparation (incluso il jump kit).
2. Qual è la differenza tra **precursori** e **indicatori**? Elenca le principali fonti e almeno 6 delle 10 raccomandazioni per l'analisi degli incidenti.
3. Su quali tre dimensioni si prioritizza un incidente? Classifica questo caso: *"ransomware cifra il server dei referti di un ospedale; i dati dei pazienti vengono pubblicati online; il servizio è giù per tutti gli utenti"*.
4. Quali criteri guidano la scelta di una **strategia di contenimento**? Spiega il trade-off tra contenere subito e osservare l'attaccante, includendo l'aspetto legale.
5. Confronta **SOC**, **CERT** e **CSIRT**; descrivi la struttura a tier di un SOC e le 6 fondamenta di un CERT (distinguendo *responsibility* e *mandate*). Quali sono le scadenze di notifica previste da **NIS2** e qual è il ruolo di ACN e CSIRT Italia?
