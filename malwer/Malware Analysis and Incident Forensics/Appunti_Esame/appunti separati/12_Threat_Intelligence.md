# Capitolo 12 — Modelli per la Cyber Threat Intelligence *(solo MAIF)*

<p class="footer-src">Fonti: slide <em>MAIF-02-models_for_threat_intelligence</em> · Lezione del 15/10 (Models for threat intelligence) e seconda parte della lezione del 22/10 (Killchain pt. 3: Pyramid of Pain e Diamond Model) · Prof. L. Querzoni</p>

## Panoramica dell'argomento

Contro attaccanti motivati e persistenti (**APT**) non basta reagire agli incidenti: bisogna **conoscere l'avversario**, cioè chi è, cosa vuole, come agisce e quali contromisure funzionano. La **Cyber Threat Intelligence (CTI)** trasforma **dati** grezzi in **intelligence** che **riduce l'incertezza di una decisione** di qualcuno nell'organizzazione. Qui impari cos'è (e cosa **non** è) la CTI, chi la usa e a quali livelli, il **ciclo di intelligence** con i **PIR**, le fonti, la **Pyramid of Pain** per valutare gli indicatori, e il **Diamond Model** per analizzare gli incidenti, complementare alla kill chain del capitolo 11.

---

## 1. Che cos'è la CTI

### 1.1 Cosa cerchiamo

Gli attacchi più pericolosi sono caratterizzati da **targeting preciso**, tecniche avanzate di intrusione e offuscamento, **controllo completo** (RAT) e **persistenza a lungo termine** (APT). L'attaccante ha **motivazioni, risorse e competenze** sufficienti per provarci a lungo, con più approcci. Per proteggerci dobbiamo sapere:

- **chi** sono;
- **quali obiettivi** hanno. Le motivazioni cambiano il modo di agire: un attaccante politico che vuole danneggiare la reputazione potrebbe lanciare una campagna di fake news invece di compromettere i sistemi;
- **come** agiscono contro di noi;
- quali **misure preventive** sono più efficaci.

!!! esame "Definizione"
    **La Cyber Threat Intelligence è informazione analizzata sugli avversari che riduce l'incertezza di una specifica decisione presa da uno specifico consumatore.**

### 1.2 Cosa la CTI **non** è

| Non è… | Perché |
|---|---|
| **Un feed** | Un abbonamento che consegna flussi di indicatori fornisce **dati sulle minacce, non intelligence**: nessuno li ha analizzati per te, e nessuno conosceva le tue decisioni. Non è **contestualizzato** sul tuo caso |
| **Uno strumento** | Una piattaforma memorizza e instrada l'intelligence, **non la produce**. *"Installare un'istanza di MISP non crea una capacità di CTI."* |
| **Le notizie** | Sapere che c'è stato un breach è **awareness**. Sapere **cosa implica per la tua esposizione** è intelligence |
| **"Teatro dell'attribuzione"** | Nominare un attore statale è l'output **più visibile** e quasi mai **il più utile**. La maggior parte del valore si produce molto più in basso |

### 1.3 Dato, informazione, intelligence

Lo stesso oggetto, ad esempio un IP, ha significati diversi a seconda di **quanto è elaborato**:

| Livello | Esempio | Caratteristiche |
|---|---|---|
| **Dato** | `185.220.101.47` | Fatto isolato. Nessun contesto né significato. **Non supporta decisioni** |
| **Informazione** | *"Exit node Tor, visto in 12 sessioni contro il portale VPN"* | Il fatto è messo **in contesto e correlato**. Utile, ma **non ancora azionabile** |
| **Intelligence** | *"Probabile ricognizione di credential stuffing, coerente con la campagna X"* | Un **giudizio con incertezza dichiarata**. **Cambia una decisione**: imporre l'**MFA** sul portale |

!!! esempio "Due organizzazioni, lo stesso dato"
    | Organizzazione A | Organizzazione B |
    |---|---|
    | **Blocca l'IP** | **Chiede chi c'è dietro** |
    | Ticket chiuso in 4 minuti | Fa *pivoting* sull'IP e trova **9 domini fratelli** |
    | L'avversario **ruota l'infrastruttura** lo stesso giorno | Riconosce una **campagna contro il proprio settore** |
    | Non si è imparato nulla: il lavoro si ripete la settimana dopo | **Cambia una decisione di controllo degli accessi**, non solo una regola del firewall |

---

## 2. Chi usa la CTI e a che livello

| Consumatore | Decisione | Prodotto di cui ha bisogno | Orizzonte |
|---|---|---|---|
| **SOC L1/L2** | Escalare o chiudere | Indicatori **arricchiti e contestualizzati** | **Minuti** |
| **Incident Response** | Contenere e delimitare l'intrusione | Profilo TTP dell'attore, indicatori correlati | Ore–giorni |
| **Threat Hunting** | Quale ipotesi testare | TTP prioritizzati, *hunt package* | Giorni |
| **Detection Engineering** | Quale rilevamento scrivere | Analisi dei gap di copertura **ATT&CK** | Settimane |
| **Vulnerability Mgmt** | Cosa patchare prima | **Evidenze di sfruttamento attivo** | Settimane |
| **Red/Purple Team** | Quale avversario emulare | Piano di emulazione | Mesi |
| **Risk / CISO** | Dove investire | Profilo di minaccia dell'organizzazione | Trimestri |
| **Board / executive** | Budget e priorità | Executive brief in formato **BLUF** (*Bottom Line Up Front*) | Anni |
| **Legal / Compliance** | Se notificare | Ricostruzione **datata e fattuale** | Scadenze legali |

### 2.1 I tre livelli di intelligence

**Esempio**: una campagna di phishing contro l'ufficio finanza, raccontata a tre consumatori diversi.

| Livello | Destinatario | Obiettivo | Contenuto | Validità |
|---|---|---|---|---|
| **Tattico** | **SOC** (operatori di sicurezza) | Bloccare e rilevare | Domini mittenti e pattern di URL, **hash** degli allegati e regola **YARA** | **Giorni**. Leggibile dalle macchine |
| **Operativo** | **IR e Hunting** (manager e analisti) | Capire la campagna | *"L'attore usa phishing con consenso OAuth, non allegati"*. Comportamento post-accesso: regole e inoltri nella casella | **Mesi**. Leggibile dagli umani |
| **Strategico** | **CISO** ed executive | Decidere dove investire | *"Il nostro settore è preso di mira sistematicamente"*. *"Il terreno conteso è l'identità, non l'endpoint"* | **Anni**. Orientata alle decisioni |

Obiettivi della "**actionable intelligence**" (iSIGHT Partners): **strategico** = capire le minacce credibili in relazione all'**impatto sul business**; **operativo** = formulare approcci e **prioritizzare** le attività del team; **tattico** = capire come mitigare e **far fare il lavoro pesante agli strumenti**.

!!! semplice "Più si sale, più dura (e più è difficile da ottenere)"
    L'informazione tattica decade in fretta: l'IP del C2 vale per giorni, e le decisioni del SOC si prendono in minuti. Quella strategica vale per anni ma richiede molta più analisi. La CTI ben fatta serve a **tutti** i livelli, e il suo valore più alto è **ai vertici**, dove si prendono le decisioni più importanti.

---

## 3. Il ciclo di intelligence

Un processo di threat intelligence efficace ha lo scopo di **caratterizzare le minacce** per identificare **controlli preventivi** utili: identificare gli attaccanti → profilarli → identificare le tattiche chiave → **ricostruirne il playbook** → riprodurlo → usare i risultati. Il riferimento sono i manuali militari (US Army FM 2-0, Joint Publication 2-0).

| # | Fase | Input e output |
|---|---|---|
| 1 | **Direction** (planning & direction) | I decisori dichiarano **cosa devono sapere**. Si scrivono requisiti e **PIR** e si produce un **piano di raccolta** |
| 2 | **Collection** | Si raccolgono dati secondo il piano: telemetria interna, fonti aperte, feed commerciali, comunità di condivisione |
| 3 | **Processing** | I dati grezzi diventano utilizzabili: **normalizzati, de-duplicati, tradotti, arricchiti, invecchiati** |
| 4 | **Analysis** (& production) | L'informazione elaborata diventa **intelligence**, con modelli e tecniche strutturate (kill chain, Diamond…) |
| 5 | **Dissemination** | L'intelligence arriva al consumatore **nel formato e nei tempi** in cui può agire |
| 6 | **Feedback** | Il consumatore dice se è servita. La decisione è stata efficace? La domanda è ancora valida? I requisiti vengono **rivisti** e il ciclo riparte |

Il ciclo non è solo una sequenza di azioni sui dati: produce anche feedback per **migliorare il processo CTI stesso**.

### 3.1 Priority Intelligence Requirement (PIR)

!!! esame "Definizione di PIR"
    Un **PIR** è **una domanda la cui risposta cambia una decisione che una persona con nome deve prendere entro una data.**

Un PIR:

- **deve essere una domanda**, non un argomento generico. *"Ransomware"* è sbagliato perché non chiarisce l'intento. *"Quali dei primi cinque gruppi ransomware il nostro EDR non rileverebbe all'accesso iniziale?"* è una domanda con intento chiaro;
- **deve appartenere al suo consumatore**: il proprietario definisce il PIR, il team CTI lo serve, il proprietario consuma gli output;
- **deve essere legato a una decisione**: senza decisione produce intelligence non azionabile;
- **deve essere legato a un tempo**: solo le decisioni con una scadenza sono utili.

**Gerarchia dei requisiti:**

| Livello | Cos'è | Esempio | Chi lo scrive |
|---|---|---|---|
| **IR** (*Intelligence Requirement*) | Un tema ampio da capire | *"Capire le minacce alle nostre operazioni di pagamento europee"* | CTI lead con gli stakeholder |
| **PIR** (*Priority IR*) | Domanda prioritizzata, legata a una decisione, con scadenza | *"Quali gruppi ransomware hanno colpito i processori di pagamento UE negli ultimi 12 mesi, e come ottengono l'accesso iniziale?"* | CTI lead, approvato dal consumatore |
| **SIR** (*Specific IR*) | Sotto-domanda che risponde in parte a un PIR | *"Quali di questi gruppi usano account validi per l'accesso iniziale?"* | Analista |
| **EEI** (*Essential Elements of Information*) | L'**osservabile concreto** da raccogliere | Liste delle vittime sui leak site, report di IR, annunci di **IAB** (*Initial Access Broker*) per il nostro settore | Analista / collector |

**Le 5 proprietà di un buon PIR:**

1. **Legato a una decisione**: sai nominare la decisione e chi la prende;
2. **Specifico**: delimitato per settore, area geografica, tecnologia o tempo;
3. **Rispondibile**: con i dati che hai o che puoi ragionevolmente ottenere;
4. **Con scadenza**, perché la decisione ne ha una;
5. **Falsificabile**: si può dire quale evidenza lo risolverebbe, **anche contro** la risposta attesa.

| ❌ Scritto male | ✅ Ben formato |
|---|---|
| *Quali sono le minacce attuali?* | *Quali attori hanno colpito i processori di pagamento retail UE da gennaio 2026, e con quale vettore di accesso iniziale?* |
| *APT29 è una minaccia per noi?* | *Un attore con i TTP attribuiti ad APT29 è stato osservato contro organizzazioni che usano il nostro stack di identità, negli ultimi 18 mesi?* |
| *Monitorate il dark web.* | *Credenziali dei nostri domini sono in vendita sui mercati dei log di infostealer, e in che volume, mese per mese?* |
| *Siamo sicuri contro il ransomware?* | *Quali dei primi cinque gruppi ransomware per numero di vittime il nostro EDR non rileverebbe all'accesso iniziale?* |
| *Dateci intelligence sulla supply chain.* | *Quali dei nostri 20 fornitori più critici hanno dichiarato un breach o sono apparsi su un leak site negli ultimi 24 mesi?* |

**Da dove nascono i PIR:**

- **Crown jewel analysis**: cosa farebbe davvero male se fosse perso, divulgato o fermato?
- **Threat modelling** dell'organizzazione: settore, geografia, dimensione, stack tecnologico, profilo pubblico, partner. Determinano **chi può essere plausibilmente interessato a te**.
- **Lezioni dagli incidenti passati**: la propria storia degli incidenti è la fonte di requisiti **più sottoutilizzata** in quasi tutte le organizzazioni.
- **Stakeholder**: chiedi con quale decisione sono in difficoltà. La maggior parte non sa cosa chiedere finché non glielo chiedi.

!!! esame "L'errore comune"
    La maggior parte dei team CTI **raccoglie ciò che è facile raccogliere** e poi cerca una domanda a cui potrebbe rispondere. Il sintomo è misurabile: il **volume di indicatori cresce** trimestre dopo trimestre e **nessuno stakeholder sa nominare una decisione** guidata dalla CTI.

### 3.2 Fonti dei dati

| Fonte | Cosa dà | Punto di forza | Debolezza |
|---|---|---|---|
| **Telemetria interna** | Cosa ti è successo davvero | *Ground truth*, alta rilevanza | Limitata alla tua visibilità |
| **Storia dei propri incidenti** | Chi ti ha già preso di mira | **La fonte più predittiva** che hai | Campione piccolo, spesso non documentato |
| **Comunità di condivisione** | Osservazioni dei pari, allerta precoce | Rilevanza per il settore, fiducia | Richiedono **reciprocità** e impegno |
| **Report dei vendor** | Analisi approfondite di attori e campagne | Competenza, telemetria su larga scala | **Incentivo di marketing**, caos dei nomi |
| **Feed aperti** | Indicatori in volume | Gratuiti, immediati | **Rumorosi, vecchi**, raramente contestualizzati |
| **Feed commerciali** | Indicatori curati, report finiti | Copertura, SLA | Costo, sovrapposizioni, metodologia opaca |
| **Underground / dark web** | Access broker, leak, chiacchiere | Segnale precoce sulle intenzioni | **Esposizione legale ed etica** |
| **Honeypot, sinkhole, scansioni** | Infrastruttura avversaria su larga scala | Osservazione originale | Costo operativo |

Le organizzazioni scelgono livelli di maturità diversi: CTI fatta in casa (costosa ma su misura), acquistata da un fornitore (molto costosa), o soluzioni intermedie.

### 3.3 Pre-elaborazione (processing)

- **Normalizzazione**: una sola rappresentazione per tipo di oggetto. Indicatori **defanged** (ad esempio `hxxp://evil[.]com`), **timestamp in UTC**, nomi degli attori coerenti.
- **De-duplicazione**: lo stesso indicatore arriva da più feed. Va unificato per avere metriche pulite.
- **Arricchimento**: geolocalizzazione, WHOIS, passive DNS, reputazione, first/last seen. **È l'arricchimento a trasformare il dato in informazione.**
- **Invecchiamento e decadimento** (*ageing & decay*): un indicatore non è vero per sempre. Un modello di decadimento **riduce la confidenza nel tempo** e alla fine lo ritira automaticamente.
- **Controllo qualità**: i feed contengono **sinkhole dei difensori stessi**, **resolver DNS pubblici**, indirizzi di **CDN**. Bloccarli farebbe danni.

### 3.4 Rendere l'intelligence azionabile: l'economia dell'attaccante

L'attaccante sceglie gli attacchi **meno costosi e più redditizi** in base a chi sono i bersagli, al tasso di successo richiesto e alla velocità di conversione.

| Economici, redditizi, scalabili o ripetibili | Costosi, poco redditizi, non scalabili o irripetibili |
|---|---|
| Phishing | Vulnerabilità web |
| Riuso di credenziali | **0-day** |
| Vulnerabilità note **con exploit pubblico** | Vulnerabilità note **senza** exploit pubblico |
| Macro di Office | Dispositivi embedded |
| Spyware | Debolezze crittografiche |
| Compromissione di fornitori | Insider threat |

---

## 4. La kill chain come metodo di analisi (richiamo)

La kill chain (Hutchins et al., *"Intelligence-Driven Computer Network Defense Informed by Analysis of Adversary Campaigns and Intrusion Kill Chains"*, 2011) **non è solo un modo per rappresentare gli attacchi, ma una metodologia per analizzare i tentativi di intrusione ed estrarne intelligence azionabile**. Indicatori, ciclo di vita, ricostruzione, Courses of Action e campaign analysis sono nel **Capitolo 11**.

**Ricostruzione in 5 passi (slide):**

1. **Anchor**: piazza l'osservazione sulla catena (hash dell'implant = installation; beacon = C2);
2. **Work backwards**: cosa doveva essere vero perché succedesse?
3. **Work forwards**: cosa viene dopo se l'avversario non viene fermato? È ciò che **cerchi ora**;
4. **Mark the gaps**: ogni fase senza evidenza è un **gap di raccolta** oppure un passo **non avvenuto**: decidi quale, e dichiaralo;
5. **Extract indicators**: per ogni fase registra ciò che puoi **riconoscere di nuovo**, e a che livello della piramide si trova.

**Caso Hutchins et al. (2009, settore difesa USA)**: tre tentativi con PDF o PPT malevoli.

| Fase | Intrusione 1 | Intrusione 2 | Intrusione 3 |
|---|---|---|---|
| Recon | PDF benigno `tcnom.pdf` (lista destinatari dal sito AIAA) | PDF benigno `MDA_Prelim_09.pdf` | PPT benigno |
| Weaponization | Cifratura banale, **chiave 1** | Cifratura banale, **chiave 1** | Cifratura banale, **chiave 2** |
| Delivery | `dn…etto@yahoo.com`, IP 60.abc.xyz.215 | **stesso mittente**, IP **216.abc.xyz.76** | `ginette.c…@yahoo.com`, **stesso IP 216…76** |
| Exploitation | CVE-2009-0658 | CVE-2009-0658 | **0-day PowerPoint** (poi CVE-2009-0556) |
| C2 | 202.abc.xyz.7 | 202.abc.xyz.7 | 202.abc.xyz.7 |
| Objectives | N/A | N/A | N/A |

Grazie agli indicatori maturi, la **terza intrusione fu bloccata al delivery nonostante lo 0-day**: l'attaccante aveva riusato algoritmo, installer, backdoor e C2. *"Qualsiasi componente ripetuto dall'attaccante è una debolezza"*: la **persistenza** dell'avversario diventa un vantaggio per il difensore.

**Campagne: regole pratiche:**

- tabula le intrusioni affiancate (una colonna per intrusione, una riga per fase);
- cerca gli IoC ripetuti: sono le potenziali **invarianti** dell'avversario;
- **pesa per costo del cambiamento**: un IP condiviso prova poco, una stranezza condivisa nel protocollo C2, lo stesso packer o lo stesso approccio operativo provano molto;
- attenzione all'**infrastruttura condivisa**: due attori diversi che usano lo stesso hosting *bulletproof* o lo stesso RAT commerciale non sono lo stesso attore;
- produci un'**ipotesi di campagna** con confidenza e con l'evidenza che la falsificherebbe.

**Limiti della kill chain** (slide): centrata sull'utente, descrizione di basso livello degli osservabili, troppo centrata sul malware, molte varianti, gli attaccanti non sempre seguono un playbook.

---

## 5. La Pyramid of Pain

Serve a stimare il **valore di un indicatore prima di usarlo**, attraverso il **costo ("dolore") imposto all'attaccante** quando il difensore lo neutralizza.

```
                ▲  difficile per l'attaccante cambiarlo / alto valore
           ┌─────────┐
           │  TTPs   │   Tough!         ← IoA (Indicators of Attack)
          ┌┴─────────┴┐
          │   Tools   │   Challenging
         ┌┴───────────┴┐
         │Network/Host │   Annoying
         │  Artifacts  │
        ┌┴─────────────┴┐
        │ Domain Names  │   Simple
       ┌┴───────────────┴┐
       │  IP Addresses   │   Easy
      ┌┴─────────────────┴┐
      │   Hash Values     │   Trivial      ← IoC (Indicators of Compromise)
      └───────────────────┘
                ▼  facile da ottenere / basso valore
```

| Livello | Definizione | Costo di un cambio per l'attaccante |
|---|---|---|
| **Hash** (MD5, SHA1…) | Identificano campioni specifici | **Banale**: cambia una riga e ricompila. Ce ne sono **enormi quantità** (feed automatici negli EDR) |
| **IP** | Indirizzi o netblock dell'attaccante | Facile: un altro provider o una macchina compromessa comprata sul dark web |
| **Domini** | Anche sotto-domini (`this.is.sooooo.evil.net`) | Semplice, ma costa registrazione e configurazione |
| **Network artifact** | Pattern di URI, info di C2 nel protocollo, **User-Agent** o SMTP Mailer distintivi | Fastidioso: deve **riprogettare il protocollo** (codice nel malware e nel C2) |
| **Host artifact** | Chiavi di registro, file e directory creati, nomi di servizi | Fastidioso |
| **Tool** | Software portato dall'attaccante (framework di exploit, RAT) | Impegnativo: deve trovarne o comprarne un altro, e sono asset rari |
| **TTP** | **Come** l'avversario raggiunge l'obiettivo. Esempio: *"dump delle credenziali in cache e riuso in attacchi Pass-the-Hash"* | **Durissimo**: deve **rivedere da zero** il proprio modo di attaccare |

- **IoC** (in basso) e **IoA** (in alto, i TTP comportamentali). Tool e artifact stanno a cavallo. Vedi il Capitolo 11 §4.3 per SOC e threat hunting.
- Gli indicatori in basso sono **economici** da ottenere e gestire (automazione) ma **poco efficaci**, quelli in alto sono **molto efficaci** ma difficili da estrarre. **Tutti sono utili**, a livelli diversi. Le tecniche di analisi servono a **distillare indicatori di alto livello a partire da quelli di basso livello**.

---

## 6. Il Diamond Model of Intrusion Analysis

Riferimento: Caltagirone, Pendergast, Betz, 2013. Guida l'analisi attraverso passi predefiniti che, **partendo dagli indicatori**, cercano di identificare **fatti di alto livello** sugli incidenti. È **complementare** alla kill chain: qui **il legame temporale tra le fasi scompare**.

- Descrive gli **eventi** di sicurezza tramite pochi aspetti fondamentali.
- Collega gli eventi di una stessa intrusione tramite **activity thread**.
- Identifica i punti in comune tra thread, formando **activity group** utili alla pianificazione strategica. È oggi l'approccio standard per l'**attribuzione**.

### 6.1 L'evento e le quattro feature fondamentali

> *"Per ogni evento di intrusione esiste un **avversario** che compie un passo verso un obiettivo usando una **capacità** su un'**infrastruttura** contro una **vittima** per produrre un risultato."*

```
                 ADVERSARY
                 /       \
                /         \          Meta-feature: Timestamp, Phase, Result,
     CAPABILITY ─────────── INFRASTRUCTURE    Direction, Methodology, Resources
                \         /
                 \       /
                  VICTIM
```

Gli archi sono **adversary–capability**, **adversary–infrastructure**, **infrastructure–capability**, **infrastructure–victim**, **capability–victim**. **Manca l'arco adversary–victim**: l'avversario raggiunge la vittima solo **tramite** capacità e infrastruttura. Per questo il modello di base **non aiuta a studiare le motivazioni** (per quello c'è l'estensione socio-politica).

| Feature | Definizione | Sotto-elementi |
|---|---|---|
| **Adversary** | Attore o organizzazione responsabile dell'uso di una capacità contro la vittima. Spesso **vuoto** al momento della scoperta | **Operator**: chi esegue materialmente l'intrusione. **Customer**: chi ne beneficia (può coincidere o no) |
| **Capability** | Strumenti e/o tecniche usati nell'evento | **Capability capacity**: tutte le vulnerabilità ed esposizioni sfruttabili da quella capacità. **Adversary arsenal**: l'insieme delle capacità. **Il C&C è tipicamente una capacità** |
| **Infrastructure** | Strutture fisiche e/o logiche usate per consegnare una capacità, mantenerne il controllo e ottenere risultati | **Tipo 1**: controllata direttamente. **Tipo 2**: controllata da un intermediario (ad esempio host compromessi). **Fornitori di infrastruttura pubblica** |
| **Victim** | Bersaglio contro cui si sfruttano vulnerabilità e si usano capacità | **Persona**: individuo o organizzazione. **Asset**: superficie d'attacco (reti, host, email, IP, account social…). **Victim susceptibilities**: le sue vulnerabilità sfruttabili |

Formalmente un evento è una **n-upla etichettata** in cui **ogni feature ha una propria confidenza**: ⟨Adversary, conf⟩, ⟨Capability, conf⟩, ⟨Infrastructure, conf⟩, ⟨Victim, conf⟩, timestamp, phase, result, direction, methodology, resources. Le feature si possono espandere in sotto-tuple (ad esempio Victim → organizzazione, IP, hostname, applicazione, porta). **Le feature vuote sono gap di conoscenza** che spingono a ulteriore pivoting.

**Meta-feature:**

- **Timestamp** (inizio e fine);
- **Phase**: il ruolo logico nell'activity thread (si può usare il gergo della kill chain);
- **Result**: qualitativo ⟨Success, Failure, Unknown⟩, informativo (C, I o A compromessa), dettagli sugli asset;
- **Direction**: Victim→Infrastructure, Infrastructure→Victim, Infrastructure→Infrastructure, Adversary→Infrastructure, Infrastructure→Adversary, bidirezionale, sconosciuta;
- **Methodology**: classe generale di attività (spear-phish, content delivery, SYN flood…), meglio da una tassonomia esistente;
- **Resources**: elementi di supporto (software, conoscenza, informazioni, hardware, fondi, strutture, accessi).

**Estensioni** (*Extended Diamond*):

- **Social-political** (asse adversary–victim): la **relazione** tra avversario e vittima, con **intento** e **persistenza**. Utile a definire uno *threat space* condiviso con altre vittime;
- **Technology** (asse capability–infrastructure): la tecnologia che collega e abilita infrastruttura e capacità.

### 6.2 Analytical pivoting

Si parte da un indicatore e si usano **gli archi del diamante** per trovarne altri.

!!! esempio "Pivoting (slide)"
    1. **Victim**: malware trovato sul PC `192.168.60.211`.
    2. → **Capability**: il malware ha hash `0606c10388c306f…` (lo si mappa sulla capacità). Il reverse engineering rivela un URL di C&C.
    3. → **Infrastructure**: l'URL `info.officelatest[.]com` si risolve nell'IP `142.91.132.23`, che è stato contattato.
    4. → **Adversary**: il dominio risulta registrato da `tommy.bibber…@ddd.com`, un indizio sull'avversario.

**Approcci:**

- **victim-centered** (il più comune: **si parte quasi sempre dalla vittima**): i dati sulla vittima rivelano capacità e infrastrutture;
- **capability-centered**: dalla capacità si risale ad altre vittime, all'infrastruttura, alla tecnologia, ad altre capacità e a indizi sull'avversario;
- **infrastructure-centered**: dall'infrastruttura malevola ad altri elementi. L'accesso è **difficile**;
- **adversary-centered**: riservato soprattutto alle **forze dell'ordine**.

### 6.3 Activity thread, adversary process e activity group

- **Activity thread**: eventi collegati da **archi causali** ("questo evento è avvenuto a causa di, e dopo, quell'altro"), ordinati per fase. Linee **piene** = evidenza, **tratteggiate** = ipotesi.
    - **Correlazione verticale** (dentro una coppia avversario–vittima): identifica i gap, li colma, stabilisce relazioni causali;
    - **Correlazione orizzontale** (tra thread di vittime diverse): gap comuni, conoscenza di un thread usata per colmare i gap di un altro, **feature comuni** tra vittime che portano a un activity group.
- **Adversary process**: si **tolgono i dettagli** e si tengono gli elementi ricorrenti (ad esempio ricerca web "network administrator" → email con allegato trojanizzato → exploit locale specifico → HTTP POST dalla vittima). È un sotto-processo da confrontare con altri thread.
- **Activity-attack graph**: si sovrappongono gli activity thread (i percorsi che l'avversario **ha preso**) a un attack graph tradizionale (i percorsi che **potrebbe prendere**), per prevedere i percorsi futuri e quelli preferiti.
- **Activity group**: cluster di eventi e thread simili. Processo in **6 passi**:
    1. **Analytic problem**: il problema da risolvere raggruppando;
    2. **Feature selection**: le feature e i processi avversari su cui basare la classificazione (ad esempio processo A→B→C + MD5 della capacità + IP dell'infrastruttura);
    3. **Creation**: si creano i gruppi (con un'*activity group creation function*). Gli eventi che non corrispondono restano **outlier**;
    4. **Growth**: i nuovi eventi vengono classificati nei gruppi esistenti;
    5. **Analysis**: si analizzano i gruppi per rispondere al problema;
    6. **Redefinition**: i gruppi vanno ridefiniti periodicamente per restare accurati.

!!! semplice "Kill chain e Diamond insieme"
    Ogni **diamante** descrive un singolo **evento** e si mappa su una fase. Mettendo i diamanti in sequenza temporale lungo la **kill chain** ottieni la storia completa dell'intrusione. La kill chain dà il **quando** e l'ordine, il diamante il **chi, cosa, con cosa, contro chi**.

---

## Formule, sintassi e schemi chiave

| Concetto | Da ricordare |
|---|---|
| CTI | informazione **analizzata** sugli avversari che **riduce l'incertezza di una decisione specifica di un consumatore specifico** |
| Non è | un feed, uno strumento (MISP), le notizie, teatro dell'attribuzione |
| Dato → informazione → intelligence | fatto isolato → contesto e correlazione → giudizio con incertezza che **cambia una decisione** |
| Livelli | **tattico** (SOC, giorni, machine-readable) · **operativo** (IR/hunting, mesi) · **strategico** (CISO/board, anni) |
| Ciclo | **Direction → Collection → Processing → Analysis → Dissemination → Feedback** |
| PIR | domanda + decisione + persona con nome + scadenza. Proprietà: decision-tied, specific, answerable, time-bound, **falsifiable**. Gerarchia **IR → PIR → SIR → EEI** |
| Processing | normalizzazione (defang, UTC), de-duplicazione, **arricchimento** (dato → informazione), ageing/decay, controllo qualità |
| Pyramid of Pain | Hash < IP < Domini < Network/Host artifact < Tool < **TTP** |
| Diamond | **Adversary, Capability, Infrastructure, Victim** + meta-feature; manca l'arco adversary–victim; pivoting (si parte dalla vittima); activity thread (verticale/orizzontale) → adversary process → **activity group** (6 passi) |

---

## Domande di autoverifica

1. Dai la definizione di **Cyber Threat Intelligence** e spiega perché un feed di indicatori o un'istanza di MISP non sono CTI. Qual è la differenza tra dato, informazione e intelligence? Usa l'esempio dell'IP del nodo Tor.
2. Descrivi i livelli **tattico, operativo e strategico** dell'intelligence (destinatari, contenuti, validità) e almeno quattro consumatori della CTI con il relativo orizzonte temporale.
3. Elenca e spiega le fasi del **ciclo di intelligence**. Cos'è un **PIR**, quali sono le sue cinque proprietà, e qual è la differenza tra IR, PIR, SIR ed EEI? Riscrivi *"Monitorate il dark web"* come PIR ben formato.
4. Cos'è la **Pyramid of Pain**? Elenca i livelli dal basso all'alto e spiega perché bloccare un TTP impone all'attaccante un costo molto maggiore che bloccare un hash. Come si collegano IoC e IoA alla piramide?
5. Descrivi il **Diamond Model**: le quattro feature, le meta-feature, il significato dell'arco mancante adversary–victim, l'**analytical pivoting** con un esempio, e come si passa da eventi ad **activity thread** e **activity group**.
