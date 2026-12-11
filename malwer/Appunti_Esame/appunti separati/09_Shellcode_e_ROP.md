# Capitolo 9 — Shellcode e Return-Oriented Programming

<p class="footer-src">Fonti: slide <em>10-Shellcode+ROP</em> · Lezione del 01/12 (Shellcode + ROP) · Prof. D. C. D'Elia</p>

## Panoramica dell'argomento

Lo **shellcode** è un blocco di codice eseguibile **autocontenuto e indipendente dalla posizione**: non sa dove verrà caricato e deve trovarsi da solo le API che gli servono. Si trova negli **exploit** (input malevoli che sfruttano un bug), nei **documenti infetti** e come **payload delle injection**. Le difese moderne (DEP/NX, canary, ASLR) hanno reso più difficile eseguirlo, e gli attaccanti hanno risposto con i **code reuse attack**, soprattutto il **ROP**, che ricombina frammenti di codice già presenti nel programma. Qui impari come funziona un buffer overflow sullo stack, le tecniche tipiche dello shellcode (call-pop, `fnstenv`, risoluzione delle API via PEB ed export table con hash), i tipi di shellcode, il ROP e le difese di control-flow integrity.

---

## 1. Che cos'è lo shellcode

- È un **blocco di codice eseguibile autocontenuto**. Storicamente il nome indica la capacità di **"ottenere una shell"** sulla vittima, per dimostrare che un bug è sfruttabile. Nel malware lo shellcode può fare **qualsiasi cosa**.
- **"Autocontenuto"** significa:
    - **nessuna ipotesi su dove verrà messo** in memoria, quindi **niente relocation**;
    - le dipendenze esterne, come le **API**, vanno **risolte a mano**;
    - deve usare **indirizzamento indipendente dalla posizione** (*position-independent code*, PIC) per controllo e dati, basato su **offset relativi**.
- Di solito è **piccolo** (centinaia di byte) e ha uno scopo preciso, ad esempio scaricare ed eseguire un payload più grande.

### Dove si trova

| Scenario | Descrizione |
|---|---|
| **Exploit di bug** | Si dà in pasto a un programma vulnerabile un **input avvelenato** che contiene lo shellcode. È simile all'injection, ma con **un solo processo** coinvolto |
| **Documenti infetti** | PDF, Office… Prima di DEP/NX i programmi vulnerabili venivano dirottati direttamente sullo shellcode, oggi serve un passaggio intermedio (ROP, §6) |
| **Process injection** | Payload **molto popolare**: basta scrivere una "stringa" di qualche centinaio di byte invece di più sezioni |

---

## 2. Stack buffer overflow (in breve)

Reso popolare da *"Smashing the Stack for Fun and Profit"* di **Aleph One** (Phrack 49, 1996).

- L'attaccante fa riempire a un programma un **buffer sullo stack** con input non fidato, costruito per contenere codice eseguibile (lo shellcode).
- Riguarda soprattutto **C/C++** (accesso diretto alla memoria tramite puntatori). I linguaggi gestiti (Java, C#, Python) sono protetti dal runtime, **ma** il runtime stesso e il codice nativo usato (FFI) possono avere difetti 😬.

### Stack smashing: esempio

```c
void getURL() {
    char buf[10];
    read(keyboard, buf, 64);   // legge fino a 64 byte in un buffer da 10!
    get_webpage(buf);
}
void IE() { getURL(); }
```

```
indirizzi alti  ┌──────────────────┐
                │ return address   │ ← sovrascritto: punta DENTRO buf (allo shellcode)
                │ old EBP          │ ← sovrascritto
                │ buf[10]          │ ← riempito con NOP sled + shellcode + …
indirizzi bassi └──────────────────┘
```

1. L'input sovrascrive tutto lo spazio del buffer e **oltre**, fino all'**indirizzo di ritorno**.
2. Lo modifica perché punti **all'input stesso**, dove inizia lo shellcode (o lì vicino).
3. All'epilogo (`mov esp, ebp; pop ebp; ret`), `ret` carica in EIP l'indirizzo dell'attaccante e **lo shellcode viene eseguito**.

### Il vettore di attacco tipico

```
[ NOP sled ][ shellcode ][ indirizzo dello shellcode (ripetuto) ]
```

- **Indirizzo dello shellcode**: va a sovrascrivere il return address.
- **Shellcode**: la sequenza di istruzioni (ad esempio `execve("/bin/sh")` su Linux, con `int 0x80`, oppure `setreuid` per riprendersi i privilegi di root).
- **NOP sled** (opzionale): una sequenza di istruzioni che non fanno nulla (`0x90` = `nop`). Se il salto atterra **in un punto qualsiasi** dello sled, scivola fino allo shellcode: utile quando il target del salto non è controllabile con precisione.

### Le difese (usate in combinazione)

| Difesa | Come funziona | Limite |
|---|---|---|
| **DEP / NX** | Memoria scrivibile **non** eseguibile (W⊕X): lo shellcode sullo stack non può girare | Aggirabile con il **ROP** |
| **Stack canary** (*stack cookie*, `/GS` in MSVC) | Il compilatore mette nel prologo un valore (grande quanto un puntatore) **tra le variabili locali e i dati di controllo** (EBP salvato, return address) e lo **verifica nell'epilogo**: un overflow lineare deve passarci sopra e lo altera | Se l'attaccante **conosce** il valore (leak), lo riscrive identico |
| **ASLR** | Randomizza le posizioni di stack, heap e moduli | Aggirabile con un **leak di puntatori** |

**Tipi di canary:**

- **Terminator**: contiene ad esempio `0x00` (NULL). L'attaccante che usa `strcpy` o simili non può scriverlo senza troncare la stringa;
- **Random**: valore casuale, contro gli attacchi che contano di conoscerlo;
- **Random XOR**: valore casuale ulteriormente mescolato (XOR) con dati di controllo.

---

## 3. Shellcode come codice indipendente dalla posizione

- Nessuna ipotesi su dove si troverà.
- **Istruzioni** e **dati** referenziati tramite **offset relativi**:
    - per le istruzioni, i compilatori codificano già molti `jmp` e `call` come relativi;
    - per i **dati** bisogna ottenere un indirizzo-base a runtime (un "base pointer") e sommarci gli offset.
- **Evita i trasferimenti di controllo con destinazione assoluta.**

### Leggere gli offset relativi

$$
\text{offset} = \text{destinazione} - (\text{indirizzo dell'istruzione} + \text{lunghezza dell'istruzione})
$$

- `call` a `0x40103A` verso `0x401000`: bisogna tornare indietro di `0x3A`, cioè `0xFFFFFFC6` in complemento a 2. Meno i **5 byte** della `call` dà **`0xFFFFFFC1`**: `E8 C1 FF FF FF`.
- `jnz` (short, **2 byte**: opcode + offset) a `0x401034` verso `0x401044`: avanti di `0x10`, meno 2, dà **`0x0E`**: `75 0E`.

Per i dati: `mov eax, [0x403000]` usa un **indirizzo fisso**, quindi non va bene per lo shellcode. `mov eax, [ebp+0x12]` usa uno **spiazzamento da un registro**: se carico in EBP la posizione a runtime di un byte dello shellcode, posso indirizzare tutto il resto, di cui conosco il layout.

### 3.1 Scoprire la propria posizione a runtime

**Metodo call-pop** (già visto con i packer: `call $+5; pop eax`):

```nasm
    jmp  short get_data
start:
    pop  esi              ; ESI = indirizzo dei dati che seguono la call
    ...                   ; usa [esi+offset]
get_data:
    call start            ; push dell'indirizzo successivo (= i dati) e salto indietro
    db   "/bin/sh", 0     ; dati subito dopo la call
```

La `call` mette sullo stack l'**indirizzo del primo byte dopo la call**, e un `pop` lo legge in un registro. È comodo perché nello shellcode istruzioni e dati sono vicini, anche intercalati. La `call` all'indietro evita byte nulli nell'offset.

**Metodo `fstenv` / `fnstenv`:**

- Le istruzioni floating point hanno un ambiente di esecuzione separato, con registri dedicati. Con `fstenv`/`fnstenv` si **materializza sullo stack** una struttura con lo stato della FPU, che contiene il campo **`fpu_instruction_pointer`**: l'indirizzo dell'**ultima istruzione FPU eseguita**.
- Pattern: alloca spazio sullo stack → esegui un'istruzione FPU non di controllo (ad esempio **`fldz`**) → `fnstenv [esp-0Ch]` → **`pop`** di quel campo. Ora hai l'indirizzo di `fldz`.
- Esempio dal libro (Listing 19-3): uno shellcode "Hello World!" (stringa di 13 = `0x0D` byte accanto a `fldz`) con indirizzi **hard-coded** di `MessageBoxA` ed `ExitProcess` di una specifica installazione di Windows XP SP3. Indirizzi hard-coded = **fragile**.

### 3.2 Encoding dello shellcode

- Schemi di **codifica** quando certi byte **non possono essere usati**: `0x00` se l'input passa da funzioni sulle stringhe, oppure il programma accetta solo **caratteri stampabili**. Si usa un piccolo decoder (spesso XOR) seguito dal payload codificato.
- **NOP sled**: oltre a `0x90` (che in realtà è `xchg eax, eax`), funzionano anche le istruzioni di 1 byte che incrementano o decrementano registri (`inc`/`dec`), utili per evadere le firme sui `0x90`.

---

## 4. Risolvere gli indirizzi delle API

Gli indirizzi hard-coded sono **fragili** e **inutili con ASLR**. Come i packer (strategia 4, capitolo 7), lo shellcode deve **trovarsi da solo** `LoadLibrary` e talvolta `GetProcAddress`, entrambe esportate da **kernel32.dll**, che è caricata da quasi tutti i processi.

**Procedura:**

1. **Trova il PEB**: `FS` punta al **TIB/TEB**, che contiene un puntatore al PEB → **`mov eax, fs:[0x30]`**.
2. Dal PEB (`PEB->Ldr`, a `+0x0C`) si arriva a una **lista doppiamente concatenata** dei moduli caricati (`InLoadOrder`, `InMemoryOrder`, `InInitializationOrder`).
    - Fino a **Windows Vista** kernel32.dll era sempre **in seconda posizione**, dopo ntdll.dll (nell'ordine di inizializzazione);
    - da **Windows 7** l'ordine è cambiato (c'è anche kernelbase.dll): lo shellcode deve **identificare i moduli per nome**, non per posizione.
3. Nota la **base di kernel32.dll**, analizzane il PE header e trova la **export table** (il suo RVA è in un campo dell'header, nella Data Directory):
    - `AddressOfNames` → si cerca il nome;
    - `AddressOfNameOrdinals` → l'indice trovato dà l'ordinale;
    - `AddressOfFunctions[ordinale]` → **RVA della funzione**, da sommare alla base.
4. Trovata `LoadLibrary`, per le altre API si usa lo stesso metodo oppure si trova `GetProcAddress` e la si usa.

!!! esame "API hashing: il segno distintivo dello shellcode"
    Mettere i nomi completi delle API sarebbe lungo e vistoso. Lo shellcode contiene invece **valori di hash** (ad esempio con **ROR 13** e somma dei caratteri): per ogni nome nella export table calcola l'hash e lo **confronta** con quelli che cerca. Se vedi un loop che scorre gli export con `ror reg, 0Dh` / `add` e confronti con costanti a 32 bit "strane", è **risoluzione per hash**. È una forma di **offuscamento leggero**: il trucco è conoscerlo (e cercare le costanti online o in database di hash di API).

---

## 5. Tipi di shellcode

| Tipo | Descrizione |
|---|---|
| **Local** | Un attaccante con accesso limitato colpisce una vulnerabilità in un **processo privilegiato** (privilege escalation) |
| **Remote** | Colpisce un processo vulnerabile su una macchina in rete e stabilisce una comunicazione remota |
| ↳ **Reverse shell** | È il processo **attaccato** a **connettersi all'attaccante** (passa meglio i firewall in uscita) |
| ↳ **Bind shell** | Lo shellcode **si mette in ascolto** su una porta e aspetta la connessione dell'attaccante |
| ↳ **Download & execute** | **Scarica ed esegue** malware: crea un processo oppure fa una DLL injection per essere più stealth |
| **Staged** | Lo spazio per l'injection è **limitato**: lo **stage 1** scarica e inietta uno shellcode più grande (**stage 2**) |
| **Egg-hunt** | Si può iniettare uno shellcode grande ma **non si sa dove finirà**: un piccolo *egg hunter* in posizione prevedibile **cerca in memoria** il marcatore ("egg") dello shellcode grande e gli salta |
| ↳ **Omelette** | Si possono iniettare solo **piccoli blocchi**: lo shellcode li **riunisce** in uno grande e lo esegue |

### Database e generatori

- Scrivere shellcode richiede molta esperienza. Esistono **database online** di shellcode preassemblati (bind/reverse shell, download & execute), ma **molti esempi sono vecchi** e non funzionano sui sistemi moderni.
- **Metasploit** (msfvenom) **genera shellcode automaticamente**, tenendo conto di dimensione del payload, versione dell'OS e **byte vietati** nell'encoding.
- Per l'analisi esistono **emulatori di shellcode** (ad esempio *speakeasy* di FireEye, *scdbg*) e strumenti come **pe_to_shellcode**.

---

## 6. Code reuse attack e ROP

### 6.1 Perché sono nati

- **DEP/NX** limita lo shellcode: impedisce lo sfruttamento classico del buffer overflow che esegue codice iniettato.
    - La **PE injection con shellcode non è toccata** da DEP: l'injector **controlla l'allocazione** e può chiedere memoria RWX.
- Gli attaccanti hanno iniziato a scrivere payload **riusando frammenti di codice dell'applicazione vittima**: l'era dei **code reuse attack**.
    - **return-into-libc**: il primo tentativo, cioè sovrascrivere il return address con l'indirizzo di una funzione di libreria esistente (ad esempio `system`);
    - **ROP** (*Return-Oriented Programming*): la forma più popolare;
    - varianti: *jump-oriented programming*, *sigreturn-oriented programming*; un'altra famiglia: *counterfeit object-oriented programming* (COOP);
    - ultimo trend: **attacchi data-oriented**.

### 6.2 Come funziona il ROP

- Prende il nome dal meccanismo che "incolla" le sequenze di codice: l'istruzione **`ret`**.
- Usa **gadget**: brevi sequenze di istruzioni già presenti in memoria che **terminano con `ret`** (ad esempio `pop eax; ret`, `mov [edx], eax; ret`).
- Ogni `ret` **legge dallo stack l'indirizzo del gadget successivo** e aggiorna EIP. I gadget combinati formano una **ROP chain**: sullo stack si alternano **indirizzi di gadget** e **operandi dati**.
- **Aggira DEP**: tutte le istruzioni eseguite sono **legittime**, perché stanno in regioni **eseguibili e di sola lettura** del programma.
- È **difficile da analizzare** con gli strumenti di reversing classici: **lo stack pointer fa da vero instruction pointer**.

!!! esempio "ROP chain per `execve("/bin/sh", NULL, NULL)` (Linux, 64 bit)"
    | Obiettivo | Gadget usati |
    |---|---|
    | `rdi` ← puntatore a un buffer globale | `pop rdi; ret` + indirizzo del buffer |
    | Scrivi `"/bin/sh"` nel buffer (immediato `0x68732f6e69622f`) | Non c'è `pop rbx` → `pop rax; ret` + valore, poi `mov [rdi], rax; ret` |
    | `rax` ← `0x3b` (numero della syscall `execve`) | `pop rax; ret` + `0x3b` |
    | `rsi` ← 0, `rdx` ← 0 | gadget equivalenti disponibili (ad esempio `xor`) |
    | Chiamata | `syscall` |

    I gadget sono quelli che si **trovano** scansionando la memoria della vittima: statisticamente non ci sono tutti quelli che vorresti, quindi si arriva al risultato **per vie traverse**.

### 6.3 Usare il ROP in pratica

- **ASLR** ostacola il code reuse (servono gli indirizzi dei gadget), ma altri difetti (**leak di puntatori**) permettono di aggirarlo.
- Per anni il ROP ha permesso di **aggirare DEP e far rivivere lo shellcode**. L'input malevolo contiene **sia una ROP chain sia uno shellcode**:
    1. il buffer overflow sovrascrive il return address con l'**inizio della ROP chain**;
    2. la chain **aggiunge i permessi di esecuzione** alla pagina dello shellcode (`VirtualProtect`) **oppure alloca un buffer RWX** nell'heap (`VirtualAlloc`) e ci copia lo shellcode;
    3. infine **trasferisce il controllo allo shellcode**.
- Il ROP è diventato anche una **tecnica di codifica a sé stante**, **Turing-completa**:
    - l'exploit per **CVE-2013-0641** incorporava in un **PDF** una catena complessa per uscire dalla sandbox di Adobe Reader e fare una DLL injection di una libreria scritta su disco (analizzato dal docente);
    - un prototipo di **rootkit Linux interamente in ROP** aggirava i meccanismi di integrità del kernel (NDSS 2014);
    - **Rope** (Black Hat USA 2021): malware distribuito e multi-processo guidato dal ROP (lavoro del gruppo del docente);
    - **Raindrop** (DSN'21) e **ROPfuscator** (WOOT'23): codificano interi programmi come catene ROP per **offuscarli**.

---

## 7. Difese moderne sul control flow

Con tantissime vulnerabilità (anche scoperte dall'AI), la linea di difesa più importante sono le **mitigazioni**.

| Difesa | Protegge | Esempi |
|---|---|---|
| **Control-Flow Integrity (CFI)** | Flusso **in avanti**: limita i **trasferimenti indiretti** (call/jmp tramite registro) a un insieme di **destinazioni legittime**. Policy da *coarse-grained* (target validi) a controlli **basati sui tipi** | **Windows CFG** (Control Flow Guard), **LLVM CFI** (type-based, usato in Chrome) |
| **Shadow stack** | Flusso **all'indietro**: copia **protetta** degli indirizzi di ritorno. A ogni `ret` si confronta l'indirizzo con la copia | Blocca le ROP chain classiche che sovrascrivono i return address |
| **Supporto hardware** | Applicazione in hardware | **Intel CET**: *Shadow Stack* (SHSTK) + *Indirect Branch Tracking* (IBT). **ARM**: *Pointer Authentication* (PAC) + *Branch Target Identification* (BTI) |

---

## Formule, sintassi e schemi chiave

```nasm
; GetPC (scoprire la propria posizione)
call $+5            ; oppure jmp/call all'indietro
pop  eax            ; EAX = indirizzo corrente

fldz                ; istruzione FPU qualsiasi
fnstenv [esp-0Ch]   ; salva l'ambiente FPU sullo stack
pop  eax            ; EAX = fpu_instruction_pointer (indirizzo di fldz)

; Trovare kernel32
mov  eax, fs:[30h]  ; PEB
mov  eax, [eax+0Ch] ; PEB->Ldr → liste dei moduli (InMemoryOrder…) → per NOME
; → base → PE header → Export Directory → AddressOfNames/NameOrdinals/Functions
; → confronto tra hash (ad esempio ROR 13) e costanti
```

| Concetto | Da ricordare |
|---|---|
| Offset relativo | dest − (indirizzo istruzione + lunghezza): `call` = 5 byte, `jcc` short = 2 byte |
| Vettore di overflow | NOP sled (0x90) + shellcode + indirizzo che sovrascrive il return address |
| Difese | DEP/NX (W⊕X) · canary (terminator / random / random-XOR) · ASLR |
| Tipi | local · remote (reverse / bind / download&exec) · staged · egg-hunt · omelette |
| Code reuse | ret2libc → **ROP** (gadget + `ret`, ESP = "EIP") → JOP/SROP/COOP → data-oriented |
| Usare il ROP | overflow → ROP chain → `VirtualProtect`/`VirtualAlloc` RWX → shellcode |
| Difese CF | CFI (forward: CFG, LLVM CFI) · shadow stack (backward) · Intel CET (SHSTK + IBT) · ARM PAC/BTI |

---

## Domande di autoverifica

1. Cosa significa che uno shellcode è **autocontenuto** e **indipendente dalla posizione**? Come calcoli l'offset relativo codificato in una `call` o in un `jcc` short?
2. Descrivi uno **stack buffer overflow** classico e la struttura del **vettore di attacco** (NOP sled, shellcode, indirizzo). Come funzionano DEP, gli **stack canary** (e i loro tipi) e ASLR, e quali sono i rispettivi limiti?
3. Spiega i metodi **call-pop** e **`fnstenv`** per ottenere a runtime la posizione dello shellcode. Perché lo shellcode ne ha bisogno?
4. Come trova uno shellcode l'indirizzo di `LoadLibrary` senza import e senza indirizzi hard-coded (PEB, lista dei moduli, export table)? Perché da Windows 7 bisogna cercare i moduli per nome, e come riconosci l'**API hashing** nel disassemblato?
5. Cos'è il **Return-Oriented Programming**? Come aggira DEP, perché è difficile da analizzare, e come si combina con lo shellcode in un exploit? Quali difese moderne (CFI, shadow stack, Intel CET, ARM PAC/BTI) lo contrastano?
