# Capitolo 3 — Basic Dynamic Analysis

<p class="footer-src">Fonti: slide <em>04-Basic_dynamic_analysis</em> · Lab03 (domande 4–9 sull'esecuzione) · Nessuna registrazione dedicata: le spiegazioni integrano le slide con il libro di testo (Practical Malware Analysis, cap. 2–4) e con i riferimenti fatti nelle altre lezioni</p>

## Panoramica dell'argomento

L'**analisi dinamica di base** consiste nell'**eseguire deliberatamente** il malware in un ambiente controllato e **osservarne gli effetti** sul sistema: file, registro, processi, rete. Si usa quando l'analisi statica arriva a un punto morto, ad esempio per offuscamento o packing. Mostra cosa fa *davvero* il campione, ma **solo lungo il percorso di esecuzione osservato** e solo se il malware non si accorge di essere analizzato. Qui impari gli strumenti (Procmon, Process Explorer, Regshot, Wireshark, INetSim/ApateDNS), come configurare la VM in sicurezza e dove il malware si nasconde per sopravvivere ai riavvii (**persistence**).

---

## 1. Perché e quando l'analisi dinamica

- **Definizione**: eseguire il malware di proposito monitorandone i risultati.
- Richiede un **ambiente controllato e sicuro**: bisogna impedire che il malware si diffonda alle macchine di produzione. Le macchine reali vanno messe in **air-gap**, cioè senza connessione a Internet o ad altre macchine.
- L'analisi statica può arrivare a un **vicolo cieco** per:
    - **offuscamento**;
    - **packing**;
    - esaurimento delle tecniche statiche disponibili.
- *"Dynamic analysis will show you exactly what the malware does… **not really**."* Mostra solo ciò che il malware decide di fare **in quel momento e in quell'ambiente**.
- **Obiettivo principale**: capire il **comportamento** del malware.

---

## 2. Quattro approcci, dal più semplice al più potente

| Approccio | Come funziona | Pro | Contro | Strumenti |
|---|---|---|---|---|
| **Diffing** | Snapshot del sistema **pulito**, esecuzione, nuovo snapshot del sistema **compromesso**, confronto *prima/dopo* | Artefatti facili da osservare | **Perde le prove create e poi cancellate** dal malware durante l'esecuzione (ad esempio file temporanei) | **Regshot**, Autoruns |
| **System monitoring** | Da uno stato pulito, **registra ogni singola modifica** al sistema e al traffico di rete dopo l'esecuzione | Raccoglie **tutte** le modifiche manifeste | **Troppa informazione**: bisogna filtrare il rumore | **Procmon**, **Wireshark** |
| **API tracing** | **Hook** e registrazione delle chiamate API importanti del processo sospetto | Visibilità **oltre** file, registro, processi e rete. È più vicino al tipo di interpretazione dell'analisi statica | Tanta informazione. L'interpretazione API per API richiede tempo, ma meno dell'analisi statica | **Rohitab API Monitor**, WinApiOverride |
| **Debugging** | **Breakpoint** nel file per fermarne l'esecuzione in un punto e ispezionarne lo stato | **Sovrainsieme** delle funzionalità di un API monitor | Va affiancato ad analisi statica e lettura dell'assembly. Il malware spesso **cambia comportamento o si rifiuta di girare** sotto debugger | IDA, OllyDbg, x64dbg, Immunity, WinDbg |

```
Facilità d'uso / livello di astrazione  ───────────────►  più alto
Diffing  →  Monitoring (file/reg/proc/net)  →  API tracing  →  Debugging
Potenza dell'analisi                    ◄───────────────  più alta
```

L'API monitoring è approfondito nel *seminario sull'API Monitoring* (capitolo 5), il debugging nel capitolo *Advanced dynamic analysis*.

---

## 3. Limiti dell'analisi dinamica e come la si implementa

### 3.1 Limiti da tenere sempre presenti

1. In genere si esamina **un solo percorso** (*execution trace*).
2. L'ambiente di analisi **potrebbe non essere invisibile**: il malware può rilevarlo (capitolo *Malware evasion*).
3. L'ambiente **potrebbe non essere completo**: mancano servizi, rete, file attesi dal malware.
4. Ci sono **problemi di scalabilità**: non si possono analizzare a mano migliaia di campioni.

### 3.2 Dove si inserisce lo strumento di analisi (instrumentation)

| Livello | Come | Vantaggi | Svantaggi |
|---|---|---|---|
| **Program instrumentation** | L'analisi opera **nello stesso spazio d'indirizzamento** del campione: debugger, **Detours** (hooking delle API di Windows). Il binario viene **modificato** (breakpoint inseriti, funzioni riscritte, *debug register*) | Massimo dettaglio | **Non invisibile**: il malware può rilevare gli artefatti. Richiede molto lavoro manuale |
| **OS instrumentation** | L'analisi opera **nel sistema operativo** in cui gira il campione (ad esempio hook delle system call) | Abbastanza invisibile al malware **user-mode** | Problemi se il malware gira **nel kernel**. **Visibilità limitata** dentro il programma: niente breakpoint su funzioni |
| **HW instrumentation** | Si fornisce un **processore virtuale** (ad esempio emulazione software delle istruzioni), a volte con l'OS. L'analisi osserva **"dall'esterno"** | **Trasparente** al campione e all'OS guest | Bisogna fornire un ambiente OS. Ambiente limitato: più veloce ma rilevabile. Ambiente completo: più fedele ma più lento. **È il principio delle sandbox** |

### 3.3 Cosa si osserva: le system call

- Un processo interagisce con l'ambiente (file system, rete, registro…) **solo tramite il sistema operativo**, cioè con le **system call**: monitorarle è la chiave.
- Molte system call di Windows (le **Native API** di `ntdll.dll`) sono **non documentate** e possono cambiare senza preavviso. Gli sviluppatori dovrebbero usare le **Windows API** (librerie user-mode stabili: kernel32, advapi32…).
- Ovviamente il malware **può aggirare le Windows API** chiamando direttamente le Native API o le syscall, per sfuggire agli hook user-mode.

### 3.4 Il report tipico

| Categoria | Cosa si registra |
|---|---|
| **File activity** | read, write, create, open, delete… |
| **Registry activity** | chiavi e valori creati, modificati, letti |
| **Service activity** | avvio e arresto di servizi Windows (tramite il Service Control Manager) |
| **Process activity** | avvio e terminazione di processi, comunicazione inter-processo |
| **Network activity** | chiamate API e log dei pacchetti |

---

## 4. Sandbox

- Software **"all-in-one"** per l'analisi dinamica di base: un ambiente virtualizzato che **simula anche i servizi di rete**.
- Esempi storici e attuali: Norman Sandbox, GFI Sandbox, Anubis, **Joe Sandbox**, ThreatExpert, BitBlaze, Comodo. Oggi anche Cuckoo/CAPE, ANY.RUN, Hybrid Analysis.
- Sono **costose ma facili da usare**, alcune hanno un **free tier**. **Automatizzano** l'analisi dinamica e producono un bel **report PDF**.
- Limiti: sono il bersaglio principale delle tecniche di **evasione**. Il malware rileva la sandbox e mostra un comportamento innocuo.

### Classificazione delle famiglie

Un sottoprodotto utile delle sandbox è la **classificazione (tentativa) della famiglia**, con convenzioni di nome derivate dallo schema **CARO** (*Computer Antivirus Research Organization*):

| Vendor | Convenzione | Esempio |
|---|---|---|
| Symantec | `Prefix.Name.Suffix` | `Infostealer.Banker.C` |
| Avira | `Prefix:Name [Type]` | `Win32:Zbot-BS [Trj]` |
| Kaspersky | `[Prefix:]Behaviour.Platform.Name[.Variant]` | `Trojan.Win32.Genome.taql` |

!!! nota "Attenzione"
    Gli schemi di classificazione **non sono coerenti** tra vendor: lo stesso campione riceve nomi e famiglie diversi da antivirus diversi.

---

## 5. Ambiente di analisi: macchine reali o virtuali

| | **Macchina reale** | **Macchina virtuale** (il metodo più comune) |
|---|---|---|
| Vantaggi | Il malware che **rileva le VM** gira normalmente | **Protegge l'host**. **Snapshot** e ripristino istantaneo a uno stato pulito |
| Svantaggi | Senza Internet parti del malware non funzionano. **Rimuovere il malware è difficile**: serve il re-imaging della macchina | Il malware può **rilevare la VM** e comportarsi diversamente. Bug della virtualizzazione possono permettere **VM-escape** (possibili ma oggi improbabili). L'uso ingenuo della VM è molto più pericoloso |

### 5.1 Configurazione di rete (VirtualBox)

VirtualBox è gratuito, legge i dischi VMware e ha prestazioni sufficienti per il corso.

- **Rete disabilitata**: si scollega l'adattatore virtuale, anche a VM accesa.
- **Host-only networking**: il traffico può raggiungere l'**host** ma **non Internet**.
- **Configurazioni più complesse**: due o più VM sulla stessa rete virtuale isolata, una per l'**analisi** e una che offre **servizi finti** (DNS, HTTP… tramite INetSim). Il malware "vede" una rete, ma la rete non è collegata a nulla di importante.
- Consiglio dal libro: tieni l'host **aggiornato** e con un **firewall restrittivo** verso la VM, nel caso il malware provi a diffondersi.

### 5.2 Snapshot

- Proteggono un'**installazione pulita** dell'ambiente di analisi.
- Tengono traccia dei **progressi** durante un'analisi lunga.
- Permettono di **passare da un'analisi all'altra** quando si analizzano più campioni contemporaneamente.

### 5.3 Windows come OS di analisi

- La maggior parte del malware è per Windows. Nel corso si usa una **VM Windows 10**.
- Alcuni malware vecchi **non girano senza privilegi di amministratore**.
- Le protezioni interne (ad esempio **Windows Defender**) vanno **disabilitate** (anche con `gpedit.msc`), altrimenti i campioni vengono messi in quarantena o cancellati.

### 5.4 Eseguire una DLL

Un EXE si lancia direttamente, una DLL no. Si usa **`rundll32.exe`**:

```bat
rundll32.exe NomeDLL.dll, NomeExport argomenti
```

- `NomeExport` è una delle funzioni **esportate** viste in Dependency Walker, PEview o PE Explorer. Si può usare anche `#ordinale`.
- Molte DLL malevole **non hanno export utili** e il loro codice parte da `DllMain` al caricamento. Il caso viene ripreso nei lab.

---

## 6. Gli strumenti di monitoraggio

### 6.1 Process Monitor (Procmon, Sysinternals)

- Monitora l'attività su **registro, file system, rete, processi e thread**.
- **Registra tutti gli eventi**, ma si può **filtrare la visualizzazione** per trovare quelli di interesse.
- ⚠️ **Non lasciarlo girare troppo a lungo**: riempie la RAM e fa crashare la macchina.
- Barra strumenti: Start/Stop capture, **filtri predefiniti per categoria** (Registry, File system, Network, Processes), cancellazione dei filtri.

**Uso tipico:**

1. Avvia Procmon e **pulisci gli eventi** (*clear*) un attimo prima di eseguire il malware.
2. Filtra su **Process Name = nome del campione**, oppure **escludi** l'attività normale (tasto destro sul nome del processo → *Exclude*).
3. I filtri più utili sono **Process Name**, **Operation** (ad esempio `RegSetValue`, `WriteFile`, `CreateFile`, `Process Create`, `TCP Connect`) e **Detail**.

!!! esame "Domanda tipica di lab: *Name a procmon filter and why you used it*"
    Esempi di risposta:

    - `Process Name is Lab03-01.exe`: isolo gli eventi del campione.
    - `Operation is RegSetValue`: vedo quali valori di registro scrive (persistence?).
    - `Operation is WriteFile` / `CreateFile`: vedo quali file crea o deposita (*dropper*).
    - `Operation is Process Create`: vedo se lancia altri processi (ad esempio `cmd.exe`).

    Attenzione: se il malware **inietta codice** in un altro processo o **lancia figli**, filtrare solo per nome del campione fa perdere quegli eventi. Bisogna seguire anche i processi figli.

### 6.2 Process Explorer (Sysinternals)

È un Task Manager potenziato, con **codici colore**:

| Colore | Significato |
|---|---|
| **Rosa** | Servizi |
| **Blu** | Processi (dello stesso utente) |
| **Verde** (per un attimo) | **Nuovi** processi |
| **Rosso** (per un attimo) | Processi **terminati** |

Funzioni utili:

- **DLL caricate** e **handle** aperti da ogni processo (mutex, file, chiavi di registro);
- **Proprietà**: stato di **DEP** e **ASLR**. Il pulsante **Verify** controlla la **firma digitale** del file **su disco**, **non** l'immagine in memoria, quindi **non rileva la *process replacement*** (o *hollowing*);
- Tab **Strings**: confronta le stringhe **Image** (su disco) con quelle **Memory** (in RAM). **Se sono molto diverse** può indicare **process replacement** (capitolo *Code injection*) oppure un campione **packed** che si è decompresso in memoria.

!!! esempio "Rilevare documenti malevoli"
    1. Apri il documento (ad esempio un PDF) su un sistema con un'applicazione **vulnerabile** (una vecchia versione di Adobe Reader).
    2. Guarda in Process Explorer se il lettore **lancia un nuovo processo**.
    3. Nella tab **Image** delle proprietà di quel processo vedi **dove si trova l'eseguibile** del malware.

### 6.3 Il registro di Windows

È il **repository di configurazione** di Windows:

- **impostazioni di sistema**: driver da caricare, configurazione del memory manager e del process manager, impostazioni lette dalle applicazioni;
- **impostazioni per utente**: preferenze, documenti recenti.

**Terminologia:**

- **Chiave** (*key*): contenitore di sottochiavi o valori, come una cartella.
- **Valore** (*value*): contiene dati di un tipo, ad esempio `REG_SZ` (stringa), `REG_DWORD`, `REG_BINARY`.

| Root key | Contenuto | Link? |
|---|---|---|
| **HKEY_CLASSES_ROOT (HKCR)** | Associazioni dei file, registrazione di oggetti **COM** (ProgID, CLSID) | Vista *merged* di HKLM e HKCU |
| **HKEY_CURRENT_USER (HKCU)** | Dati dell'**utente loggato** | Sì → `HKU\<SID dell'utente>` |
| **HKEY_LOCAL_MACHINE (HKLM)** | Impostazioni **globali** della macchina | No |
| **HKEY_USERS (HKU)** | Tutti gli account della macchina | No |
| **HKEY_CURRENT_CONFIG (HKCC)** | Profilo hardware corrente | Sì → `HKLM\SYSTEM\CurrentControlSet\Hardware Profiles\Current` |

- `HKLM\SYSTEM\CurrentControlSet` è un link a `HKLM\SYSTEM\ControlSet00X`.
- **Hive**: gruppo logico di chiavi, sottochiavi e valori con file di supporto su disco (ad esempio `HKLM\SAM` sta in `C:\Windows\System32\config\SAM`). Altri hive sono costruiti dinamicamente in memoria.
- **Scrivere in HKLM richiede privilegi di amministratore**, HKCU no.

### 6.4 Regshot (diffing del registro)

Fai uno snapshot **prima** dell'esecuzione e uno **dopo**, poi **confronti**. Esempio di output:

```
Values added: 3
HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Run\ckr: C:\WINDOWS\system32\ckr.exe
Values modified: 2
HKLM\SOFTWARE\Microsoft\Cryptography\RNG\Seed: 00 43 7C ...   ← rumore di sistema
Total changes: 5
```

Il valore aggiunto in `...\Run` è una chiara **persistence**: `ckr.exe` partirà a ogni avvio. Il `RNG\Seed` modificato è **rumore** del sistema, da ignorare.

---

## 7. Persistence: dove si nasconde il malware

Tecniche per sopravvivere al riavvio:

- **chiavi di registro**;
- **file system / cartelle di avvio** (*startup locations*);
- **DLL search order hijacking**;
- **trojanizzazione** di file di sistema;
- **MBR** (*Master Boot Record*) e **BIOS**, i livelli più bassi e più difficili da ripulire.

### 7.1 Chiavi di registro usate frequentemente

La lista non è esaustiva e l'ordine non indica importanza.

**Richiedono privilegi di amministratore (HKLM):**

| Chiave | Meccanismo |
|---|---|
| `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Run` | Programmi avviati al logon di qualsiasi utente |
| `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon\` `Shell` e `Userinit` | Programmi lanciati da Winlogon al logon |
| `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Windows\AppInit_DLLs` | DLL caricate in **ogni processo** che carica user32.dll |
| `HKLM\System\CurrentControlSet\Control\Session Manager\KnownDlls` | DLL "note" caricate dalla directory di sistema |
| `HKLM\System\CurrentControlSet\Services` | **Servizi** |
| `HKLM\Software\Microsoft\Windows NT\CurrentVersion\Image File Execution Options` | Campo `Debugger`: quando parte un programma, viene lanciato *al suo posto* l'eseguibile indicato |
| `HKLM\Software\Microsoft\Windows\CurrentVersion\Explorer\Browser Helper Objects` | Plugin (BHO) caricati da Internet Explorer |

**Senza privilegi di amministratore (HKCU):**

- `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`
- `HKCU\Software\Policies\Microsoft\Windows\System\Scripts\Logon`
- `HKCU\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon\Shell`

### 7.2 Persistence tramite file system

Cartelle **Startup**:

- utente corrente: `%USERPROFILE%\Start Menu\Programs\Startup`
- tutti gli utenti: `%ALLUSERSPROFILE%\Start Menu\Programs\Startup`

### 7.3 Servizi Windows

- Eseguibili **a lunga esecuzione senza interazione con l'utente**, come i *daemon* Unix. Possono **partire automaticamente al boot**, spesso come SYSTEM.
- Si registrano con l'API **`CreateService()`** (si avviano con `StartService`, si aprono con `OpenSCManager`).
- I servizi registrati stanno in `HKLM\System\CurrentControlSet\Services`.

### 7.4 svchost.exe

- `C:\Windows\System32\svchost.exe` è un **processo host generico per i servizi implementati come DLL**.
- Di solito girano **più istanze**, ognuna con un **gruppo di servizi**. I gruppi sono elencati in `HKLM\Software\Microsoft\Windows NT\CurrentVersion\Svchost`.
- Trucchi comuni del malware:
    - chiamarsi **`svchost.exe`** ma girare da una **directory diversa** da `System32` (ad esempio `C:\Windows\svchost.exe`). Controlla sempre il **percorso** in Process Explorer;
    - **aggiungere una propria DLL** come servizio ospitato dal vero svchost.

!!! esame "Domanda di lab (Lab03-4): *Is the malware performing actions to persist? Which strategy does it use?*"
    Cerca in Procmon e Regshot scritture in `...\Run`, nella cartella Startup, creazione di servizi (`HKLM\...\Services\<nome>`), copie dell'eseguibile in directory di sistema con nomi ingannevoli (`svchost.exe`, `winlogon.exe`…), modifiche a `Winlogon`, `AppInit_DLLs`, `Image File Execution Options`.

---

## 8. Analisi della rete

### 8.1 Wireshark

- Cattura e analizza i pacchetti (*sniffing*).
- **Follow TCP Stream** ricostruisce l'intera conversazione tra malware e server. Da lì si possono anche **salvare i file** trasferiti.

### 8.2 Simulare Internet: ApateDNS, Ncat, INetSim

| Strumento | Ruolo |
|---|---|
| **ApateDNS** | Server DNS finto: **risponde a tutte le query** con un IP scelto (ad esempio quello della VM o di localhost) e **mostra quali domini** il malware cerca di risolvere |
| **Ncat** (di Nmap) | Si mette **in ascolto** su una porta (`ncat -l -p 80`) e mostra ciò che il malware invia, ad esempio la richiesta HTTP di beaconing |
| **INetSim** | **Simula decine di servizi Internet** (HTTP/S, DNS, SMTP, FTP…) e risponde in modo plausibile: "inganna" un browser e perfino Nmap. Così il malware procede con la comunicazione e ne vedi il protocollo |

!!! semplice "In parole semplici"
    Molti malware, se non riescono a contattare il C2, **si fermano**. ApateDNS fa credere al malware che il dominio esista e porti alla tua macchina, INetSim o Ncat fingono di essere il server. Così osservi il traffico **senza contattare il vero attaccante** (vedi il warning del capitolo 2). Il tema è ripreso nel capitolo *Network communications*.

---

## 9. Procedura operativa riassuntiva

1. **Snapshot** pulito della VM, rete **isolata** o **simulata** (ApateDNS/INetSim su una seconda VM).
2. Avvia **Process Explorer**, **Procmon** (pulisci gli eventi, prepara i filtri), **Regshot** (primo snapshot), **Wireshark**.
3. Fai una **copia di backup** del campione: alcuni malware si cancellano da soli.
4. **Esegui** il malware. Per le DLL usa `rundll32`.
5. Osserva Process Explorer (nuovi processi, percorso, stringhe Image/Memory) e il traffico (DNS, HTTP).
6. Ferma Procmon, fai il secondo snapshot di Regshot e **confronta**.
7. Estrai le **signature host-based** (file, chiavi, servizi, mutex) e **network** (domini, IP, URL, User-Agent).
8. **Ripristina lo snapshot.**

---

## Formule, sintassi e schemi chiave

```bat
rundll32.exe malware.dll, ExportName [args]      :: eseguire una DLL
ncat -l -p 80                                    :: ascolta sulla porta 80
```

| Strumento | Categoria | Uso principale |
|---|---|---|
| Regshot / Autoruns | Diffing | Modifiche al registro, punti di avvio automatico |
| Procmon | Monitoring | File, registro, processi, thread, rete (con filtri!) |
| Process Explorer | Monitoring | Albero dei processi, DLL e handle, Verify della firma, stringhe Image/Memory |
| Wireshark | Monitoring rete | Pacchetti, Follow TCP Stream |
| ApateDNS / INetSim / Ncat | Simulazione rete | DNS finto, servizi finti, listener |
| API Monitor | API tracing | Chiamate API con parametri |
| x64dbg / OllyDbg / IDA | Debugging | Breakpoint, ispezione dello stato |

| Persistence | Dove |
|---|---|
| Run keys | `HKLM\…\CurrentVersion\Run` (admin), `HKCU\…\CurrentVersion\Run` (utente) |
| Startup folder | `%USERPROFILE%\…\Startup`, `%ALLUSERSPROFILE%\…\Startup` |
| Servizi | `CreateService` → `HKLM\System\CurrentControlSet\Services` |
| Winlogon | `Shell`, `Userinit` |
| DLL injection "di sistema" | `AppInit_DLLs`, `KnownDlls`, DLL search order hijacking |
| Altro | Image File Execution Options, BHO, MBR, BIOS |

---

## Domande di autoverifica

1. Confronta **diffing**, **system monitoring**, **API tracing** e **debugging**: cosa vede ciascuno, quali sono i limiti e quali strumenti si usano? Perché il diffing può perdere prove importanti?
2. Quali sono i **limiti intrinseci** dell'analisi dinamica? Spiega le differenze tra **instrumentation** a livello di programma, di sistema operativo e di hardware, e perché quest'ultima è alla base delle sandbox.
3. Come configureresti una **VM di analisi** sicura (rete, snapshot, Defender)? Quali sono i vantaggi e i rischi rispetto a una macchina reale?
4. Elenca almeno **cinque** meccanismi di **persistence** su Windows, indicando quali richiedono privilegi di amministratore. Come li individueresti con Procmon e Regshot?
5. A cosa servono **ApateDNS** e **INetSim**? Perché non bisogna mai lasciare che il malware contatti il vero C2? In Process Explorer, cosa indica una forte differenza tra stringhe *Image* e *Memory*, e perché il pulsante *Verify* non basta a escludere una *process replacement*?
