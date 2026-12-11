# Capitolo 11 — La Cyber Kill Chain e l'Intelligence-Driven Defense *(solo MAIF)*

<p class="footer-src">Fonti: slide <em>MAIF-01-killchain</em> · Lezioni del 01/10 (pt. 1, registrazione dell'anno precedente), 08/10 (pt. 2) e 22/10 (pt. 3) · Prof. L. Querzoni</p>

## Panoramica dell'argomento

La parte MAIF del corso guarda gli attacchi dal punto di vista di chi deve **difendere un'organizzazione**: chi sono gli attaccanti, cosa vogliono, come si sono evoluti, e soprattutto **come organizzare le informazioni** su un incidente per trasformarle in decisioni. La **Cyber Kill Chain** di Lockheed Martin è il modello più usato per descrivere le fasi di un'intrusione. Non è solo descrittivo: è uno **strumento operativo** per ricostruire un incidente a partire da un indizio, scegliere le contromisure (*courses of action*) e studiare **campagne** di un attaccante persistente. All'esame MAIF questa parte compare nel **questionario Vero/Falso**.

!!! esame "Formato della prova scritta MAIF"
    **10 domande Vero/Falso** sugli argomenti delle lezioni del giovedì. Servono **almeno 6 risposte corrette su 10**. La prova **non fa media** (il voto viene solo dalla parte pratica) ma è **obbligatoria** per registrare il voto. Di solito si sostengono le due parti insieme, ma si possono separare.

---

## 1. Il contesto: perché la sicurezza informatica conta

### 1.1 Definizioni

- **Cyber security**: *"preservazione di confidenzialità, integrità e disponibilità dell'informazione nel Cyberspace"* (ISO 27000).
- **Cyberspace**: *"l'ambiente complesso risultante dall'interazione di persone, software e servizi su Internet tramite dispositivi e reti, che non esiste in alcuna forma fisica"* (NIST).

### 1.2 Casi emblematici

| Anno | Evento | Lezione |
|---|---|---|
| 2016–17 | **Yahoo**: nel 2017 Verizon rivela che **tutti i 3 miliardi** di account sono stati probabilmente compromessi | Dimensione dei data breach |
| 2016 | **Mirai**: botnet di dispositivi **IoT** usata per DDoS enormi | Dispositivi insicuri come armi |
| 2017 | **Equifax**: dati di 143 milioni di consumatori, **vulnerabilità nota non patchata** | Patch management |
| 2016–17 | **Shadow Brokers** pubblicano gli strumenti dell'**Equation Group** (NSA), compresi degli 0-day | Armi da stato in mano a tutti |
| 2017 | **WannaCry** (EternalBlue) e **NotPetya** (ransomware trasformato in **malware distruttivo** contro l'Ucraina) | Crescita del ransomware, exploit avanzati |
| 2017 | La **FDA** richiama **pacemaker** vulnerabili | Impatto fisico e sanitario |
| 2019– | **LockBit**: Ransomware-as-a-Service, tripla estorsione (cifratura, pubblicazione dei dati, pressione con DDoS o sugli utenti finali), bug bounty, customer care, **modello basato sulla fiducia** | Il crimine come business |
| 2020 | **SolarWinds / SUNBURST**: il software Orion compromesso inietta la backdoor in decine di migliaia di sistemi (poi TEARDROP e beacon Cobalt Strike) | **Sicurezza della supply chain** |
| 2021 | **Log4j** (CVE-2021-44228) | L'open source **non è garanzia** di sicurezza |
| 2024 | **xz Utils**: backdoor fortemente offuscata introdotta da uno sviluppatore malevolo infiltrato nella comunità open source | Attacchi alla supply chain open source |

**Mercato nero dei dati** (prezzo per record, fonte CNBC): numeri di previdenza sociale 2–25 $, patenti 10–20 $, dati bancari 15–25 $, carte di credito 10–20 $, dati sanitari 10–1000 $, **passaporti > 1000 $**. I mercati neri offrono anche strumenti avanzati di ricerca nei dati.

**Rilevanza politica**: piano nazionale di cybersecurity di Obama (2016); Juncker (2017) indica la cybersecurity come **seconda sfida più importante** per l'UE. La **cyberwarfare** è una realtà di ogni conflitto moderno (rapporto Microsoft sull'Ucraina).

### 1.3 Le 5W di un attacco

| Domanda | Risposte |
|---|---|
| **WHO** (bersagli) | Singoli utenti; industrie (finanza, sanità, energia, IT, manifattura); **pubblica amministrazione**; militare e difesa |
| **WHO** (minacce) | Hacker, **attivisti**, operazioni sotto copertura, **spionaggio industriale**, cyberterroristi, **cyberwarfare** |
| **WHO** (altri attori) | Ricerca (accademia, agenzie, individui), aziende ed esperti di sicurezza, **white-hat hacker**, **CERT** e agenzie governative |
| **WHAT** | Furto di dati, controllo delle macchine, frode finanziaria, interruzione dell'operatività, *defacing*, **danni fisici** |
| **WHY** | **Guadagno economico**, politica e **hacktivism**, **doxing**, terrorismo e cyberwarfare, vendetta |
| **WHEN/WHERE** | Ovunque e continuamente (mappe live come cybermap.kaspersky.com) |

### 1.4 Evoluzione del malware (tappe da ricordare)

| Anno | Malware | Caratteristica |
|---|---|---|
| 1998 | **CIH (Chernobyl)** | Studente taiwanese. ~1 KB, infetta i PE senza farli crescere. **Sovrascrive il primo MB dei dischi** e prova a **riscrivere il BIOS flash** (danno hardware). 60 milioni di PC, 1,6 miliardi $ |
| 1998 | — | Primo **DDoS distribuito** |
| 2001 | **Code Red** | Bug di Microsoft IIS, defacing, colpisce siti del governo USA (sito della Casa Bianca fermato). 359.000 host al picco |
| 2003 | **Slammer** | Il worm **più veloce di sempre**: >75.000 host (90% dei bersagli) in **meno di 10 minuti**. Buffer overflow in MS SQL Server. Nessun payload dannoso ma **saturazione della banda** (bancomat di Bank of America, 911, una centrale nucleare in Ohio) |
| 2004 | **MyDoom** | Primo worm serio **via spam**. DDoS contro sco.com + backdoor |
| 2005 | **Poison Ivy** | Primo esempio di **RAT** (Remote Access Trojan): sorveglianza, esfiltrazione |
| 2007 | **Zeus** | **Keylogger** per credenziali bancarie, via phishing, nascosto con certificato fidato. Botnet più grande dell'epoca (~3,6 milioni di PC solo negli USA) |
| 2008 | **Agent.btz** | Furto di dati via **chiavette USB** (la prima lasciata nel parcheggio di una base militare USA). Primo spyware? |
| 2010 | **Stuxnet** | Prima **cyber-arma** di complessità senza precedenti. Sabota l'arricchimento dell'uranio in Iran: fa girare le centrifughe fuori specifica **mostrando valori normali** alle console SCADA. Attribuita (non confermato) a USA e Israele |
| 2011 | **DigiNotar** | Prima volta che il bersaglio è una **Certification Authority root**: centinaia di certificati validi emessi, CA messa in blacklist, **bancarotta** |
| 2012 | **Flame** | Malware modulare per spionaggio mirato (Iran). Firmato con un certificato fraudolento ottenuto con una **collisione MD5** |
| 2017 | **WannaCry, NotPetya** | Ransomware + exploit avanzati (EternalBlue). NotPetya usato come arma distruttiva |

**Evoluzione dell'attaccante**: dal "ragazzino nerd" agli **esperti** fino alle **organizzazioni criminali strutturate**. Sono cambiate soprattutto le **motivazioni**: dal *"sono un hacker, figo eh?"* alla dimostrazione o protesta, fino a **profitto**, **spionaggio** e monitoraggio.

### 1.5 Il panorama attuale (dati Verizon DBIR e altri)

- **Costi** crescenti (Accenture 2019): il malware è l'attacco più frequente e costoso. Phishing e social engineering colpiscono l'85% delle organizzazioni.
- **Attori**: prevalentemente **esterni**, soprattutto **criminalità organizzata**, poi attori statali. Tra gli interni spiccano gli **amministratori di sistema**. Motivazione dominante: **economica**, poi **spionaggio**.
- **Asimmetria temporale**: la compromissione richiede spesso **minuti o meno** (87%), mentre la scoperta richiede **mesi o più** (68%), e spesso è una **terza parte** ad accorgersene (forze dell'ordine, partner, clienti).
- Il denominatore comune di quasi il 90% degli incidenti sono **le persone** (*"I am the problem"*).
- **Vulnerabilità vecchie** ancora sfruttate: il **99,9%** delle vulnerabilità sfruttate era stato compromesso **più di un anno** dopo la pubblicazione della CVE (DBIR 2015). **10 CVE** coprono quasi il **97%** degli exploit. Allo stesso tempo, **metà** delle CVE sfruttate passa dalla pubblicazione all'exploit **in meno di un mese**: il tempo di weaponization è critico.
- **Consapevolezza e organizzazione aiutano**: il Cyber Security Report italiano 2014 (CIS) mostra che le PA con **risk assessment, piano di risposta e ISMS** hanno risultati nettamente migliori in *Defense*, *Organization* e *Awareness*.

---

## 2. Anatomia di un attacco moderno

Gli attacchi più pericolosi oggi sono caratterizzati da:

- **targeting preciso** (campagne di massa contro bersagli precisi);
- **controllo completo** del bersaglio (RAT, accesso remoto + **privilege escalation**);
- attacchi e compromissioni **multi-step**: l'attaccante punta al controllo totale;
- **persistenza a lungo termine** (**APT**, *Advanced Persistent Threat*): **più backdoor**, alcune **silenti** per avere un accesso di riserva dopo la bonifica;
- **offuscamento** dell'attività: aggiramento delle misure di sicurezza ed **evasione**.

---

## 3. La Intrusion Kill Chain (Lockheed Martin)

Modello in **7 fasi**, preso in prestito dal gergo militare. Le slide dell'intro del capitolo 1 lo presentano in una variante a 8 passi (persistence, callback, exfiltration, lateral spread): la versione canonica è questa.

| # | Fase | Contenuto | Durata tipica |
|---|---|---|---|
| 1 | **Reconnaissance** | Definizione della superficie d'attacco, ricerca della strategia migliore. **Profilazione** del bersaglio tramite social media, fonti pubbliche, **doxing**. *Fase molto sottovalutata* | giorni / mesi |
| 2 | **Weaponization** | Un attacco teorico (o un PoC) diventa **codice funzionante**. Richiede **forti competenze tecniche** e spesso è **"esternalizzata"**. Gli **0-day** sono preziosissimi (venduti sui mercati neri) e valgono **finché restano segreti** | giorni / mesi |
| 3 | **Delivery** | L'exploit arriva tramite un **vettore**: **phishing**, **spear phishing** (mirato), **watering hole** (si compromette un sito frequentato dalle vittime). Formati: EXE, ZIP, documenti Office, PDF, JavaScript, Flash… L'**email** è il vettore dominante (92,4%) e i file di primo stadio sono soprattutto **.js** (37%), .vbs, Office e PDF, che poi scaricano il secondo stadio (EXE) | minuti / ore |
| 4 | **Exploitation** | Metodo d'attacco: **0-day**, vulnerabilità nota, **misconfiguration**, **comportamento scorretto dell'utente** | millisecondi |
| 5 | **Installation** | Download del payload, che deve restare **offuscato** mentre attraversa le difese perimetrali: canali sicuri, **offuscamento e polimorfismo**, cifratura, **steganografia**, "usa la fantasia" (tweet, messaggi Facebook…) | millisecondi |
| 6 | **Command & Control (C2)** | Il payload **ripulisce le tracce** dell'infiltrazione, può usare exploit locali per **elevare i privilegi**. Da qui **rilevare l'intrusione è difficilissimo**. Contatta il C2 per istruzioni e moduli, in modo offuscato. Esempi: *downloader.BMP.exe* (comandi cifrati nell'**header di un BMP**), *TROJAN.MSIL.BERBOMTHUM.AA* (comandi nascosti in **immagini JPG su Twitter**: `/print` screenshot, `/processos`, `/clip`, `/username`, `/docs`) | **anni** |
| 7 | **Actions on Objectives** | **Esfiltrazione** (password, chiavi private, documenti, informazioni sulla rete. Con privilegi di admin: installare software, **impersonarti**, fare da **proxy**, **spiarti con la webcam**…). **Lateral spread**: il tuo PC è solo un punto d'accesso a una rete più ampia, e l'attaccante esplora con calma per **restare il più a lungo possibile** | **anni** |

!!! semplice "Cos'è una vulnerabilità?"
    Immagina tre insiemi: i **requisiti** (cosa il software dovrebbe fare), le **funzionalità implementate** (cosa fa davvero) e, dentro queste, **bug** e **feature non desiderate, non progettate o non documentate**. Le **vulnerabilità potenziali** stanno in quella zona di comportamenti non previsti.

!!! esame "Concetti da ricordare per il V/F"
    - La **reconnaissance** è una fase **sottovalutata**, e la **weaponization** è quella che richiede **più competenze tecniche** (spesso esternalizzata).
    - **Delivery, exploitation, installation** durano **minuti, ore, millisecondi**. **C2 e actions on objectives** possono durare **anni**.
    - Uno **0-day** vale finché resta **segreto**. Le vulnerabilità **vecchie** restano largamente sfruttate.

---

## 4. Intelligence-driven defense: usare la kill chain per difendersi

La kill chain non è solo un modo per **descrivere** un incidente: è uno **strumento operativo** per **analizzare** le informazioni raccolte, nella fase di *analysis & production* del ciclo di intelligence (capitolo 12).

### 4.1 Gli indicatori

Un **indicatore** è qualsiasi informazione che descrive **in modo oggettivo** un'intrusione.

| Tipo | Definizione | Esempi |
|---|---|---|
| **Atomico** | Non si può scomporre senza perdere significato | **Indirizzo IP**, email, dominio |
| **Calcolato** (*computed*) | Derivato dai dati dell'incidente tramite elaborazione | **Hash** di un file, **espressione regolare** |
| **Comportamentale** (*behavioral*) | Combinazione di indicatori atomici e calcolati con **logica combinatoria** e quantificatori | *"L'intruso usa inizialmente una backdoor (hash) che genera traffico che corrisponde a una regex, a una certa frequenza, verso un certo IP"* |

Atomici e calcolati sono indicatori di **basso livello** (*raw*), ma non tutti allo stesso modo: un **dominio** porta con sé più informazioni (IP associati, dati di registrazione) di un semplice hash.

### 4.2 Il ciclo di vita di un indicatore

```
REVEALED ──(corrisponde a un PIR? lo sfrutto)──► MATURE ──(viene "colpito")──► UTILIZED
   ▲                                                                              │
   └──────────── l'analisi dell'evento genera NUOVI indicatori ◄──────────────────┘
```

1. **Revealed**: ne vieni a conoscenza (dalla tua analisi, da un report esterno, da un feed CTI).
2. **Mature**: lo **sfrutti**, perché corrisponde a un **PIR** (*Priority Intelligence Requirement*, capitolo 12): lo inserisci nella configurazione dell'**EDR** o del firewall, oppure valuti l'impatto di quel comportamento sul business. A questo punto è già **intelligence azionabile**.
3. **Utilized**: viene effettivamente usato, cioè **"colpito"**. Ad esempio il firewall registra un tentativo di connessione verso l'IP del C2 da un PC che non sapevi compromesso: hai **bloccato** l'esfiltrazione **e** scoperto un nuovo host da analizzare, che genera **nuovi indicatori**.

Molti indicatori maturi **non vengono mai utilizzati**: non rivedrai più quel malware, che è una buona notizia.

### 4.3 Il valore di un indicatore

Il valore **reale** si conosce solo **a posteriori** (dopo l'uso), ma serve stimarlo **prima** per decidere le priorità. Si usa come **proxy** il **costo imposto all'attaccante** per aggirare la contromisura basata su quell'indicatore: è la **Pyramid of Pain** (capitolo 12).

- **IoC** (*Indicator of Compromise*): descrive accuratamente **una specifica intrusione** (hash, dominio del beacon). Uso **reattivo**: blocco, **sinkhole** (il DNS interno risolve il dominio del C2 verso una macchina tua: l'attaccante non se ne accorge e tu osservi il comportamento). Lo usa il **SOC**.
- **IoA** (*Indicator of Attack*): i **TTP**, cioè **come si comporta abitualmente** un attaccante. Uso **proattivo**: cercare segni di un attaccante non ancora rilevato (**threat hunting**).
- **Tool** e **network/host artifact** stanno al confine tra le due categorie.

!!! semplice "Perché si punta al costo per l'attaccante"
    L'attaccante razionale agisce in modo **cost-effective**. L'unico modo per fermarlo è fare in modo che **il costo del successo superi la ricompensa**. Non si tratta tanto di **bloccarlo** quanto di **scoraggiarlo**, come con la serratura di casa: basta che la tua sia migliore di quella del vicino, e il ladro passa oltre.

---

## 5. Kill chain analysis: ricostruire un incidente

**Scenario** (lezione): un dipendente nota il PC lentissimo, l'help desk vede un **processo sconosciuto al 100% di CPU**, la macchina viene isolata. Il primo indicatore è l'**hash del file**, che si mappa sulla fase di **Installation**.

**Metodo:**

1. **Àncora**: piazza l'indicatore iniziale sulla fase corrispondente.
2. **Analisi all'indietro** (verso la reconnaissance): *"per installare questo campione, cosa deve aver fatto prima l'attaccante?"*
    - Formula **ipotesi**: l'utente ha installato software? (No, non ha i diritti.) È stata sfruttata una **vulnerabilità** nel software installato? Elenca il software e le versioni, cerca CVE compatibili. Come è arrivato il codice? Link malevolo (controlla la cronologia del browser) o allegato email (controlla la casella)?
    - **Ogni ipotesi deve avere una regola di falsificazione**: un fatto che, se vero, la **smentisce**. Così escludi quelle non credibili.
    - Per le ipotesi credibili: *"se è andata così, dovrei trovare queste tracce"*. Questo ti spinge a ispezionare **altri asset** e log.
    - Esempio: trovi un'**email con un Excel pieno di macro offuscate**, cioè un nuovo indicatore sulla fase di Delivery.
3. **Analisi in avanti**: il malware ha contattato un C2? Ha fatto altro su questa o altre macchine?
4. A ogni fase identifica i **gap** e cerca **evidenze** per colmarli. Se le trovi, il gap si chiude con un nuovo indicatore. **L'assenza di prove non falsifica un'ipotesi**: l'attaccante nasconde le tracce, e il gap resta aperto ma possibile.

**Risultato tipico**: file installati, IP contattato via HTTP, **CVE del 2009 non patchata**, email (oggetto, IP e indirizzo mittente, corpo), allegato **cifrato** con algoritmo e chiave noti, **lista dei destinatari ricavata da un PDF dimenticato sul sito aziendale** (`tcnom.pdf`): reconnaissance! Ogni elemento è un **IoC**, già **azionabile** a basso livello: patch dei PC vulnerabili, blocco del mittente, hash nell'EDR, regola firewall sull'IP.

---

## 6. Courses of Action (CoA): la matrice delle contromisure

Per ogni **fase** della kill chain e per ogni **indicatore** si sceglie un'**azione**:

| Azione | Significato | Esempio |
|---|---|---|
| **Detect** | **Sapere** che l'indicatore viene usato di nuovo | Regola sul mail server che **dà l'allarme** per email con quelle caratteristiche (delivery); **IDS/EDR** per l'exploitation; **web analytics** per accessi sospetti a file poco usati (reconnaissance: il PDF dimenticato) |
| **Deny** | **Impedire** che l'incidente avvenga | **Eliminare l'allegato** (delivery); **patchare** la vulnerabilità (exploitation); firewall sull'IP del C2 |
| **Disrupt** | **Interrompere** l'attacco in corso | L'EDR **termina** il processo che scrive nella memoria di un altro processo; **DEP** (Data Execution Prevention) |
| **Degrade** | **Ridurre l'efficacia** dell'attacco | Contro un DDoS: il load balancer dirotta le richieste di un certo autonomous system su una sola macchina. L'attaccante deve spendere di più |
| **Deceive** | Far credere all'attaccante di **avere successo**, deviandolo su un'infrastruttura finta | L'email viene aperta in un ambiente simulato (**honeypot**) con **dati falsi**: si osserva cosa fa senza impatto reale |
| **Destroy** | **Eliminare la capacità** dell'avversario | DDoS o intrusione nel C2. **In Italia ed Europa è illegale** per privati e aziende: è riservata alle **forze dell'ordine**. Negli USA alcune modifiche legislative la consentono, con autorizzazione. Esiste una zona grigia per i servizi acquistati all'estero |

La matrice serve a **pianificare gli investimenti**: cosa si implementa subito cambiando una configurazione, cosa richiede budget. Poi va **monitorata l'efficacia** delle misure adottate.

---

## 7. Campaign analysis e altri usi della kill chain

### 7.1 Studiare una campagna

Contro un attaccante **persistente** non si studia più il singolo incidente ma la **campagna**: si mappano **affiancati** sulla kill chain gli indicatori di più tentativi di intrusione.

- **Tentativo 1** (riuscito) → ti difendi. **Tentativo 2** (bloccato al delivery): stesso mittente e stesso algoritmo di cifratura, ma oggetto, destinatari e IP diversi. L'attaccante cambia **dettagli minimi**: è motivato ma investe poco. **Tentativo 3**: cambia mittente, oggetto e corpo, e soprattutto **passa da una vecchia CVE a uno 0-day di PowerPoint** scoperto 3 giorni prima, cambiando la chiave ma **non l'algoritmo**. È **molto motivato** (lo 0-day costa).
- L'attaccante cambia prima gli indicatori **in basso** nella Pyramid of Pain (costano meno) e poi, se non basta, quelli più in alto.
- **Inflection point**: gli indicatori che restano **stabili** da un'intrusione all'altra. L'attaccante, per qualche motivo, non vuole investire nel cambiarli: diventano un **profilo dell'attaccante**, utile per **attribuire** nuovi tentativi allo stesso attore.

!!! esame "Trappole nell'attribuzione"
    - Stesso **IP del C2** ≠ stesso attaccante: potrebbe essere una macchina compromessa le cui **credenziali sono vendute** sul mercato nero a più attori.
    - Stessa **vulnerabilità** ≠ stesso attaccante: dopo la pubblicazione di una CVE **tutti** corrono a sfruttarla (oggi anche generando l'exploit con l'AI e scansionando tutto IPv4).
    - Ciò che caratterizza davvero un attore sono i **comportamenti (TTP)**, in cima alla piramide.

### 7.2 Altri usi della kill chain

- **Pianificazione delle contromisure** a livello operativo (la matrice CoA).
- **Coverage assessment**: le difese coprono tutte le fasi e tutti gli indicatori noti? Ci sono **gap**?
- **Valutazione dell'efficacia** delle contromisure: quali hanno funzionato contro i tentativi ricevuti?
- **Analisi post-mortem**: dopo un attacco riuscito, cosa si poteva fare meglio in ogni fase?
- **Pianificazione degli investimenti**.

### 7.3 Limiti della kill chain

- Dà **una sola vista**: l'**evoluzione temporale** fase per fase. **Non correla** natura dell'attaccante, natura della vittima e asset usati.
- Organizza **IoC**, che sono **conseguenze** dell'uso di una tecnica: evidenze spesso **incomplete** per ricostruire i TTP. Per questo è così difficile risalire la Pyramid of Pain.
- È centrata sugli **attacchi basati su malware**: un DDoS si può mappare, ma forzando lo strumento.
- Assume che l'attaccante segua un **playbook** preciso, mentre a volte devia per opportunità.

Per questo gli analisti la **affiancano** ad altri modelli, primo fra tutti il **Diamond Model** (capitolo 12), dove il legame temporale scompare e ogni evento è descritto da **adversary, capability, infrastructure, victim**.

---

## Formule, sintassi e schemi chiave

```
RECON → WEAPONIZATION → DELIVERY → EXPLOITATION → INSTALLATION → C2 → ACTIONS ON OBJECTIVES
giorni/mesi  giorni/mesi   min/ore      ms              ms          anni        anni
```

| Concetto | Da ricordare |
|---|---|
| Indicatori | **atomico** (IP, email) · **calcolato** (hash, regex) · **comportamentale** (combinazione + logica) |
| Ciclo di vita | **revealed → mature → utilized** (e nuovi indicatori) |
| IoC e IoA | IoC = specifico, reattivo (SOC); IoA = TTP, proattivo (threat hunting) |
| Kill chain analysis | àncora → all'indietro (ipotesi + falsificazione) → in avanti → colmare i gap |
| CoA | **Detect, Deny, Disrupt, Degrade, Deceive, Destroy** (Destroy illegale per i privati in Italia/UE) |
| Campaign analysis | indicatori affiancati; **inflection point** = indicatori stabili → profilo / attribuzione |
| Usi | contromisure, coverage assessment, efficacia, post-mortem, investimenti |
| Limiti | solo vista temporale, solo IoC, centrata sul malware, assume un playbook |

---

## Domande di autoverifica

1. Elenca le **7 fasi** della Cyber Kill Chain con la loro durata tipica. In quale fase un attaccante ha più bisogno di competenze tecniche, e quale è considerata più sottovalutata?
2. Distingui indicatori **atomici**, **calcolati** e **comportamentali**. Descrivi il **ciclo di vita** di un indicatore e la differenza tra **IoC** e **IoA**.
3. Partendo dall'hash di un processo sospetto, descrivi come si conduce una **kill chain analysis** all'indietro e in avanti. Che ruolo hanno le **regole di falsificazione** e come vanno trattati i gap senza evidenze?
4. Illustra la matrice delle **Courses of Action** (Detect, Deny, Disrupt, Degrade, Deceive, Destroy) con un esempio per ciascuna. Perché *Destroy* non è praticabile da un'azienda italiana?
5. Cos'è un **inflection point** nell'analisi di una campagna e perché aiuta l'**attribuzione**? Perché lo stesso IP di C2 o la stessa CVE non bastano ad attribuire due attacchi allo stesso attore? Quali sono i **limiti** della kill chain?
