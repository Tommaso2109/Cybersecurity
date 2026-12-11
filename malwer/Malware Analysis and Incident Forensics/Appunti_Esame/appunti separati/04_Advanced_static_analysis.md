# Capitolo 4 — Advanced Static Analysis

<p class="footer-src">Fonti: slide <em>05-Advanced_static_analysis</em> · Lab04 (Reverse code, la "bomba") · Lab05 (DudeLocker) · Lezione del 27/10 e lab del 30/10 · Prof. D. C. D'Elia</p>

## Panoramica dell'argomento

L'**analisi statica avanzata** è il **reverse engineering del codice** con un disassemblatore (IDA). Si fa quando le tecniche base non bastano, ad esempio per una minaccia nuova. Non si legge tutto riga per riga: si individuano le **API chiamate**, si guardano **argomenti e flusso di controllo** attorno a esse, si ricostruisce il **comportamento** e si estraggono gli **IoC**. Per farlo bisogna conoscere come un programma Windows interagisce con il sistema operativo (privilegi, Native API e Win32 API, registro, rete, processi, thread, servizi, COM) e saper riconoscere i **costrutti C** nell'assembly. In questo capitolo si assume che il codice **non sia offuscato**.

---

## 1. Il workflow

```
 Disassembla e ispeziona (IDA)      → scorri il codice, cerca snippet, interpreta il flusso
   ↪ Identifica API e funzioni rilevanti
     ↪ Ispeziona call site, argomenti, control flow
       ↪ Capisci il comportamento malevolo
         ↪ Estrai gli IoC (path, chiavi, nomi di mutex, domini…)
```

!!! semplice "Come si lavora davvero"
    - Prima una **panoramica**: quali subroutine sono "grosse" (molti blocchi e molta logica) e quali "sottili" (una o due chiamate API)?
    - Le **API** caratterizzano l'interazione con l'ambiente. Un campione che non chiama API lascia poche tracce e interessa poco.
    - Con l'esperienza riconosci **costanti e valori tipici**: un percorso sensibile del file system, una `VirtualAlloc` con permessi eseguibili ("sta per scrivere codice da qualche parte")…
    - **Aggiungi dettaglio solo dove serve.** Non c'è *il* modo, ma questa è la pratica comune.

---

## 2. Privilegi e interazione con il kernel

### 2.1 Ring di protezione

| Ring | Uso in Windows |
|---|---|
| **Ring 0** — Kernel mode | Kernel e **driver hardware** |
| Ring 1, 2 | **Non usati** da Windows |
| **Ring 3** — User mode | Quasi tutto il codice, **malware compreso** |

- Il codice user-mode **non accede direttamente all'hardware**, solo tramite le API. Alcune **istruzioni sono privilegiate** (ad esempio quelle sui registri `CR*`).
- **Processi user-mode**: ognuno ha uno **spazio di indirizzamento isolato**, permessi e risorse propri. Se va in crash, Windows termina il processo e ne recupera le risorse.
- **Kernel**: tutto il codice condivide memoria e risorse. Un'istruzione invalida provoca il **BSoD** (*Blue Screen of Death*). Ci sono meno controlli di sicurezza, ma c'è **PatchGuard**, che rileva modifiche al codice del kernel. Alcune soluzioni di sicurezza hanno componenti kernel; Windows offre anche interfacce dedicate agli antivirus, come **AMSI**.
- Il **malware kernel-mode** (ad esempio i **rootkit**) è raro, specializzato e sofisticato: "un altro campionato".

### 2.2 Chiamare il kernel

Non si può saltare in un punto arbitrario del kernel. Esistono istruzioni-**gate** che invocano funzioni predefinite tramite **tabelle di lookup**: **`sysenter`**, **`syscall`**, **`int 0x2e`**. Il numero della system call va messo in un registro.

!!! esame "Indicatore"
    Trovare `syscall`, `sysenter` o `int 2Eh` **direttamente nel codice del malware** significa che parla **direttamente con il kernel**, scavalcando le librerie. Lo fa il malware sofisticato, per eludere il monitoraggio delle API. È complicato perché i numeri delle syscall **cambiano tra versioni di Windows** e non sono documentati, anche se esistono tabelle ricavate per reverse.

### 2.3 Native API e Win32 API

```
  Applicazione / malware
        │  Win32 API (kernel32, advapi32, user32, ws2_32, …)  ← documentate, stabili
        ▼
     ntdll.dll  (Native API: Nt*/Zw*)                          ← poco documentate
        │  syscall / sysenter / int 2Eh
        ▼
     ntoskrnl.exe (kernel)
```

- **Native API**: l'interfaccia di livello più basso. Le funzioni di **`ntdll.dll`** (prefisso `Nt`, ad esempio `NtWriteVirtualMemory`, `NtCreateThreadEx`) sanno quale versione del kernel stai usando e come parlarle.
    - **Rare nel goodware**, **popolari nel malware**: sono **più potenti e più stealth** delle Win32 API.
    - **Documentazione ufficiale limitata**, ma molta documentazione nata dal reverse. Il docente suggerisce di guardare come le usa **ReactOS**, un'implementazione open source compatibile con il kernel di Windows.
    - Esempi tipici: **`NtQuerySystemInformation`**, `NtQueryInformationProcess`, `NtQueryInformationThread`, `NtQueryInformationFile`, `NtQueryInformationKey`. Danno **molte più informazioni** delle Win32 API: con `NtQuerySystemInformation` si ricavano oltre 50 proprietà di sistema, utili ad esempio per fare il **fingerprint di una sandbox**.
- **Win32 API**: le funzioni esportate dalle DLL di sistema, decine di migliaia di API (il docente cita circa 100.000 in totale e oltre 60.000 diffuse). Anche `kernel32.dll` si appoggia a ntdll quando deve parlare al kernel.

!!! esame "Nota d'esame"
    *"Negli esami di solito mettiamo una o due Nt API."* Non sono difficili: cercale e vedrai che sono solo un po' più complesse delle API standard.

---

## 3. Concetti della Win32 API

### 3.1 Tipi e notazione ungherese

Windows ridefinisce i tipi C: `int` non lo vedrai quasi mai.

| Tipo (prefisso) | Significato |
|---|---|
| `WORD` (`w`) | Intero **unsigned a 16 bit** |
| `DWORD` (`dw`) | Intero **unsigned a 32 bit** |
| Handle (`h`) | Riferimento a un oggetto |
| Long Pointer (`lp`) | Puntatore a un altro tipo |
| `LPCSTR` | *Long Pointer* a stringa **C**ostante (ASCII), non modificabile |
| `LPCWSTR` | Come sopra, ma **wide** |

La **notazione ungherese** mette davanti al nome della variabile un prefisso che ne indica tipo o uso: `dwFlags`, `lpBuffer`, `hObject`, `phkResult` (*pointer to HKEY*). Utile: leggendo **solo il nome** del parametro capisci già il tipo.

### 3.2 Handle

- Si riferiscono a oggetti aperti o creati nell'OS: processi, menu, file, finestre…
- Sono come **puntatori immutabili** a oggetti dell'OS: **niente aritmetica**, si conservano e si riusano per riferirsi allo stesso oggetto per tutta l'esecuzione.
- A volte si controlla la validità confrontandoli con **`INVALID_HANDLE_VALUE`** (`-1`).
- Esempio: `CreateWindowEx` restituisce un `HWND`, e per fare qualcosa a quella finestra (ad esempio `DestroyWindow`) serve quell'handle.

### 3.3 API del file system

| API | Uso |
|---|---|
| `CreateFile`, `ReadFile`, `WriteFile` | I/O normale su file (`CreateFile` apre anche file esistenti) |
| **`CreateFileMapping`** + **`MapViewOfFile`** | Caricano il contenuto di un file **in RAM**: il primo crea l'oggetto di mapping, il secondo lo mappa nello spazio del processo e restituisce un **puntatore alla base** |

!!! nota "Perché il file mapping interessa il malware"
    Windows stesso carica le DLL tramite memory mapping. Combinando `CreateFileMapping` + `MapViewOfFile`, con permessi di scrittura ed esecuzione, il malware può **eseguire un file senza passare dal loader di Windows** (*manual mapping*). Una soluzione di sicurezza che sorveglia il loader potrebbe non accorgersene. Il tema torna nel capitolo *Code injection*.

### 3.4 Percorsi e file speciali

| Forma | Significato | Rilevanza per il malware |
|---|---|---|
| `\\server\share\file.txt` | Percorso **UNC** (*Universal Naming Convention*): risorsa condivisa su un altro computer | **Propagazione laterale** su condivisioni di rete |
| `\\?\C:\…` | Prefisso per percorsi **estesi** (locali o UNC): salta l'elaborazione Win32 dei path e supera il limite di **260 caratteri** (`MAX_PATH`) | Percorsi molto lunghi o strani per nascondere file |
| `\` | Namespace più basso, contiene tutto | — |
| `\\.\` | **Device namespace**: I/O **diretto sul disco** | Il worm **Witty** (2004) scriveva su `\\.\PhysicalDisk1` per **corrompere il disco**. Con due API (`CreateFile` + `WriteFile` sul settore di boot) si "tostava" la macchina |
| `file.txt:altro.txt` | **Alternate Data Stream** (ADS, solo **NTFS**): un secondo flusso di dati associato al nome del file, invisibile in `dir` | Nascondere dati o payload dentro file legittimi |

---

## 4. Il registro: lato codice

Il registro è un enorme database gerarchico (radice → chiavi → valori) che contiene di tutto: preferenze del desktop, dispositivi USB collegati, aggiornamenti. Le 5 root key sono quelle viste nel capitolo 3. Le più importanti per l'analisi sono **HKLM** (globale, richiede admin) e **HKCU** (utente corrente).

**Persistence classica**: `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Run` (eseguibili lanciati al logon). Esiste anche **`RunOnce`**: il programma parte al prossimo avvio e il valore viene **cancellato**. Il malware può darsi un nome che **imita software legittimo** (cambiando una lettera…).

### 4.1 API comuni

| API | Funzione |
|---|---|
| **`RegOpenKeyEx`** | Apre una chiave in lettura o scrittura (va fatto **prima** di leggere o scrivere) |
| **`RegSetValueEx`** | Aggiunge o imposta un **valore** con i suoi dati |
| **`RegGetValue`** / `RegQueryValueEx` | Legge i dati di un valore |
| `RegCreateKeyEx`, `RegDeleteValue`, `RegCloseKey` | Crea una chiave, cancella un valore, chiude l'handle |

**Suffissi** (vedi anche il capitolo 2): `Ex` = versione estesa (esiste perfino `ExEx`); **`A`** = stringhe ASCII; **`W`** = stringhe **wide** (2 byte per carattere). La documentazione spesso omette la A o la W finale.

!!! semplice "Riconoscere una stringa wide in memoria"
    Una stringa ASCII diventa wide aggiungendo un byte `00` dopo ogni carattere. In un dump vedi `41 00 42 00 43 00 00 00` = `L"ABC"`: lettere alternate a zeri, terminate da un **doppio zero**.

### 4.2 Esempio annotato (dalle slide)

```nasm
lea  ecx, [esp+7E8h+phkResult]
push ecx                            ; phkResult  → dove l'API scriverà l'HANDLE
push 20006h                         ; samDesired = KEY_WRITE (livello di accesso)
push 0                              ; ulOptions
push offset aSoftwareMicros         ; "Software\\Microsoft\\Windows\\CurrentVersion\\Run"
push HKEY_CURRENT_USER              ; hKey (root)
call ds:RegOpenKeyExW               ; 5 parametri; EAX = codice di stato (0 = OK)
...
push edx                            ; cbData  = dimensione dei dati
push eax                            ; lpData  = puntatore ai dati (il path del malware)
push REG_SZ                         ; dwType  = stringa
push 0                              ; Reserved
push offset ValueName               ; "System"   ← nome del valore (IoC!)
push ecx                            ; hKey aperto prima
call ds:RegSetValueExW
...
call ds:RegCloseKey
```

**Come leggerlo velocemente** (consiglio del docente):

1. guarda la **root** (HKCU/HKLM, che IDA riconosce come costanti);
2. guarda la **sottochiave** (la stringa passata come secondo argomento);
3. salta i parametri di basso livello e guarda dove finisce l'**handle di output** (`phkResult`): verrà passato alla `RegSetValueEx`;
4. nella `RegSetValueEx` leggi il **nome del valore** e i **dati**: tipicamente il percorso del malware.

Conclusione: valore "System" in `HKCU\…\Run` che punta al malware, cioè **persistence**. Nota che l'handle **non è il valore di ritorno**: l'API lo scrive tramite il puntatore passato, e il `test eax, eax` successivo controlla solo lo **stato**.

I file **`.reg`** contengono dati di registro leggibili: con un doppio clic vengono fusi nel registro. Il malware può usarli, ma più spesso modifica il registro direttamente via codice.

---

## 5. API di rete

### 5.1 Winsock (ws2_32.dll): socket di Berkeley

Sono quasi identiche tra Windows e Unix. Su Windows bisogna prima inizializzare il sottosistema con **`WSAStartup`**.

| Lato | Sequenza di chiamate |
|---|---|
| **Server** (attende connessioni) | `socket` → `bind` → `listen` → `accept` → `send`/`recv` |
| **Client** (si connette) | `socket` → `connect` → `send`/`recv` |

`accept` + `recv` + parsing dei comandi fanno pensare a una **backdoor o RAT** che riceve comandi. `connect` + `send` fanno pensare a un **beacon o C2** in uscita.

### 5.2 WinINet (wininet.dll): alto livello

Implementa protocolli applicativi (**HTTP**, **FTP**):

- **`InternetOpen`**: inizializza l'uso della libreria (qui compare lo **User-Agent**, un IoC);
- **`InternetOpenUrl`**: si connette a un URL;
- **`InternetReadFile`**: legge i dati dall'URL.

Per un semplice *downloader* di "stage 2" basta anche **`URLDownloadToFile`** (urlmon). Se lo trovi, aspettati attività di rete interessante.

---

## 6. Meccanismi di esecuzione

`jmp` e `call` trasferiscono il controllo **nel thread corrente**. Windows offre però meccanismi per eseguire codice **in altri thread o processi** e coordinarli: **DLL, processi, thread, mutex, servizi, COM, eccezioni**. Il malware li usa tutti.

### 6.1 DLL

Il malware le usa in tre modi:

1. usare le **DLL di Windows** per interagire con l'OS (ovvio);
2. mettere il **codice malevolo in una DLL**:
    - per eludere soluzioni che controllano solo l'EXE principale (lo "stage 2" sta nella DLL);
    - per **farla caricare a un altro processo**, diluendo la funzionalità malevola fra più entità: *DLL search order hijacking*, **DLL injection** con una sola chiamata API (vedi *Code injection*);
3. usare **DLL di terze parti**, ad esempio quelle di Firefox per connettersi a un server invece della Win32 API: il codice "fidato e firmato" abbassa la guardia dei sistemi di sicurezza.

**Struttura di una DLL:**

- stesso **formato PE** di un EXE; **un solo flag** nell'header li distingue (con un editor si può trasformare una DLL in EXE);
- **molti export, pochi import** (al contrario degli EXE);
- **`DllMain`**: funzione di inizializzazione e pulizia. **Non è esportata**, ma è indicata come **entry point** nel PE header. È chiamata con un parametro **`fdwReason`** in 4 eventi:

| `fdwReason` | Valore | Evento |
|---|---|---|
| `DLL_PROCESS_DETACH` | 0 | La DLL viene scaricata (il processo esce) |
| `DLL_PROCESS_ATTACH` | 1 | La DLL viene **caricata** |
| `DLL_THREAD_ATTACH` | 2 | Il processo **crea un thread** |
| `DLL_THREAD_DETACH` | 3 | Un thread termina |

!!! esame "Analizzare una DLL"
    Guarda **subito `DllMain`**: capisci se il malware ha comportamenti **automatici** (ad esempio codice malevolo eseguito appena viene caricato in un processo, o un hook su ogni nuovo thread) oppure se è una libreria da invocare tramite **export** specifici.

### 6.2 Processi

- Un processo è un **contenitore** con risorse proprie (handle, memoria…) e uno o più **thread**.
- Il malware può girare come processo autonomo **o eseguire codice dentro un altro processo**.
- **`CreateProcess`**: ha molti parametri, quasi tutti possono essere 0. Contano:
    - **`lpCommandLine`**: cosa eseguire;
    - **`STARTUPINFO`**: contiene gli handle di **stdin, stdout, stderr**. Se li imposti su un **socket**, ottieni una **reverse/remote shell**;
    - `dwCreationFlags` (ad esempio `CREATE_SUSPENDED`, fondamentale per il *process hollowing*).

### 6.3 Thread

- I processi sono contenitori, **i thread sono ciò che Windows esegue davvero**: sequenze indipendenti di istruzioni, schedulate dall'OS, eseguibili in concorrenza o in parallelo.
- I thread di un processo **condividono la memoria**, ma ognuno ha **il proprio stack** e il proprio **contesto CPU**: lo stato dei registri, compresi EIP ed ESP. L'OS lo salva e lo ripristina a ogni cambio di contesto.
- Si creano con **`CreateThread`** (funzione di partenza indicata). In un altro processo si usa **`CreateRemoteThread`**.
- **Thread hijacking**: `SuspendThread` → `GetThreadContext` → modifica di EIP → `SetThreadContext` → `ResumeThread`. Il thread riprende eseguendo il codice dell'attaccante.

!!! semplice "Cosa cercare"
    Tieni d'occhio tutte le API sui thread: `CreateThread`, `CreateRemoteThread`, `ResumeThread`, `Get/SetThreadContext`, `QueueUserAPC`… Sono un forte indizio di injection.

### 6.4 Eccezioni (SEH)

- Le eccezioni sono causate da **fault hardware** (divisione per zero, accesso a memoria invalida) o **sollevate esplicitamente** dal software.
- **SEH** (*Structured Exception Handling*): quando si verifica un'eccezione, Windows trasferisce il controllo a un handler appropriato.
- **`FS`** è un registro di segmento che punta ai **dati del thread** (il TEB). **`FS:[0]`** punta al **primo record SEH sullo stack**. Windows percorre la **catena** di record finché trova un handler adatto, come una cascata di `try/catch`. Se non lo trova, il programma termina.
- Nel codice la riconosci da istruzioni come `mov eax, fs:[0]` e dall'installazione di un nuovo record (`push handler; push fs:[0]; mov fs:[0], esp`).
- Esiste anche il **VEH** (*Vectored Exception Handling*), con scopo analogo e implementazione diversa.

!!! esame "Eccezioni come anti-debug"
    Il malware può **sollevare eccezioni apposta**. Il debugger, per default, le intercetta. Il malware ha registrato il suo handler e, se non viene chiamato, **capisce di essere sotto debugger**. Un buon analista, quando il debugger segnala l'eccezione, **la passa al programma** invece di gestirla. Approfondimento nei capitoli *Evasion* e *Advanced dynamic analysis*.

### 6.5 Mutex

- Sono oggetti di **sincronizzazione** per coordinare l'accesso a risorse condivise. Sono oggetti **IPC**: condivisibili tra thread **e processi**.
- Possono avere un **nome**, spesso **hard-coded**: sono un'ottima **fonte di IoC**.
- Il malware li usa per il **controllo di istanza singola**.

| API | Funzione |
|---|---|
| `CreateMutex` | Crea un mutex (o apre un mutex con nome già esistente) |
| `OpenMutex` | Apre un mutex con nome esistente |
| `WaitForSingleObject` | Attende di acquisirne il possesso (bloccante) |
| `ReleaseMutex` | Lo rilascia |

!!! esempio "Single-instance check (slide)"
    ```nasm
    push offset Name          ; "HGL345"
    push 0
    push 1F0001h              ; MUTEX_ALL_ACCESS
    call ds:OpenMutexW
    test eax, eax             ; ZF=1 se EAX==0 (il mutex NON esiste)
    jz   short crea           ; non esiste → lo creo e proseguo
    push 0
    call ds:exit              ; esiste già → un'altra istanza è attiva → esco
    crea:
    push offset Name          ; "HGL345"
    push 0
    push 0
    call ds:CreateMutexW
    ```
    In un report: *"questa famiglia crea il mutex `HGL345`"*. È un IoC host-based. Accanto a `CreateMutex`/`OpenMutex` cerca un `ExitProcess` o un `Sleep(INFINITE)` vicini.

### 6.6 Servizi

- Sono **processi in background senza input dell'utente**, gestiti dal **Service Control Manager (SCM)**.
- Possono girare **senza che nessuno abbia fatto login** e partire automaticamente al boot.
- Ogni servizio gira con un account: alcuni come **LocalSystem (SYSTEM)**, con privilegi locali estesi ("più di un amministratore"), altri con account ristretti.
- Creare un servizio richiede privilegi. Il malware li usa per la **persistence**, potenzialmente **con privilegi elevati**: un'alternativa ai bypass dell'**UAC**.

| API | Funzione |
|---|---|
| **`OpenSCManager`** | Restituisce un handle all'SCM (è il primo segnale!) |
| **`CreateService`** | Aggiunge un servizio. Si può impostare l'**avvio automatico al boot** |
| **`StartService`** | Avvia un servizio fermo (ad esempio creato da un altro componente del malware) |

**Tipo di servizio** (`dwServiceType` di `CreateService`):

- `SERVICE_WIN32_OWN_PROCESS` (**0x10**): processo dedicato;
- `SERVICE_WIN32_SHARE_PROCESS` (**0x20**): condivide un processo con altri servizi.

**svchost.exe** è l'host dei servizi implementati come **DLL**. Il codice vero sta nella DLL, non in svchost. Il malware registra la propria DLL come servizio condiviso e in Task Manager compare solo l'ennesimo `svchost.exe`. Per scoprirlo bisogna ispezionare la configurazione del servizio e il valore **`ServiceDll`**.

**Nel registro**: `HKLM\System\CurrentControlSet\Services\<NomeServizio>`

| Valore | Esempio | Significato |
|---|---|---|
| `Start` | `0x03` | *Load on demand*. Altri valori: `0x02` = automatico al boot |
| `Type` | `0x20` | `WIN32_SHARE_PROCESS` |
| `ImagePath` | `%SystemRoot%\system32\svchost.exe -k netsvcs` | Eseguibile o driver |
| `Parameters\ServiceDll` | `C:\…\evil.dll` | DLL eseguita da svchost |

### 6.7 COM (Component Object Model)

- Permette ai componenti software di esporre funzionalità tramite **interfacce standardizzate**, anche **tra processi** diversi. È più strutturato delle DLL: si condividono interfacce, non codice grezzo. È noto anche come OLE: è il meccanismo dell'interoperabilità di Office (una tabella Excel dentro PowerPoint).
- Ogni thread che usa COM lo inizializza con **`OleInitialize`** o **`CoInitializeEx`**.
- Classi e interfacce sono identificate da **GUID**:
    - **CLSID** (classi): `HKEY_CLASSES_ROOT\CLSID`;
    - **IID** (interfacce): `HKEY_CLASSES_ROOT\Interface`.
- **Attivazione**: **`CoCreateInstance(CLSID, …, IID, …)`**. Windows usa la registrazione del CLSID per trovare l'implementazione:
    - **`InprocServer32`**: una **DLL** caricata nel processo chiamante;
    - **`LocalServer32`**: un **EXE** in un processo separato.
- Rilevanza per il malware:
    - usare oggetti COM per accedere a funzionalità di Windows in modo meno visibile;
    - **COM hijacking**: modificare la registrazione di un CLSID (ad esempio aggiungendo una voce in HKCU, che ha precedenza) in modo che **applicazioni legittime carichino codice dell'attaccante**. Funziona anche come primitiva di **privilege escalation**: un oggetto COM con privilegi elevati e mal protetto. È un'area "poco studiata e prolifica", oggetto di una tesi nel gruppo del docente.

---

## 7. Riconoscere i costrutti C nell'assembly

Ricorda: l'obiettivo è capire la **funzionalità complessiva**, non ogni singola istruzione.

### 7.1 Variabili globali e locali

| | In C | In assembly |
|---|---|---|
| **Globale** | dichiarata fuori dalle funzioni | **Indirizzo fisso di memoria**: `dword_40CF60` (in `.data`/`.bss`). Ogni funzione che la usa vede la modifica |
| **Locale** | dichiarata dentro la funzione | **Offset dallo stack**: `[ebp-4]`, che IDA etichetta `var_4` (rinominalo!) |

```nasm
; globale                               ; locale
mov eax, dword_40CF60                   mov dword ptr [ebp-4], 0
add eax, dword_40C000                   mov dword ptr [ebp-8], 1
mov dword_40CF60, eax                   mov eax, [ebp-4]
                                        add eax, [ebp-8]
                                        mov [ebp-4], eax
```

### 7.2 `switch`

**Stile "if"**: una serie di `cmp` + `jz`, poi i blocchi dei `case`, ognuno chiuso da un `jmp` alla fine (il `break`).

```nasm
cmp [ebp+var_8], 1
jz  loc_case1
cmp [ebp+var_8], 2
jz  loc_case2
cmp [ebp+var_8], 3
jz  loc_case3
jmp loc_end           ; default
```

Dal disassemblato è **difficile, se non impossibile, distinguere** uno `switch` da una sequenza di `if`: sono equivalenti.

**Jump table** (per `switch` grandi e contigui): il compilatore evita i confronti multipli.

```nasm
mov ecx, [ebp+var_8]
sub ecx, 1                    ; normalizza i case 1..4 → 0..3
cmp ecx, 3
ja  loc_default               ; fuori range → default
jmp ds:off_401088[ecx*4]      ; salto indiretto: tabella di indirizzi da 4 byte
```

La variabile dello switch fa da **indice** in una tabella di puntatori. Il fattore ×4 è la dimensione di un indirizzo a 32 bit. La vista a **grafo** di IDA rende questo costrutto molto più chiaro.

### 7.3 Array

Si accede con **indirizzo base + indice × dimensione dell'elemento**:

```nasm
mov [ebp+ecx*4+var_14], edx     ; a[i] = …   array LOCALE  (base sullo stack)
mov dword_40A000[ecx*4], edx    ; b[i] = …   array GLOBALE (base fissa)
```

Il malware usa spesso **array di puntatori a stringhe**, ad esempio una lista di hostname C2 alternativi.

### 7.4 Struct

Sono come gli array ma con elementi di **tipi diversi**, a cui si accede con **offset fissi dalla base**: `[eax+0]`, `[eax+4]`, `[eax+8]`… Le API di Windows usano moltissime struct (`STARTUPINFO`, `SHELLEXECUTEINFO`, `CONTEXT`…). In IDA si possono applicare i tipi di struttura noti per avere nomi di campo leggibili.

### 7.5 Altre istruzioni viste nel lab

- **`movzx dst, byte ptr [src]`**: legge 1 byte e lo estende a 32 bit **riempiendo con zeri** (*zero-extension*).
- **`movsx`**: estende **replicando il bit di segno** (*sign-extension*).
    - Durante il lab l'istruzione è stata descritta un po' confusamente: la regola corretta è **ZX = zeri, SX = segno**.
    - Il compilatore usa `movsx`/`movzx` + `test` per leggere un carattere e verificare se è il terminatore `\0`: **lettura byte per byte di una stringa**.
- **`imul eax, [mem]`**: moltiplicazione con segno, `EAX = EAX × [mem]`.
- **`scanf`** restituisce il **numero di elementi letti con successo**. Un `cmp eax, 6` dopo `scanf("%d %d %d %d %d %d")` verifica che siano stati letti 6 interi.

---

## 8. Tecniche pratiche in IDA (dai lab)

| Operazione | Come |
|---|---|
| Trovare il `main` | Dall'entry point (`start`) salta `__security_init_cookie` (stack cookie, l'equivalente dei *canary*) e `__tmainCRTStartup`. Il `main` è **l'ultima call prima di `exit`**, a cui vengono passati `argc`, `argv`, `envp`. Le versioni recenti di IDA lo trovano da sole |
| Lista stringhe | *View → Open subviews → Strings* (Shift+F12) |
| **Cross-reference** | Seleziona una stringa, una variabile o una funzione e premi **`X`**: vedi **chi la usa** (istruzione precisa, lettura o scrittura). Tasto destro → *Xrefs graph to* per il grafo delle chiamate |
| Rinominare | **`N`** (anche `main`, accettato come nome standard) |
| Commenti | `:` oppure `;` (ripetibile) |
| Definire o annullare | **`A`** per interpretare come stringa ASCII, **`U`** per *undefine*, **`C`** per codice |
| Tornare indietro | **`Esc`** |
| Evidenziare | Clic su un valore: IDA evidenzia **tutte le occorrenze** (utile per capire che una funzione è chiamata 6 volte) |
| Funzioni *noreturn* | Se dopo una `call` IDA non disegna un arco verso l'istruzione successiva, la funzione **non ritorna** (ad esempio chiama `exit`). Nella bomba era `explode_bomb` → rinominala `BOOM` |
| Decompilatore | **F5**. Utile per pattern noiosi (ad esempio l'aritmetica di un loop), ma **verifica sempre** |
| Salvare | Alla chiusura salva il database (`.idb`) per tenere le annotazioni |

!!! esame "Indizi utili da basic static prima di aprire IDA"
    - Il **percorso del PDB** nelle stringhe (ad esempio `C:\Documents and Settings\user\Desktop\bomb\Release\bomb.pdb`) rivela che il binario è una build di debug o di sviluppo, e talvolta **username e percorsi dell'autore**. Nel malware vero è un ottimo indizio di attribuzione.
    - Il **manifest** in `.rsrc` indica il compilatore (ad esempio MSVC90, Visual C++ 2008): i compilatori vecchi producono eseguibili più piccoli.
    - `IsDebuggerPresent` fra gli import **non è per forza anti-debug**: quasi tutti i programmi MSVC lo importano tramite il runtime.
    - **Non caricare su VirusTotal** i campioni di un perimetro sensibile (governo, infrastrutture critiche): chiunque abbia un abbonamento può scaricarli.

---

## 9. Lab04: la "bomba" (esercizio svolto)

È un programma **non malevolo**, una variante Windows della *binary bomb* della CMU. Bisogna indovinare l'input di ogni fase, altrimenti "BOOM".

**Basic static**: import da `msvcr90` (`fgets`, `sscanf`, `fopen`, `printf`, `getenv`…) e da `kernel32`, niente rete né crypto. Le stringhe però sono molto informative:

- `Usage: %s [<input_file>]`: l'input può arrivare da un **file**;
- `Phase 1 defused…`, `Halfway there!`: le fasi;
- `%d %c %d`, `%d %d %d %d %d %d`: le format string;
- `Public speaking is very easy.`;
- `Austin Powers`, *secret stage*.

**Struttura del `main`**:

- controlla **`argc`**: 1 → input da terminale; 2 → `fopen(argv[1])`; più di 2 → stampa l'usage;
- poi un unico grande blocco con, per 6 volte, il "sandwich" **`get_input()` → `phase_N(buf)` → `check_secret()`**.

**Fase 1**:

```nasm
push offset aPublicSpeakingIsVeryEasy_   ; stringa fissa
push [ebp+arg_0]                        ; input
call strings_not_equal                  ; 2 argomenti (add esp, 8 dopo)
test eax, eax
jz   ok                                 ; 0 = uguali → ok
call explode_bomb
```

`strings_not_equal` chiama due volte `string_length`: un loop che **incrementa un contatore e il puntatore** finché il byte letto è diverso da 0. Se le lunghezze differiscono, BOOM. Poi confronta **byte per byte** (`buf1++`, `buf2++`). **Soluzione: `Public speaking is very easy.`**

!!! semplice "Il trucco dell'amico analista"
    *"Molte volte non controlla la documentazione: esegue e guarda registri e memoria."* Provare la stringa trovata nelle `strings` ha funzionato subito. Poi però si **verifica nel codice** che la congettura sia corretta, perché la stringa poteva essere un'esca.

**Fase 2**: `read_six_numbers` chiama `sscanf(buf, "%d %d %d %d %d %d", &v[0]…&v[5])` e controlla che restituisca 6. Poi:

```c
if (v[0] != 1) boom();
for (i = 1; i < 6; i++)
    if (v[i] != v[i-1] * (i + 1)) boom();
```

È un **fattoriale**. **Soluzione: `1 2 6 24 120 720`.** Il decompilatore qui fa risparmiare molto tempo. A mano si simula il loop con carta e penna (`imul eax, [ebp+ecx*4+var_20]`).

**Secret stage**: la variabile globale controllata (`num_input_strings`) viene **incrementata da `get_input`** a ogni lettura. Il controllo scatta solo quando vale **6**, cioè alla sesta fase. Allora `sscanf` rilegge un input precedente con `"%d %s"` e confronta la stringa con `Austin Powers`. Il messaggio di successo appare comunque: se sbagli, **non lo sai**.

**Fasi 3 e 4** (da fare per esercizio): la 3 contiene uno **switch con jump table**, la 4 una **funzione ricorsiva**.

**Formato del file di risposte**: una risposta per riga e **niente spazi in più**, perché i confronti di stringhe sono esatti.

---

## 10. Lab05: DudeLocker (Flare-On 2016 #2), ransomware didattico

Percorso guidato: le domande delle slide sono la traccia per analizzare un **ransomware**.

| Fase | Cosa osservare |
|---|---|
| Inizio di `sub_4019A0` | Una serie di `mov` di byte costruisce **una stringa sullo stack** (offuscamento leggero). `SHGetFolderPathW` restituisce il percorso del **Desktop** dell'utente. Il campione cerca una cartella **`Briefcase`** lì e, se manca, esce |
| `CreateFileW` + `sub_401040` | **`GetVolumeInformationA`**: legge il **numero seriale del volume** e lo confronta con la costante **`74AB1D35h`** indicata nella slide (alcuni write-up riportano `0x7DAB1D35`: verificalo in IDA). È **targeting** (un solo disco vittima) e insieme **anti-analisi**: in sandbox esce. Soluzioni: **patch** del salto o modifica del seriale (utility `VOL`/`VolumeID`) |
| `sub_401940` | Decodifica una stringa nell'heap, byte per byte (**XOR** con il seriale del volume) |
| `sub_401080` / `sub_401180` | Catena crittografica: **`CryptAcquireContext`** (provider `PROV_RSA_AES` = `0x18`) → **`CryptCreateHash`** (**SHA-1**) → **`CryptHashData`** sulla stringa decodificata → **`CryptDeriveKey`** (AlgId **AES-256**) → **`CryptSetKeyParam`** (IV / modalità) |
| `sub_401300` | **Enumerazione ricorsiva** dei file (`FindFirstFileW`/`FindNextFileW`), concatenazione dei percorsi, **`rep movsd`** (copia di blocchi da 4 byte). `sub_401770` calcola un IV per file (hash del nome) |
| `sub_401500` | `ReadFile`/`WriteFile` **in un loop** con `CryptEncrypt`: **cifratura dei file** |
| `sub_401220` | Cambia lo **sfondo** del desktop con il messaggio di riscatto (il "segno di avanzamento" tipico degli esami) |
| Bonus | **Decifrare** `BusinessPapers.doc`: scrivere un decryptor (C o Python con `wincrypto`), oppure **patchare la IAT** perché il campione chiami `CryptDecrypt` al posto di `CryptEncrypt`. *"Non fidarti delle estensioni dei file"*: il .doc in realtà è un'immagine |

!!! esame "Pattern ransomware da riconoscere"
    **Targeting o anti-analisi** (seriale del volume, cartella attesa) → **derivazione della chiave** (CryptAcquireContext → CreateHash → HashData → DeriveKey) → **enumerazione dei file** (FindFirst/NextFile) → **lettura, cifratura e scrittura in loop** → **nota di riscatto** o cambio di sfondo. IoC: nome della cartella, seriale, algoritmi (SHA-1 / AES-256), stringa usata per la chiave.

---

## Formule, sintassi e schemi chiave

| Area | API / pattern chiave |
|---|---|
| Kernel diretto | `syscall`, `sysenter`, `int 2Eh` |
| Native API | `Nt*`/`Zw*` in ntdll: `NtQuerySystemInformation`, `NtQueryInformationProcess`… |
| File | `CreateFile`/`ReadFile`/`WriteFile`; `CreateFileMapping`+`MapViewOfFile` (manual mapping) |
| Path speciali | `\\server\share` (UNC), `\\?\` (lunghi), `\\.\PhysicalDrive0` (disco raw), `file:stream` (ADS) |
| Registro | `RegOpenKeyEx` → `RegSetValueEx` → `RegCloseKey`; `…\CurrentVersion\Run(Once)` |
| Rete | Server `socket/bind/listen/accept`, client `socket/connect`, `WSAStartup`; WinINet `InternetOpen/OpenUrl/ReadFile`; `URLDownloadToFile` |
| Processi e thread | `CreateProcess` (STARTUPINFO → socket = shell), `CreateThread`, `CreateRemoteThread`, `Get/SetThreadContext` |
| Eccezioni | `mov eax, fs:[0]` (catena SEH), VEH |
| Mutex | `CreateMutex`/`OpenMutex` + `exit` = istanza singola, il nome è un IoC |
| Servizi | `OpenSCManager` → `CreateService` → `StartService`; `Type` 0x10 / 0x20; `ServiceDll` |
| COM | `CoInitializeEx`, `CoCreateInstance(CLSID, IID)`, `InprocServer32`/`LocalServer32`, COM hijacking |
| DllMain | `fdwReason` 0 detach, 1 attach, 2 thread attach, 3 thread detach |
| Costrutti | globali = indirizzo fisso; locali = `[ebp-n]`; switch = catena cmp/jz oppure `jmp [tab+reg*4]`; array = `base+i*size`; struct = `base+offset` |

---

## Domande di autoverifica

1. Descrivi il **workflow** dell'analisi statica avanzata. Perché si parte dalle **API chiamate** e non dalla prima istruzione dell'entry point?
2. Che differenza c'è tra **Native API** e **Win32 API**? Perché il malware preferisce le prime, e cosa indica la presenza di `syscall`/`sysenter`/`int 2Eh` nel codice?
3. Dato il disassemblato di `RegOpenKeyExW` + `RegSetValueExW` con sottochiave `Software\Microsoft\Windows\CurrentVersion\Run`, spiega quali parametri guarderesti per primi, dove finisce l'handle aperto e quale comportamento e quali IoC ne ricavi.
4. Spiega come il malware può usare **mutex**, **servizi** (compreso `svchost.exe` e `ServiceDll`), **DLL** (`DllMain`) e **COM hijacking**. Per ciascuno indica le API da cercare e un possibile IoC.
5. Come distingui nell'assembly una variabile **globale** da una **locale**? Come appare uno `switch` compilato con **jump table**, e perché il codice sottrae 1 alla variabile prima del salto indiretto? Come si accede all'elemento *i* di un array di interi?
