# Capitolo 1 — Introduzione al corso e Assembly x86

<p class="footer-src">Fonti: slide <em>01-Intro</em> e <em>02-Assembly</em> · Lezioni del 25/09 (Introduction + x86 assembly) e del 06/10 (x86 assembly, con hands-on in IDA) · Prof. D. C. D'Elia</p>

## Panoramica dell'argomento

Il corso insegna ad **analizzare software malevolo per Windows**: capire cosa fa un campione, come lo fa e come si nasconde. La maggior parte dei malware è distribuita come **codice binario nativo**, quindi alla fine l'unica "verità" è ciò che la CPU esegue, cioè **istruzioni assembly x86**. Questo primo capitolo dà il quadro generale (cos'è un malware, quali comportamenti aspettarsi, il modello della *kill chain*) e poi un **corso accelerato di lettura** dell'assembly x86 a 32 bit con sintassi Intel. È la lingua che ti serve per tutta l'analisi statica e dinamica avanzata.

---

## 1. Informazioni sul corso e sull'esame

| Voce | Dettaglio |
|---|---|
| Corsi | **MAIF** – Malware Analysis and Incident Forensics (9 CFU, Cybersecurity) · **MA** – Malware Analysis (6 CFU, Engineering in CS) |
| Docenti | Daniele Cono D'Elia, Leonardo Querzoni (co-docenza su tutti i 9 CFU) |
| Testo di riferimento | Sikorski & Honig, *Practical Malware Analysis* (No Starch Press). È datato negli strumenti, ma i **principi sono invariati** |
| Materiale | Slide, registrazioni, esercizi su Classroom. Secondo il docente sono *"more than enough"* per prendere un voto alto |
| VM | Windows 10 volutamente **non aggiornato**, senza Defender e con gli update disabilitati. **Non usarla per altro.** Si consiglia di fare uno **snapshot pulito** |

### Formato d'esame

1. **Prova pratica (MAIF e MA)**: fino a ~3 ore. Ricevi un **campione sintetico** creato dai docenti (ogni volta con tecniche e comportamenti diversi) e devi analizzarlo rispondendo a domande specifiche. **Determina il voto** (18–30).
2. **Questionario (solo MAIF)**: domande **Vero/Falso**, obbligatorio ma **pass/fail**, non fa media.

Le due parti si possono superare in appelli diversi e il risultato positivo resta valido, **purché** l'altra parte sia stata affrontata seriamente. Un report vuoto viene considerato un tentativo di aggirare le regole.

!!! esame "Cosa ha sottolineato il docente"
    - Durante l'esame il campione può **cambiarti lo sfondo o mostrare messaggi**: è il segno che hai fatto progressi. Tieni pronto lo snapshot per ripristinare la VM.
    - **Non fidarti ciecamente dei decompilatori.** Negli esami vede spesso *"wonderful hallucinations"* di studenti che hanno copiato l'output del decompilatore senza verificarlo sull'assembly.
    - Il corso insegna a **leggere** assembly, non a scriverlo.

### Obiettivi di apprendimento

- Capire le caratteristiche di base di un **cyber attack**.
- Conoscere la **struttura di un campione** di malware.
- Fare analisi **statica e dinamica di base** (strumenti automatici) e **avanzata** (reverse engineering manuale e debugging).
- Capire gli ostacoli posti dalle tecniche di **anti-analysis**.
- *(solo MAIF)* Concetti di **Threat Intelligence** ed estrazione di **IoC** (*Indicators of Compromise*) dagli incidenti.

Il focus è su **Windows**: è la piattaforma con più malware e quello più **sofisticato** (offuscamenti molto più forti rispetto a IoT o, in gran parte, mobile). I **metodi** però sono generali: debugger, sandbox e analisi statica esistono per ogni piattaforma.

!!! nota "Disclaimer etico"
    Le tecniche che impari a riconoscere sono quelle usate per **costruire** malware. Sviluppare e diffondere malware è reato. Se trovi vulnerabilità segui la **responsible disclosure**: contatti il vendor, non vai a vantartene su un forum. Inoltre analizzare malware reale è **pericoloso** e richiede macchine dedicate, da ripristinare a uno stato pulito ogni volta. I campioni del corso sono innocui (al massimo "prank").

---

## 2. Che cos'è il malware e perché è rilevante

**Malware** = *malicious software*, software progettato per **arrecare danno**. È l'arma principale dei cyber attack. Storicamente esisteva anche prima degli attacchi mirati: c'erano virus scritti "per divertimento".

### Casi storici visti a lezione (evoluzione della minaccia)

| Anno | Evento | Lezione da ricordare |
|---|---|---|
| 2016 | **Yahoo** data breach (~500 milioni di account), attribuito ad attori **state-sponsored** | Conflitto tra costi della sicurezza e scelte di business |
| 2017 | **Equifax**: dati di oltre 160 milioni di persone esposti tramite una **vulnerabilità nota non patchata**; un audit interno del 2015 l'aveva già segnalata | Il problema non è tecnico ma organizzativo |
| 2016–17 | **Shadow Brokers** mettono all'asta e poi pubblicano (14/4/2017) un arsenale attribuito all'**Equation Group** (presunto legame con l'NSA), con diversi **0-day** | Strumenti da stato-nazione finiscono nelle mani di chiunque |
| 2017 | **WannaCry** si diffonde con l'exploit **EternalBlue** (SMB), preso dal leak. Colpisce anche ospedali del Regno Unito | Diffusione rapidissima ma design poco curato: un **kill-switch** basato su un dominio, una volta registrato, ne ha fermato la propagazione |
| 2019– | **LockBit**: **Ransomware-as-a-Service**, giunto alla terza versione | Modello di business: **tripla estorsione** (cifratura, minaccia di pubblicare i dati, pressione su terze parti), *bug bounty* e *customer care* |

!!! semplice "In parole semplici"
    L'evoluzione va da "rubo dati" a "vendo il ransomware come servizio cloud". Tecnologie avanzatissime sono ormai alla portata di qualunque criminale con un budget, e oggi anche dell'AI generativa. Il mercato della malware analysis è cresciuto di circa 4–5 volte dal 2017: c'è richiesta di specialisti.

---

## 3. Anatomia di un attacco: la Cyber Kill Chain

Modello di **Lockheed Martin**, preso in prestito dal gergo militare. Descrive le fasi con cui un attaccante porta a termine un'intrusione. È utile soprattutto per **comunicare** tra tecnici e non tecnici.

| # | Fase | Significato |
|---|---|---|
| 1 | **Reconnaissance** | Esplorare il bersaglio: software vulnerabile, persone da colpire con social engineering o phishing |
| 2 | **Weaponization** | Trasformare la debolezza in un'arma, ad esempio concatenando più vulnerabilità in un exploit |
| 3 | **Delivery** | Recapitare l'arma: email di phishing, chiavetta USB… |
| 4 | **Exploitation** | Ottenere un *foothold* nel sistema, eventualmente con privilege escalation o bypass dell'UAC |
| 5 | **Persistence** | Sopravvivere a reboot e cambiamenti |
| 6 | **Callback** | Contattare l'attaccante (beaconing / C2) |
| 7 | **Data exfiltration** | Portare fuori i dati |
| 8 | **Lateral spread** | Muoversi verso altre macchine della rete |

Il corso si concentra sulle fasi dalla **Exploitation in poi** (soprattutto 5–8), cioè su quello che il malware fa una volta entrato. Il modello è approfondito nel capitolo sulla Kill Chain (parte MAIF).

---

## 4. Comportamenti attesi di un malware

Quando analizzi un campione, queste sono le "famiglie" di comportamento da cercare.

### 4.1 Persistence

Il malware **si installa** nel sistema e garantisce di **sopravvivere** a reboot, crash e altri cambiamenti. Per farlo di solito **modifica la configurazione del sistema operativo**: dalla semplice icona in *Startup* a tecniche più nascoste che coinvolgono librerie, percorsi e chiavi di registro. Spesso queste modifiche sono **nascoste**.

> *Esempio dal docente:* hai impiegato mesi per entrare in una macchina, poi va via la corrente o qualcuno rovescia il caffè sulla tastiera. Senza persistence perdi tutto.

### 4.2 Uniqueness (single-instance)

Controlli all'avvio garantiscono che giri **una sola copia**. Più istanze concorrenti sono inutili o addirittura **dannose per il malware stesso**: si pensi a due ransomware che competono per gli stessi file, con il rischio di cifrarli due volte. Se trova un'istanza già attiva, il campione termina oppure si limita ad **aggiornarla**. Tipicamente si usa un *mutex* o un controllo equivalente.

### 4.3 Targeting

Alcuni malware colpiscono **solo bersagli specifici** e verificano di essere sulla macchina giusta controllando:

- informazioni di **regione e lingua** (classico dei *banking trojan*);
- caratteristiche **HW/SW** (ad esempio un modello di CPU acquistato da un ente governativo);
- presenza di **configurazioni, dispositivi esterni, documenti noti**…

Se non è sulla vittima giusta può terminare, comportarsi in modo benigno o perfino **fingersi un altro malware** più banale per non attirare analisi.

!!! esempio "Caso reale citato a lezione"
    Il docente ha analizzato un malware bancario (**Retefe**) che si attivava solo in **Svizzera** e solo con **layout di tastiera francese**, per colpire le banche della Svizzera francofona.

### 4.4 Obfuscation & evasion

Il malware cerca di **nascondere la propria presenza e i propri effetti**:

- **offusca il codice** per eliminare indizi evidenti della sua natura malevola (stringhe, firme);
- **inietta codice** in altri processi per nascondere la sua vera identità (vedi capitolo *Code Injection*);
- usa tecniche per **ostacolare l'analisi** (anti-debug, anti-VM, *packing*: vedi capitoli *Evasion* e *Packing*).

L'obiettivo tipico è **restare nascosto il più a lungo possibile**. **Eccezione: il ransomware.** Deve essere **veloce** e cifrare quanti più file possibile prima di essere fermato, e comunque prima o poi si rivela da solo chiedendo il riscatto.

!!! semplice "Perché offuscare?"
    Se l'analista capisce *come* lavora il malware, può scrivere una **firma** (ad esempio "se trovi questa stringa, è quel malware") o, per un ransomware, un **decryptor**. L'offuscamento non rende l'analisi impossibile: con tempo e competenze infinite si arriva in fondo. Serve a **scoraggiare e rallentare**.

### 4.5 Fingerprinting & beaconing

Il malware **raccoglie informazioni** sul sistema infetto (modello, regione, IP, username, processi…) e le invia a un server remoto dell'attaccante per **notificare** la nuova vittima. Questa fase si chiama **beaconing**.

### 4.6 Communication (Command & Control)

Il malware comunica con server **C2 / C&C** per:

- **ricevere istruzioni e comandi** (ad esempio i *RAT*, Remote Access Trojan, che funzionano come un software di desktop remoto ma su migliaia di vittime);
- **aggiornare** i propri componenti;
- **esfiltrare dati**.

I canali sono estremamente vari:

| Canale | Idea |
|---|---|
| **Link diretti** | Connessione HTTP/SSH/custom verso un IP |
| **Cloud storage** | L'attaccante deposita comandi in una cartella online e il malware li legge. Il difensore non vede con chi si comunica davvero |
| **Social network** | Tweet o commenti da account fake usati come canale bidirezionale |
| **Servizi di rete (DNS)** | Dati codificati in query DNS verso domini inesistenti (sembrano errori di battitura) |

Spesso i dati scambiati sono **offuscati**. I dettagli sono nel capitolo *Network communications*.

---

## 5. Perché l'assembly: analizzare codice binario

La maggior parte del malware è **codice nativo compilato**, eseguito senza interprete o VM (a differenza degli script offuscati). Non serve fare reverse dell'intero campione: **solo alcune porzioni richiedono analisi istruzione per istruzione**.

**Fatto chiave:** il codice malevolo non assomiglia al codice generato da un compilatore (`malicious code ≉ compiler-generated code`) perché presenta:

- **offuscamento** di control flow e data flow;
- **semantica sottile**: ad esempio un salto **nel mezzo di un'altra istruzione**;
- sequenze **scritte a mano**, come gli algoritmi di *API hashing*;
- **codice auto-modificante** (*self-modifying code*);
- altri **decoy** (esche).

!!! semplice "L'analogia del libro"
    Su x86 le istruzioni hanno lunghezza variabile e l'interpretazione di ogni byte dipende da dove hai iniziato a leggere. È come un libro **senza spazi**: se inizi a leggere da metà parola ottieni frasi completamente diverse. Il malware può saltare "a metà parola" e far vedere al disassemblatore un testo diverso da quello che la CPU esegue davvero.

### Decompilatori: utili ma imperfetti

I decompilatori (**Ghidra**, **Hex-Rays** in IDA) provano a ricostruire una rappresentazione C-like. I loro limiti sono strutturali:

- la compilazione **perde informazioni**: **nomi** di variabili e funzioni, **tipi** (per la CPU "la memoria è memoria"), strutture;
- decompilare codice **offuscato** produce un sorgente **offuscato**;
- esistono tecniche **anti-decompilazione**. Ad esempio, usare ESP come registro dati rompe le analisi che assumono che ESP punti sempre allo stack.

Restano comunque molto utili ai professionisti per **riconoscere pattern** (ad esempio 8 istruzioni che costruiscono una stringa carattere per carattere sullo stack). La regola è: **usali per velocizzare, verifica sull'assembly.** Nel corso vengono introdotti solo dopo qualche settimana.

---

## 6. CPU, ISA e architettura x86

### 6.1 Instruction Set Architecture (ISA)

L'**ISA** è il **modello astratto** di ciò che un programmatore deve sapere per programmare la macchina: registri disponibili, istruzioni, codifiche. Fa da **contratto/interfaccia** tra software e hardware:

- l'hardware può implementare internamente i registri come vuole, purché rispetti il contratto;
- il programmatore o il compilatore produce assembly conforme e l'**assembler** lo codifica nel formato binario (opcode e operandi) che la CPU capisce.

### 6.2 x86, IA-32, x64

- **x86** è l'ISA definita da Intel per l'8086 (1976–78). Le estensioni successive hanno mantenuto la **retrocompatibilità** (16 → 32 → 64 bit).
- **x86 a 32 bit = IA-32**. **x86-64 = x64** è il successore a 64 bit.
- **La maggior parte del malware per Windows è ancora a 32 bit.** Ci sono macchine o OS ancora a 32 bit, ma soprattutto il sottosistema **WoW64** (*Windows on Windows 64*), che permette di eseguire codice a 32 bit su Windows a 64 bit, offre **molte opportunità per tecniche evasive**.

!!! esame "Nota del docente"
    Quello che impari su x86 a 32 bit basta: per passare a x64 servono circa 45 minuti di differenze (più registri, convenzioni di chiamata diverse). Ci sarà una lezione dedicata.

### 6.3 Word size e tipi di dato

La **word size** è l'unità di dato "naturale" della CPU: per x86 è **32 bit**. Per **retrocompatibilità**, però, nella terminologia delle istruzioni:

| Tipo | Dimensione |
|---|---|
| **byte** | 8 bit |
| **word** | **16 bit** (eredità dell'8086) |
| **dword** (*double word*) | 32 bit, la dimensione più usata nel corso |
| **qword** (*quad word*) | 64 bit (x64) |

Con 16 bit indirizzi solo $2^{16} = 65\,536$ byte. Con 32 bit si arriva a $2^{32}$ byte $= 4$ GB.

### 6.4 Endianness

La memoria è sempre indirizzata **a byte**. L'**endianness** stabilisce in che ordine si scrivono in memoria i byte di un valore multi-byte.

Esempio: la dword `0xABADCAFE` scritta all'indirizzo `0x1000`.

| Indirizzo | `0x1000` | `0x1001` | `0x1002` | `0x1003` |
|---|---|---|---|---|
| **Big Endian** (MSB prima) | AB | AD | CA | FE |
| **Little Endian** (LSB prima) — **x86** | **FE** | **CA** | **AD** | **AB** |

!!! semplice "Attenzione"
    Si invertono i **byte** (a coppie di cifre esadecimali), **non** le singole cifre: `FE` resta `FE`, non diventa `EF`. Inoltre l'endianness riguarda **solo la memoria**: i **registri** non hanno endianness, e il debugger te li mostra nel verso "umano". In un dump di memoria, invece, i numeri appaiono "al contrario".

### 6.5 Registri

Le variabili sono molte, i registri pochi. I registri sono celle **velocissime** dentro la CPU.

- **General-Purpose Registers (GPR)**: contengono dati o indirizzi. Su x86 sono **8, a 32 bit**.
- **Status register (EFLAGS)**: bit impostati dalla CPU dopo ogni istruzione (overflow, zero, segno…).
- **Program counter (EIP)**: indirizzo dell'istruzione corrente.
- **EIP ed EFLAGS non sono accessibili direttamente** in lettura o scrittura come gli altri registri.

| Registro | Uso tipico |
|---|---|
| `EAX` | Accumulatore, **valore di ritorno** delle funzioni |
| `EBX` | Base, uso generale |
| `ECX` | **Contatore** (loop, `rep`) |
| `EDX` | Dati, usato con EAX in moltiplicazioni e divisioni |
| `ESI` | *Source index* (sorgente nelle operazioni su buffer) |
| `EDI` | *Destination index* (destinazione nelle operazioni su buffer) |
| `ESP` | **Stack pointer**, punta alla cima dello stack. **Di fatto riservato** |
| `EBP` | **Base/frame pointer**. Spesso posto uguale a ESP all'inizio di una funzione, altrimenti è libero |

**Sotto-registri** (solo per A, B, C, D):

```
EAX (32 bit) = [ 16 bit alti, non accessibili da soli | AX (16 bit) ]
AX           = [ AH (8 bit alti) | AL (8 bit bassi) ]
```

- Prefisso **E** = *extended*, 32 bit. Senza E si usano i 16 bit bassi (`AX`, `SI`, `BP`…). Su x64 diventa **R** (`RAX`).
- `AL`/`AH`, `BL`/`BH`, `CL`/`CH`, `DL`/`DH` sono i due byte bassi.
- I 16 bit **alti** di EAX non si possono toccare da soli.

!!! semplice "In parole semplici"
    In pratica hai solo **6–7 registri liberi**: ESP è sempre occupato dallo stack, ed EBP spesso fa da frame pointer, salvo compilazione ottimizzata. Per questo il codice usa tanto lo stack per salvare valori temporanei (*spilling*).

### 6.6 Ciclo di istruzione: fetch-decode-execute

1. **Fetch**: la CPU legge l'istruzione all'indirizzo contenuto in EIP.
2. **Decode**: l'unità di controllo ne determina il significato.
3. **Execute**: esegue il calcolo (ALU) o lo spostamento di dati.
4. EIP avanza all'istruzione **adiacente**, a meno che l'istruzione corrente non abbia alterato il flusso (jump, call, ret).

Le istruzioni sono **a lunghezza variabile (1–15 byte)** e sono memorizzate consecutivamente insieme agli eventuali **operandi immediati**. I registri operandi sono invece codificati **dentro l'opcode**:

```
b8 01 00 00 00    mov eax, 0x1     ; B8 = "mov in EAX", poi 1 in little endian
bf 01 00 00 00    mov edi, 0x1     ; BF = "mov in EDI": cambia l'opcode, non un operando
```

### 6.7 Mappa di memoria di un processo Windows a 32 bit

```
0x00000000  ┌──────────────────────────────┐
            │ Stack del thread principale  │  ← cresce verso indirizzi BASSI
            │ Heap                         │
0x00400000  │ Program image (PE header,    │  ← base tipica degli EXE
            │  .text, .rdata, .data, .rsrc)│
            │ Spazio per stack/heap di     │
            │  altri thread                │
            │ DLL                          │
0x7FFDE000  │ TEB, PEB, shared user page   │  ← indirizzi fissi
0x7FFFFFFF  └──────────────────────────────┘
0x80000000 – 0xFFFFFFFF : kernel (non accessibile dai programmi utente)
```

- **2 GB bassi** per lo user space, **2 GB alti** per il kernel. Su Windows esiste un'opzione di boot per fare 3 GB + 1 GB.
- **Program image** = header PE, `.text` (codice), `.rdata` (dati in sola lettura, ad esempio le costanti stringa), `.data` (globali), `.rsrc` (risorse).
- **Stack e heap crescono in direzioni opposte.** Lo stack cresce verso **indirizzi più bassi**.
- **TEB** (*Thread Environment Block*) e **PEB** (*Process Environment Block*) si trovano a indirizzi noti. Il malware li usa spesso per trovare le DLL caricate senza chiamare API.

### 6.8 Protezione della memoria

- La **paginazione** determina se un indirizzo è valido e applica i permessi **R/W/X** per regione. Le pagine del kernel sono accessibili solo dal codice kernel.
- Mitigazioni del sistema operativo contro lo sfruttamento delle vulnerabilità:
  - **DEP** (*Data Execution Prevention*): la memoria dati non è eseguibile;
  - **ASLR** (*Address Space Layout Randomization*): gli indirizzi di base sono randomizzati;
  - randomizzazione dell'heap e altre protezioni su Windows 10+.

Queste protezioni torneranno in *Shellcode + ROP*.

---

## 7. Modalità di indirizzamento

Un'istruzione può avere **al più un operando in memoria**. L'indirizzo effettivo può combinare immediati e registri:

$$
\text{EA} = \text{base} + \text{index} \times \text{scale} + \text{displacement}, \qquad \text{scale} \in \{1, 2, 4, 8\}
$$

| Modalità | Sintassi Intel |
|---|---|
| Immediato (assoluto) | `mov eax, [0x1000]` |
| Registro | `mov eax, [esi]` |
| Registro + offset | `mov eax, [esp-8]` |
| Registro × larghezza + offset | `mov eax, [ebx*4+0xff]` |
| Base + Registro × larghezza + offset | `mov eax, [edx+ebx*4+8]` |

Le **parentesi quadre** indicano **dereferenziazione**: "vai a quell'indirizzo e leggi o scrivi il contenuto".

---

## 8. Istruzioni di base

I programmi contengono tre famiglie di istruzioni: **movimento dati**, **aritmetico-logiche**, **controllo di flusso**.

### 8.1 Movimento dati

- `mov dest, src`: copia da {registro, memoria, immediato} a {registro, memoria}. Non si può fare memoria → memoria.
- `push src` / `pop dest`: manipolazione dello stack (vedi §10).

### 8.2 Aritmetica

| Istruzione | Effetto |
|---|---|
| `add dest, src` | `dest += src` |
| `sub dest, src` | `dest -= src` |
| `inc dest` | `++dest` |
| `dec dest` | `--dest` |
| `not dest` | complemento a 1 |
| `neg dest` | complemento a 2 (cambio segno) |

Sono importanti per il calcolo di offset e indirizzi di funzione, per la modifica dello stack pointer e per aggiornare EFLAGS.

### 8.3 Logica (bit a bit)

`and`, `or`, `xor dest, src`.

- **`xor eax, eax`** è l'idioma classico per **azzerare** un registro.
- Si usano per estrarre bit, verificare condizioni e **offuscare** (lo XOR è il "cifrario" più comune nel malware).
- ⚠️ Sono operazioni **bit a bit**: `&&` e `||` del C hanno una semantica diversa (cortocircuito).

### 8.4 Shift e rotazioni

| Istruzione | Significato |
|---|---|
| `shr` / `shl` | shift **logico** (unsigned) a destra/sinistra |
| `sar` / `sal` | shift **aritmetico** (signed: preserva il segno) |
| `ror` / `rol` | **rotazione** (i bit che escono rientrano dall'altro lato) |
| `rcr` / `rcl` | rotazione attraverso il **carry flag** |

Se `src` è assente, vale 1. `ror`/`rol` sono tipici degli **algoritmi di hashing delle API** usati dal malware (ad esempio ROR-13).

---

## 9. Controllo di flusso

Tre meccanismi:

1. **salto incondizionato**: EIP viene sostituito con un indirizzo;
2. **salto condizionato**: EIP viene sostituito solo se certi bit di EFLAGS soddisfano una condizione;
3. **chiamate e ritorni di funzione**: salti incondizionati "speciali".

Nell'assembly le posizioni del codice si annotano con **label**.

### 9.1 Salto incondizionato: `jmp`

La destinazione può essere:

- un **offset relativo** all'EIP corrente (`jmp L`, `jmp 0x4`);
- un **indirizzo assoluto** in un registro o in memoria (`jmp eax`, `jmp [eax]`): questo è un **salto indiretto**, risolto solo a runtime.

Gli offset relativi si calcolano dall'indirizzo dell'istruzione **successiva** al jmp (*"7+5=c"* sulla slide: indirizzo 7, istruzione di 5 byte, quindi base 0xC).

### 9.2 Flag di EFLAGS

| Flag | Impostato quando… |
|---|---|
| **ZF** (Zero) | il risultato è zero |
| **SF** (Sign) | il risultato è negativo |
| **CF** (Carry) | c'è un errore in aritmetica **unsigned** (riporto o prestito) |
| **OF** (Overflow) | c'è un errore in aritmetica **signed** |

### 9.3 `cmp` e `test`

- **`cmp D, S`** calcola `D − S` **senza salvare il risultato** e imposta i flag.
- **`test D, S`** calcola `D AND S` **senza salvare il risultato**. Idioma: `test eax, eax` seguito da `jz` significa "salta se EAX == 0".
- Il malware (e anche i compilatori ottimizzanti) non usa solo `cmp`/`test`: ad esempio `dec ecx` seguito da `jz` sfrutta il fatto che `dec` imposta già ZF.

### 9.4 Salti condizionati (`jcc`)

Dopo `cmp D, S`:

| Salta se… | Istruzione | Negazione |
|---|---|---|
| D == S | `je` / `jz` | `jne` / `jnz` |
| D > S (signed) | `jg` / `jnle` | `jng` / `jle` |
| D ≥ S (signed) | `jge` / `jnl` | `jnge` / `jl` |
| D > S (**unsigned**) | `ja` / `jnbe` | `jna` / `jbe` |
| D ≥ S (**unsigned**) | `jae` / `jnb` | `jnae` / `jb` |

!!! semplice "Trucco mnemonico"
    **G**reater/**L**ess per i numeri **con segno**, **A**bove/**B**elow per quelli **senza segno**. I `jcc` accettano solo **offset**, non indirizzi assoluti.

### 9.5 Riconoscere i costrutti di alto livello (dall'hands-on)

- **Loop**: un `cmp` seguito da un salto condizionato il cui target **torna indietro** (*back edge*). Una variabile incrementata a ogni giro è il **contatore**, quella confrontata è il **limite**.
- Un `for` può essere compilato come un `do-while`: prima il corpo, poi il controllo in fondo, con un salto iniziale al controllo. La vista a grafo di IDA può rendere gli archi in modo fuorviante; la **vista flat** chiarisce.

---

## 10. Funzioni, stack e stack frame

### 10.1 Il concetto

Per la CPU le funzioni **non esistono**: sono un'astrazione per gli umani. Il codice è disposto in memoria **senza separatori**, e un avversario può **rimescolarne la disposizione** rendendo difficile trovare i confini delle funzioni.

Una funzione:

- non deve sovrascrivere i registri in uso dal chiamante;
- usa lo **stack** per salvare valori (*spill*) e per le variabili locali.

Lo stack è diviso in **frame**, uno per ogni funzione attiva. Un frame contiene di solito:

- gli **argomenti** della chiamata;
- le **variabili locali** e altro spazio di appoggio;
- l'**indirizzo di ritorno** (dove riprendere l'esecuzione nel chiamante).

### 10.2 `push` e `pop`

- **`push src`**: prima **sottrae 4** a ESP (lo stack cresce verso il basso), poi scrive `src` in `[ESP]`.
- **`pop dest`**: prima **legge** `[ESP]` in `dest`, poi **somma 4** a ESP.

Equivalenze:

```nasm
push ebp        ≡   sub esp, 4
                    mov [esp], ebp

pop edx         ≡   mov edx, [esp]
                    add esp, 4
```

Tutto ciò che sta **sotto** ESP (a indirizzi più bassi) è considerato **dato non valido** (*stale*), anche se fisicamente è ancora in memoria.

!!! esempio "Spilling di un registro"
    Non hai registri liberi ma vuoi fare `EDX += EBX − ECX`:
    ```nasm
    push eax          ; parcheggio EAX sullo stack
    mov  eax, ebx
    sub  eax, ecx
    add  edx, eax
    pop  eax          ; ripristino EAX
    ```

!!! esame "Ordine inverso!"
    Se salvi `push esi` e poi `push ebx`, devi ripristinare con **`pop ebx`** e poi **`pop esi`**: lo stack è LIFO. Se l'ordine fosse lo stesso, i valori finirebbero scambiati. Il docente lo ha chiesto in aula.

### 10.3 Base pointer (EBP) e variabili locali

**Prologo** standard:

```nasm
push ebp          ; salvo l'EBP del chiamante
mov  ebp, esp     ; EBP = "ancora" fissa per tutta la funzione
sub  esp, 8       ; spazio per 2 variabili locali da 4 byte
```

ESP è un **bersaglio mobile** (cambia con push, pop e sub), mentre EBP resta fisso. Quindi:

- **`[EBP − n]`** → **variabili locali** (indirizzi più bassi di EBP);
- **`[EBP + n]`** → **argomenti** (indirizzi più alti: oltre l'EBP salvato e l'indirizzo di ritorno).

Esempio dalle slide: dopo `sub esp, 8`, `mov [ebp-8], 0x1111` e `mov [ebp-4], 0xABADCAFE` scrivono le due variabili locali.

Con le **ottimizzazioni** il compilatore può non usare EBP come frame pointer (per avere un registro in più) e indirizzare tutto con **`[ESP + n]`**. Spesso fa una sola grande `sub esp, N` all'inizio, che copre anche lo spazio per gli argomenti delle chiamate successive. In quel caso gli argomenti si scrivono con `mov [esp], …` e `mov [esp+4], …` invece che con `push`.

### 10.4 `call` e `ret`

- **`call target`**: fa **push dell'indirizzo di ritorno** (l'istruzione successiva alla call) e poi salta a `target`.
- **`ret`**: fa **pop** dell'indirizzo in cima allo stack in **EIP** e lì riprende l'esecuzione.
- **`ret N`**: come `ret`, ma poi somma **N** a ESP per eliminare gli argomenti. Lo stack pointer avanza in totale di N+4 byte, cioè N più l'indirizzo di ritorno.

Terminologia: **caller** = chi chiama, **callee** = la funzione chiamata.

!!! semplice "In parole semplici"
    `call` è come dire *"segnati dove sei arrivato (sullo stack) e vai di là"*. `ret` è *"riprendi il segnalibro e torna lì"*. Il malware a volte non usa `call`/`ret` in modo standard, proprio per confondere l'analisi.

---

## 11. Calling conventions

Le convenzioni di chiamata (parte dell'**ABI**, *Application Binary Interface*) stabiliscono:

1. **come si passano i parametri** (registri o stack) e **in che ordine**;
2. **quali registri il callee deve preservare** per il caller;
3. **chi riallinea ESP** (chi "pulisce" gli argomenti) dopo il ritorno.

Il malware può usare **convenzioni custom** per le funzioni interne (così l'analista deve dedurre le regole da zero), ma **deve seguire quelle standard per chiamare le API di Windows**.

### 11.1 Registri caller-save e callee-save (cdecl e stdcall)

| Categoria | Registri | Regola |
|---|---|---|
| **Caller-save** | `EAX`, `ECX`, `EDX` | Il callee può usarli liberamente. Se il **caller** ne ha bisogno dopo la chiamata, li salva **prima** della call |
| **Callee-save** | `EBX`, `ESI`, `EDI`, `EBP` | Se il **callee** vuole usarli, li salva nel **prologo** e li ripristina nell'**epilogo** |

Per motivi di performance i compilatori **preferiscono** i registri callee-save (si paga un costo una volta sola, in prologo ed epilogo).

### 11.2 Tabella comparativa

| | **cdecl** | **stdcall** | **fastcall** | **thiscall** |
|---|---|---|---|---|
| Uso tipico | Programmi C, Linux | **Win32 API** | Meno comune | Metodi non statici di classi in Visual C++ |
| Passaggio argomenti | Stack, da **destra a sinistra** | Stack, da destra a sinistra | I primi **2 in ECX, EDX**, il resto sullo stack da destra a sinistra | **`this` in ECX**, argomenti sullo stack da destra a sinistra |
| Pulizia stack | **Caller** (`add esp, N`) | **Callee** (`ret N`) | Callee | Callee se gli argomenti sono fissi, caller se variabili |
| Valore di ritorno | **EAX** | EAX | EAX | EAX |

Il valore di ritorno sta **sempre in EAX** (su Windows e su Linux). Per strutture o array si restituisce un **puntatore**. Il caso EDX:EAX per valori a 64 bit esiste ma nel corso non si vede.

### 11.3 Esempio cdecl

```c
int __cdecl subtract(int arg1, int arg2) { return arg1 - arg2; }
```

```nasm
; --- caller ---
mov  ecx, 20
...
push ecx            ; ECX è caller-save e mi serve dopo → lo salvo
push 10             ; arg2 (prima l'ultimo argomento!)
push 30             ; arg1
call subtract
add  esp, 8         ; cdecl: il CALLER pulisce i 2 argomenti
pop  ecx            ; ripristino ECX
cmp  eax, ecx       ; risultato in EAX (30-10 = 20)
jnz  ErrorLabel

; --- callee ---
subtract:
push ebp            ; EBP è callee-save
mov  ebp, esp
mov  eax, [ebp+8]   ; arg1
mov  edx, [ebp+12]  ; arg2
sub  eax, edx       ; risultato in EAX
pop  ebp
ret
```

**Perché `[ebp+8]` e `[ebp+12]`?** Appena entrati nel callee, `[esp]` = indirizzo di ritorno, `[esp+4]` = arg1, `[esp+8]` = arg2. Il `push ebp` aggiunge altri 4 byte, quindi con `ebp = esp` diventano `+8` e `+12`.

```
indirizzi alti   ┌──────────────┐
                 │ arg2 = 10    │  [ebp+12]
                 │ arg1 = 30    │  [ebp+8]
                 │ return addr  │  [ebp+4]
EBP, ESP  ──►    │ EBP salvato  │  [ebp]
indirizzi bassi  └──────────────┘  (le variabili locali starebbero a [ebp-4], [ebp-8]...)
```

### 11.4 Esempio stdcall

Il codice è identico, con due differenze:

- nel **callee** `ret` diventa **`ret 8`**;
- nel **caller** l'`add esp, 8` **sparisce**.

Questo è il pattern che vedrai sempre chiamando le API di Windows.

!!! esame "Domande da lab (calls\\stdcall.exe, calls\\cdecl.exe)"
    - Guardando solo l'assembly, **come capisci la calling convention** di una funzione? Cerca `ret N` (stdcall) oppure `add esp, N` dopo la call (cdecl).
    - A cosa serve `sub esp, 18h` nel prologo? Riserva spazio per le variabili locali e per gli argomenti delle chiamate successive. Il compilatore spesso arrotonda per allineamento: 24 byte anche se ne servono 12.
    - Perché il compilatore fa `push esi` / `push ebx` dopo il prologo? Sono **callee-save** che la funzione userà.
    - Perché `mysum()` termina con solo `pop ebp` e non con `leave`? Perché **ESP non è mai stato modificato** dopo `mov ebp, esp`, quindi non serve ripristinarlo.

---

## 12. Istruzioni "speciali" da riconoscere

### 12.1 `enter` e `leave`

| Sequenza | Istruzione unica |
|---|---|
| `push ebp` + `mov ebp, esp` (+ `sub esp, N`) | `enter N, 0` (rara nel codice reale: è inefficiente) |
| `mov esp, ebp` + `pop ebp` | **`leave`** (molto comune) |

`leave` significa "ridammi lo stack pointer che avevo a inizio funzione e ripristina EBP". In questo modo ESP torna a puntare all'EBP salvato, subito sopra l'indirizzo di ritorno.

### 12.2 `lea` (Load Effective Address)

Calcola un indirizzo **senza dereferenziarlo**.

Con EBX = `0x1000` e `0xABADCAFE` memorizzato in `0x1004`:

- `mov eax, [ebx+4]` → EAX = **`0xABADCAFE`** (legge la memoria);
- `lea eax, [ebx+4]` → EAX = **`0x1004`** (calcola solo l'indirizzo).

Due usi:

1. **aritmetica dei puntatori** (ad esempio prendere l'indirizzo di una variabile locale: `lea eax, [ebp-0Ch]`);
2. **aritmetica generica compatta**: per calcolare $C = A + 2B - 1$ con EAX = A ed EBX = B basta `lea ecx, [eax+2*ebx-1]`. Vincolo: il fattore moltiplicativo deve essere 1, 2, 4 (o 8).

Nell'hands-on `lea eax, [esi+ebx]` era semplicemente la **somma** `a + b` del sorgente C.

### 12.3 Istruzioni su stringhe con `rep`

Operano su buffer. Le usi per riconoscere al volo le funzioni della libreria C:

| Istruzione | Operazione | Equivalente C |
|---|---|---|
| `rep cmpsb` | confronta byte di due buffer | `memcmp` |
| `rep stosb` | riempie un buffer con lo stesso byte (AL) | `memset` |
| `rep movsb` | copia un buffer in un altro | `memcpy` |
| `rep scasb` | cerca un byte (AL) in un buffer | `memchr` |

Registri coinvolti: **EDI** = destinazione (primo buffer), **ESI** = sorgente, **AL** = byte da impostare o cercare, **ECX** = contatore. Il prefisso `rep` ripete finché `ECX == 0`; le varianti `repe`/`repne` si fermano anche su una condizione di ZF.

### 12.4 `loop`

```nasm
    mov ecx, 10
L:  add eax, 1
    loop L          ; ECX-- ; se ECX != 0 salta a L
```

- `loope` salta se ECX ≠ 0 **e** ZF = 1; `loopne` salta se ECX ≠ 0 **e** ZF = 0.
- I compilatori lo **evitano** perché è inefficiente: se lo vedi, probabilmente è codice **scritto a mano**, quindi sospetto.

### 12.5 Sintassi Intel e AT&T

Nel corso si usa **Intel**, che è dominante su Windows e nella pratica dell'analisi malware.

| | **Intel** | **AT&T** (Linux, GDB, objdump di default) |
|---|---|---|
| Ordine operandi | `dest, src` | `src, dest` |
| Dimensione | dedotta dal registro (`byte`/`word`/`dword ptr` se ambigua) | suffisso: `b`, `w`, `l` |
| Sigilli | nessuno | `$` per gli immediati, `%` per i registri |
| Indirizzi | `[base+idx*w+off]` | `off(base, idx, w)` |

Esempio: Intel `mov eax, [ebx+4]` corrisponde ad AT&T `movl 4(%ebx), %eax`. La semantica e gli opcode generati sono **identici**.

---

## 13. Anti-disassembly e self-modifying code (esercizi bonus)

### 13.1 `antidisassembly.exe` e il pattern `call $+5`

1. `call $+5` salta all'istruzione **immediatamente successiva** (la call è lunga 5 byte), ma intanto fa **push del suo indirizzo**.
2. `pop eax` recupera quell'indirizzo: ora **EAX = EIP corrente** (nell'esempio `0x401468`). È il modo classico per **leggere il proprio indirizzo**, perché EIP non è accessibile direttamente.
3. Il codice calcola la destinazione: `0x401468 + 0x0A = 0x401472`, e ci salta.
4. Il disassemblatore (le versioni vecchie di IDA) aveva interpretato i byte a partire da `0x401470`, cioè **a metà istruzione**, e mostra codice sbagliato.

**Soluzione statica in IDA:** *undefine* dell'istruzione sbagliata, poi indicare che il codice inizia a `0x401472` (tasto `C`) ed eventualmente creare una funzione lì (`P`).

### 13.2 `smc.exe` (self-modifying code)

- Usa sempre `call $+5` per calcolare due indirizzi (in EAX ed EDX).
- Dopo aver chiamato **`VirtualProtect`** per rendere il codice **scrivibile**, esegue un loop che **scambia i byte** (inverte l'endianness di 4 byte alla volta).
- Effetto: la sequenza `pop ebp; ret` sparisce, e i byte `02 EB` diventano `EB 02` = **`jmp $+2`**, che salta oltre e porta all'esecuzione del codice "vero" (lo stesso di antidisassembly.exe).
- Lezione: con il **debugger** lo vedi subito, staticamente devi simulare a mano le modifiche. Il pattern `call $+5` tornerà nel capitolo sullo shellcode.

---

## 14. Suggerimenti pratici da IDA (hands-on)

- **Trovare il `main`** in un eseguibile MinGW senza simboli: dall'entry point si attraversano stub del compilatore (TLS callback, exception handling, `set_app_type`…). Il main è la call che sta **tra il recupero di environment e command line** (`__getmainargs` o simili) **e `exit`**. Lo riconosci perché contiene le **format string** delle `printf`.
- La prima `call` dentro il main è spesso uno **stub generato dal compilatore** (`__main`): segnalo con un commento e passa oltre.
- **Rinomina** (tasto `N`) variabili e funzioni appena ne capisci il ruolo (`limit`, `index`, `result`…) e **commenta** (`;`).
- IDA mostra offset del tipo `[esp+20h+var_1C]`. Con il tasto `K` / *"Manual"* puoi convertirli nella forma leggibile `[esp+4]`.
- Gli indirizzi in **`.bss`** sono **variabili globali non inizializzate**.
- `nop` (o `mov eax, eax`) non fa nulla: serve per allineamento o padding.
- Alla chiusura IDA chiede se **salvare il database** (`.idb`/`.i64`) con le annotazioni: di norma salvalo.
- Con compilazione `-O0` (senza ottimizzazioni) trovi istruzioni **ridondanti** (rilegge un valore appena scritto): non cercarci un significato nascosto.

---

## Formule, sintassi e schemi chiave

```nasm
; PROLOGO                         ; EPILOGO
push ebp                          mov  esp, ebp   ; oppure: leave
mov  ebp, esp                     pop  ebp
sub  esp, N    ; locali           ret             ; cdecl
push ebx/esi/edi ; callee-save    ret  N          ; stdcall

[ebp+8], [ebp+12], ...  → argomenti 1, 2, ...
[ebp-4], [ebp-8], ...   → variabili locali
EAX                     → valore di ritorno

call $+5 / pop reg      → reg = indirizzo corrente (GetPC)
xor reg, reg            → reg = 0
test reg, reg ; jz      → if (reg == 0)
lea r, [a+b*k+c]        → r = a + b·k + c   (nessun accesso in memoria)
```

| Concetto | Da ricordare |
|---|---|
| Endianness x86 | **Little endian**: in memoria prima il byte meno significativo |
| Tipi | byte 8 · **word 16** · dword 32 · qword 64 |
| Stack | cresce verso **indirizzi bassi**. `push` = `sub esp,4` + scrittura; `pop` = lettura + `add esp,4` |
| Caller-save | EAX, ECX, EDX |
| Callee-save | EBX, ESI, EDI, EBP |
| cdecl | argomenti da destra a sinistra, **caller** pulisce |
| stdcall (WinAPI) | argomenti da destra a sinistra, **callee** pulisce (`ret N`) |
| fastcall | primi 2 argomenti in ECX, EDX |
| thiscall | `this` in ECX |
| Signed / unsigned | `jg`/`jl` (signed) e `ja`/`jb` (unsigned) |

---

## Domande di autoverifica

1. Elenca e spiega i principali **comportamenti attesi** di un malware (persistence, uniqueness, targeting, obfuscation/evasion, beaconing, C2). Perché il ransomware fa eccezione all'obiettivo "restare nascosto il più a lungo possibile"?
2. Perché un decompilatore non può ricostruire fedelmente il sorgente di un malware? Indica almeno **tre** cause e spiega perché in sede d'esame va sempre verificato l'assembly.
3. Data la dword `0x12345678` scritta all'indirizzo `0x2000` su x86, qual è il contenuto dei byte da `0x2000` a `0x2003`? E come la mostrerebbe un debugger se fosse in EAX?
4. Disegna lo stack subito dopo il prologo di una funzione **cdecl** con due argomenti e due variabili locali. Spiega perché gli argomenti si trovano a `[ebp+8]` e `[ebp+12]` e le variabili locali a offset negativi.
5. Come distingui, guardando solo il disassemblato, una funzione **cdecl** da una **stdcall**? Cosa fanno `leave`, `lea eax,[ebx+4]` (rispetto a `mov eax,[ebx+4]`) e la sequenza `call $+5; pop eax`, e perché quest'ultima può confondere un disassemblatore?
