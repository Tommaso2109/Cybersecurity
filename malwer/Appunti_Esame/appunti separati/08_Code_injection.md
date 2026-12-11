# Capitolo 8 — Code Injection (Covert Launching)

<p class="footer-src">Fonti: slide <em>09-Code_Injection</em> · Lab09 (Injection: sample01–03) · Lezione del 17/11 (Code injection) · Prof. D. C. D'Elia</p>

## Panoramica dell'argomento

Il packing nasconde il codice all'analisi **statica**. La **code injection** (o *covert launching*) lo nasconde all'analisi **dinamica**: il malware non esegue il payload nel proprio processo, ma lo fa eseguire a un **processo vittima di terze parti**, ad esempio un'utility di Windows, `svchost.exe` o un browser. Debugger, sandbox e API monitor che osservano l'**injector** non vedono il payload girare. È una tecnica **solo malevola**, che abusa di meccanismi nati per estendere le applicazioni. Qui impari le tecniche principali (process hollowing, DLL injection, PE injection, thread hijacking, reflective DLL injection, hook e APC injection), come riconoscerle dalle API e come **estrarre il payload** per analizzarlo da solo.

---

## 1. Concetti generali

- Il **packing** nasconde il codice all'**analisi statica**.
- Le tecniche di **covert launching** nascondono il codice all'**analisi dinamica**: l'esecuzione dei comportamenti malevoli è celata a utenti e strumenti.
- Di solito si **abusa di un processo vittima** di terze parti, preferibilmente **non correlato** al malware (non un figlio ovvio). All'esame le vittime sono utility di Windows come Paint o applicazioni del pannello di controllo.
- La **code injection** è il metodo più comune: il campione carica sezioni di codice nella **memoria della vittima**. Il campione si chiama **launcher** o **injector**.

**Due sotto-problemi**, combinabili liberamente tra tecniche diverse:

1. **scrivere** codice o dati nella memoria della vittima;
2. **far eseguire** quel codice alla vittima (spostarne l'instruction pointer lì).

!!! semplice "Pensa in astratto"
    Esistono almeno 15 tecniche e ne nascono sempre di nuove (ogni blog post genera patch, ogni patch genera varianti). Non imparare a memoria un singolo pattern: riconosci le **primitive** **alloca → scrivi → esegui in un altro processo**. Se cambia l'implementazione, l'obiettivo resta lo stesso. È l'approccio del paper del gruppo del docente (Di Pietro et al., AsiaCCS 2025), che ha trovato anche tecniche non documentate.

### Obiettivi dell'analista

1. **Individuare il bersaglio** (la vittima) del launcher;
2. **riconoscere la tecnica** usata, per sapere **dove** finisce il payload;
3. **analizzare il payload**, possibilmente **estraendolo offline** (come con l'unpacking) ed eseguendolo in modo controllato. Debuggare Chrome intero per trovare il payload è sconsigliato.

### Funzioni ricorrenti

| Scopo | API |
|---|---|
| Trovare una vittima | **`CreateToolhelp32Snapshot`** → `Process32First`/`Process32Next` (processi) oppure `Thread32First`/`Thread32Next` (thread); `OpenProcess`, `OpenThread` |
| Allocare in un altro processo | **`VirtualAllocEx`** |
| Scrivere in un altro processo | **`WriteProcessMemory`** |
| Eseguire in un altro processo | **`CreateRemoteThread`**, `NtCreateThreadEx`, `SetThreadContext` + `ResumeThread`, `QueueUserAPC` |
| Svuotare la memoria della vittima | **`NtUnmapViewOfSection`** / `ZwUnmapViewOfSection` (stessa funzione: `Zw` è il nome usato in kernel, `Nt` in user mode) |

---

## 2. Process Hollowing

È la tecnica **più usata** in assoluto (studi di prevalenza del gruppo del docente), robusta e affidabile ma **invasiva**. Serve a **mascherare il malware da processo legittimo**: gli antivirus sorvegliano meno un binario noto e firmato.

**Versione "da manuale":**

1. **`CreateProcess`** di un programma legittimo con flag **`CREATE_SUSPENDED` (`0x4`)**: il loader carica tutto ma non avvia l'entry point. Da sospeso, solo un'azione esterna può farlo partire. Avendolo creato, l'injector ha già i **diritti** per modificarne la memoria;
2. **deallocare** l'immagine eseguibile originale della vittima con **`NtUnmapViewOfSection`**;
3. **allocare** memoria per il payload con **`VirtualAllocEx`**, di solito **una sola grande allocazione RWX** della dimensione dell'immagine, per mantenere le distanze relative tra le sezioni;
4. **scrivere** il payload con **`WriteProcessMemory`**: prima il PE header, poi una scrittura **per ogni sezione**. I più puliti poi sistemano i permessi con `VirtualProtectEx`;
5. **aggiornare il contesto** del thread principale sospeso con `GetThreadContext` / **`SetThreadContext`**: EIP (in realtà un registro del contesto iniziale, EAX) punta all'**entry point del payload**. Eventualmente si aggiorna anche l'ImageBase nel PEB;
6. **`ResumeThread`**.

**Relocation**: `VirtualAllocEx` può provare un indirizzo specifico, ma potrebbe non ottenerlo. Bisogna rispettare l'ImageBase atteso dal payload **oppure applicare le relocation**: il payload deve contenere le informazioni di relocation (in MSVC, `/FIXED:NO`).

!!! esame "Indicatore e scoperta recente"
    - **`push 4` prima di `CreateProcess`** (`dwCreationFlags = CREATE_SUSPENDED`) è un **forte indizio** di hollowing.
    - **Di Pietro et al. (2025)**: gli autori moderni **non svuotano più** la memoria come primo passo. Iniettano e **rilocano** il payload in uno spazio libero, **lasciando lì** il codice della vittima, che semplicemente non verrà mai eseguito. Motivi: niente bisogno di indirizzi specifici, e le soluzioni di sicurezza confrontano la memoria con il file su disco, quindi rimuovere o sostituire codice firmato si nota. La letteratura che cercava `NtUnmapViewOfSection` **classificava male circa metà** dei casi di hollowing. La sequenza moderna è: `CreateProcess(SUSPENDED)` → `VirtualAllocEx` → `WriteProcessMemory`… → `SetThreadContext` → `ResumeThread`.

**Come analizzarlo**: il payload sta nell'injector (spesso cifrato) oppure lo trovi in memoria nella vittima. Metti un breakpoint su `WriteProcessMemory` o su `ResumeThread`: a quel punto il payload è già scritto e puoi farne il **dump** (dal buffer dell'injector o dalla vittima con il debugger collegato, Process Hacker…).

---

## 3. DLL Injection

È la seconda per diffusione e **usa il più possibile funzionalità di Windows**: si chiede alla vittima di eseguire **`LoadLibrary`** sulla DLL malevola.

- **Pro**: aggira restrizioni sui processi (ad esempio un firewall che autorizza il browser: il codice girerà "come" browser).
- **Contro**: è **vistosa** e **richiede la DLL su disco**, perché `LoadLibrary` vuole un percorso e non esiste una `LoadLibrary` "da memoria". Se la DLL è nota agli antivirus, viene bloccata appena scritta.

**Procedura:**

1. ottenere un **handle a una vittima adatta**: `CreateToolhelp32Snapshot` → `Process32First` → `Process32Next` → `OpenProcess` (servono i diritti necessari);
2. **allocare** memoria nella vittima per la **stringa con il percorso della DLL** (basta RW, al massimo 260 byte = `MAX_PATH`) e **scriverla** (`VirtualAllocEx` + `WriteProcessMemory`);
3. trovare l'indirizzo di **`LoadLibraryA`** e usarlo come **entry point del thread remoto**, con il percorso come argomento: **`CreateRemoteThread(hProc, …, LoadLibraryA, pPath, …)`**.

!!! semplice "Perché l'indirizzo di LoadLibrary è lo stesso nella vittima?"
    `kernel32.dll` fa parte delle DLL di sistema: anche con **ASLR**, la base viene randomizzata **una volta per avvio** ed è **la stessa in tutti i processi** (sarebbe inefficiente avere copie diverse). L'injector fa quindi `GetModuleHandle("kernel32.dll")` + `GetProcAddress(…, "LoadLibraryA")` **nel proprio processo** e usa quell'indirizzo per la vittima.

**Facile da rilevare durante il debugging:**

- il nome o il percorso della DLL spesso si materializza **subito prima** della `WriteProcessMemory`;
- allocazione, scrittura e creazione del thread avvengono **in questo ordine**;
- l'indirizzo di `LoadLibraryA` può essere cercato in qualsiasi momento, anche prima di `OpenProcess`;
- una volta trovato il percorso, **analizzi la DLL separatamente** (non serve nemmeno farla caricare alla vittima).

---

## 4. PE Injection

Scrive ed esegue **codice nuovo accanto a quello della vittima**, in un processo **già in esecuzione**. È un ibrido tra hollowing e DLL injection.

- **Più stealth** della DLL injection (**nessun file**) e dell'hollowing (**nessuna sospensione**).
- Richiede codice preparato con cura per non far crashare la vittima:
    - non si può contare su un indirizzo base specifico, quindi servono le **relocation**;
    - a meno di iniettare **shellcode autocontenuto**, serve attenzione a dati (stringhe), **import** e relocation del payload.
- **Pattern tipici:**
    - `VirtualAllocEx` + **più `WriteProcessMemory`** (almeno una per sezione);
    - **loop che sistemano le relocation** subito prima di **`CreateRemoteThread`**;
    - **prima che il thread parta**, l'analista può fare il dump dei contenuti scritti.

**Riconoscere il loop delle relocation:** due loop annidati (blocchi di relocation × voci). Ogni voce è di **2 byte**: i **primi 4 bit** sono il **tipo** di relocation, gli **ultimi 12 bit** l'**offset** dall'inizio della pagina. Quindi un **`and reg, 0FFFh`** (estrazione di 12 bit) dentro un loop che manipola indirizzi indica il loop delle relocation. Non serve analizzarlo nel dettaglio: basta riconoscerlo (dopo le scritture, prima del thread remoto).

---

## 5. Thread Execution Hijacking ("suspend, inject & resume")

Invece di **creare** un thread remoto (molto sorvegliato), si **dirotta un thread esistente** della vittima.

1. Trova un thread adatto: `CreateToolhelp32Snapshot` → `Thread32First` → `Thread32Next` → `OpenThread`.
2. **`SuspendThread`**.
    - ⚠️ Può **far crashare** la vittima (o bloccarne la GUI: l'utente se ne accorge). Per mitigare, l'injector controlla con `GetThreadContext` se **EIP è dentro `ntdll.dll`**: il thread è fermo in una **syscall non ancora ritornata**, e allora **non va toccato**.
3. `VirtualAllocEx` + `WriteProcessMemory`: percorso di una DLL, shellcode o un PE intero.
4. **`GetThreadContext`** → modifica di **EIP** nella struttura `CONTEXT` → **`SetThreadContext`**.
5. **`ResumeThread`**: il thread riprende dal codice malevolo e non fa più ciò che doveva.

!!! esempio "Trojan generico (slide)"
    `GetThreadContext(lpContext)` → EIP nel `CONTEXT` = indirizzo di **`LoadLibraryA`** (ricavato da kernel32) → lo stack nel contesto viene aggiornato per far leggere come argomento il **percorso della DLL** → `SetThreadContext` + `ResumeThread`. **Per l'analista:** quando vedi `SetThreadContext`, ispeziona l'oggetto `CONTEXT` all'offset del campo **Eip**: lì c'è il **nuovo entry point**. Se è un PE intero, quello è il suo OEP.

---

## 6. Reflective DLL Injection

Risolve i due difetti della DLL injection (la DLL **su disco** e il caricamento sorvegliato con `LoadLibrary`) e riduce al minimo le API "rumorose" nell'injector, spostando il lavoro **nella vittima**. Gli antivirus usano soglie: meno azioni sospette fai, meno superi la soglia.

- Windows **non offre** una `LoadLibrary` che carichi un modulo **dalla memoria**, ma si può **replicare il loader a mano**.
- Il payload è compilato **come DLL** (con `DllMain`) e contiene una funzione esportata **`ReflectiveLoader`** che fa il lavoro del loader di Windows, prendendo l'input dalla memoria.

**Injector** (poche API):

1. **una** allocazione nella vittima (**RWX**, l'unico svantaggio rispetto alla DLL injection) e copia dell'**intera DLL** nel buffer;
2. calcolo dell'indirizzo di `ReflectiveLoader` (**RVA nella DLL + base del buffer**);
3. **thread remoto** (o hijacking…) che esegue `ReflectiveLoader`.

**ReflectiveLoader** (gira nella vittima):

1. trova la propria posizione in memoria e il **PEB** (`mov eax, fs:[0x30]`);
2. percorre il PEB per trovare **kernel32.dll** e le altre DLL caricate;
3. analizza gli **export di kernel32** per trovare **`LoadLibrary`, `GetProcAddress`, `VirtualAlloc`** (più `NtFlushInstructionCache`), **riempie la IAT** e **applica le relocation**;
4. esegue **`DllMain`** come entry point con **`DLL_PROCESS_ATTACH`**.

Proof of concept: `github.com/stephenfewer/ReflectiveDLLInjection`, circa 200–500 righe standard. È tipica degli attori **sofisticati**: il malware medio resta su hollowing e DLL injection.

---

## 7. Hook Injection

Windows permette a un processo di registrare **hook** per intercettare **messaggi** (eventi della GUI, tastiera, mouse…) destinati a sé o a un **altro** processo (*remote hook*).

- A seconda del tipo di evento possono servire privilegi speciali (ad esempio per tastiera e mouse globali).
- I remote hook si usano per il **keylogging**, ma anche per **caricare una DLL** 🧐:
    - **high-level**: la funzione hook è **esportata da una DLL**, che Windows carica nella vittima quando arriva l'evento. **È questa che il malware abusa**;
    - **low-level**: la funzione gira nel processo che ha installato l'hook.

**`SetWindowsHookEx(idHook, lpfn, hMod, dwThreadId)`**:

| Parametro | Significato |
|---|---|
| `idHook` | Tipo di hook: `WH_KEYBOARD[_LL]`, `WH_MOUSE[_LL]`, ma anche eventi meno vistosi (`WH_GETMESSAGE`, `WH_CBT`…) |
| `lpfn` | Indirizzo della funzione hook (il punto d'ingresso del malware) |
| `hMod` | Handle del **modulo** che la contiene. Per gli hook high-level è la DLL, che quindi va **prima caricata nell'injector** con `LoadLibrary`: non si passa un percorso |
| `dwThreadId` | Thread da monitorare. **0 = tutti** (unica opzione per i low-level, più vistosa: serve ai keylogger generici, non all'injection). Per l'injection basta **un thread specifico** con un hook high-level |

!!! esempio "Locky ransomware"
    `LoadLibrary` (DLL malevola nell'injector) + `GetProcAddress` (funzione hook) → `CreateToolhelp32Snapshot` + `Thread32Next` per trovare un thread specifico → **`SetWindowsHookExA`** → attesa (`WaitForSingleObject`, ~1,4 s) → **`UnhookWindowsHookEx`**. Quando un evento corrispondente scatta, la DLL viene caricata nella vittima e il codice malevolo parte. L'injector può anche **provocare l'evento** (ad esempio con `PostThreadMessage`). La DLL deve proteggersi dalle attivazioni multiple, ad esempio con un flag globale "già attivato".

**Pro**: niente `VirtualAllocEx` né `WriteProcessMemory`, quindi meno vistosa. **Contro**: la DLL deve stare **su disco**. Tecnica oggi meno popolare.

---

## 8. APC Injection

- Una **APC** (*Asynchronous Procedure Call*) **devia temporaneamente** l'esecuzione di un thread per fargli eseguire un compito: *"quando hai un momento, fai questo"*.
- Può **sostituire** la creazione o il dirottamento del thread nell'injection.
- Ogni thread ha una **coda di APC** gestita dall'OS. Le APC vengono eseguite quando il thread è in stato **alertable**, cioè mentre esegue una di queste funzioni: `WaitForSingleObjectEx`, `WaitForMultipleObjectsEx`, `MsgWaitForMultipleObjectsEx`, `SleepEx`, `SignalObjectAndWait`.
- **`QueueUserAPC(pfnAPC, hThread, dwData)`**:
    - `pfnAPC`: la funzione da eseguire (ad esempio **`LoadLibraryA`**);
    - `hThread`: il thread vittima;
    - `dwData`: **un solo** argomento (ad esempio il percorso della DLL).
- Storia: molto usata intorno al 2017–2018, poi bloccata dai vendor. **Revival** con la Native API sottostante **`NtQueueApcThread`** (3 argomenti invece di 1) e con **AtomBombing** (vedi §11).

---

## 9. Injection per altri scopi

L'injection non serve solo al covert launching: si usa anche per **rubare dati** da un processo in esecuzione. Esempio: **Ursnif** (Gozi-ISFB), banking trojan, iniettava un componente **specifico per ogni browser** per rubare credenziali bancarie. Per evitare il rilevamento creava processi figli e ne **alterava le TLS callback** per iniettare la DLL **ancora prima che partissero**.

---

## 10. 32 e 64 bit: WoW64 e Heaven's Gate

Molto malware è ancora a 32 bit (macchine a 32 bit residue; il layer **WoW64** offre API poco sorvegliate), ma i sistemi sono a 64 bit.

- Il codice a 32 bit può rilevare WoW64 con **`IsWow64Process()`**.
- **Iniettare codice a 32 bit in un processo nativo a 64 bit non è supportato.** La vittima va scelta tra i processi a 32 bit. WoW64 aiuta: ad esempio `svchost.exe` esiste in `%SystemRoot%\System32\` (64 bit) ma anche in `%SystemRoot%\SysWOW64\` (32 bit), e si può creare una vittima a 32 bit.
- Un malware ben fatto porta con sé **payload a 32 e a 64 bit** e sceglie in base alla vittima.

**Iniettare in una vittima a 64 bit da un injector a 32 bit?**

- Con le tecniche viste no: un thread remoto a 32 bit in un processo a 64 bit non funziona.
- **Ma**: la CPU interpreta le istruzioni come 32 o 64 bit a seconda del **selettore del segmento di codice** (**`0x23`** = 32 bit, **`0x33`** = 64 bit). WoW64 usa proprio questo meccanismo per fare le system call (il kernel di Windows esegue solo codice a 64 bit).
- **Heaven's Gate**: l'injector a 32 bit **passa in modalità 64 bit** (far jump o far call con selettore `0x33`) e invoca direttamente le **API native a 64 bit**. Così torna possibile iniettare nelle vittime a 64 bit. Esistono librerie che automatizzano il passaggio (rewolf-wow64ext). Il codice in questa modalità **sfugge al monitoraggio user-space** delle soluzioni di sicurezza.

---

## 11. Bonus: tecniche avanzate

| Tecnica | Idea |
|---|---|
| **Phantom DLL Hollowing** | Usa **Transactional NTFS (TxF)**: apre una **transazione** su una DLL legittima di Windows, ne modifica il codice (le modifiche restano **invisibili agli altri processi**, antivirus compresi) e la fa caricare (`NtCreateSection` + `NtMapViewOfSection`) **senza alterare i permessi di memoria**. Rivista a Black Hat USA '21 (lavoro del gruppo del docente, tesi di un suo studente) per aggirare **Code Integrity Guard** |
| **AtomBombing** | Usa le **Atom Table** (pensate per condividere stringhe tra applicazioni) per **scritture stealth** nella vittima, poi forza l'esecuzione con **`NtQueueApcThread`**. `QueueUserAPC` passa un solo argomento, mentre `GlobalGetAtomName` ne vuole 3: la syscall sottostante ne accetta proprio 3 🤪. I byte scritti non sono eseguibili, quindi serve una **catena ROP** per aggirare DEP. È elegante perché sfrutta difetti di design e sembra legittima |
| **pe-sieve** (strumento) | Scansiona i processi alla ricerca di **impianti** (PE iniettati, hook, modifiche) in modo euristico |

---

## 12. Lab09: come si analizza un injector

| Campione | Domande guida / tecnica |
|---|---|
| **sample01** | API risolte **dinamicamente** all'inizio del `main` (salvate in `dword_4087xx`): rinominale, insieme alle variabili locali in cui vengono copiate. Un loop con `sub_401000` **confronta i nomi dei processi** (snapshot) con un nome target → `hProcess` della vittima. Da `loc_40128C` il pattern è evidente: **alloca → scrivi → thread remoto**. Domande: la vittima esiste sulla macchina? Quanta memoria viene allocata? A quale indirizzo (verificalo in Process Hacker o Process Explorer)? Dove è memorizzato il payload (ad esempio nelle **risorse**, da estrarre con Resource Hacker o HxD)? Estrai il payload e analizzalo separatamente: cosa dice la struttura del suo `main`? |
| **sample02** | Trova la subroutine dell'injection **prima** di analizzare il resto. Riconosci la tecnica e la vittima **senza eseguire**. Il payload è **codificato**: si può estrarre e **decodificare staticamente**? |
| **sample03** | Indizi nella sezione **dati**. Quale **tipo di evento** usa (cerca i valori `idHook` su MSDN) → **hook injection**. Come innesca l'evento (**`PostThreadMessageW`**)? Come si collegano le due chiamate a `PostThreadMessageW` con il comportamento del payload? |

!!! nota "Debuggare una DLL estratta (rundll32)"
    - In IDA carica la DLL come un eseguibile normale, poi *Debugger → Process options*:
        - **Application**: `C:\Windows\SysWOW64\rundll32.exe` (a 32 bit!);
        - **Parameters**: `file.dll,SomeExport`.
    - Qualunque export tu chieda, Windows chiama **prima `DllMain` con `DLL_PROCESS_ATTACH`** (1). Di solito lì l'autore crea un **thread** che avvia il payload da una subroutine non esportata. Per un payload **senza export** basta un nome fittizio come `SomeExport`.
    - Valori: `DLL_PROCESS_DETACH 0`, `DLL_PROCESS_ATTACH 1`, `DLL_THREAD_ATTACH 2`, `DLL_THREAD_DETACH 3`.
    - Arrivato al `main` del payload, **sospendi gli altri thread** perché possono interferire.

---

## Formule, sintassi e schemi chiave

| Tecnica | Sequenza di API caratteristica | File su disco? | Vittima |
|---|---|---|---|
| **Process hollowing** (classico) | `CreateProcess(CREATE_SUSPENDED=4)` → `NtUnmapViewOfSection` → `VirtualAllocEx` → `WriteProcessMemory`×N → `SetThreadContext` → `ResumeThread` | No | Creata dall'injector |
| **Hollowing moderno** | come sopra **senza unmap**, con relocation | No | Creata |
| **DLL injection** | `OpenProcess` → `VirtualAllocEx` (RW) → `WriteProcessMemory`(path) → `GetProcAddress(LoadLibraryA)` → `CreateRemoteThread(LoadLibraryA, path)` | **Sì** | Esistente |
| **PE injection** | `VirtualAllocEx` → `WriteProcessMemory`×sezioni → loop di relocation (`and 0FFFh`) → `CreateRemoteThread` | No | Esistente |
| **Thread hijacking** | `Thread32First/Next` → `OpenThread` → `SuspendThread` → alloca/scrivi → `Get/SetThreadContext`(EIP) → `ResumeThread` | Dipende | Esistente (non in ntdll!) |
| **Reflective DLL** | `VirtualAllocEx` (RWX) → `WriteProcessMemory`(DLL intera) → `CreateRemoteThread(ReflectiveLoader)` → nella vittima: PEB → kernel32 → export → IAT, relocation → `DllMain` | No | Esistente |
| **Hook injection** | `LoadLibrary`(DLL) → `GetProcAddress` → `SetWindowsHookEx(idHook, lpfn, hMod, tid)` → evento → `UnhookWindowsHookEx` | **Sì** | Esistente (thread GUI) |
| **APC injection** | alloca/scrivi path → `QueueUserAPC(LoadLibraryA, hThread, path)` (thread alertable) | Sì (con LoadLibrary) | Esistente |

| Altri concetti | |
|---|---|
| Relocation entry | 2 byte: 4 bit di tipo + 12 bit di offset nella pagina (`and 0FFFh`) |
| kernel32 | stessa base in tutti i processi dello stesso avvio, quindi `LoadLibraryA` ha lo stesso indirizzo |
| WoW64 | 32 bit non iniettabile in 64 bit; **Heaven's Gate**: selettore `0x23` (32) → `0x33` (64) |
| Estrazione | breakpoint su `WriteProcessMemory`/`ResumeThread`, dump del buffer o della vittima; DLL: analisi separata con rundll32 |

---

## Domande di autoverifica

1. Che differenza c'è tra **packing** e **covert launching** rispetto al tipo di analisi che ostacolano? Quali sono i tre obiettivi dell'analista davanti a un injector?
2. Descrivi il **process hollowing** classico, passo per passo, con le API coinvolte. Cosa hanno scoperto Di Pietro et al. (2025) sul suo uso moderno, e perché la vecchia definizione portava a classificare male molti campioni?
3. Spiega la **DLL injection**: perché l'indirizzo di `LoadLibraryA` calcolato nell'injector è valido anche nella vittima? Quali sono i suoi vantaggi e svantaggi, e come si estrae il payload?
4. Confronta **PE injection**, **thread execution hijacking** e **reflective DLL injection**: come scrivono ed eseguono il codice, quali API le tradiscono, quali precauzioni servono (relocation, thread bloccati in ntdll)? Come riconosci il loop delle relocation?
5. Come funzionano **hook injection** (`SetWindowsHookEx`: significato dei 4 parametri) e **APC injection** (stato alertable, `QueueUserAPC`)? Perché iniettare da 32 a 64 bit è normalmente impossibile e come lo rende possibile **Heaven's Gate**?
