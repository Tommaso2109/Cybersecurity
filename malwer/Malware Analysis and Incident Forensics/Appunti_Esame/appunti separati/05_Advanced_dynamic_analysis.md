# Capitolo 5 — Advanced Dynamic Analysis (Debugging)

<p class="footer-src">Fonti: slide <em>06-Advanced_dynamic_analysis</em> · Lezione del 03/11 (Advanced dynamic analysis, con le slide anti-debug del capitolo Evasion) · Lab del 06/11 (debugging in IDA: construct, la bomba, DudeLocker) · Prof. D. C. D'Elia</p>

## Panoramica dell'argomento

L'**analisi dinamica avanzata** consiste nell'eseguire il malware **dentro un debugger**: osservi ogni istruzione, registro e locazione di memoria, e puoi **alterare l'esecuzione** (forzare un salto, cambiare un valore, patchare il codice). È lo strumento che sblocca i casi in cui le altre tecniche falliscono: **evasione**, comportamenti **attivati da trigger**, codice **offuscato, packed o auto-modificante**. In questo capitolo vedi come funzionano stepping e **breakpoint** (software, hardware, memoria, condizionali), come gestire **eccezioni** e **ASLR**, come si usa il debugger di **IDA**, e quali trucchi usa il malware per **accorgersi del debugger**.

---

## 1. Perché serve il debugger

| Tecnica | Cosa vede | Perché può non bastare |
|---|---|---|
| Basic dynamic | Il comportamento **esterno** (interazioni con l'OS) | **Evasione**: gli strumenti e la VM lasciano artefatti rilevabili |
| Advanced static | Gli **interni** del codice | **Offuscamento**, **packing**, **anti-disassembly**, **self-modifying code** |
| Entrambe | — | **Trigger-based behavior**: funzionalità "dormienti" che si attivano solo con un input o evento, ad esempio un pacchetto con un comando dal C2 ("scarica questa DLL e falla caricare a un altro processo", "esfiltra la clipboard") |

!!! semplice "In parole semplici"
    Il comportamento attivato da trigger è, secondo il docente, uno dei problemi **più difficili** in assoluto. In un'esecuzione normale non lo vedi, e anche se il C2 risponde vedi solo i comandi che ti invia, non tutti quelli supportati. Il debugger ti mette "**seduto sopra la CPU**": vedi e controlli tutto.

### Cosa offre un debugger

- osservazione **a livello di istruzione** (anche istruzioni specifiche come `rdtsc` o `cpuid`, viste nel capitolo *Evasion*);
- contenuto di **registri e memoria** prima e dopo ogni istruzione;
- **chiamate a funzione**: sia API sia **subroutine interne**, a differenza delle sandbox;
- **thread ed eccezioni**;
- possibilità di **alterare** l'esecuzione: forzare un ramo, ad esempio per bypassare un controllo anti-VM.

---

## 2. Debugging in user space

**Due modalità:**

1. **Caricare ed eseguire** il programma dal debugger: controlli tutto fin dall'avvio. È il caso più comune.
2. **Collegarsi (*attach*)** a un processo già in esecuzione. Nel malware analysis si usa soprattutto per agganciare il **processo vittima** di un'injection e intercettare il momento in cui il malware vi carica codice. Raramente ci si attacca al malware stesso.

**Funzionalità desiderate**: ispezionare e modificare memoria e registri (**anche EIP**); catturare trasferimenti di controllo e istruzioni specifiche; **controllare i thread** (pausa e ripresa, per ignorare quelli non interessanti); **modificare il codice**.

Il debugging del **kernel** è un altro campo, con strumenti diversi (WinDbg, debugging tramite hypervisor): i principi sono simili ma nel corso non si vede.

### 2.1 Seguire le istruzioni (stepping)

Un debugger segue **un thread alla volta**.

| Comando | Effetto | Attenzione |
|---|---|---|
| **Single-step / Step into** | Esegue **una istruzione**. Su una `call` **entra** nella funzione | Costoso: usalo **solo su porzioni di codice limitate** |
| **Step over** | Su una `call` esegue l'intera funzione e riprende il controllo **al ritorno**. Il debugger mette un breakpoint sull'indirizzo di ritorno | Se la funzione **non ritorna mai** (exit, cambio di thread, anti-analisi) **perdi il controllo** |
| **Step out / Run until return** | Riprende l'esecuzione e si ferma **quando la funzione corrente termina** | È **euristico**: funziona bene se sei all'inizio della funzione. Se sei troppo in profondità può fallire |
| **Run / Continue** | Esegue fino al prossimo breakpoint o eccezione | — |

Prima e dopo una `call`, Step into e Step over si comportano allo stesso modo: la differenza c'è solo sulla `call`.

!!! esame "Consigli operativi del docente"
    - Sulle funzioni di **libreria** (`CreateFile`, `printf`…) fai sempre **step over**: non serve debuggare Windows.
    - **Prima di entrare in una `call` sconosciuta, metti un breakpoint sull'istruzione successiva.** Se dentro scopri che non ti interessa, premi *Continue* e ti fermi lì, senza affidarti al "run until return".
    - Se entri per sbaglio in una funzione di libreria lunga, prova **Run until return**.
    - Se il programma sembra "sparito" (non vedi più l'istruzione evidenziata), il thread è probabilmente **bloccato in attesa** (ad esempio di input da console) o è stato deschedulato. Fornisci l'input nella finestra del processo. Puoi aggiungere breakpoint **anche mentre il processo è in attesa**.

---

## 3. Breakpoint

### 3.1 Tipi

| Tipo | Quando si ferma |
|---|---|
| **Instruction breakpoint** | Quando **EIP raggiunge** l'indirizzo |
| **Memory breakpoint** | Quando la CPU **accede** a certi indirizzi: in **lettura/scrittura**, **solo scrittura**, oppure **esecuzione** (come un instruction breakpoint) |
| **Conditional breakpoint** | Solo se è vera una **condizione aggiuntiva**, ad esempio "fermati a `0x401130` solo se ECX == 8" |

### 3.2 Software breakpoint (INT 3)

- Il debugger **sostituisce il primo byte** dell'istruzione con **`INT 3`**, opcode **`0xCC`**.
- La CPU genera un **interrupt software** e il debugger cattura l'evento. Poi rimette il byte originale per eseguire l'istruzione e reinserisce `0xCC`.
- `INT 3` è lungo **1 byte** di proposito: è la dimensione minima di un'istruzione x86, quindi si può mettere su qualsiasi istruzione.
- Puoi metterne **quanti ne vuoi**.
- **Contro: sono vistosi.** Modificano il codice, e il malware li può cercare:
    - calcolando un **checksum della sezione `.text`**;
    - cercando byte **`0xCC`** nel proprio codice (l'autore sa quali sono legittimi).

### 3.3 Hardware breakpoint

- **Non modificano il codice**: usano i **registri di debug** della CPU (**DR0–DR3** per gli indirizzi, DR7 per il controllo). La CPU si ferma da sola.
- **Solo 4** su x86.
- **Più difficili da rilevare**, e sono la scelta giusta contro il malware "corazzato". Restano comunque rilevabili:
    - i registri DR non si leggono da user mode, **ma** Windows li copia nella struttura **`CONTEXT`**. Il malware fa `GetThreadContext` sul proprio thread e controlla se **DR0–DR3 ≠ 0**;
    - in teoria anche tramite **side channel** microarchitetturali. Il docente ne ha parlato in un talk a Black Hat, ma il malware comune non lo fa.
- Rallentano l'esecuzione in modo **trascurabile**: in pratica non misurabile.
- I plugin professionali (ad esempio ScyllaHide) **nascondono** questi artefatti.

### 3.4 Conditional breakpoint

- Il debugger valuta una condizione fornita dall'utente e sospende solo se è vera.
- Molto utili nei **loop** ("fermati solo dopo N iterazioni") e sulle **chiamate di funzione** (condizioni sugli argomenti, ad esempio `CreateFile` solo su un certo percorso).
- **Attenzione:** **rallentano** l'esecuzione anche quando non sospendono. Il breakpoint scatta comunque ogni volta, il debugger valuta la condizione e riprende. Il rallentamento può anche **tradire** la presenza del debugger.

### 3.5 Memory breakpoint

- **Hardware**: fino a **4 byte** (una dword) per breakpoint registrato. Veloci, ma solo 4.
- **Software**: il debugger **cambia i permessi della pagina** (granularità di **4 KB**) per provocare un fault a ogni accesso.
    - **Non affidabili al 100%**;
    - **lenti**: scatta un fault per qualsiasi accesso a tutta la pagina, non solo all'indirizzo che ti interessa.
- **Utilissimi con il malware packed**: un breakpoint in esecuzione sulla regione in cui lo stub scrive il codice decompresso ti porta all'**OEP** (capitolo *Code packing*).

!!! semplice "Quale breakpoint uso?"
    - Codice normale e niente anti-debug: **software**, quanti ne vuoi.
    - Malware che fa checksum o cerca `0xCC`: **hardware** (ne hai 4, usali bene).
    - Vuoi sapere **chi scrive o legge** una variabile (ad esempio il contatore della secret stage della bomba): **memory breakpoint**, preferibilmente hardware.
    - Ti interessa solo **l'ultima iterazione** di un loop da 1000 giri: **condizionale**, oppure un breakpoint **dopo** il loop.

---

## 4. Eccezioni

- Le eccezioni sono un meccanismo di **flusso di controllo alternativo** (ad esempio per recuperare da un errore). **Per la CPU sono interrupt**, come l'istruzione `int`.
- Il debugger le usa per **riprendere il controllo**:
    - con i breakpoint (instruction o memory);
    - con il **single-stepping**: impostando il **Trap Flag (TF)** in EFLAGS, la CPU genera un'eccezione dopo **ogni istruzione**.
- Per gestire un'eccezione serve un **handler registrato** (SEH/VEH, vedi capitolo 4). I programmi benigni le usano per gli errori (ad esempio la divisione per zero), il malware **per ostacolare l'analisi**: se il debugger cattura un'eccezione destinata al malware, ne **rivela la presenza**.

### 4.1 First-chance e second-chance

1. **First-chance**: l'eccezione viene presentata **prima al debugger**, per dare all'analista la possibilità di ispezionare lo stato. Se non è legata al debugging (ad esempio floating point o divisione per zero), **passala al programma**: se il programma ha un handler, tutto procede normalmente.
2. **Second-chance**: se il programma **non riesce a gestirla** (nessun handler), il debugger la riceve **di nuovo**. A quel punto devi intervenire (correggere il contesto), altrimenti il programma termina.

Alcune API si **comportano diversamente sotto debugger** e sollevano eccezioni per avvisare l'utente (vedi `CloseHandle`, §7).

!!! esame "Regola pratica"
    In generale, alla prima occasione **passa l'eccezione al programma** (*pass to application*). Se non ha un handler, la rivedrai come second-chance.

    **Eccezione alla regola**: con trucchi come `CloseHandle(handle_invalido)` (§7) l'eccezione esiste **solo perché c'è il debugger**. Se la passi al programma, il suo blocco `except` si esegue e il malware conclude "sono debuggato". In quel caso va **gestita (soppressa) nel debugger**.

---

## 5. Debugging e ASLR

- Per i programmi compilati con **`/DYNAMICBASE`**, Windows randomizza l'**indirizzo di base** del modulo. Gli indirizzi del disassemblato statico (ad esempio `0x401023`) **potrebbero non coincidere** con quelli del debugger.
- Quello che **non cambia** è l'**offset** dalla base. Con base `0x400000`, `0x401023` è all'offset `0x1023`. Se il modulo viene caricato a `0x440000`, l'istruzione si trova a `0x441023`.

$$
\text{indirizzo}_{debugger} = \text{base}_{effettiva} + (\text{indirizzo}_{statico} - \text{ImageBase})
$$

**Soluzioni:**

- se avvii il programma da IDA, il **riallineamento è automatico**;
- se ti colleghi a un processo: **Edit → Segments → Rebase Program** (oppure caricamento manuale del PE);
- in alternativa disattiva l'ASLR del modulo nel PE header con **CFF Explorer**: *OptionalHeader → DllCharacteristics → "DLL can move"* = 0. Il nome è storico, perché l'ASLR nacque per le DLL. Alcune impostazioni di Windows 10+ possono **ignorare** il flag.

---

## 6. Strumenti

### 6.1 Debugger diffusi

| Debugger | Note |
|---|---|
| **IDA Pro / IDA Freeware** | Debugger integrato con il disassemblatore. **Scelta del corso**: un solo strumento per statica e dinamica. La versione free non ha integrazione con strumenti terzi come Scylla, né alcune funzioni di scripting avanzato (IDAPython) |
| **x64dbg** / OllyDbg | Molto usati per malware e **unpacking**, integrati con **Scylla** (ricostruzione della IAT). Preferiti dal docente per i packer |
| **WinDbg** | Kernel debugging, interfaccia testuale |
| Immunity Debugger | Pensato anche per exploit e forensics |
| radare2 | Con plugin |

### 6.2 Interfaccia di debug di IDA

Lo sfondo diventa **azzurro** in modalità debug. Ci sono quattro quadranti:

1. **Disassembler** (in alto a sinistra): l'istruzione corrente è evidenziata e i breakpoint sono in **rosso**. Un breakpoint disabilitato diventa verde;
2. **Registri** (in alto a destra): con i **flag bit per bit** (ZF, SF, OF, CF, TF…). **I registri modificati dall'ultima istruzione diventano blu**;
3. **Stack** (in basso a destra): ESP e gli slot vicini;
4. **Memory dump** (in basso a sinistra): hex dump di qualsiasi area.

**Memory Map**: nome, inizio, fine e **permessi** di ogni regione, più gli indirizzi di caricamento delle DLL.

- Una regione **scrivibile + eseguibile (RWX)** fa pensare a **packing o self-modifying code**: con DEP, il codice normale è "write XOR execute".
- Una regione i cui **permessi cambiano** (da RW a RX) suggerisce la stessa cosa, oppure il caricamento custom di un modulo.
- Un clic su una base aggiorna la vista codice o dati. Se trovi **`MZ`** in un buffer, lì c'è un **PE in memoria**.

**Altri pannelli**: Graph (Space alterna vista flat e grafo; il ramo che verrà preso **lampeggia**), Breakpoints (con *hit count*, condizione, hardware sì/no, enable/disable), **Call stack** (catena delle chiamate attive ricostruita dagli indirizzi di ritorno), **SEH**, Symbols, **Threads** (sospendi e riprendi singoli thread), Modules.

Se chiudi un pannello per sbaglio: **Windows → Reset desktop**.

### 6.3 Comandi e scorciatoie di IDA

| Tasto | Azione |
|---|---|
| **F2** | In statica: mette o toglie un breakpoint. In debug: modifica il valore selezionato (F2 di nuovo per applicare) |
| **F7 / F8** | Step into / Step over |
| Ctrl+F7 | Run until return |
| **F9** | Run / Continue |
| **G** | Vai a un indirizzo (nella vista che ha il focus!) |
| **Space** | Alterna testo e grafo |
| **X** / **N** | Cross-reference / Rinomina |
| Esc / Ctrl+Enter | Indietro / Avanti |
| Tasto destro sul dump → **Synchronize with EAX** (o ESP…) | La vista segue il registro. Ricordati di toglierlo dopo |

Nella versione free i pulsanti di debug vanno riattivati a ogni sessione: tasto destro sulla toolbar → *Debugger commands*.

---

## 7. Alterare l'esecuzione

| Cosa | Come in IDA | Avvertenze |
|---|---|---|
| **Registri** | Doppio clic sul valore e modifica. Anche **EIP**: tasto destro → **Set IP** | — |
| **Flusso (forced execution)** | **Set IP** sull'altro ramo di un salto condizionato | **Non è "sound"**: l'altro ramo può dipendere da dati mai inizializzati. Va bene per controlli isolati (anti-VM, "l'utente si chiama Daniele?"), è rischioso per la logica vera |
| **Memoria** | Tasto destro sul dump o sullo stack → **Edit**, scrivi i byte, poi **Apply changes** (il colore torna normale) | Rispetta il **little endian**: `0x2D0` va scritto `D0 02 00 00`, **non** `00 00 02 D0` né `0D 20…` |
| **Codice** | Modifica le istruzioni (ad esempio inverti `jz` ↔ `jnz`, oppure riempi di `nop`) se c'è **spazio sufficiente** | Le modifiche **non sopravvivono al riavvio**, salvo renderle permanenti con **File → Patches** (applica al file, esporta, ripristina). Attenzione ai **controlli di integrità** e allo **stack pointer** se rimuovi una `call` (o le sue `push`/`add esp`) |

!!! esempio "Lab: la fase 2 della bomba risolta con il debugger"
    1. Input di prova `1 2 3 4 5 6`, così ogni numero è distinguibile in memoria.
    2. Breakpoint all'inizio di `phase_2` e dopo la `call`. Step over su `read_six_numbers`.
    3. Al `cmp` del loop, il passaggio del mouse su `[ebp+edx*4+var_1C]` mostra l'indirizzo e il valore atteso già calcolato. Alla 3ª iterazione EAX = 6 ma in memoria c'è 3.
    4. **Patch della memoria** (6 al posto di 3), poi si prosegue. Si scoprono così i valori 24 (0x18), 120 (0x78), 720 (0x2D0).
    5. Se forzi un salto **senza** correggere la memoria, l'iterazione successiva legge il valore sbagliato (`v[i-1]`) e l'algoritmo "deraglia". Lo si recupera tornando con *Set IP* all'inizio del blocco, che non aveva scritto in memoria, e rieseguendolo. È la lezione sul perché la forced execution è pericolosa.

!!! esempio "Lab: osservazioni utili sul codice reale"
    - `and esp, 0FFFFFFF0h` all'inizio del `main` **allinea lo stack a 16 byte**: azzera i 4 bit bassi e fa scendere ESP, cioè allarga lo stack.
    - Dopo `push ebp` vedi **ESP diminuire di 4** e il vecchio EBP comparire in cima allo stack. Dopo `mov [glob], 1Eh` nel dump compare `1E 00 00 00`, cioè little endian.
    - Nell'elenco dei moduli di un processo a 32 bit su Windows a 64 bit compaiono le DLL di **WoW64** e quelle di `SysWOW64`. **`kernelbase.dll`** viene sempre caricata con kernel32. Le DLL di sistema stanno a indirizzi alti (`0x7…`) randomizzati.
    - **DudeLocker**, prima parte: una serie di `mov dword` copia dati da `.rdata` sullo stack. Nel dump appare **`B.r.i.e.f.c.a.s.e.`**, una **stringa wide** (zeri intercalati, terminatore `00 00`). IDA non l'aveva riconosciuta perché i dati erano definiti come dword: si risolve con **Undefine** (`U`) e poi **A** (o Unicode). Poi `SHGetFolderPathW` restituisce il percorso del **Desktop**. *"Obviously you're not a reverse engineer"*: è il messaggio di scherno se la `CreateFile` sulla cartella attesa fallisce.

---

## 8. Rilevare il debugger (anti-debugging)

Un debugger **altera** la normale esecuzione del processo, e il sistema operativo ne riflette gli effetti **direttamente** (risposte delle API) o **indirettamente** (strutture dati, eccezioni, tempi).

### 8.1 Le strutture TEB e PEB (x86)

```nasm
mov eax, fs:[18h]     ; TEB (Thread Environment Block) — puntatore a sé stesso
mov eax, fs:[30h]     ; PEB (Process Environment Block)   ← il più usato
```

| Campo del PEB (32 bit) | Offset | Sotto debugger |
|---|---|---|
| **`BeingDebugged`** | `+0x02` (1 byte) | **1**. È ciò che legge **`IsDebuggerPresent`** |
| **`NtGlobalFlag`** | `+0x68` | **`0x70`** = `FLG_HEAP_ENABLE_TAIL_CHECK` \| `FREE_CHECK` \| `VALIDATE_PARAMETERS`, impostati quando il processo è **creato** dal debugger |
| `ProcessHeap` → flag | vari | Valori anomali dei flag dell'heap |

**Varianti:**

- API dirette: `IsDebuggerPresent`, `CheckRemoteDebuggerPresent`, **`NtQueryInformationProcess`** con `ProcessDebugPort` (7), `ProcessDebugFlags`, `ProcessDebugObjectHandle`;
- **WoW64**: un processo a 32 bit su Windows a 64 bit ha **due PEB** (32 e 64 bit). I plugin poco accurati correggono solo quello a 32 bit, e un malware scrupoloso controlla anche `NtGlobalFlag` nel **PEB64**, a offset diversi (`PEB64+0xBC`, raggiunto via `TEB64+0x60`). Il docente ha visto molti malware riuscirci;
- gli **offset** possono essere **costruiti a runtime** per non farsi notare nel disassemblato.

!!! esempio "Flare-On 2014"
    ```nasm
    mov eax, large fs:30h        ; PEB
    mov eax, [eax+68h]           ; NtGlobalFlag
    cmp eax, 70h
    jz  sei_debuggato            ; → "feel the sting of the monarch!"
    ```
    I plugin anti-anti-debug riportano `BeingDebugged` e `NtGlobalFlag` a 0.

### 8.2 Trucchi con le eccezioni

| Tecnica | Idea |
|---|---|
| **`CloseHandle` / `NtClose` su un handle invalido** (ad esempio `0x99999`) | Senza debugger non succede nulla, **sotto debugger** viene sollevata un'**eccezione** (`EXCEPTION_INVALID_HANDLE`). Il malware la intercetta con `__try/__except` e, se scatta, sa di essere debuggato. La variante con **`NtClose`** è più difficile da neutralizzare rispetto a un hook su `CloseHandle`. **Va gestita nel debugger, non passata** |
| **`INT 2Dh`**, `INT 3` "spurio", `ICEBP` (`0xF1`) | Sotto debugger il comportamento differisce: l'eccezione viene "mangiata" dal debugger, oppure EIP avanza in modo diverso |
| **SEH / VEH** | Il malware registra un handler, solleva un'eccezione e controlla se l'handler è stato eseguito |
| **Trap Flag** | Il malware imposta TF da sé (`pushfd`/`popfd`) e si aspetta di ricevere l'eccezione di single-step: se la "ruba" il debugger, lo scopre |

### 8.3 Altri indizi

- **Software breakpoint**: checksum di `.text` o ricerca di `0xCC` (ad esempio all'inizio delle API importate).
- **Hardware breakpoint**: `GetThreadContext` e controllo di DR0–DR3.
- **Timing**: `rdtsc`, `GetTickCount`, `QueryPerformanceCounter` attorno a un blocco di codice. Se passa troppo tempo, qualcuno sta facendo single-step.

!!! nota "Riferimenti"
    - Peter Ferrie, *The "Ultimate" Anti-Debugging Reference*: una raccolta classica di "red pill" anti-debug, ancora in gran parte attuale.
    - Check Point Research, *Anti-Debug Tricks* (anti-debug.checkpoint.com): molte implementazioni e PoC.
    - I plugin come **ScyllaHide** neutralizzano automaticamente la maggior parte di questi controlli.

!!! esame "Strategia contro l'anti-debug"
    1. Riconosci il pattern: accessi a `fs:[30h]` + `0x2`/`0x68`, `IsDebuggerPresent`, `NtQueryInformationProcess`, `GetThreadContext`, `rdtsc`, eccezioni sollevate apposta.
    2. Neutralizzalo: **patch** del salto, modifica del valore restituito (EAX = 0 dopo la call), modifica del PEB in memoria, uso di breakpoint **hardware**, scelta di **non passare** l'eccezione, plugin.
    3. Documentalo nel report: *"il campione verifica `NtGlobalFlag` (PEB+0x68) e, se vale 0x70, mostra un messaggio fasullo"*.

---

## Formule, sintassi e schemi chiave

| Concetto | Da ricordare |
|---|---|
| Software breakpoint | `INT 3` = **`0xCC`** sul primo byte. Illimitati, ma visibili (checksum, ricerca di 0xCC) |
| Hardware breakpoint | **DR0–DR3** (4 al massimo), DR7 controllo. Codice intatto. Rilevabili via `GetThreadContext` |
| Memory breakpoint | HW: fino a 4 byte. SW: guard page (4 KB), lenti e poco affidabili. Utili per packer e OEP |
| Conditional breakpoint | Rallentano sempre (il breakpoint scatta e la condizione viene valutata) |
| Single-step | **Trap Flag** (TF) in EFLAGS |
| Eccezioni | first-chance → passala; second-chance → intervieni. Eccezione: `CloseHandle`/`NtClose` invalido |
| ASLR | indirizzo = base effettiva + offset; Rebase Program; flag "DLL can move" |
| TEB / PEB | `fs:[18h]` TEB, `fs:[30h]` PEB; `PEB+2` BeingDebugged; `PEB+0x68` NtGlobalFlag = `0x70` |
| Memory map | RWX o permessi che cambiano → packing / SMC; `MZ` in un buffer → PE in memoria |
| Patch | Edit → Apply changes; File → Patches per renderle permanenti; little endian! |

---

## Domande di autoverifica

1. Quali limiti dell'analisi dinamica di base e di quella statica avanzata supera il debugger? Fai un esempio di comportamento **trigger-based** e spiega perché è difficile da osservare.
2. Spiega la differenza tra **step into**, **step over** e **run until return**. Perché è consigliabile mettere un breakpoint dopo una `call` prima di entrarci, e cosa succede se fai step over su una funzione che non ritorna?
3. Confronta i **breakpoint software, hardware e di memoria**: come sono implementati, quanti se ne possono usare, come può rilevarli il malware? Perché i breakpoint condizionali rallentano l'esecuzione anche quando non si fermano?
4. Cosa sono le eccezioni **first-chance** e **second-chance**? Perché di solito conviene passare l'eccezione al programma, e perché con il trucco `CloseHandle(handle_invalido)` bisogna fare il contrario?
5. Descrivi almeno **tre tecniche anti-debug** basate su PEB (`BeingDebugged`, `NtGlobalFlag`, PEB64 sotto WoW64), API o timing, indicando gli offset o le API coinvolte e come le neutralizzeresti. Come gestisci la differenza di indirizzi tra IDA statico e debugger dovuta all'ASLR?
