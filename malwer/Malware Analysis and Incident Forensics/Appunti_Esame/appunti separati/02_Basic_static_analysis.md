# Capitolo 2 — Basic Static Analysis

<p class="footer-src">Fonti: slide <em>03-Basic_static_analysis</em> · Lab03 (Basic analysis) · Lezione del 29/09 (Basic static analysis) e lab del 09/10 · Prof. L. Querzoni</p>

## Panoramica dell'argomento

L'**analisi statica di base** consiste nell'osservare un campione **senza eseguirlo e senza leggerne il codice assembly**, usando strumenti automatici: antivirus, hash, `strings`, ispettori del formato **PE**. È veloce ed economica e da sola non basta contro il malware avanzato. È però **il primo passo obbligato** di ogni analisi, perché produce le prime **ipotesi** e indica *dove guardare* nel codice. All'esame, con solo 3 ore a disposizione, saper estrarre rapidamente queste informazioni fa la differenza.

---

## 1. Perché analizzare il malware

### 1.1 Obiettivi

| Ambito | Cosa si ottiene dall'analisi |
|---|---|
| **Monitoring e prevenzione** | Identificare **pattern di attacco ricorrenti**, scrivere **regole di monitoring/IDS**, progettare sistemi più **resilienti** (ad esempio correggere una policy di accesso debole sfruttata dal malware) |
| **Incident response** | Capire **cosa è successo**, individuare **tutti gli asset compromessi**, **contenere** l'espansione, **eradicare** l'attacco, **ripristinare** in modo efficiente |
| **Threat intelligence** *(MAIF)* | Capire **chi** c'è dietro: comportamento e motivazioni dell'attaccante, non la sua identità personale |

Dissezionare un malware serve quindi a capire:

- **come funziona** ("know your enemy");
- **come identificarlo**: estrarre **signature / IoC** e prevenire infezioni simili;
- **come sconfiggerlo**: annullarne gli effetti (rollback) e ripulire il sistema.

!!! esempio "Esempio del docente (contenimento)"
    Analizzando il malware scopri che ogni notte alle 3:00 scansiona la rete e si replica sulle macchine con una certa porta TCP aperta. Allora metti una regola sui firewall interni che blocca quelle connessioni e **contieni la propagazione**. Senza analisi non sapresti quali macchine controllare nei log.

### 1.2 Le signature

Un report di 16 pagine serve a poco a chi deve bloccare un'infezione: serve una **regola**. Le **signature** sono informazioni la cui presenza indica, con alta probabilità, *quel* malware specifico, come una firma su carta.

| Tipo | Cosa contiene | Esempi |
|---|---|---|
| **Host-based** | Tracce verificabili sul singolo host | Nomi di file, processi, **chiavi di registro**, servizi, mutex |
| **Network** | Tracce nel traffico di rete | IP/domini del **C2**, *User-Agent* HTTP particolare, formato dei pacchetti, frequenza e tempistica dei messaggi. Più efficaci se affiancate all'analisi del malware |
| **Behavioral** | **Cosa fa** il malware al sistema, non com'è fatto | "Scrive un file in `%TEMP%`, poi si collega a un social network, cerca un profilo e scarica gli ultimi 10 messaggi" |

!!! esame "Perché le behavioral signature sono le più importanti"
    Una signature tecnica (nome file, hash, chiave di registro) l'attaccante la cambia **in un minuto**: modifica una stringa e ricompila. Cambiare il **comportamento** richiede invece di riscrivere la logica, cioè molto più tempo, sforzo e costi. È il principio della *Pyramid of Pain*, che si vedrà nella parte di Threat Intelligence. Le behavioral signature sono diverse dalle classiche firme antivirus.

---

## 2. Sicurezza prima di tutto (⚠️ WARNING)

Analizzare malware vero significa maneggiare "materiale esplosivo": un ransomware eseguito per errore cifra tutto. I campioni del corso sono innocui, ma per il malware reale valgono queste regole:

- **Backup offline** dei dati importanti. La slide lo ripete quattro volte, apposta.
- Lavora sempre in una **VM isolata** dall'host. È raro che un malware riesca a evadere dalla virtualizzazione.
- **Disconnetti la rete** della VM, salvo quando serve davvero. Più avanti si vedrà come **simulare Internet** (ad esempio con INetSim o FakeNet).
- **Mai contattare direttamente gli IP** trovati nel malware.

> *"Se qualcuno ti svaligia casa e trovi l'indirizzo del ladro, andresti a bussargli per chiedergli come è entrato?"*
> Dietro quell'IP c'è un criminale, e lo avviseresti che lo hai scoperto.

---

## 3. Panorama delle tecniche di analisi

### 3.1 Statica e dinamica

| | **Analisi statica** | **Analisi dinamica** |
|---|---|---|
| Definizione | Esaminare il malware **senza eseguirlo** | **Eseguire** il malware e monitorarne gli effetti |
| Strumenti | `strings`, PE inspector (PEStudio, PEview, CFF Explorer), disassembler (IDA) | VM + snapshot, RegShot, Process Monitor, Process Hacker, debugger. Analisi della RAM: Redline, Volatility |
| Pro | Vedi **tutti i percorsi** di esecuzione, compresi quelli che non si attivano nel tuo ambiente | Vedi l'**ambiente reale**: memoria, stack, stato della CPU. Il codice offuscato prima o poi viene **deoffuscato in memoria** |
| Contro | Devi "fare la CPU" a mano. Non conosci memoria, stack e ambiente. È **inefficace sul codice offuscato** | Osservi **un solo percorso** di esecuzione: le funzioni attivate da condizioni non soddisfatte non le vedi. Il malware può usare tecniche di **evasione** |

!!! semplice "In parole semplici"
    La statica è come leggere la ricetta, la dinamica è come guardare il cuoco al lavoro. La ricetta contiene tutte le varianti ("se manca il latte usa la panna"), ma può essere scritta in codice. Guardando il cuoco vedi esattamente cosa succede, ma solo per gli ingredienti che hai in dispensa quel giorno. Gli analisti veri **alternano** continuamente le due.

### 3.2 Livello base e avanzato

| | **Base** | **Avanzato** |
|---|---|---|
| **Statica** | Osservare il malware **senza guardarne il codice** (strings, PE). Veloce, ma fallisce con il malware avanzato e può perdere comportamenti importanti | **Reverse engineering** del codice con un disassembler. Complesso: richiede di conoscere l'assembly e l'interazione con l'OS |
| **Dinamica** | Eseguire e monitorare le interazioni con l'OS (ad esempio con Procmon). Facile ma richiede un ambiente sicuro, e non funziona con tutti i malware | Eseguire **nel debugger**, istruzione per istruzione, ispezionando lo stato interno |

"Base" **non** significa "inutile una volta imparato l'avanzato". Le tecniche base sono **veloci ed economiche** e vanno **sempre usate per prime**: le tecniche avanzate sono potenti ma costose in tempo, e vanno puntate solo sulle porzioni di codice che le tecniche base hanno indicato come interessanti.

### 3.3 Regole generali (da ricordare all'esame)

1. **Non perderti nei dettagli.** Non serve capire il 100% del codice: concentrati sulle **funzionalità chiave**. I dettagli minimi raramente producono signature utili.
2. **Prova più strumenti.** Se uno fallisce, prova un altro. Se sei bloccato su un punto difficile, **vai avanti** e cerca un'altra strada.
3. Gli autori di malware **alzano continuamente l'asticella**.

!!! esame "Il trade-off sforzo/risultato"
    *"Non avete mai visto 3 ore passare così in fretta come durante l'esame."* Analizzare tutto in dettaglio in 3 ore è impossibile, ed è **voluto**: devi capire quando fermarti su una parte e passare a un'altra. Gran parte del codice di un programma Windows è **rumore** (runtime, stub del compilatore). Saper distinguere ciò che è rilevante si impara con l'esperienza dei lab.

### 3.4 Comportamenti attesi (richiamo con le aggiunte di Querzoni)

I comportamenti sono gli stessi visti nel Capitolo 1 (persistence, uniqueness, targeting, obfuscation/evasion, fingerprinting/beaconing, C2). Querzoni ha aggiunto alcune osservazioni:

- **Persistence**: installare il malware lascia quasi sempre tracce. Per questo esiste il **malware *file-less***, che vive solo in memoria e viene "re-iniettato" a ogni riavvio da un meccanismo esterno.
- **Uniqueness**: il malware è codice **fragile**, scritto per uno scopo preciso e senza la qualità del software commerciale. Per questo non tollera istanze concorrenti. Curiosità: alcuni malware **patchano la vulnerabilità** da cui sono entrati, per non condividere la vittima con altri malware.
- **Targeting**: il malware moderno vuole **monetizzare**, quindi controlla chi colpisce. Verifica ad esempio il **fuso orario** (solo Nord America) o la **lingua**, escludendo per esempio i sistemi in spagnolo se l'autore è latinoamericano. Nei casi più complessi resta silente e osserva l'uso della macchina.
- **Evasion**: serve a far vedere all'analista, nell'analisi dinamica, il **percorso sbagliato**: il malware esce subito o mostra un comportamento credibile ma falso.
- **C2**: il malware moderno è **modulare**. Dopo il beaconing chiede "cosa devo fare?" e poi esegue le **actions on objectives** (gli *info-stealer* raccolgono ed esfiltrano dati, altri inviano email, cifrano…).

---

## 4. Tecniche di basic static analysis

Le tre tecniche principali sono: **scansione antivirus**, **hash**, **stringhe, funzioni e header** del file.

### 4.1 Scansione antivirus e VirusTotal

È il primo passo ovvio, ma:

- il malware può **cambiare facilmente la propria signature** e ingannare l'antivirus;
- **VirusTotal** analizza il file con decine di antivirus e restituisce un punteggio. È comodo, però:
    - i file caricati finiscono in un **database condiviso** (venduto ad aziende): **non caricare mai dati privati**;
    - VirusTotal memorizza l'hash e offre una **funzione di ricerca**. L'attaccante può controllare periodicamente se il **suo** campione è stato caricato. Se compare, **sa di essere stato scoperto** e cambia strategia.

!!! esame "OPSEC"
    *"VirusTotal is convenient, but using it may alert attackers that they've been caught."* È una domanda tipica: perché caricare un campione su VirusTotal può essere una cattiva idea? Una **ricerca per hash**, senza caricare il file, è molto più discreta.

### 4.2 Hash dei campioni

- **MD5** o **SHA-1** (oggi anche SHA-256) condensano un file di qualsiasi dimensione in un'**impronta di lunghezza fissa**.
- Identificano univocamente un file. Le **collisioni** (due file diversi con lo stesso hash) esistono per MD5 ma sono rare nella pratica.
- Sono lo **standard de facto** per identificare i campioni.

Usi:

- **etichettare** un campione;
- **condividerne l'hash** con altri analisti;
- **cercare l'hash online** per vedere se qualcuno l'ha già analizzato.

#### Sample e malware

| | Significato |
|---|---|
| **Malware** | La "famiglia": comportamento e caratteristiche tecniche, cioè il **codice sorgente** dell'attaccante |
| **Sample** (campione) | Un **eseguibile specifico** compilato da quel sorgente |

Se l'attaccante cambia **un dettaglio inutile** nel sorgente (aggiunge una riga che non fa nulla) e ricompila, ottiene un **nuovo sample** con un **hash completamente diverso** (effetto valanga delle funzioni hash). Gli antivirus basati sugli hash non lo riconoscono più. Due sample, stesso malware.

#### Import hash (imphash)

È un'alternativa interessante: si calcola l'hash **sull'insieme delle funzioni importate** dalle librerie. Serve a **raggruppare campioni simili** in un'unica famiglia, perché versioni diverse dello stesso malware usano probabilmente le **stesse API**. È più robusto dell'hash del file contro le piccole modifiche.

### 4.3 Stringhe

- Una **stringa** è una qualsiasi sequenza di caratteri stampabili, **terminata da un byte nullo** (`0x00`).
- **ASCII**: 8 bit per carattere. **Unicode** (UTF-16, che Microsoft chiama *wide characters*): **16 bit** per carattere.
- Il comando **`strings`** (nativo su Linux/macOS, disponibile anche per Windows nella suite Sysinternals) trova tutte le stringhe di **almeno 3 caratteri** (il minimo è configurabile).

**Come funziona e perché c'è rumore:** `strings` non conosce la struttura del PE. Scorre il file come un flusso di byte e stampa ogni sequenza di caratteri stampabili che precede un byte nullo. Di conseguenza produce molti **falsi positivi** (`T$@`, `E-@`, `D$DP`…) da **ignorare**.

!!! esempio "Esempio dalla slide: cosa ci dice l'output di strings"
    | Stringa | Interpretazione |
    |---|---|
    | `GetLayout`, `SetLayout` | Funzioni di Windows (API della GUI) |
    | `GDI32.DLL` | Libreria grafica: il programma ha probabilmente un'**interfaccia utente** |
    | `xxx.xxx.xxx.xxx` | Sembra un **indirizzo IP**: funzionalità di rete? Cercalo online |
    | `Mail system DLL is invalid. Send Mail failed…` | Messaggio d'errore per umani: indica cosa fa il programma |

    Da sole non descrivono il comportamento, ma **ti dicono dove guardare**. In IDA cerchi dove è usata la stringa dell'IP (*cross-reference*) e arrivi dritto alla funzione di rete. Questo è fondamentale, perché anche un programma semplice produce **migliaia di righe** di assembly.

**Indizi tipici da cercare nelle stringhe:**

| Indizio | Cosa può significare |
|---|---|
| IP, URL, `ip:porta` (ad esempio `:443`) | Comunicazione di rete, possibile C2. La porta 443 fa pensare a **TLS** |
| Nomi di DLL **non presenti negli import** (ad esempio `urlmon.dll`) | Caricamento **a runtime** (`LoadLibrary`) |
| `cmd.exe`, `/c del`, `>> NUL`, `%COMSPEC%` | Esecuzione di comandi di shell, **auto-cancellazione** |
| Format string (`%d`, `%s`, `send=%d`) | Costruzione dinamica di URL, comandi, parametri (`sprintf`) |
| Alfabeto completo `ABC…xyz0123…+/` | **Base64** o un encoding o cifrario "fatto in casa" |
| Chiavi di registro (`Software\Microsoft\Windows\CurrentVersion\Run`) | **Persistence** |
| Nomi delle API importate | Normale: la tabella degli import contiene stringhe e quindi compaiono anche qui |

Nella colonna *"blacklisted"* di PEStudio, ha detto il docente, **non bisogna fidarsi**.

### 4.4 Offuscamento tramite packing

- Il **packing** comprime o cifra il codice (come uno zip). La maggior parte di stringhe e istruzioni diventa **illeggibile**.
- Si vede solo il **wrapper** (*stub*): un piccolo codice che, all'esecuzione, **decomprime in memoria** il programma originale e gli passa il controllo.
- Storia: è nato negli anni '90 per **risparmiare spazio su disco** (dischi da 40 MB). Oggi gli attaccanti lo usano per **nascondere il codice** all'analisi statica.

**Rilevare un packer con PEiD** (o con *Detect It Easy*, DIE): lo strumento riconosce le firme dei packer noti (ad esempio UPX).

> ⚠️ **Attenzione:** alcuni plugin di PEiD **eseguono silenziosamente il malware** per identificare il packer. Lavora sempre in una VM isolata.

**Indicatori di un eseguibile packed** (si approfondiscono nel capitolo *Code packing*):

- **pochissime stringhe** leggibili;
- **pochissimi import**, spesso solo `LoadLibrary` e `GetProcAddress`;
- **nomi di sezione anomali** (ad esempio `UPX0`, `UPX1`);
- sezione di codice con **Virtual Size molto maggiore di Raw Size** (vedi §5.6);
- **entropia** alta.

---

## 5. Il formato PE (Portable Executable)

### 5.1 Perché serve un formato

Quando fai doppio clic su un eseguibile, il **loader** di Windows deve capire dove sono il **codice**, i **dati**, le **risorse** e i **metadati**, per mapparli correttamente in memoria e preparare le strutture del kernel necessarie all'esecuzione. Il formato **PE** (derivato dal vecchio **COFF**):

- è usato per **EXE**, **DLL** e codice oggetto. È comodo perché si trattano EXE e DLL quasi allo stesso modo;
- contiene tutte le informazioni necessarie al caricamento;
- quasi tutto ciò che si esegue su Windows è un PE.

### 5.2 Struttura generale

```
┌──────────────────────────┐ offset 0
│ DOS MZ header (64 byte)  │  magic "MZ" (0x5A4D); e_lfanew → offset del PE header
├──────────────────────────┤
│ DOS stub                 │  "This program cannot be run in DOS mode"
├──────────────────────────┤
│ PE header                │  "PE\0\0" + COFF File Header + Optional Header
├──────────────────────────┤
│ Section Table            │  un record di 40 byte per sezione
├──────────────────────────┤
│ Sezione 1 (.text)        │
│ Sezione 2 (.rdata)       │
│ …                        │
│ Sezione n (.rsrc)        │
└──────────────────────────┘
```

### 5.3 DOS header e DOS stub

- Il **DOS header** occupa i **primi 64 byte**. Serve solo per **compatibilità**: se il programma viene lanciato da MS-DOS, DOS lo riconosce come eseguibile ed esegue lo stub.
- I primi due byte sono la **magic signature `MZ`** (`4D 5A` su disco, `0x5A4D` come word little endian). Ogni file che inizia con `MZ` viene trattato dal loader come un potenziale PE.
- Gli **ultimi 4 byte** del DOS header (campo **`e_lfanew`**, offset `0x3C`) contengono l'**offset del PE header**. Serve perché lo stub ha **lunghezza variabile**.
- Il **DOS stub** di solito stampa soltanto *"This program must be run under Microsoft Windows"*: è spazio sprecato da decenni.

### 5.4 PE header: Signature e COFF File Header

- **Signature**: 4 byte `50 45 00 00` = `"PE\0\0"`.
- **COFF File Header** (20 byte, obbligatorio), con i campi più utili:
    - **`Machine`**: architettura (ad esempio i386);
    - **`NumberOfSections`**: quante sezioni ha il file;
    - **`TimeDateStamp`**: data di **compilazione** (vedi §5.8);
    - **`Characteristics`**: flag, tra cui quello che dice se il file è un **EXE o una DLL**.

### 5.5 Optional Header (224 byte su PE32)

È "opzionale" solo in teoria: c'è in tutti i PE. È composto da 96 byte di campi più 128 byte di **Data Directory**.

| Campo | Significato |
|---|---|
| **`AddressOfEntryPoint`** | **RVA** della **prima istruzione** da eseguire |
| **`ImageBase`** | Indirizzo di caricamento **preferito**. Nel 99% dei casi `0x400000` per gli EXE |
| **`SectionAlignment`** | Granularità di allineamento delle sezioni **in memoria** (ad esempio `0x1000` = 4096: ogni sezione inizia a un multiplo di 4 KB) |
| **`FileAlignment`** | Granularità di allineamento **su disco** (ad esempio `0x200` = 512 byte) |
| **`SizeOfImage`** | Dimensione totale dell'immagine **in memoria** (header + sezioni allineate a SectionAlignment). Serve al loader per allocare |
| **`SizeOfHeaders`** | Dimensione di tutti gli header più la section table, cioè l'offset su file della prima sezione |
| `Subsystem`, `DllCharacteristics`… | Tipo di applicazione (GUI o console), flag di sicurezza (ad esempio ASLR) |
| **Data Directories** | Puntatori (RVA + dimensione) alle tabelle: **Export**, **Import**, Resource, Exception, Certificate, Base Relocation, Debug, **TLS**, **IAT**, Delay Import, CLR… |

**RVA (Relative Virtual Address)**: gli indirizzi nel PE sono **relativi** all'ImageBase:

$$
\text{VA} = \text{ImageBase} + \text{RVA}
$$

Esempio: con ImageBase `0x400000` e AddressOfEntryPoint `0x1240`, l'entry point è a `0x401240`.

!!! semplice "Perché gli RVA?"
    Le versioni moderne di Windows **non rispettano** l'ImageBase: per sicurezza (**ASLR**) caricano l'immagine a un indirizzo **randomizzato**. Siccome tutti gli indirizzi sono espressi come offset rispetto alla base, al loader basta "fare qualche somma" (le *relocation*) per spostare tutto.

### 5.6 Section Table

Contiene un record (`IMAGE_SECTION_HEADER`) **di 40 byte per ogni sezione**:

| Campo | Significato |
|---|---|
| **`Name`** | 8 byte, senza terminatore obbligatorio |
| **`VirtualSize`** | Dimensione **in memoria (RAM)**, cioè quanto il loader alloca |
| **`VirtualAddress`** | **RVA** della sezione in memoria |
| **`SizeOfRawData`** | Dimensione dei dati **su disco** |
| **`PointerToRawData`** | **Offset nel file** dei dati della sezione |
| **`Characteristics`** | Flag: contiene codice, dati inizializzati o non inizializzati; permessi **R/W/X** |

!!! esame "Virtual Size e Raw Size: l'indicatore del packing"
    - Per la sezione **`.text`** le due dimensioni sono di norma **uguali o quasi**: differiscono solo per il padding di allineamento.
    - Per **`.data`** è normale che Virtual Size sia molto più grande di Raw Size: le variabili globali non inizializzate (*BSS*) esistono solo a runtime.
    - Un eseguibile **packed** mostra una **Virtual Size del codice molto più grande della Raw Size**: su disco c'è poco o niente, in memoria lo stub ci decomprimerà il codice vero. Un caso tipico è `UPX0` con Raw Size = 0.

### 5.7 Sezioni comuni

| Sezione | Contenuto | Permessi tipici |
|---|---|---|
| **`.text`** (Microsoft) / `CODE` (Borland) | **Codice eseguibile**, contiene l'entry point | R-X (non scrivibile) |
| **`.data`** / `DATA` | Variabili globali **inizializzate** | RW- |
| **`.rdata`** | Dati in **sola lettura**: costanti, stringhe, spesso import ed export | R-- |
| **`.bss`** | Globali **non inizializzate** | RW- |
| **`.rsrc`** | **Risorse**: icone, menu, stringhe, dialog, eventuali file embedded | R-- |
| **`.edata`** | Export | R-- |
| **`.idata`** | Import | R-- (o RW-) |
| **`.debug`** | Informazioni di debug (simboli, corrispondenza assembly ↔ sorgente) | — |

- **I nomi sono irrilevanti per il sistema operativo**: servono solo ai programmatori. Il malware li **rinomina** spesso, e i packer usano i propri (`UPX0`, `.aspack`…).
- La `.text` non è scrivibile e le sezioni dati non sono eseguibili **per sicurezza**: altrimenti un programma potrebbe riscriversi. È proprio ciò che gli exploit cercano di fare. Una sezione **RWX** è quindi **sospetta**.

### 5.8 Dal disco alla memoria

- **Su disco**: ogni sezione inizia a un multiplo di **FileAlignment**, con padding di byte `00` fra una sezione e l'altra. Le sezioni sono compatte per occupare meno spazio.
- **In RAM**: ogni sezione inizia su un **confine di pagina** (multiplo di **SectionAlignment**). Su x86 le pagine sono di **4 KB**, su IA-64 di 8 KB.
- Per questo **offset nel file e RVA in memoria non coincidono**, e i tool fanno la conversione:

$$
\text{offset}_{file} = \text{RVA} - \text{VirtualAddress}_{sez} + \text{PointerToRawData}_{sez}
$$

### 5.9 TimeDateStamp: la data di compilazione

- Indica **quando** l'eseguibile è stato compilato. I programmi più vecchi hanno più probabilità di essere già noti agli antivirus.
- **Può essere sbagliata**:
    - tutti i programmi **Delphi** riportano **19 giugno 1992**;
    - il campo **non è usato per l'esecuzione**, quindi l'attaccante può **falsificarlo** liberamente, e alcuni compilatori non ci scrivono un valore sensato.

### 5.10 Resource Hacker

Permette di sfogliare la sezione **`.rsrc`**: **stringhe, icone, menu**, dialog. Il malware a volte nasconde nelle risorse **un altro eseguibile** o una configurazione cifrata.

---

## 6. Librerie, import ed export

### 6.1 Indizi nelle librerie

Il PE header elenca **le librerie e le funzioni che verranno caricate**. Il malware interagisce con il sistema operativo **solo tramite le API**, quindi i loro nomi rivelano cosa fa il programma. Ad esempio **`URLDownloadToFile`** indica che il programma **scarica qualcosa** da Internet.

### 6.2 Tre modi di collegare il codice delle librerie

| | **Static linking** | **Dynamic linking** | **Runtime linking** |
|---|---|---|---|
| Come | Il codice della libreria viene **copiato nell'eseguibile** in fase di link | Il PE dichiara le funzioni necessarie e il **loader** le risolve **al caricamento** | È il **programma stesso** a caricare la libreria **durante l'esecuzione** |
| Diffusione | **Raro su Windows**, più comune su Unix/Linux | **Il metodo più comune** | Raro nei programmi "amichevoli" (plugin), **comune nel malware**, soprattutto packed o offuscato |
| Pro / contro | Eseguibile **grande** e autosufficiente ("portable"). Nell'analisi il codice di libreria si **confonde** con quello dell'autore | Vedi **nomi di librerie e funzioni** negli import, ma non il loro codice | Gli import non rivelano nulla: i nomi possono essere **offuscati** e comparire solo a runtime |
| API chiave | — | Import Table / **IAT** | **`LoadLibrary`** + **`GetProcAddress`** |

**Come funziona il dynamic linking (IAT).** Nella **Import Table** il PE elenca, per ogni DLL, le funzioni usate. Ogni voce ha un "link penzolante" (*dangling*) nella **Import Address Table**. Al caricamento il loader:

1. verifica che la DLL sia presente e la carica in memoria;
2. trova l'indirizzo di ogni funzione richiesta;
3. lo **scrive nella IAT** al posto del riferimento non valido.

Da quel momento il codice chiama le API passando dalla IAT, con istruzioni del tipo `call [IAT_entry]`.

!!! esame "Perché il runtime linking piace al malware"
    Con il dynamic linking chiunque apra il PE vede `InternetOpenUrlA`, `CreateRemoteThread`… Con il runtime linking negli import vedi solo `LoadLibraryA`/`GetProcAddress`. I nomi delle API vere (ad esempio `"urlmon.dll"`) possono essere **cifrati** e ricostruiti solo in memoria. Se trovi in `strings` il nome di una DLL che **non compare negli import**, è un forte indizio di runtime linking.

    Variante più subdola: importare molte API **inutilizzate** come rumore e risolvere quelle vere a runtime.

### 6.3 Dependency Walker e numero di DLL

**Dependency Walker** mostra le funzioni collegate dinamicamente, sia import sia export.

- I programmi normali importano **molte DLL** (ad esempio il vero `services.exe`).
- Il malware spesso importa **pochissime DLL**. È il caso di `services.ex_`, un malware che si spaccia per il file di sistema.
- Un programma **packed** ha **pochissime funzioni**: vedi soltanto quelle dell'unpacker.

### 6.4 DLL comuni e cosa suggeriscono

| DLL | Contenuto | Cosa può indicare |
|---|---|---|
| **Kernel32.dll** | Funzioni core: memoria, file, processi, thread | Presente nel 99,9% dei programmi. Guarda **quali** funzioni |
| **Advapi32.dll** | API avanzate: **registro**, servizi, sicurezza e token, crittografia | Persistence tramite registro o servizi, privilege escalation |
| **User32.dll** | Componenti della **GUI**: finestre, messaggi, **hook di tastiera** | Se il campione non ha GUI ma la importa: hook (keylogger), lettura del contenuto di finestre altrui |
| **Gdi32.dll** | Grafica, disegno | GUI o **screenshot** |
| **Ntdll.dll** | Interfaccia **diretta al kernel** (le "system call" di Windows) | **Non documentata ufficialmente** da Microsoft (c'è documentazione non ufficiale ottenuta per reverse). Se importata esplicitamente: tentativo di aggirare kernel32 o hook, tecniche avanzate (injection, anti-debug) |
| **WSock32.dll / Ws2_32.dll** | **Winsock**: socket di rete, quasi compatibili con BSD (`socket`, `connect`, `send`, `recv`…) | Comunicazione di rete a basso livello |
| **Wininet.dll** | API di rete **di alto livello**: HTTP, FTP (`InternetOpenUrl` scarica un URL con una sola chiamata) | Download, comunicazione HTTP con il C2 |
| **Shell32.dll** | Interazione con la shell: `ShellExecute(Ex)` | **Rara** nei programmi normali: esecuzione di comandi o processi |
| **Urlmon.dll** | Gestione URL, `URLDownloadToFile` | Download |
| **Msvcrt.dll** | Runtime C di Visual C++ (`malloc`, `printf`…) | Normale per i programmi compilati con Visual Studio |

!!! semplice "Import comuni e import rari"
    `CreateProcess`, `CreateThread`, `ReadFile`, `WriteFile` compaiono in tantissimi programmi **innocui**, perché il runtime di Windows è pesante. Considerali sospetti **solo se rinforzati da altri indizi**. Gli import **rari o esotici** (`ShellExecuteExA`, `SetWindowsHookEx`, `CreateRemoteThread`, `WriteProcessMemory`, `IsDebuggerPresent`) meritano invece subito attenzione.

### 6.5 Leggere i nomi delle API di Windows

- **Suffisso `A` / `W`**: la stessa funzione esiste in versione **ASCII** (`…A`) e **wide/Unicode** (`…W`), a seconda del tipo di stringhe nei parametri. Esempio: `CreateFileA` / `CreateFileW`. A lezione è stato detto "U", ma il suffisso corretto è **W**.
- **Suffisso `Ex`**: versione **estesa o nuova** di una funzione preesistente, mantenuta accanto alla vecchia per compatibilità (ad esempio `ShellExecute` → `ShellExecuteEx`).
- Molte API hanno **decine di parametri**. A volte Microsoft li ha raccolti in un'unica **struttura** passata per puntatore (ad esempio `ShellExecuteExA(SHELLEXECUTEINFOA*)`), e la documentazione utile è quella della struttura.
- **Handle**: è un riferimento opaco a un oggetto del kernel (simile al *file descriptor* Unix, ma usato ovunque: file, processi, thread, socket, finestre, chiavi di registro).
- **Import per ordinale**: invece del nome, il PE può importare una funzione con il suo **numero d'ordine** nella DLL (ad esempio `WS2_32.dll` ordinali 3, 4, 9…). È un offuscamento leggero, perché le tabelle ordinale → nome si trovano online. Per Winsock gli ordinali corrispondono a `closesocket`, `connect`, `htons`, `recv`, `send`, `WSAStartup`…
- **Thread**: il kernel di Windows schedula **thread**, non processi. Il processo è un contenitore organizzativo di thread e risorse.

!!! esempio "Esempio: keylogger (slide)"
    - Importa **`User32.dll`** e usa **`SetWindowsHookEx`**: è il modo più diffuso con cui un keylogger riceve gli input da tastiera.
    - **Esporta** `LowLevelKeyboardProc` e `LowLevelMouseProc`: le callback dell'hook, per inviare i dati altrove.
    - Usa **`RegisterHotKey`** per definire una combinazione speciale (ad esempio Ctrl+Shift+P) che fa "raccogliere" i dati registrati.

### 6.6 Export

- Le **DLL esportano** funzioni, gli **EXE le importano**. Entrambe le liste stanno nel PE header.
- Ci si aspetta: **EXE** con molti import e **zero export**, **DLL** con molti export e pochi import.
- **Un EXE che esporta funzioni è insolito** (anche se capita) e merita un'indagine. Ad esempio può esportare le callback di un hook globale, come nel keylogger.

---

## 7. Caso di studio: Lab03-1.exe (svolto in aula)

Strumento usato: **PEStudio**. Il campione **non va eseguito** fino all'ultimo.

| Domanda | Risposta / ragionamento |
|---|---|
| **Quando è stato compilato?** | *Compiler stamp* del 2009. Plausibile, ma il campo è falsificabile. PEStudio mostra anche gli **hash** (MD5/SHA) da cercare online |
| **Struttura** | 4 sezioni con nomi standard. `.text` con Virtual ≈ Raw, eseguibile, contiene l'entry point. `.data` scrivibile con Virtual ≫ Raw (dati di runtime). `.rdata` di sola lettura. `.rsrc` quasi vuota. È un EXE, non una DLL. Compilato con **MSVC++ 6** (da qui `msvcrt.dll`) |
| **Librerie** | `kernel32`, `user32` (1 sola funzione), **`ws2_32`** (8 funzioni, **per ordinale**: è Winsock, quindi rete), **`shell32`** (2 funzioni, rara!), `msvcrt` |
| **Import sospetti** | **`ShellExecuteExA`** (esecuzione tramite shell: verbi `open`, `runas`… e campi `lpFile` + `lpParameters`). `CreatePipe`, `PeekNamedPipe` (IPC). `CreateProcess`, `CreateThread`, `ReadFile`, `WriteFile` (comuni, servono altri indizi). Ipotesi di uno studente: una shell remota collegata al socket tramite pipe. È ragionevole ma va verificata |
| **Stringhe interessanti** | **`60.248.52.95:443`**: IP **noto come IoC** (dal libro di testo), porta 443 quindi probabilmente TLS. **`urlmon.dll`**: assente dagli import, quindi caricata **a runtime**. **`cmd.exe`** + **`/c del`** + **`>> NUL`** + `COMSPEC`: comando di **cancellazione**, i due pezzi vanno nei due campi di `SHELLEXECUTEINFO`. `send=%d`: format string. Un URL che inizia con un "1" anomalo, senza riscontri online |
| **Esecuzione (ultimo passo)** | "Non succede nulla"… ma il file **si cancella da solo**. Ecco perché il nome del file da cancellare non compariva nelle stringhe: lo ricava **a runtime** (`GetModuleFileName`) e lo concatena al comando |
| **Signature host-based** | Uso di `cmd.exe /c del … >> NUL`, caricamento di `urlmon.dll` |
| **Signature network** | IP `60.248.52.95`, porta 443, l'URL |
| **Cosa ha ostacolato l'analisi** | L'**auto-cancellazione**: per questo si fa una copia di backup prima di eseguire. Il malware resta solo in memoria e nasconde la sua presenza |

!!! esame "Metodo di lavoro da replicare all'esame"
    1. Apri il campione in un PE viewer: hash, timestamp, sezioni (nomi, permessi, Virtual/Raw), possibile packer.
    2. Elenca le **librerie** e gli **import rari**. Cerca la documentazione MSDN delle API che non conosci.
    3. Scorri le **stringhe**: IP, URL, comandi, chiavi di registro, format string, DLL non importate.
    4. **Formula ipotesi** e annotale: guideranno l'analisi avanzata (cross-reference in IDA dalla stringa o dall'API alla funzione).
    5. Solo alla fine **esegui** (backup prima!) e verifica le ipotesi.

    Domande ricorrenti nei lab: *è packed? con cosa? riesci a fare l'unpack? quali signature host e network? cosa ha ostacolato l'analisi? qual è lo scopo del malware? usa la persistence, e come?*

---

## Formule, sintassi e schemi chiave

| Concetto | Da ricordare |
|---|---|
| Magic DOS | `MZ` = `4D 5A` (primi 2 byte) |
| Puntatore al PE header | `e_lfanew`, ultimi 4 byte del DOS header (offset `0x3C`) |
| Signature PE | `PE\0\0` = `50 45 00 00` |
| COFF File Header | 20 byte: Machine, **NumberOfSections**, **TimeDateStamp**, **Characteristics** (EXE/DLL) |
| Optional Header | 224 byte: **AddressOfEntryPoint** (RVA), **ImageBase** (`0x400000`), Section/FileAlignment (`0x1000` / `0x200`), SizeOfImage, Data Directories |
| Section header | 40 byte: Name, **VirtualSize**, VirtualAddress, **SizeOfRawData**, PointerToRawData, Characteristics |
| Indirizzi | $\text{VA} = \text{ImageBase} + \text{RVA}$ |
| Packing | Virtual Size ≫ Raw Size in `.text`, pochi import (`LoadLibrary`/`GetProcAddress`), poche stringhe, nomi di sezione strani |
| Linking | static (codice copiato) · dynamic (IAT risolta dal loader) · runtime (`LoadLibrary` + `GetProcAddress`) |
| API | `…A` ASCII / `…W` wide · `…Ex` versione estesa · import per **ordinale** |
| Strumenti | VirusTotal (attenzione all'OPSEC), `md5sum`/HashCalc, `strings`, PEiD/DIE, PEStudio/PEview/CFF Explorer, Resource Hacker, Dependency Walker |

---

## Domande di autoverifica

1. Distingui **host-based**, **network** e **behavioral signature** con un esempio per ciascuna. Perché le behavioral signature sono le più difficili da aggirare per l'attaccante?
2. Quali sono i **limiti** dell'analisi statica e di quella dinamica? Perché nella pratica si alternano, e perché le tecniche "base" vanno usate per prime?
3. Qual è la differenza tra **sample** e **malware**? Perché l'hash del file è fragile come identificatore di famiglia, e come aiuta l'**imphash**? Perché caricare un campione su VirusTotal può essere rischioso?
4. Descrivi la struttura di un file **PE** (DOS header, stub, PE header, section table, sezioni). A cosa servono `e_lfanew`, `AddressOfEntryPoint` e `ImageBase`? Come si calcola un VA a partire da un RVA?
5. Elenca almeno **quattro indizi** che un eseguibile sia packed. Spiega la differenza tra dynamic e **runtime linking** e perché il secondo ostacola l'analisi statica di base. Cosa suggerisce la presenza di `urlmon.dll` fra le stringhe ma non fra gli import?
