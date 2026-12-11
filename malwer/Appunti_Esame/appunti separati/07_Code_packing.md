# Capitolo 7 — Code Packing e Unpacking

<p class="footer-src">Fonti: slide <em>08-Code_packing</em> · Lab06 (Packing: sample-01…04) · Lezione del 10/11 (Code packing) · Lab del 13/11 (patching di DudeLocker + inizio packing) e del 20/11 (Code packing) · Prof. D. C. D'Elia</p>

## Panoramica dell'argomento

Il **packing** nasconde il codice originale di un programma sotto uno o più strati di **compressione o cifratura**. Su disco e nel disassemblatore vedi solo un piccolo **unpacking stub**, che a runtime ricostruisce in memoria il programma vero e gli passa il controllo. È la prima vera tecnica "avversaria" contro l'analisi statica, ed è usatissima dal malware, anche per generare varianti **polimorfiche** che sfuggono alle firme. Qui impari come funziona, come **riconoscere** un eseguibile packed, come trovare la **tail jump** e l'**OEP** nel debugger, come fare il **dump** della memoria e **ricostruire la IAT** con Scylla, e quali strategie usano i packer per risolvere gli import.

---

## 1. Che cos'è il packing

- È una tecnica per **nascondere il codice originale** con uno o più strati di **compressione e/o cifratura**. Il codice **non è** semplicemente in un punto difficile da trovare: i byte delle istruzioni **non esistono in chiaro** finché non vengono decodificati.
- Il malware lo usa per:
    - rendere più difficile l'**analisi statica**;
    - ingannare gli antivirus tramite **polimorfismo**: cambiando leggermente l'algoritmo o la chiave di packing si ottengono infinite varianti con **fingerprint diversi** dello stesso malware.
- Ha anche **usi legittimi**: ridurre la dimensione degli installer (storicamente, con le connessioni lente) e **proteggere la proprietà intellettuale** dal reverse engineering, spesso insieme all'offuscamento.
- L'analisi approfondita di un malware packed **parte nel debugger**: l'obiettivo è **"spacchettarlo"** (*unpack*) e recuperare il codice originale.

### 1.1 Come carica un programma il loader di Windows

1. legge il **PE header** su disco;
2. alloca memoria per **ogni sezione** dichiarata;
3. copia il contenuto delle sezioni dal file alla memoria;
4. applica le **relocation** se necessario (ASLR: se il modulo non è caricato all'ImageBase, corregge i puntatori assoluti con la differenza tra la base attesa e quella reale);
5. **risolve gli import** (riempie la IAT);
6. salta all'**entry point**.

Per un programma packed, il loader carica in realtà l'**unpacking stub**. Lo stub implementa una **procedura di caricamento custom** del programma originale, rifacendo i passi 2–5.

```
   File packed su disco                       In memoria, dopo lo stub
 ┌──────────────────────┐                  ┌──────────────────────┐
 │ PE header (dello stub)│                  │ PE header            │
 │ UPX0  (raw=0, virt=N) │ ── decompress ─► │ codice originale ◄── OEP
 │ UPX1  dati compressi  │                  │ dati, IAT ricostruita│
 │       + stub  ◄── EP  │ ── tail jump ──► │                      │
 └──────────────────────┘                  └──────────────────────┘
```

**OEP (Original Entry Point)**: l'entry point dell'applicazione originale. L'entry point del file packed è lo **stub**, che alla fine **salta all'OEP**.

### 1.2 Caratteristiche dei packer

- **Packing annidato** (multi-layer): uno strato ne contiene un altro.
- I packer sofisticati sono anche **executable protector**, con tecniche:
    - anti-debugging;
    - anti-sandbox / anti-VM;
    - anti-tampering (controllo di integrità);
    - anti-disassembly.
- **Packer a compressione o a cifratura**: i programmi compressi possono **conservare proprietà statistiche** dell'originale (per questo si preferisce la cifratura). Entrambi producono regioni ad **alta entropia**, che sono un **indicatore di packing, non necessariamente di malevolenza** (anche un'immagine compressa ha entropia alta).
    - Alcuni packer moderni sono progettati per avere **bassa entropia** e sfuggire a questa euristica (paper di colleghi di Genova).

---

## 2. Il ruolo dell'unpacking stub

- È **l'unico codice esposto** all'analista. Analizzarlo staticamente rivela **poco o nulla sul payload**: stai studiando l'algoritmo del packer, che potrebbe proteggere qualunque programma.
- Esegue **tre passi**:
    1. **spacchetta** l'eseguibile originale in memoria;
    2. **risolve gli import** dell'eseguibile originale;
    3. **trasferisce l'esecuzione all'OEP**.
- Lo stub ricostruisce la tabella degli import e può aggiornare il PE header. **L'eseguibile spacchettato in genere differisce dall'originale**, anche nei metadati PE: è **funzionalmente equivalente** ma non identico byte per byte (un checksum non coinciderà).

### 2.1 Risoluzione degli import: INT e IAT

| Tabella | Contenuto |
|---|---|
| **INT** (*Import Name Table*), puntata da `OriginalFirstThunk` | **Quali funzioni** importare (per nome o ordinale) da quali DLL: la "lista della spesa" |
| **IAT** (*Import Address Table*), puntata da `FirstThunk` | Gli **indirizzi** delle funzioni importate, una volta risolti. Il codice chiama le API passando da qui: `call [IAT+n]` |

Il loader di Windows **non conosce gli import del programma packed**: vede solo quelli dello stub. È quindi **lo stub a dover ricostruire la IAT** per il programma originale.

!!! semplice "In parole semplici"
    La INT dice *"mi servono `CreateFileA` da kernel32 e `send` da ws2_32"*, la IAT è la rubrica con i loro **numeri di telefono** in questa esecuzione. Gli indirizzi cambiano a ogni versione di Windows e a ogni riavvio (ASLR), quindi la rubrica va compilata a runtime: di solito lo fa il loader, qui lo fa lo stub.

### 2.2 La tail jump

Una volta finito il lavoro, lo stub trasferisce l'esecuzione all'OEP. Questo trasferimento si chiama **tail jump**.

- I packer **semplici** saltano al codice spacchettato **una volta sola** e non tornano più indietro.
- Quelli **complessi** possono spostare pezzi dello stub in una nuova regione e continuare a spacchettare da lì (più "hop").
- Forme possibili:
    - **`jmp`**: la più comune, ma anche la più ovvia;
    - **`call`**: lascia un indirizzo di ritorno che non verrà mai usato;
    - **`push addr` + `ret`**: un salto simulato;
    - **salti condizionati**;
    - funzioni dell'OS che trasferiscono il controllo, come **`NtContinue`**.

---

## 3. Riconoscere il codice packed

| Indicatore | Dettaglio |
|---|---|
| **Pochi import** | Solo quelli che servono allo stub, tipicamente **`LoadLibrary` e `GetProcAddress`**, più `VirtualAlloc`/`VirtualProtect`, `ExitProcess` |
| **Poco codice riconosciuto** | IDA trova una o due funzioni in un file di decine di KB |
| **Nomi di sezione caratteristici** | `UPX0`, `UPX1`, `.MPRESS1`, `.aspack`… (possono anche essere un'**esca**: un altro packer che si spaccia per UPX) |
| **Dimensioni anomale** | **Raw size = 0 e Virtual size > 0**: lo stub ci scriverà il codice. Attenzione: la Virtual size è sempre arrotondata a multipli di pagina (4096). Una differenza piccola (raw 3000, virtual 4096) è **normale**, una grande (raw 3000, virtual 16 KB) no |
| **Entropia alta** | Vicina a 8 per i dati cifrati o compressi (MPRESS ~8, UPX ~4,5 con il tool del lab: confronta valori relativi, perché ogni tool la calcola a modo suo) |
| **Entry point non nella prima sezione** | PEStudio lo evidenzia: insolito per un programma normale |
| **Sezioni RWX** | La sezione destinata al codice spacchettato deve essere scrivibile ed eseguibile |
| **Stringhe** | Poche o nessuna stringa leggibile |

!!! esame "Regola d'oro"
    **Nessun indicatore va considerato da solo**: uno potrebbe essere un'esca. **Quando se ne verificano diversi**, il campione è probabilmente packed. Una domanda tipica del lab è *"Ci sono indicazioni che il malware sia packed? Quali? Con cosa?"*: rispondi elencandone più d'uno. Strumenti: PEStudio, **Detect It Easy (DIE)**, PEiD.

---

## 4. Approcci all'unpacking

| Approccio | Come funziona | Pro e contro |
|---|---|---|
| **Statico automatico** | Un "estrattore" per algoritmi noti, ad esempio `upx -d`. Strumenti: PE Explorer, Universal Extractor, Quick Unpack | Funziona **solo per packer specifici e semplici** |
| **Dinamico automatico** | Esegue il campione e cerca di intercettare la fine del lavoro dello stub | Adatto ai packer **one-shot**, **poco affidabile** |
| **Manuale** | Nel debugger | **Spesso l'unico modo.** A volte veloce, a volte doloroso |

### 4.1 Unpacker dinamici automatici (ricerca)

- **PinDemonium** (Black Hat USA 2016, Politecnico di Milano): monitora gli **intervalli di memoria scritti** e cerca il pattern **"esecuzione da una regione precedentemente scritta"**, una policy **W⊕X comportamentale**. Euristica: fa il **dump** della regione ogni volta che l'esecuzione vi entra.
- **BinUnpack** (CCS 2018): monitorare la memoria è costoso, quindi intercetta le **API chiamate tramite una IAT ricostruita**. L'intuizione è che a quel punto l'unpacking sia finito. Poi risale all'OEP. L'implementazione non è mai stata rilasciata.

### 4.2 Unpacking manuale: due strade

1. **Capire l'algoritmo e reimplementarlo**: scrivi un unpacker statico. Richiede molto tempo e, secondo il docente, non conviene, nemmeno con l'AI, sui packer reali.
2. **Lasciar lavorare lo stub e poi fare il dump della memoria** (approccio "greedy"): procedi per tentativi. Se fatto bene, basta **correggere il PE header** e **ricostruire la tabella degli import** per ottenere un eseguibile funzionante. **È l'approccio del corso.**

---

## 5. Trovare l'OEP (e la tail jump)

### 5.1 Ispezione manuale: indizi della tail jump

- È l'**ultima istruzione valida prima di un mucchio di byte spazzatura**.
- Il **target** del salto mostra **byte spazzatura** nel disassemblatore (staticamente lì non c'è ancora codice).
- Cerca salti con target **molto lontano** dall'indirizzo corrente. I salti normali codificano `if`/`else` e loop **dentro una funzione**: pochi byte di distanza. Le ottimizzazioni del compilatore (*tail call*) possono però saltare in altre funzioni.
- **Trucco IDA**: *Options → General → Number of opcode bytes* mostra gli opcode, così distingui i salti **short** (`EB xx`, ±127 byte, da scartare) da quelli **near/far** (`E9 xx xx xx xx`). Cerca le istruzioni con la ricerca testuale o con **Alt+↑/↓** sull'operando evidenziato.
- Gli **indirizzi delle sezioni** aiutano: un salto dalla sezione dello stub (ad esempio `UPX1`) a quella vuota (`UPX0`) è il candidato perfetto.
- Verifica le ipotesi con i **breakpoint**:
    - quante volte ti aspetti che scatti? La tail jump **una sola volta**. Un salto in un loop scatta molte volte, quindi non è lei;
    - al target, quando ci arrivi, deve **materializzarsi codice sensato**, come la sequenza di avvio di un programma (`push ebp; mov ebp, esp`, `GetVersion`, `GetCommandLine`…).

!!! esame "Software breakpoint sulla sorgente, hardware breakpoint sul target. Perché?"
    Un software breakpoint scrive **`0xCC`** in memoria. Se lo metti sul **target** (dove lo stub scriverà il codice decompresso), lo stub **lo sovrascrive** e il breakpoint non scatta mai. Se invece sopravvive, finisce **dentro il dump** come byte `CC` spurio. Sul target usa **sempre breakpoint hardware**, che non modificano la memoria. Sulla **sorgente** (codice dello stub) i software breakpoint vanno bene, salvo anti-debug.

### 5.2 Il trucco `pushad` / `popad` (breakpoint sullo stack)

Molti stub **salvano tutti i registri** all'inizio (`pusha`/`pushad`, che mette sullo stack gli 8 registri general purpose) e li **ripristinano** (`popa`/`popad`) poco prima della tail jump, per consegnare all'OEP lo stato iniziale dei registri.

1. Esegui in single-step le prime istruzioni dello stub, fino a dopo il `pushad`.
2. Nella vista Stack seleziona l'indirizzo appena scritto (il primo slot salvato) e metti un **memory breakpoint hardware in lettura/scrittura** (*Debugger → Breakpoints → Add breakpoint*).
3. Riprendi l'esecuzione: il breakpoint scatta quando il `popad` **rilegge** quei valori.
4. La **tail jump è a poche istruzioni di distanza**. A volte prima c'è un loop di pulizia che azzera lo stack: lascialo finire con un breakpoint dopo il loop.

Variante (sample-04, MPRESS): all'inizio c'è `pushad`, poi **`call $+5`** + `pop eax` per ottenere EIP. Il breakpoint va messo sulla **cima dello stack dopo il `pop eax`**.

### 5.3 Section hopping (trace over)

- Idea: fermare il debugger quando EIP **cambia sezione**, ignorando le chiamate a funzione (le API escono dalla sezione, ma ritornano). È come uno "step over per la memoria".
- In **IDA 8+**: breakpoint su un'istruzione, *Tracing → Instruction tracing* attivo, *Stop condition*: `get_segm_start(eip) != 0x404000` (la base della sezione dello stub, da trovare). Spesso va aumentato il numero massimo di operazioni.
- In **x32dbg**: *Trace Over* con condizione `mem.base(cip) != 00404000`.
- **Contro:**
    - è **lentissimo** (ogni istruzione viene fermata, valutata e loggata: circa 2000 istruzioni al secondo);
    - ci possono essere **più hop**;
    - il packer può usare **`call` che non ritornano** proprio per ingannare questo metodo.
- Funziona con i packer semplici come **UPX**. In generale **cercare la tail jump resta la strategia migliore**. Il trace salvato su file a volte è troncato per il buffering.

### 5.4 Altri indizi

- **Identifica i loop e seguili**: la tail jump spesso sta subito dopo l'ultimo loop di decompressione o di risoluzione degli import.
- **Traccia le chiamate a `GetProcAddress`**: se lo stub sta ricostruendo la IAT sei già avanti, ma manca ancora un po' prima della tail jump.
- **Traccia le funzioni usate all'avvio dei programmi** (`GetVersion`, `GetCommandLine`, `GetModuleHandle`) e poi **guarda all'indietro**.

!!! esempio "Lab06: i campioni (stesso programma, packer diversi)"
    | Campione | Packer | Note |
    |---|---|---|
    | **sample-01** | **UPX** | Sezioni `UPX0` (vuota, RWX, raw 0), `UPX1` (contiene stub ed entry point), `UPX2`. Pochi import (`LoadLibraryA`, `GetProcAddress`, `VirtualProtect`, `ExitProcess`). **Tail jump a `0x4054EC`** (`jmp` verso UPX0) → **OEP `0x401090`**. Funzionano sia la ricerca manuale sia pushad/popad sia section hopping |
    | **sample-02** | **FSG** | DIE non lo riconosce subito. La tail jump è un **salto condizionato**: viene preso solo quando la ricostruzione degli import è **finita** (se provi Scylla troppo presto: "IAT found, no imports"). Stesso OEP `0x401090` |
    | sample-03 | da riconoscere | Senza aiuti. *"Pro hint"*: se le due euristiche IAT di Scylla danno risultati diversi, confronta **dimensione della IAT e numero di import** trovati |
    | **sample-04** | **MPRESS** | Entropia vicina a 8. `pushad` + `call $+5`/`pop eax`. Il primo salto "lontano" (a `0x409719`) **non** è la tail jump: Scylla risponde "no IAT found", quindi il lavoro non è finito. La vera tail jump porta a **`0x401000`**. Il metodo del breakpoint sullo stack è il più rapido, il section hopping può ingannare |

    **Attenzione alla terminologia**: la **tail jump** è l'*istruzione* di salto (ad esempio a `0x4054EC`), l'**OEP** è la sua *destinazione* (`0x401090`). Il docente ha visto molti studenti confonderli all'esame.

---

## 6. Dump e ricostruzione di IAT e PE header

Un dump grezzo della memoria **non è eseguibile**: il PE header è ancora quello dello stub (rilanciandolo ripartirebbe lo stub) e gli import non sono dichiarati. Bisogna:

1. far puntare l'**entry point** nel PE header al **nuovo OEP**;
2. includere i **metadati corretti** (una INT valida), così che il loader di Windows possa ricostruire la IAT **dove il programma se l'aspetta**, come faceva lo stub.

### 6.1 ImpREC (Import Reconstructor)

È lo strumento storico, descritto nel libro.

- Vuole l'**RVA dell'OEP**, cioè l'indirizzo relativo alla base usata nel processo spacchettato. Esempio: OEP a `0x402323` con ImageBase `0x400000` → **RVA = `0x2323`**.
- **IAT Autosearch**: euristiche che localizzano la IAT riempita dallo stub.

### 6.2 Scylla (lo strumento del corso)

- Ampiamente usato, risolve i limiti di ImpREC. Una versione precompilata è inclusa in **x64dbg**. Si usa anche standalone.
- Come ImpREC, **si collega a un processo in esecuzione**: il campione **fermo all'OEP nel debugger**.

**Procedura** (con il debugger fermo sull'OEP):

1. Apri Scylla e collegati al **processo del campione**. Non a Scylla stesso, non a un altro processo: *"l'ho visto negli screenshot d'esame"*.
2. Inserisci l'**OEP** (indirizzo **completo**, ad esempio `00401090`: Scylla calcola da solo l'RVA). Scylla legge dal PE header l'EP dello stub: va sostituito.
3. **IAT Autosearch**, poi **Get Imports**: controlla la lista (✓ validi, ✗ **invalid**).
4. **Dump**: salva la memoria del processo su file (ad esempio `sample-01_dump.exe`).
5. **Fix Dump**: seleziona il dump e Scylla aggiunge la nuova sezione degli import e corregge l'EP (ad esempio `sample-01_dump_SCY.exe`).
6. **Valida**:
    - il file parte senza crash?
    - in IDA le chiamate API sono riconosciute per nome?
    - confronta con la versione di riferimento (`unpacked-01-02.exe`).

!!! nota "Scylla è fragile"
    Se fai troppi tentativi, **chiudilo e riaprilo**, eventualmente con una nuova sessione di debug. Prima del dump **rimuovi o disabilita i software breakpoint**, oppure usa solo breakpoint hardware: altrimenti i `0xCC` finiscono nel file.

### 6.3 Trappole nella ricostruzione di IAT e INT

*"Recuperare la IAT/INT originale è essenzialmente un'attività di hacking."*

- Alcune voci recuperate automaticamente possono essere **spurie** (marcate *invalid*): **ispezionale** prima di decidere se rimuoverle o correggerle.
- Import ricostruiti male impediscono al PE di caricarsi (il loader non trova un'API inesistente) o causano **crash** quando l'API mancante viene usata.
- Il loader usa **due tabelle**: alcuni packer **cancellano la INT originale** (con i nomi) dopo aver scritto gli indirizzi nella IAT, per ostacolare la ricostruzione.
- Se la ricostruzione automatica fallisce, l'analista ispeziona le chiamate e gli indirizzi risolti nel codice spacchettato e **ripara le tabelle a mano**: "questo indirizzo è `CreateFileA`, lo scrivo nella tabella".

---

## 7. Packing e offuscamento, e altre varianti

!!! esame "Domanda da colloquio (e da esame): packing o offuscamento?"
    - Il **packer** **ripristina il codice originale** per eseguirlo: è una trasformazione **reversibile**, il codice prima o poi compare in chiaro in memoria.
    - L'**offuscatore** trasforma la rappresentazione del codice **in modo permanente**: non si torna all'originale, come un testo riscritto.
    - Sono **ortogonali**, ma spesso **usati insieme**: gli *executable protector* (packing + offuscamento + anti-debug…) sono molto popolari tra gli autori di malware. *"Molti candidati sbagliano questa domanda ai colloqui."*

- L'unpacking è un processo **one-shot** solo nei packer semplici:
    - **più strati** di packing: si ripete la procedura per ogni strato;
    - packer **"shifting-decode-frame"**: rivelano **solo una piccola porzione di codice alla volta**, tipicamente **una pagina**. Quando serve codice non ancora decodificato scatta un'eccezione e il packer decodifica quella pagina. Le pagine non più necessarie vengono **ricifrate**. In memoria non c'è mai tutto il programma: è un incubo, ancora senza soluzioni efficaci generali.

---

## 8. Approfondimento: come lo stub ricostruisce la IAT

### Strategia 1: `LoadLibrary` + `GetProcAddress` per ogni import (la più semplice e comune)

1. dopo l'unpacking, **legge la INT originale**;
2. **carica ogni DLL** referenziata con `LoadLibrary`;
3. **risolve ogni funzione** con `GetProcAddress`;
4. **riempie la IAT** con gli indirizzi.

```c
// schema semplificato (risoluzione per nome)
PIMAGE_NT_HEADERS nt = /* NT headers alla base spacchettata */;
PIMAGE_DATA_DIRECTORY impDir =
    &nt->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT];
PIMAGE_IMPORT_DESCRIPTOR impDesc = base + impDir->VirtualAddress;

for (DWORD i = 0; impDesc[i].Characteristics; ++i) {          // una voce per DLL
    HMODULE hDll = LoadLibraryA(base + impDesc[i].Name);
    PIMAGE_THUNK_DATA pINT = base + impDesc[i].OriginalFirstThunk;  // nomi
    PIMAGE_THUNK_DATA pIAT = base + impDesc[i].FirstThunk;          // indirizzi
    while (pINT->u1.AddressOfData) {                           // una voce per API
        PIMAGE_IMPORT_BY_NAME pName = base + pINT->u1.AddressOfData; // {Hint, Name}
        pIAT->u1.Function = (DWORD)GetProcAddress(hDll, pName->Name);
        ++pINT; ++pIAT;                                        // percorse in parallelo
    }
}
```

**Pro**: non rivela nulla degli import originali. **Contro**: **molte chiamate a `LoadLibrary`** su DLL diverse **allertano gli antivirus**, perché i programmi normali non lo fanno.

### Le quattro strategie a confronto

| # | Strategia | Cosa vede l'analisi statica | Pro | Contro |
|---|---|---|---|---|
| 1 | Importa solo `LoadLibrary` + `GetProcAddress`, risolve tutto da sé | Solo le due API | Nasconde gli import | Molti `LoadLibrary` → **alert AV** |
| 2 | **Lascia intatta la IAT originale** (la risolve il loader) | **Tutti gli import originali** | Stub semplice, nessun alert AV | **Niente stealth**: gli import rivelano le capacità, ed è possibile il fingerprint con **imphash** |
| 3 | **Una funzione importata per DLL** nella IAT/INT originale | Una funzione per libreria, quindi **l'elenco delle DLL** (ad esempio crypt32, ws2_32 → crypto e rete) | Il loader carica le DLL: niente `LoadLibrary` (si usa `GetModuleHandle`). Si può usare un `GetProcAddress` custom. **Il miglior compromesso** secondo il docente | Rivela quali DLL si usano |
| 4 | **Nessun import**: trova `LoadLibrary`/`GetProcAddress` in memoria | Nulla | Massimo stealth | Trova **kernel32** in memoria (sempre caricata: PEB via `fs:[30h]` → lista dei moduli) e ne analizza la **export table**, come fa lo shellcode. Stub più complesso. Restano i molti `LoadLibrary` che allertano gli AV |

---

## 9. Patching di codice in IDA (dal lab su DudeLocker)

Quando un controllo ambientale blocca il malware (ad esempio DudeLocker esige la cartella `Briefcase` sul Desktop e un certo **seriale del volume**):

- **Prima scelta: adattare l'ambiente** quando è facile (creare la cartella, cambiare il seriale con un'utility tipo *VolumeID*).
- Altrimenti **patch del codice**: *Edit → Patch program → Assemble*.
    - Lo spazio è **limitato** ai byte dell'istruzione originale. Lavora nella **vista flat**, per vedere cosa succede ai byte successivi.
    - L'assembler di IDA vuole **numeri**, non i nomi simbolici: `[ebp-4]`, non `[ebp+var_4]`.
    - Esempio dal lab: trasformare il `cmp` con la costante del seriale in un **`mov`** che carica il valore atteso, oppure riempire di `nop` un salto. Così EAX contiene il valore giusto qualunque cosa abbia restituito l'API.
- *Edit → Patch program → Patched bytes* elenca le modifiche. *Apply patches to input file* (con **backup**) le scrive sul file.

---

## Formule, sintassi e schemi chiave

```
Packed:   EP → [unpacking stub] → (1) decomprime/decifra in memoria
                                  (2) ricostruisce la IAT (LoadLibrary/GetProcAddress)
                                  (3) tail jump  ──►  OEP (codice originale)

Unpacking manuale:
  trova OEP (tail jump | pushad→HW mem BP→popad | section hop | GetProcAddress/GetVersion)
  → debugger fermo all'OEP → Scylla: attach, OEP, IAT Autosearch, Get Imports
  → Dump → Fix Dump → valida (si avvia? API visibili in IDA?)

RVA(OEP) = OEP − ImageBase      (ad esempio 0x402323 − 0x400000 = 0x2323)
```

| Indicatori di packing | Pochi import (LoadLibrary/GetProcAddress) · poco codice in IDA · nomi `UPX0`/`.MPRESS1` · raw = 0 e virtual > 0 · entropia ~8 · EP non nella prima sezione · sezioni RWX |
|---|---|
| **Tail jump** | `jmp`/`call`/`push+ret`/`jcc`/`NtContinue` · target lontano · target con byte spazzatura · seguita da spazzatura · scatta una volta sola |
| **Breakpoint** | software sulla sorgente, **hardware sul target** (gli `0xCC` vengono sovrascritti o finiscono nel dump) |
| **Strategie IAT** | 1 LL+GPA · 2 IAT intatta (imphash) · 3 una API per DLL + GetModuleHandle · 4 nessun import (kernel32 via PEB) |
| **Packing e offuscamento** | reversibile e permanente · ortogonali · spesso combinati (protector) |

---

## Domande di autoverifica

1. Descrivi i passi del **loader di Windows** e quali di questi rifà l'**unpacking stub**. Cos'è l'**OEP** e che differenza c'è tra **tail jump** e OEP?
2. Elenca almeno **cinque indicatori** di un eseguibile packed e spiega perché nessuno va considerato da solo. Come interpreti una sezione con raw size 3000 e virtual size 4096, e una con raw size 0 e virtual size 16 KB?
3. Illustra tre metodi per **localizzare la tail jump** (ispezione manuale, `pushad`/`popad` con memory breakpoint, section hopping), con vantaggi e limiti di ciascuno. Perché sul target conviene un breakpoint **hardware**?
4. Spiega il ruolo di **INT** e **IAT** e descrivi la procedura con **Scylla** (attach, OEP, IAT Autosearch, Get Imports, Dump, Fix Dump). Quali problemi possono emergere (voci *invalid*, INT cancellata) e come si risolvono?
5. Confronta le **quattro strategie** con cui uno stub può risolvere gli import (stealth, rischio di alert AV, imphash). Qual è la differenza tra **packing** e **offuscamento**, e cosa sono i packer **shifting-decode-frame**?
