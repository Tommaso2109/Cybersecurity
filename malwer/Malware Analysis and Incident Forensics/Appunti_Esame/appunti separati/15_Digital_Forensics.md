# Capitolo 15 — Digital Forensics e Memory Forensics *(solo MAIF)*

<p class="footer-src">Fonti: slide <em>MAIF-04-Forensics</em> · Lezioni del 05/11 (Digital forensics pt. 1) e del 19/11 (pt. 2) · Prof. D. C. D'Elia</p>

## Panoramica dell'argomento

L'**analisi forense digitale** ricostruisce **rigorosamente** cosa è successo, con metodi che **preservano l'integrità delle prove**, così che i risultati siano **difendibili**, anche in tribunale. Si distingue dall'**incident response**, che dà priorità a contenimento e ripristino, ma le sue best practice servono anche lì (analisi post-mortem di host infetti). Qui impari il **processo forense in 8 fasi**, la **catena di custodia**, l'**ordine di volatilità**, la scelta tra acquisizione **live e dead**, la **copia forense** dei dischi (e perché gli **SSD** sono un problema), e la **memory forensics** con **Volatility**: processi, strutture del kernel (KDBG, EPROCESS), ricerca di malware nascosto e YARA sulla memoria.

---

## 1. Forensics e incident response

| | **Incident response** | **Forensic analysis** |
|---|---|---|
| Priorità | **Contenimento e ripristino** | **Ricostruire rigorosamente** cosa è successo, **preservando le prove** |
| Fasi | Preparation → Identification → Containment → Eradication → Recovery → Lessons learned | Acquisizione delle prove, analisi di log e timeline, analisi dei media (file system), ricerca di stringhe, recupero dati, analisi degli artefatti (malware), reporting |

**Compiti tipici della forensics:**

- **acquisire le prove senza alterarle**: immagini disco, dump della RAM;
- estrarre e correlare i **log** per costruire **timeline**;
- analizzare i **file system** e **recuperare contenuti cancellati**;
- cercare in media e memoria **stringhe e contenuti strutturati**;
- esaminare **resti di malware** (ad esempio codice iniettato);
- produrre **report strutturati e "difendibili"** per i team di IR o per le autorità.

!!! esempio "Il conflitto IR / forensics"
    Con un ransomware in corso, l'IR vuole **spegnere o isolare subito** la macchina, mentre la forensics vorrebbe prima **dumpare la RAM** (dove potrebbe esserci la **chiave di cifratura**) e acquisire le immagini. Se acquisire richiede tempo durante cui la cifratura continua, bisogna scegliere: è un compromesso che richiede **esperienza e competenza**.

---

## 2. Cos'è la digital forensics

- **Definizione**: acquisizione, preservazione e analisi di informazioni memorizzate elettronicamente **in modo da supportarne l'ammissibilità** come prova, reperto o dimostrazione **in tribunale**.
- **"Forensic"** (Eoghan Casey): *"caratteristica di una prova che ne soddisfa l'idoneità ad essere ammessa come fatto e la capacità di persuadere sulla base di una dimostrazione (o di un'alta confidenza statistica)"*.
- Le **prove digitali** sono **reperti** (sequenze di bit) prodotti da una o entrambe le parti di un processo. La **testimonianza** deve stabilire il **processo** usato per **identificare, raccogliere, preservare, trasportare, conservare, analizzare, interpretare, attribuire e ricostruire** l'informazione, e che la prova riflette la sequenza di eventi che si sostiene l'abbia prodotta.
- Le prove digitali sono tipicamente **latenti**: diventano visibili al livello di dettaglio voluto **solo con strumenti specializzati**.
- La loro affidabilità dipende dalla **corretta interpretazione dei dati e del contesto**. Per intenzione o per errore, una delle parti può alterare contenuto o contesto, distorcendo **contenuto, tempi, relazioni o significato** e portando a **falsi positivi o falsi negativi**.
- In senso più ampio, oggi "forensics" indica anche l'**analisi post-mortem di asset compromessi**: host infetti, server violati, tracce di rete sospette. Le best practice valgono sia per la forensics classica sia per l'IR.

---

## 3. Il processo forense in 8 fasi

| # | Fase | Domanda | Punti chiave |
|---|---|---|---|
| 1 | **Identification** | Cosa potrebbe essere una prova rilevante? | Enorme quantità di prove potenziali (processi, comunicazioni, file system), anche **disperse in rete**. Si possono identificare **in anticipo** durante il risk assessment |
| 2 | **Acquisition & Collection** | Come catturarla in modo affidabile? | **Preservare l'integrità**. Lavorare su una **copia**, non sull'originale. Spesso si raccolgono grandi quantità di dati da esaminare poi in laboratorio (attenzione alla **privacy**). I dispositivi **non devono essere alterati** |
| 3 | **Transportation** | Come spostarla senza rischi? | **Fisico**: minimizzare il rischio di danni accidentali. **Elettronico**: meccanismi (checksum, anti-tampering) per **dimostrare l'assenza di errori o manomissioni** |
| 4 | **Storage** | Dove conservarla in modo sicuro e integro? | Per tutta la durata del processo. Attenzione a **decadimento** dei supporti, cambiamenti ambientali, incidenti (incendi, alluvioni), limiti del **GDPR** sui dati personali |
| 5 | **Analysis, Interpretation, Attribution** | Cosa significa e chi è stato? Quale storia racconta? | Considerare **spiegazioni alternative** e il **grado di certezza**: *"In base alle prove a mia disposizione in questo momento, sembra che X abbia fatto Y producendo Z"*. Collegare il digitale con prove **fisiche**. Le sequenze possibili sono finite ma enormi: si caratterizzano **pattern e scenari omogenei**. **È la fase che separa i bravi dai mediocri** |
| 6 | **Reconstruction** | Quale sequenza di eventi è davvero avvenuta? | Utenti e software si comportano in modi diversi. Collegare gli eventi alle prove e **identificare i gap**, che suggeriscono nuove direzioni d'indagine |
| 7 | **Presentation** | Come comunicare in modo chiaro e oggettivo? | Report, deposizioni, testimonianze. *"Più arte che scienza"*. **Conosci il tuo pubblico** (giudici, giurie non tecniche): affidabile, convincente, chiaro |
| 8 | **Destruction** | Quando consentito, come ritirare le prove in sicurezza? | Spesso il tribunale ordina **distruzione o restituzione** a fine procedimento (segreti industriali, dati riservati, opere protette) |

### 3.1 Catena di custodia (*chain of custody*)

- È il processo che **documenta come una prova è stata raccolta, tracciata e protetta** nel suo percorso fino al tribunale.
- **Senza catena di custodia la prova perde valore.** *"Tratta tutto come se dovesse finire in tribunale."*
- **Il documento iniziale** contiene:
    - numero del caso;
    - azienda incaricata dell'indagine e investigatore assegnato;
    - breve descrizione del caso;
    - chi ha **duplicato** i dati;
    - **data e ora** di inizio custodia;
    - **dove** è stato trovato il supporto fisico;
    - **produttore, modello e numero di serie** del supporto.
- **A ogni passaggio** a un nuovo investigatore si aggiungono: nome, data e ora di **presa in custodia** e di **rilascio**, **azioni eseguite** sulla prova.

---

## 4. Raccolta dei dati

### 4.1 Stati del sistema e volatilità

La raccolta avviene in tre stati principali: sistema **acceso e connesso**, **acceso e disconnesso** dalla rete, **spento**.

**Volatilità**: alcune prove degradano **nel tempo** o **cambiando lo stato** della macchina.

- La RAM **non sopravvive allo spegnimento**.
- Lo stato di rete cambia quando le connessioni si chiudono o se ne aprono di nuove.
- Le **chiavi di cifratura** non sono disponibili a macchina spenta, e i **dischi cifrati** possono diventare inaccessibili.
- Il **malware fileless** esiste solo in memoria.

**Ordine di volatilità** (riferimento: **RFC 3227**, *Guidelines for Evidence Collection and Archiving*):

1. **Memoria**
2. **Processi in esecuzione**
3. **Stato di rete**
4. **Storage permanente**

Si raccoglie **prima ciò che degrada più in fretta**, **minimizzando l'impatto** sul sistema. Lo stato del sistema verrà comunque modificato, quindi **documenta tutto ciò che fai**. **Pianifica**: cosa cerchi, dove si trova, come lo ottieni.

### 4.2 Spegnere o no? Acquisizione dead o live

| Opzione | Effetti |
|---|---|
| **Staccare la corrente / la batteria** | **Distrugge le prove volatili**, ma preserva ciò che era completamente scritto al momento del sequestro |
| **Spegnimento "pulito"** | **Altera file di sistema** e permette a eventuale **software di pulizia** di girare. In pratica ha poco senso |

| Acquisizione **dead** quando… | Acquisizione **live** quando… |
|---|---|
| Il sistema è **instabile**, c'è un'**attività distruttiva in corso**, si sospetta un **dead man's switch** (il malware distrugge tutto se rileva un'indagine) | Servono le **chiavi di cifratura del disco** |
| Serve una **forte garanzia** contro l'alterazione delle prove | Bisogna preservare **malware fileless**, processi o codice sospetti (il payload iniettato non lo trovi altrove) |
| | Lo **stato di rete** e i log volatili sono essenziali per spiegare l'attività |

**Nel dubbio: dumpa la RAM e prendi artefatti minimi, poi decidi** se serve un'acquisizione completa. *La scelta sbagliata può distruggere le prove per sempre.*

### 4.3 La copia forense

- La raccolta si fa ottenendo una **"copia forense"** dei dati originali. La **prima** copia si chiama **"best evidence"**: è relativamente facile dimostrare che corrisponde completamente all'originale.
- Si usano **funzioni hash** per ottenere impronte dei dati, che poi vengono **firmate e marcate temporalmente**.
- La copia deve avvenire **con la garanzia di non modificare l'originale**. Non sempre è possibile: spesso basta una **buona documentazione** del processo. **Minimizza la tua impronta.**

### 4.4 Triage acquisition: serve davvero acquisire tutto?

```
Dump della RAM → Controllo della cifratura del disco (EDD) → Immagine di triage rapida → Analisi del triage
                                                                       → (solo se serve) Immagine completa dei dischi
```

**Prove minime su Windows** (prendi subito ciò che muore in fretta o che sblocca tutto il resto):

1. **Immagine della memoria**: chiavi, codice iniettato, processi volatili;
2. **Stato della cifratura del disco**: è montato? La chiave è accessibile?
3. **Artefatti chiave** per un'acquisizione rapida (ad esempio con **FTK Imager**):
    - **hive del registro**;
    - file **LNK** e **Jump list**;
    - **Prefetch** (programmi eseguiti);
    - **Event log**;
    - dati del **browser**;
    - **Cestino**;
    - **MFT** (*Master File Table*) e log/**journal NTFS**;
    - **Pagefile** e file di **ibernazione** (se disponibili).

---

## 5. Copia forense di un hard disk

- Una **copia bit a bit** è fattibile. Ma **basta avviare il PC** per modificare il contenuto del disco.
    - Rimuovi fisicamente il disco e duplicalo su un'altra macchina;
    - usa **distribuzioni live** per non alterare il disco;
    - usa **write blocker hardware**, che impediscono fisicamente le scritture.
- La copia si fa su un **supporto fisico sterile**, azzerato su tutta la superficie (spesso più volte), oppure su un supporto logico (**immagine disco**). Esistono soluzioni hardware dedicate: **costose ma comode**, e più facili da spiegare a una giuria non tecnica.
- **Integrità tramite hash:**
    1. **prima** della copia calcola l'**impronta** del disco originale (operazione di sola lettura) e **firmala con un timestamp crittografico**;
    2. **dopo** la copia fai lo stesso con l'immagine;
    3. l'**uguaglianza delle impronte** è una prova "abbastanza forte" che l'originale non è stato alterato. Lo stesso si fa quando la best evidence passa ad altri investigatori.

**Procedura di acquisizione (best practice):**

1. Documenta la configurazione hardware e software dell'esaminatore.
2. Apri il case per accedere ai dischi, proteggi l'hardware da elettricità statica e campi magnetici, identifica i dispositivi da acquisire (interni ed esterni).
3. Documenta i dischi interni (marca, modello, geometria, jumper, interfaccia, posizione) e i componenti (schede audio, video, di rete con **MAC address**).
4. **Scollega** i dischi (alimentazione e dati) per evitare alterazioni.
5. **Primo avvio controllato**: cattura le informazioni di CMOS/BIOS (sequenza di boot, per avviare da un supporto esterno; **data e ora**; password di accensione).
6. **Secondo avvio controllato**: verifica il **disco di boot forense** (con i dischi ancora scollegati).
7. Ricollega i dischi, **terzo avvio controllato** (sempre con il disco forense inserito, per non avviare per sbaglio dai dischi) per catturare la configurazione dei dischi (LBA, CHS…).
8. Spegni. Quando possibile, **rimuovi il disco** e acquisiscilo sul sistema dell'esaminatore.
9. **Verifica** l'acquisizione confrontando gli hash, o settore per settore.

**Quando non rimuovere il disco**: **RAID** (acquisire i dischi singolarmente può dare risultati inutilizzabili, per gli algoritmi proprietari di distribuzione dei dati), **laptop** (disco difficile da raggiungere o inutilizzabile fuori dal sistema), **hardware legacy** (illeggibile su sistemi nuovi), **dischi cifrati**.

---

## 6. Acquisizione da SSD

I processi forensi sugli HDD presuppongono che **cancellare i dati sia scomodo** e che **sovrascrivere non costi nulla**. Sugli SSD non è così.

**Problemi fondamentali della memoria flash NAND:**

- le aree vanno **cancellate prima di essere riscritte**: non si può sovrascrivere una pagina fisica **sul posto**;
- si **scrive per pagine** (4–16 KB) ma si **cancella per erase block** interi (diversi MB);
- il numero di **cicli di scrittura e cancellazione è limitato** (10k–50k).

**Soluzioni del controller e loro conseguenze:**

| Meccanismo | Funzionamento | Effetto forense |
|---|---|---|
| **FTL** (*Flash Translation Layer*) | Indirezione tra **pagine logiche e fisiche**: il sistema presenta all'interfaccia un'immagine di pagine scritte e libere, ma le alloca altrove fisicamente | Indirizzi logici ≠ posizioni fisiche: una copia "fisica" differisce da ciò che vede l'OS. **Non c'è un buon modo di accedere alle pagine fisiche** |
| **Wear leveling** | Il controller tiene un contatore di cancellazioni per blocco e alloca nei blocchi meno usati. L'OS non lo sa | L'SSD **sposta continuamente i dati**, anche durante l'acquisizione |
| **Garbage collection** | Per liberare spazio trova blocchi con poche pagine valide, **copia** quelle valide altrove e **cancella** il blocco. Può farlo anche **proattivamente** in background | Il contenuto delle pagine logiche "vuote" **cambia ogni volta che l'SSD è acceso** |
| **TRIM** | L'OS segnala i blocchi cancellati e il controller li **ripulisce proattivamente** | **Ostacola il recupero** dei dati cancellati |

!!! esame "Conseguenza chiave"
    Il controller dell'SSD modifica lo storage fisico **indipendentemente dall'OS**. Un SSD **non può essere "congelato nel tempo"** a livello fisico: letture ripetute di alcune aree logiche possono **dare risultati diversi**. Non si possono più impedire del tutto le modifiche al dispositivo, e i **confronti tra hash vanno interpretati con cautela**: bisogna capire quali parti differiscono e perché.

---

## 7. Acquisizione dei dati volatili

- I dati volatili **cambiano rapidamente** e si perdono al riavvio o alla perdita di alimentazione.
    - La **RAM** contiene chiavi di cifratura, credenziali, codice iniettato, strumenti dell'attaccante, stato dei processi;
    - i dati di **rete** (cache ARP, connessioni attive, tabelle di routing) possono sparire in secondi.
- Si segue l'**ordine di volatilità**.
- **Ogni azione sul sistema modifica le prove volatili, compreso eseguire gli strumenti forensi**: pensa alla RAM occupata quando avvii un tool. Uno strumento da mezzo GB di RAM non va bene: servono strumenti **compatti ed efficienti**, possibilmente portabili e senza installazione.

| Cosa | Come |
|---|---|
| **RAM** | Immagine raw (ad esempio *memdump*, DumpIt, WinPmem); acquisizione hardware; per una VM, **snapshot** |
| **Rete** | Porte e connessioni aperte (`netstat`, `lsof`), scansione Nmap (host vivi, porte, servizi) |
| **Processi** | Lista dei processi, **dump dei processi** (ad esempio `pcat`) |
| **Altro (Linux)** | `uptime`, `uname -a`, `date`, `fdisk -l`, `mount` |

---

## 8. Memory forensics

### 8.1 Perché analizzare la memoria

- Molti attacchi **vivono solo in RAM**: malware fileless, codice iniettato, payload in memoria.
- La RAM contiene **chiavi, credenziali, righe di comando, stato di rete**.
- Gli attaccanti spesso **cancellano le tracce su disco ma dimenticano la memoria**.
- La memoria può colmare il divario tra **cosa è successo** e **chi l'ha fatto**.
- **La memoria fisica non è una "copia in cache" dei file del disco: contiene dati unici che non si trovano altrove.** Ad esempio: chiavi segrete di dischi o canali cifrati, stato volatile dell'OS (cache ARP) e cache (log non ancora scritti), **processi nascosti**, malware disk-less, **rootkit**, codice iniettato, e anche **una vista sul passato** (dati vecchi non ancora sovrascritti).

!!! esempio "Unire i puntini con la memoria"
    L'IDS segnala un **pacchetto SSL anomalo** da un PC, ma sulla macchina girano solo processi autorizzati. L'analisi della memoria rivela che **un processo di sistema è stato iniettato** ed è lui a generare il traffico. Si estraggono le **master key** del canale, si **decifra** il payload e si ricostruisce parte del **protocollo C2**, utile a capire l'obiettivo dell'attaccante.

**Obiettivi**: cosa sta succedendo ora, chi fa cosa, un altro pezzo del puzzle, **orientare l'analisi statica**, ottenere password e dati in chiaro. Le informazioni servono a ricostruire sessioni (web, FTP, telnet, IM), trovare file (scaricati o accessi via rete), password, macchine remote.

### 8.2 Persistenza dei dati in memoria

- La maggior parte dei sistemi **non sovrascrive né cancella** i dati sensibili in memoria dopo l'uso, e la maggior parte delle applicazioni non è progettata per gestirli (word processor con dati finanziari o sanitari, liste di password…).
- Una password inserita nel browser può essere **duplicata molte volte**: buffer del kernel, window manager, buffer dell'applicazione, allocatore dinamico. Un crash può farla trapelare nel **core dump**.
- **Chow, Pfaff, Garfinkel, Rosenblum (USENIX Security 2005)**: dei "timbri" da 20 byte scritti in memoria **persistevano per giorni o settimane** con carichi di lavoro normali (su un server Linux circa 23 KB dopo 14 giorni, circa 7 KB dopo 28).
- I dati possono persistere **anche ai riavvii**: il vecchio "memory check" al boot è stato abbandonato (boot più veloci, RAM enormi, RAM più affidabile). Molti sistemi conservano dati dopo un warm reboot, un reset o perfino un cold reboot, a seconda di hardware e BIOS. È il principio dei **cold boot attack**.

### 8.3 Live response e memory analysis

| **Live response** | **Memory analysis** |
|---|---|
| Focus sul **tempo** | Focus sulla **"best evidence"** |
| Acquisizione e analisi **in un solo passo** | Acquisizione e analisi **separate** |
| Ambiente **non fidato** | Acquisizione in ambiente non fidato, **analisi in ambiente fidato** (strumenti non limitati dall'OS bersaglio) |
| **Non ripetibile**, strumenti invasivi | Analisi **ripetibile** (l'acquisizione no) |

**Vincoli della live forensics:** minimizzare modifiche e artefatti (bilanciare impronta degli strumenti e utilità), acquisire e analizzare in tempo, avere **accesso** al sistema, minimizzare l'impatto, soprattutto sui sistemi **mission-critical**.

### 8.4 Richiami sulla memoria virtuale (x86)

- Spazio di indirizzamento: 32 bit = **4 GB**; 32 bit + **PAE** = fino a **64 GB** totali (sempre max 4 GB per processo); 64 bit = tipicamente **8 TB** (limiti pratici di CPU e OS).
- La **memoria virtuale** nasconde la gerarchia di memoria ai processi, dà a tutti uno spazio uniforme, **isola** le aree e ottimizza l'allocazione. La traduzione da virtuale a fisico trasforma ogni indirizzo virtuale in una posizione fisica.
- **Implicazioni forensi**: la memoria virtuale nasconde il layout reale della RAM. Per ogni processo il registro **CR3** punta alla radice della gerarchia di traduzione (la *page directory*, il cui riferimento è salvato nel **KPROCESS**). Gli strumenti forensi **ricostruiscono gli spazi virtuali dal dump fisico percorrendo questa gerarchia**. Il malware può **manometterla** per nascondere processi o regioni.
- Spazio x86: **2 GB kernel** (`0x80000000–0xFFFFFFFF`) + **2 GB utente**.

**Traduzione di un indirizzo x86 (senza PAE)**: es. `0x3460A30F`

```
 | PDI (10 bit) | PTI (10 bit) | Offset (12 bit) |
   0011010001     1000001010     001100001111
CR3 → Page Directory[PDI] = PDE → Page Table[PTI] = PTE → pagina fisica + Offset = byte cercato
```

- Una page directory per processo (**1024** voci), page table da 1024 voci. PDE e PTE contengono **flag di validità**.
- **Con PAE**: 2 bit per il **PDPI** (*Page Directory Pointer Index*, 4 voci) + PDI 9 bit + PTI 9 bit + offset 12 bit, con voci da 8 byte (512 per tabella), per gestire più RAM.

### 8.5 Acquisizione della memoria: pericoli e metodi

- **Pericoli**: la maggior parte degli strumenti live si affida all'**OS** per i servizi di base (leggere la memoria fisica, dumpare il disco).
    - **Malware user-level** ("trucchi superficiali"): modifica gli strumenti di sistema, altera statistiche del disco e liste dei processi;
    - **Malware kernel-level / rootkit** ("trucchi profondi"): modifica l'OS perché produca **risultati arbitrari**, nasconde file e **blocchi di memoria fisica** anche agli eseguibili fidati (driver del disco, memoria virtuale, sostituzione di librerie condivise). Contromisure: **link statico** degli strumenti, **syscall dirette**.
- **Approccio generale**: impronta minima con **software fidato**; non cambiare nulla (sapendo che tutto cambia continuamente); **registrare ogni passo e ogni artefatto introdotto**, così da poterlo spiegare; basso profilo.
- **Metodologia**:
    - **prima** dell'indagine: **agenti preinstallati** (richiedono accesso precedente, e gli agenti non devono essere stati compromessi);
    - **durante**: servono credenziali e **eseguibili noti come buoni**.
- **Strumenti:**

| Metodo | Note |
|---|---|
| **Hardware** | Dipendente dall'architettura, richiede supporto software |
| **Software** | `\\.\PhysicalMemory` è **negato agli utenti normali da Windows XP SP2**: servono privilegi e un **driver**. Problema: ci si affida all'OS, che potrebbe essere compromesso, e il malware può rilevare l'acquisizione e **contrattaccare** (DoS, dati falsi) |
| **Macchine virtuali** | Memoria e disco si estraggono dagli **snapshot**. Limite: il sistema deve essere una VM |
| **File di ibernazione** (`hiberfil.sys`) | Snapshot della memoria fisica **dal passato** |
| **Pagefile** (`pagefile.sys`) | Pagine di memoria virtuale **scaricate su disco** |

### 8.6 Cosa si trova (e cosa no) in un dump

| ✅ Si trova | ❌ Non si trova |
|---|---|
| **Processi** in esecuzione (con connessioni di rete, attività sul registro, **DLL caricate**, **parametri della riga di comando**) | Stato **live dei registri della CPU** |
| **File aperti** | Dispositivi mappati in memoria |
| **Connessioni di rete** | Pagine **swappate** (dipende) |
| **Frammenti di documenti** non cifrati | Stato volatile specifico dell'hardware |
| **Chiavi** per la cifratura dell'intero disco | |
| **Copie di malware volatile** (da disassemblare) | |

Alcuni dati possono riferirsi a **vecchie attività**. La **memoria di un singolo processo** è più fine del dump intero: è più facile dare senso a uno spazio virtuale, ci sono più strutture contigue, e si trovano password e documenti.

### 8.7 Approcci all'analisi

**Analisi delle stringhe**: dà piste (password, URL, IP non presenti nel binario, nomi e contenuti di file). Cerca stringhe **ASCII e Unicode**. Aspettati **molti dati e rumore**: la memoria è molto frammentata, quindi **non saltare a conclusioni**.

**Enumerazione dei processi: list walking**

- L'OS mantiene una **lista dei processi** attivi (`PsActiveProcessHead`). La si percorre: è semplice ed efficiente.
- La tecnica è robusta ai cambi di versione, ma l'implementazione richiede di conoscere **strutture e offset specifici** dell'OS.

```text
$ python vol.py -f win7.raw --profile=Win7SP0x64 pslist      # Volatility 2
Offset(V)          Name          PID   PPID  Thds  Hnds  Start                 Exit
0xfffffa80004b09e0 System          4      0    78   489  2012-02-22 19:58:20
0xfffffa8000c5eb30 services.exe  428    332     6   193  2012-02-22 19:58:32
0xfffffa80011c5700 lsass.exe     444    332     6   557  2012-02-22 19:58:32
0xfffffa80008f3420 explorer.exe 1652    840    21   760  2012-02-22 20:02:42
0xfffffa8000c9a630 regsvr32.exe 1180   1652     0   ---  2012-02-22 20:03:05  2012-02-22 20:03:08
```

(In **Volatility 3**: `vol -f mem.raw windows.pslist`, senza `--profile`.)

**Scansione: pool scanning (`psscan`)**

- Il malware avanzato si nasconde con:
    - **DKOM** (*Direct Kernel Object Manipulation*): **scollega il proprio EPROCESS** dalla lista dei processi attivi, così `pslist` (e Task Manager) non lo vedono;
    - **migrazione** dell'esecuzione in un processo esistente (injection).
- **Ma gli oggetti scollegati restano in memoria**: gli strumenti li trovano **scansionando** la memoria alla ricerca di **firme delle strutture dati** (dipendenti dall'OS). Così si trovano anche i **processi terminati**.

!!! esame "pslist e psscan"
    Un processo che compare in **`psscan` ma non in `pslist`** (e non risulta terminato) è un forte indizio di **DKOM / rootkit**. `pslist` percorre la lista concatenata, `psscan` cerca le strutture `_EPROCESS` in tutta la memoria. Altri plugin utili: `pstree`, `dlllist`, `cmdline`, `netscan`, `handles`, **`malfind`** (regioni RWX con codice iniettato).

**Analisi non strutturata (data carving)**: approccio a forza bruta che cerca "qualsiasi cosa utile".

- Strumenti: **strings**, **Bulk Extractor**, **Page_Brute** (YARA sul pagefile).
- La frammentazione in pagine da 4 KB complica la ricostruzione di oggetti grandi: cercare header e footer di file grandi è poco affidabile, conviene cercare **pezzi piccoli e autocontenuti**.
- Cosa cercare: stringhe uniche (percorsi), URL, IP, MAC, email, **header PE** (`MZ`), strutture dell'OS (csrss, conhost).

**Bulk Extractor** scansiona alla ricerca di pattern predefiniti, decomprime automaticamente certi artefatti (ZIP, `hiberfil.sys`) e crea sottodirectory con i risultati:

- numeri di carte di credito (`ccn.txt`), domini (`domain.txt`), email (`email.txt`), MAC (`ether.txt`), EXIF (`exif.txt`), IP da carving di pacchetti (`ip.txt`), telefoni, URL (`url.txt`), istogramma delle **ricerche web** (`url_searches.txt`);
- **pacchetti di rete** (`packets.pcap`), **wordlist** (anche in formato per password cracking), ZIP (`zip.txt`);
- file `histogram_*` e un `report.xml`. Supporta la scansione ricorsiva, ma **non funziona benissimo sulle immagini di memoria**.

**Page_Brute** divide `pagefile.sys` in blocchi da 4 KB e vi applica **YARA** (regole di default o personalizzate).

**YARA in Volatility: `yarascan`**

```text
vol.py -f memory.img yarascan --yara-file=stuxnet.yar     # regole da file → match in services.exe (PID 668)
vol.py -f memory.img yarascan -Y "https:"                 # regola al volo
vol.py -f memory.img yarascan -p 796 -Y "http:"           # limitata a un processo (iexplore.exe)
```

### 8.8 Strutture del kernel di Windows

**KDBG (Kernel Debugger Data Block)**

- È una struttura usata da Windows per il debugging. Contiene variabili e **puntatori** a strutture aggiornate a runtime:
    - **`PsLoadedModuleList`**: moduli del kernel caricati;
    - **`PsActiveProcessHead`**: lista dei processi attivi;
    - `PspCidTable`: tabella dei processi usata dallo scheduler;
    - `MmUserProbeAddress`: indirizzo user space più alto;
    - `MmUnloadedDrivers`: driver scaricati di recente.
- La sua struttura cambia leggermente da versione a versione: **ottima per il fingerprinting** dell'OS. Si cerca la stringa **`KDBG`** = `4B 44 42 47`, seguita da byte specifici della versione (ad esempio `…4B 44 42 47 40 03` = Windows 7 x86; su x64 è preceduta da `00 F8 FF FF`).
- Le versioni recenti **codificano** il KDBG, quindi servono passi aggiuntivi. Il plugin **`kdbgscan`** di Volatility trova e identifica i KDBG (versione, build, numero di processi e moduli, KernelBase con verifica `MZ`…).

**EPROCESS ("Executive Process")**

- Ogni processo ha una struttura **`_EPROCESS`** nel **kernel space**, con puntatori a liste importanti: **handle table**, **SID** (sicurezza), **moduli caricati**, **thread** (`ThreadListHead`), **VAD** (*Virtual Address Descriptor*, `VadRoot`: le regioni di memoria del processo).
- Campi rilevanti: `Pcb` (`_KPROCESS`, con la DTB/CR3), `CreateTime`, `ExitTime`, `UniqueProcessId`, **`ActiveProcessLinks`** (`Flink`/`Blink` della lista doppiamente concatenata, che parte da `PsActiveProcessHead`), `ActiveThreads`, **`Peb`** (puntatore al PEB in user space), `VadRoot`.
- **KDBG → PsActiveProcessHead → EPROCESS → Flink/Blink → EPROCESS…** è esattamente il percorso di `pslist`. Il DKOM manipola proprio `Flink`/`Blink`.

**Volshell**: shell Python interattiva con l'overlay di Volatility. Comandi: `ps()`, `cc()` (cambia contesto), `db/dd/dq` (dump), `dis` (disassembla), `dt("_EPROCESS", addr)` (mostra una struttura), `list_entry`, `getprocs()`, `modules()`.

**Internals del processo**: un processo Windows è un **contenitore** di informazioni per gestire i **thread**, che sono l'unica vera unità di esecuzione. Definisce variabili d'ambiente, parametri, ambiente, heap, uno stack per thread, codice, handle, DLL. Il **PEB** contiene tra l'altro:

- **`BeingDebugged`** (debugger collegato?);
- **`ImageBaseAddress`** (dove è caricato l'eseguibile);
- **`Ldr`** (`_PEB_LDR_DATA`: moduli caricati, la stessa lista che lo shellcode percorre per trovare kernel32);
- **`ProcessParameters`** (percorso completo e argomenti della riga di comando).

---

## Formule, sintassi e schemi chiave

| Concetto | Da ricordare |
|---|---|
| Forensics e IR | ricostruzione rigorosa + integrità delle prove **e** contenimento/ripristino |
| 8 fasi | Identification → Acquisition/Collection → Transportation → Storage → Analysis/Interpretation/Attribution → Reconstruction → Presentation → Destruction |
| Catena di custodia | chi, quando, dove, cosa (modello, S/N), ogni passaggio di mano con le azioni svolte |
| Ordine di volatilità (RFC 3227) | **Memoria → Processi → Rete → Storage** |
| Dead e live | dead: sistema instabile, distruzione in corso, dead man's switch; live: chiavi di cifratura, fileless, stato di rete. Nel dubbio: RAM + triage |
| Copia forense | best evidence, **hash prima e dopo** firmati con timestamp, write blocker, supporto sterile |
| SSD | FTL, wear leveling, garbage collection, **TRIM**: non congelabile, hash da interpretare |
| Memory forensics | dati unici; persistenza per giorni; live response (tempo) e memory analysis (best evidence, ripetibile) |
| Indirizzi x86 | PDI 10 + PTI 10 + Offset 12; CR3 → PDE → PTE. PAE: PDPI 2 + 9 + 9 + 12 |
| Volatility | `pslist` (list walking) e **`psscan`** (scanning → DKOM), `pstree`, `dlllist`, `cmdline`, `netscan`, `malfind`, `kdbgscan`, `yarascan`, `volshell` |
| Strutture | **KDBG** (`PsActiveProcessHead`, `PsLoadedModuleList`), **EPROCESS** (`ActiveProcessLinks` Flink/Blink, `Peb`, `VadRoot`), **PEB** (`BeingDebugged`, `ImageBaseAddress`, `Ldr`, `ProcessParameters`) |
| Carving | strings (ASCII + Unicode), Bulk Extractor, Page_Brute (YARA sul pagefile) |

---

## Domande di autoverifica

1. Che differenza c'è tra **incident response** e **forensic analysis**? Elenca e spiega le **8 fasi** del processo forense, e in particolare cosa deve contenere una **catena di custodia**.
2. Cos'è l'**ordine di volatilità** e perché va rispettato? In quali casi preferiresti un'acquisizione **dead** e in quali una **live**? Cosa conviene fare nel dubbio?
3. Descrivi come si esegue una **copia forense** di un hard disk garantendone l'integrità (hash, timestamp, write blocker, avvii controllati). Perché gli **SSD** complicano l'acquisizione (FTL, wear leveling, garbage collection, TRIM) e come vanno interpretati gli hash?
4. Perché la **memory forensics** è indispensabile? Quali informazioni si trovano solo in memoria e quali **non** si trovano in un dump? Che differenza c'è tra **live response** e **memory analysis**, e quali pericoli comporta acquisire la memoria su un sistema compromesso?
5. Spiega la differenza tra i plugin **`pslist`** e **`psscan`** di Volatility e come permettono di scoprire un processo nascosto tramite **DKOM**. Che ruolo hanno le strutture **KDBG**, **EPROCESS** e **PEB**, e come si usa **`yarascan`**?
