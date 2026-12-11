# Capitolo 16 — Seminario: API Monitoring in Malware Analysis

<p class="footer-src">Fonti: slide <em>api-monitoring-seminar-Nov2026</em> (C. Assaiante) · Registrazione del seminario del 12/11 · Paper di riferimento: D'Elia et al., <em>Designing Robust API Monitoring Solutions</em>, IEEE TDSC 2023; Assaiante et al., <em>Evading Userland API Hooking, Again</em>, DIMVA 2024</p>

## Panoramica dell'argomento

L'**API monitoring** registra quali API chiama un programma, con quali argomenti e quali risultati. È uno dei modi più efficaci per capire **automaticamente** il comportamento di un malware (capitolo 3, *API tracing*). Ma gli strumenti classici, basati su **IAT hooking** o **trampolini**, sono **visibili** al malware e **incompleti**. Il seminario presenta le sfide, gli strumenti tradizionali e i loro limiti, **Sniper** (basato su **Dynamic Binary Instrumentation**) e due classi di attacchi contro i monitor (**completeness**: *stolen code*; **correctness**: *TOCTTOU*), più la difesa principiata **Toxotidae**, sviluppati nel gruppo di ricerca di D'Elia e Querzoni.

---

## 1. API monitoring 101

- Le **API** offrono ai programmi user-land le routine per i compiti più vari (file, rete, processi…).
- Un **API monitor** rileva le invocazioni di API del programma analizzato, o di tutto il sistema.
- È **cruciale** per capire il comportamento di un programma malevolo **in modo automatizzato**.

### 1.1 Le sei sfide

| Sfida | Significato |
|---|---|
| **Transparency** | Le operazioni di intercettazione possono introdurre **artefatti** che l'avversario cerca (capitolo 6) |
| **Recall** | **Dove** nello stack software avviene il monitoraggio determina **quante** chiamate si catturano |
| **Coverage** | Tracciare i **valori degli argomenti** è molto più informativo del solo nome della funzione |
| **Relevant calls** | Le **chiamate interne** di un'API gonfiano i log ma sono poco informative: va registrato solo ciò che chiama il programma |
| **Output values** | Bisogna catturare il **valore di ritorno** e i **dati scritti** dall'API (parametri OUT) |
| **Derived flows** | Bisogna seguire i **flussi derivati**, cioè **processi figli** e **thread remoti**, spesso usati per nascondere comportamenti malevoli (capitolo 8) |

### 1.2 Convenzioni di chiamata delle API (richiamo)

| | **32 bit** | **64 bit** (Microsoft x64) |
|---|---|---|
| Argomenti | Tutti **sullo stack**, allineati a 4 B (stdcall per le Win32 API) | I primi **4 nei registri** **RCX, RDX, R8, R9**, il resto sullo stack allineato a 8 B |
| Extra | — | Il chiamante alloca **32 byte** di *shadow space* (*registers area*) sullo stack |
| All'ingresso dell'API | `[esp]` = indirizzo di ritorno, `[esp+4]` = primo argomento… | `[rsp]` = indirizzo di ritorno, `[rsp+0x28]` = quinto argomento |

### 1.3 Come un programma invoca un'API

| Modo | Come |
|---|---|
| **Chiamata legittima** | Il compilatore genera una `call` diretta, con l'indirizzo risolto tramite la **IAT** (capitolo 2) |
| **Caricamento a runtime** (più stealth) | `module = LoadLibraryA("path dll")` → `GetProcAddress(module, "nome api")`. Il malware può anche **ricostruirsi una IAT** propria (*IAT reconstruction*): `IAT.create_file = GetProcAddress(kernel32, "CreateFileW")`… |

### 1.4 Le basi del monitoraggio

- **All'ingresso dell'API**: registrare i parametri **IN** e **IN/OUT**. Si può anche ispezionare l'**indirizzo di ritorno** per sapere dove proseguirà l'esecuzione (e chi ha chiamato).
- **All'uscita dell'API**: registrare il **valore di ritorno** e i parametri **OUT**.

---

## 2. Strumenti tradizionali e loro limiti

### 2.1 IAT hooking (es. Rohitab API Monitor)

- Si **patcha la IAT** sostituendo l'indirizzo dell'API con quello di una funzione che **registra** la chiamata e i parametri, e poi chiama l'API vera.
- **Debolezze:**
    - **Transparency** scarsa: la IAT patchata è **facile da scoprire** per il malware (basta confrontare gli indirizzi con quelli delle DLL);
    - **Recall** scarsa: si monitorano **solo le API chiamate tramite la IAT**, quindi **le API risolte a runtime sfuggono** (`GetProcAddress`);
    - **Relevant calls**: le chiamate interne compaiono tutte nell'interfaccia e vanno filtrate dall'utente in post-elaborazione.

### 2.2 Trampolini (es. Nektra SpyStudio, WinAPIOverride)

- Si **patcha il prologo dell'API** con un **salto indiretto** a una funzione di monitoraggio. Dopo il log, il "trampolino" esegue le istruzioni sovrascritte e **riporta l'esecuzione** al codice originale subito dopo il prologo patchato. È la tecnica di Microsoft **Detours** (capitolo 3).
- **Debolezze:**
    - **Transparency**: il codice dell'API patchato è **facile da rilevare**: il malware legge il codice caricato e controlla il prologo (ci si aspetterebbe `mov edi, edi; push ebp; mov ebp, esp`);
    - **Relevant calls**: il filtraggio è lasciato all'utente (WinAPIOverride offre un utile filtro per chiamante);
    - **Derived flows**: SpyStudio segue i processi figli ma **non i thread remoti**; WinAPIOverride monitora altri processi per nome.

---

## 3. Monitoraggio (quasi) robusto: Sniper e la DBI

### 3.1 Dynamic Binary Instrumentation (DBI)

La **DBI** inserisce **routine di analisi** nel binario **durante l'esecuzione**: il codice di instrumentazione gira accanto alle istruzioni originali **senza ricompilare né modificare il programma su disco** (ad esempio Intel **Pin**). Il codice del programma viene ricompilato al volo in una *code cache*, e il programma non vede i propri byte modificati.

### 3.2 Sniper (D'Elia et al., IEEE TDSC 2023)

È uno strumento di API monitoring che **supera le soluzioni commerciali** grazie alla DBI, che lo rende difficilmente rilevabile dai controlli ambientali del malware.

**Shadow stack** (per abbinare le uscite agli ingressi):

- all'**ingresso** dell'API l'indirizzo di ritorno viene messo su uno **stack ombra**;
- all'**uscita** si tolgono elementi finché non si trova quell'indirizzo di ritorno. Così **ogni uscita corrisponde esattamente a un ingresso**, anche con eccezioni o chiamate annidate.

**Registrazione delle sole chiamate rilevanti (interval tree):**

- a ogni **caricamento di DLL** (all'avvio o a runtime) si aggiunge a un **interval tree** l'intervallo di indirizzi `(start, end)` del suo codice;
- all'ingresso di un'API, se l'**indirizzo di ritorno** cade nel codice di una libreria, la chiamata è **interna** e **non viene registrata**. Si registrano solo quelle provenienti dal codice del malware.

**Come risolve le sei sfide:**

| Sfida | Soluzione di Sniper |
|---|---|
| Transparency | Gli hook DBI sono di fatto **"invisibili"** al malware |
| Recall | Ogni DLL viene vista dal motore DBI quando viene caricata: **il caricamento a runtime non è più un problema** |
| Coverage | Tutti i parametri, con **prototipi accurati** ricavati dalla documentazione Microsoft |
| Relevant calls | Filtraggio immediato con l'**interval tree** |
| Output values | Hook in uscita: valore di ritorno + parametri OUT |
| Derived flows | Segue **tutti i processi figli e i thread, compresi quelli remoti** |

**Confronto riassuntivo (slide):**

| Sistema | Tecnologia | Transparency | Recall | Coverage | Output values | Relevant calls | Derived flows |
|---|---|---|---|---|---|---|---|
| API Monitor | IAT hooking | Poor | Poor | Basic | Good | No | Good |
| SpyStudio | Trampolini | Poor | Good | Poor | Good | No | Poor |
| WinAPIOverride | Trampolini | Poor | Good | Good | Good | Poor | Poor |
| **Sniper** | **DBI / VT** | **Good** | **Good** | **Good** | **Good** | **Good** | **Good** |

---

## 4. Attacchi agli API monitor

*"Funziona tutto bene… ma siamo sicuri di non perdere nulla? Gli attaccanti sanno essere molto creativi."*

### 4.1 Completeness attack: nascondere le chiamate

Mirano a **nascondere** le chiamate API al monitor (ad esempio la sequenza di injection `OpenProcess`, `VirtualAllocEx`, `WriteProcessMemory`, `CreateRemoteThread`).

**Stolen code:**

- L'attaccante **"ruba" le prime istruzioni** dell'API (il prologo), le **copia nel proprio codice**, le esegue lì e poi **salta dentro l'API dopo il punto agganciato** (ad esempio `API_ENTRY+6`). L'hook sul prologo **non scatta mai** e il monitor crede che l'API non sia stata chiamata.
- È usato da **software protector** (Themida, VMProtect, Obsidium) e da campioni di malware. Esempio reale: un campione che prepara indirizzo e argomenti, esegue le istruzioni rubate (`8B FF mov edi,edi`, `55 push ebp`, `8B EC mov ebp,esp`) e salta nell'API, con un controllo della versione di Windows (i prologhi cambiano tra versioni).

```
Codice del malware                     Codice dell'API
STOLEN_API:                            API_ENTRY:      (HOOKED)
  push ebp     ← copiate               push ebp
  mov ebp,esp                          mov ebp, esp
  sub esp,20h                          sub esp, 20h
  jmp API_ENTRY+6 ───────────────────► API_ENTRY+6: [...]
```

- **Extended stolen code** (Assaiante et al., DIMVA 2024): le versioni base rubano 2–6 istruzioni e sono facili da contrastare (basta agganciare un po' più in profondità). La versione estesa ruba codice **il più in profondità possibile**, fino alla prima **chiamata interna** dell'API.
- **Lezioni:**
    - **un solo hook all'ingresso non basta**;
    - una difesa deve sapere **dove si trovano i parametri** nei punti in cui aggancia, perché le posizioni d'ingresso **non contengono più necessariamente** i parametri.

### 4.2 Correctness attack: far registrare valori falsi

Mirano a fornire **indicatori falsi** al monitor, inducendolo a registrare **parametri ingannevoli**. Ad esempio il monitor registra `LoadLibrary(shell32.dll)` mentre la chiamata vera è `LoadLibrary(fake.dll)`.

**TOCTTOU (Time-Of-Check-To-Time-Of-Use):**

- Vulnerabilità classica, nata nei file system Unix e poi sfruttata in molte applicazioni (OpenSSH, il software della Tesla Model 3, AWS DNS…):

```c
if (access("file", W_OK) != 0) exit(1);   // CHECK
// ← finestra: l'attaccante sostituisce "file" con un symlink a /etc/passwd
fd = open("file", O_WRONLY);              // USE
write(fd, buffer, sizeof(buffer));
```

- **Applicata all'API monitoring**: un **thread attaccante** del malware chiama l'API con parametri **falsi**. Il monitor all'ingresso registra i **parametri falsi**, poi, nella finestra tra il controllo (il log) e l'uso, il thread **sovrascrive** i parametri con quelli **veri**, che l'API usa davvero. Eventualmente li ripristina falsi prima dell'uscita.
- **Lezione**: i parametri vanno letti **dopo la finestra vulnerabile**, perché le posizioni d'ingresso possono contenere valori falsi.

---

## 5. La difesa: Toxotidae

Gli attacchi mostrano quanto siano **fragili** le soluzioni attuali: **gli hook sulle istruzioni d'ingresso non bastano**.

**Toxotidae** (DIMVA 2024) è una soluzione **principiata** basata sull'**analisi statica del codice delle DLL**, per trovare punti di hook **efficaci ed efficienti** che garantiscano un monitoraggio **completo e corretto**.

1. **Analisi data-flow**: si traccia la **propagazione dei parametri** dalla loro posizione d'ingresso (definita dalla calling convention) attraverso tutto il **CFG** dell'API. Algoritmo a worklist: si inizializza lo stato d'ingresso, si accoda il blocco iniziale, e finché la coda non è vuota si uniscono gli stati dei predecessori, si calcola la propagazione e, se lo stato cambia, si accodano i successori. Possono esistere **più copie** di un parametro (in registri e sullo stack) a causa di flussi alternativi.
2. **Hook sulle copie vive**: con la **liveness analysis** si trovano le copie **vive** di ogni parametro. Con una visita del **dominator tree** si sceglie per ciascun parametro il punto di hook **il più profondo possibile** (oltre la profondità degli attacchi stolen code e TOCTTOU) che **copra tutti i percorsi** di esecuzione.

**Risultati**: sulle DLL di Windows 10 a 64 bit (advapi32, crypt32, kernel32, kernelbase, ole32, oleaut32, shell32, user32, wininet, ws2_32) la profondità media degli hook di Toxotidae **supera** quella media degli attacchi stolen code e TOCTTOU.

**Su malware reali** ha rivelato comportamenti **completamente nascosti** agli altri monitor:

- un campione che invoca `LoadLibraryA` con uno stolen code semplice per caricare **`cmcfg32.dll`** (configurazione di Microsoft Connection Manager per accessi remoti);
- un campione protetto presumibilmente con **Obsidium** che esegue molti **controlli evasivi** su debugger e virtualizzazione, ad esempio `CreateFileW` su `\??\VBOXGUEST` (capitolo 6). Protector come **Themida** e **VMProtect** implementano proprio questi controlli tramite stolen code.

---

## Formule, sintassi e schemi chiave

| Concetto | Da ricordare |
|---|---|
| Sei sfide | transparency, recall, coverage, relevant calls, output values, derived flows |
| IAT hooking | patch della IAT; visibile; perde le API risolte a runtime (`GetProcAddress`) |
| Trampolini | patch del prologo (`jmp` al monitor, poi ritorno); visibile (controllo del prologo) |
| DBI | instrumentazione a runtime senza toccare il binario su disco (Pin) |
| Sniper | DBI + **shadow stack** (abbinamento ingresso/uscita) + **interval tree** (filtro delle chiamate interne tramite l'indirizzo di ritorno) |
| Stolen code | copia del prologo nel codice del malware + `jmp API+n` → l'hook sul prologo non scatta. Versione estesa: fino alla prima chiamata interna |
| TOCTTOU | parametri falsi al momento del log, veri al momento dell'uso (thread concorrente) |
| Toxotidae | analisi statica: data-flow dei parametri + liveness + dominator tree → hook profondi su tutte le copie vive |
| x64 | argomenti in RCX, RDX, R8, R9 + 32 byte di shadow space |

---

## Domande di autoverifica

1. Quali sono le **sei sfide** di un API monitor? Spiega perché le chiamate API risolte con `LoadLibrary`/`GetProcAddress` sono un problema per l'IAT hooking.
2. Confronta **IAT hooking** e **trampolini**: come funzionano e perché il malware riesce a rilevarli?
3. Cos'è la **Dynamic Binary Instrumentation** e perché rende Sniper più trasparente? Spiega il ruolo dello **shadow stack** e dell'**interval tree**.
4. Descrivi l'attacco **stolen code** (base ed esteso). Perché un hook sul solo prologo dell'API è insufficiente, e quali software lo usano?
5. Come si applica il concetto di **TOCTTOU** all'API monitoring? Come risponde **Toxotidae** a entrambe le classi di attacco (data-flow, liveness, dominator tree)?
