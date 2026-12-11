# Malware Analysis and Incident Forensics — Dispensa completa

<p class="footer-src">Appunti d'esame generati da slide, lab e trascrizioni delle lezioni (A.A. 2026/2027) · Sapienza Università di Roma · Proff. D. C. D'Elia e L. Querzoni</p>

## Come usare questa dispensa

- **Capitoli 1–10**: parte comune **Malware Analysis** (MAIF + MA). È la base della **prova pratica**: analisi di un campione sintetico in circa 3 ore, voto 18–30.
- **Capitoli 11–15**: parte **solo MAIF** (Incident Forensics e Threat Intelligence). È la base del **questionario Vero/Falso**: 10 domande, almeno 6 corrette, obbligatorio ma non fa media.
- **Capitoli 16–17**: **seminari** di approfondimento.
- Ogni capitolo ha la stessa struttura: panoramica, spiegazione dettagliata, riquadri *In parole semplici*, *Esempi* e *Punti d'esame*, schema riassuntivo finale e domande di autoverifica.

!!! esame "Strategia per la prova pratica (dai consigli dei docenti)"
    1. **Basic static** (cap. 2): hash, PE (sezioni, Virtual/Raw size, entropia), import rari, stringhe. È packed? (cap. 7)
    2. **Formula ipotesi** e annotale.
    3. **Advanced static** in IDA (cap. 4): parti dalle API e dalle stringhe interessanti, usa le cross-reference (X), rinomina (N), commenta.
    4. **Advanced dynamic** nel debugger (cap. 5): breakpoint mirati (hardware se c'è anti-debug), patch dei controlli di **evasione** (cap. 6).
    5. Se è packed: tail jump → OEP → **Scylla** (dump + fix) (cap. 7). Se c'è injection: individua la **vittima**, la **tecnica** e il **payload** (cap. 8).
    6. Rete: **FakeNet/INetSim**, come è costruito il beacon (cap. 10).
    7. **Non perderti nei dettagli**: sono 3 ore, salta le parti bloccanti e torna dopo. Verifica sempre l'output del decompilatore sull'assembly.

## Indice

1. Capitolo 1 — Introduzione al corso e Assembly x86
2. Capitolo 2 — Basic Static Analysis
3. Capitolo 3 — Basic Dynamic Analysis
4. Capitolo 4 — Advanced Static Analysis
5. Capitolo 5 — Advanced Dynamic Analysis (Debugging)
6. Capitolo 6 — Malware Evasion
7. Capitolo 7 — Code Packing e Unpacking
8. Capitolo 8 — Code Injection (Covert Launching)
9. Capitolo 9 — Shellcode e Return-Oriented Programming
10. Capitolo 10 — Network Communications e Command & Control
11. Capitolo 11 — La Cyber Kill Chain e l'Intelligence-Driven Defense *(solo MAIF)*
12. Capitolo 12 — Modelli per la Cyber Threat Intelligence *(solo MAIF)*
13. Capitolo 13 — Regole YARA *(MAIF)*
14. Capitolo 14 — Condivisione della Cyber Threat Intelligence *(solo MAIF)*
15. Capitolo 15 — Digital Forensics e Memory Forensics *(solo MAIF)*
16. Capitolo 16 — Seminario: API Monitoring in Malware Analysis
17. Capitolo 17 — Seminario: Fuzzing


<div style="page-break-before: always"></div>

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


<div style="page-break-before: always"></div>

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


<div style="page-break-before: always"></div>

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


<div style="page-break-before: always"></div>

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


<div style="page-break-before: always"></div>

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


<div style="page-break-before: always"></div>

# Capitolo 6 — Malware Evasion

<p class="footer-src">Fonti: slide <em>07-Malware_evasion</em> · Lezione del 20/10 (Malware evasion) · Prof. D. C. D'Elia (le slide 30–33 sull'anti-debugging sono trattate nel Capitolo 5)</p>

## Panoramica dell'argomento

Ogni giorno compaiono migliaia di nuovi campioni: l'analisi statica non basta e serve quella **dinamica** (sandbox). Il malware però sa che verrà analizzato e cerca **artefatti** che distinguono un sistema di analisi da una vera vittima: virtualizzazione, hardware strano, installazione "troppo pulita", strumenti di analisi, tempi anomali. Se li trova, **inganna** anche la sandbox più sofisticata: esce, dorme o mostra un comportamento innocuo. Qui impari le famiglie di tecniche di **evasione**, come riconoscerle nel codice e le contromisure (blue pill, *Virtual Machine Introspection*).

---

## 1. Perché il malware evade

- Restare **non rilevato** è vitale per il malware (firme antivirus, rilevamento di rete).
- L'**analisi dinamica è indispensabile** per i nuovi campioni:
    - l'analisi statica ha capacità limitate o costose. Gli indizi statici (ad esempio l'offuscamento) non bastano per bloccare un file: si rischiano falsi positivi su software legittimo che protegge la propria proprietà intellettuale;
    - il **comportamento osservabile dall'esterno** (API, file, registro…) è cruciale per identificare e classificare;
    - solo pochi campioni, come i nuovi ceppi, vengono analizzati a mano;
    - gli autori generano varianti a volontà (diversificazione).
- **Una volta rilevato un artefatto** dell'esecuzione o dell'ambiente, il malware può ingannare qualsiasi sistema di analisi.

!!! semplice "L'effetto Heisenberg"
    Osservare qualcosa lo modifica. Un sistema di analisi lascia per forza **artefatti**, piccole "sbavature" che tradiscono la sua presenza, e il malware le cerca attivamente. Il docente ci ha fatto ricerca per anni, con un brevetto industriale, una pubblicazione e il sistema **BluePill**.

### 1.1 Malware evasivo e targeted

| | **Evasivo** | **Targeted** |
|---|---|---|
| Obiettivo | Evitare **sandbox e analisti** | Evitare anche le **vittime sbagliate** |
| Cosa controlla | Artefatti di analisi: VM, strumenti, tempi | Caratteristiche della vittima attesa: modello di CPU dell'ufficio bersaglio, software specifico, lingua |
| Perché | Non farsi studiare e firmare | Restare nascosto **ancora più a lungo**: una vittima sbagliata potrebbe scoprirlo |

---

## 2. Le discrepanze: cosa distingue un sistema di analisi da una vittima

1. **Artefatti di virtualizzazione**
2. **Caratteristiche hardware**
3. **Installazione di Windows**
4. **Applicazioni** presenti
5. **Artefatti dell'utente** (*wear and tear*)
6. **Overhead temporali** e impronta di memoria

### 2.1 Artefatti di virtualizzazione: le *red pill*

Il nome viene da *Matrix*: la pillola rossa rivela la realtà. Una **red pill** è una sequenza di istruzioni che **rileva se il codice gira in una VM**. Sfrutta:

- **istruzioni più lente** in VM (soprattutto `cpuid`, che provoca una *VM exit*);
- **errata** di istruzioni, cioè **emulazione incompleta**. Ad esempio nell'emulatore usato sui Mac ARM alcuni hardware breakpoint su memoria non sono emulati. Il paper *"A Fistful of Red-Pills"* genera automaticamente istruzioni mal emulate: il malware punta ai **casi limite**, come chi cerca vulnerabilità;
- **informazioni** rivelatrici:
    - dati di identificazione della CPU da `cpuid`;
    - **tabelle del firmware** (stringhe SMBIOS, tabelle ACPI);
    - contenuto e **posizione in memoria** di strutture specifiche (ad esempio la IDT, *Interrupt Descriptor Table*);
    - **stato microarchitetturale** (cache, TLB): il VMM che gira accanto al guest "sporca" la cache, rilevabile con side channel (lavoro del gruppo del docente, *My Ticks Don't Lie*, Black Hat EU 2020);
    - **porte di I/O** (ad esempio la *backdoor port* di VMware).

#### Esempio: `cpuid`

`cpuid` legge da **EAX** il tipo di record richiesto e scrive il risultato in **EAX, EBX, ECX, EDX**.

| Input EAX | Output utile | Rivela |
|---|---|---|
| **`1`** | Feature in **ECX**: **bit 31 = hypervisor bit** | 1 = sei sotto un hypervisor |
| **`0x40000000`** | **Brand dell'hypervisor** in EBX, ECX, EDX: 12 byte ASCII | `"KVMKVMKVM\0\0\0"`, `"Microsoft Hv"`, **`"VMwareVMware"`**, `"XenVMMXenVMM"`, `"prl hyperv  "`, **`"VBoxVBoxVBox"`** |

```c
// Hypervisor bit
__asm__ volatile ("cpuid"
    : "=a"(eax), "=b"(ebx), "=c"(ecx), "=d"(edx)   // output
    : "a"(1)                                       // input: EAX = 1
    : "memory");
printf("%d\n", (int)(ecx >> 31));                  // 1 → hypervisor
```

!!! esempio "Riconoscere il controllo del brand in assembly"
    Dopo `mov eax, 40000000h; cpuid` trovi confronti di ECX ed EDX con costanti come `0x65726177` (`"ware"` in little endian) e `0x4D566572`. Basta confrontare due registri su tre, perché la stringa si ripete (`VMware` `VMware`). **Trucco:** se vedi costanti esadecimali "strane" in un confronto, convertile in ASCII ricordando il little endian.

#### Latenza di `cpuid` con `rdtsc`

- Sotto hypervisor, `cpuid` provoca una **VM exit**: interviene il VMM e l'istruzione richiede molto più tempo.
- **`rdtsc`** legge il **Time Stamp Counter** in EDX:EAX. Non è un orologio vero, ma un contatore che sulle CPU moderne avanza a **frequenza costante** anche con frequency scaling. Spesso basta EAX, perché le differenze stanno in 32 bit.

```nasm
rdtsc                 ; t0 in EAX
mov  [tmp], eax       ; salvo t0 (cpuid sovrascriverà EAX)
mov  eax, 1
cpuid
rdtsc                 ; t1 in EAX
sub  [tmp], eax       ; t0 - t1
neg  [tmp]            ; = t1 - t0 = cicli trascorsi
```

| Ambiente | Cicli tipici per `cpuid` |
|---|---|
| Nativo | ~**60–130** |
| Sotto hypervisor | ~**500–1000+**, un ordine di grandezza in più |

Si ripete la misura più volte e si usa la **media**, per filtrare il rumore. Al-Khaser usa ad esempio la soglia `media > 1000` → VM. Il progetto **Al-Khaser** raccoglie moltissime implementazioni di queste tecniche.

### 2.2 Caratteristiche hardware

| Caratteristica | Cosa controlla il malware |
|---|---|
| **CPU e core** | Modello di CPU incoerente con il numero di core (una CPU da 16 core con solo 2 core visibili) |
| **Adattatori di rete** | Numero di adattatori, **famiglia del MAC address** |
| **Disco** | Dimensione (chi ha un disco da 50 GB oggi?), numero di serie |
| **Periferiche** | Scheda audio realistica? |
| **Sensori** | Velocità della ventola e temperatura **costanti** o assenti (in VM sono emulati con valori fissi) |

**Prefissi MAC tipici degli hypervisor:**

| Prefisso | Hypervisor |
|---|---|
| `08:00:27` | **VirtualBox** |
| `00:05:69`, `00:0C:29`, `00:1C:14`, `00:50:56` | **VMware** |
| `00:1C:42` | Parallels |

!!! esempio "TeslaCrypt e il controllo dell'altoparlante"
    Il ransomware **TeslaCrypt** non si limita a verificare che una **scheda audio** esista. Usa **DirectShow** (COM) e chiama API più avanzate come `AddFilter`, per smascherare un dispositivo **emulato in modo incompleto** dalla sandbox. Lezione: **dichiarare** la presenza di un dispositivo non basta, perché l'attaccante può **verificarne il realismo**.

!!! nota "La virtualizzazione non è più sinonimo di sandbox"
    Oggi molti usano la virtualizzazione in modo legittimo: cloud, Windows 11 con VBS. Rilevare una VM, per un malware moderno, significa soprattutto **diventare sospettoso** e fare altri controlli, non necessariamente uscire subito.

### 2.3 Installazione di Windows

- **Informazioni di contesto**: **fuso orario**, **lingua**, **uptime** (infettato al primo minuto dal boot? È più probabile una sandbox appena avviata; 10 giorni senza riavvio non sono realistici per un PC desktop), **data di installazione** (installato ieri? sospetto), **product key** (copie non genuine, tipiche delle macchine degli analisti).
- Gli hypervisor e le loro **guest additions** (cartelle condivise, clipboard condivisa, grafica fluida) lasciano tracce: **chiavi di registro**, **processi**, **driver**.

**Esempio: VirtualBox nel registro (HKLM)**

| Tipo | Percorso | Valore rivelatore |
|---|---|---|
| Valore | `HARDWARE\DEVICEMAP\Scsi\Scsi Port 0\Scsi Bus 0\Target Id 0\Logical Unit Id 0` | `Identifier = "VBOX"` |
| Valore | `HARDWARE\Description\System` | `SystemBiosVersion = "VBOX"`, `VideoBiosVersion = "VIRTUALBOX"`, `SystemBiosDate = "06/23/99"` |
| Chiave | `HARDWARE\ACPI\DSDT\VBOX__` (anche `FADT`, `RSDT`) | esistenza della chiave |
| Chiave | `SOFTWARE\Oracle\VirtualBox Guest Additions` | esistenza |
| Chiave | `SYSTEM\ControlSet001\Services\VBoxGuest`, `VBoxMouse`, `VBoxService`, `VBoxSF`, `VBoxVideo` | servizi delle guest additions |

Esistono strumenti che "mantellano" la VM rimuovendo o modificando queste stringhe. Funzionano contro il malware semplice.

### 2.4 Applicazioni

La presenza di un programma può essere:

1. una **condizione necessaria** per attivare il payload: malware targeted (il software dell'ente bersaglio) o che sfrutta un componente vulnerabile (vecchio Office, JVM, browser);
2. un **avversario da disarmare**, ad esempio un antivirus noto, che il malware disabilita;
3. una **condizione sufficiente per evadere**: se trova **IDA**, x64dbg, Process Hacker, Wireshark, LordPE, ImportREC… sei un analista.

!!! esempio "Furtim: il malware che fa perdere tempo"
    **Furtim** (dal latino *furtim*, "di nascosto") conteneva **300–400 controlli**: all'uscita nessuna sandbox pubblica riusciva a eseguirlo. Rilevava e disabilitava molti antivirus, poi cercava **29 strumenti** usati dagli analisti. **Non usciva subito**: continuava come se nulla fosse e **crashava diverse subroutine dopo**, per **frustrare l'analista** che credeva di aver fatto progressi. Joe Sandbox impiegò circa due settimane per riuscire a eseguirlo. Il docente e un suo studente lo hanno analizzato e aggirato.

- *Idea del "vaccino"*: installare finti strumenti di analisi sui PC normali, così il malware evasivo li evita. Funziona contro alcuni malware, **non è una difesa robusta**: un malware ben scritto capisce che sono esche.
- Gli analisti professionisti usano **più VM** con configurazioni, versioni di Windows e software diversi, generate al volo da modelli base.

### 2.5 Artefatti dell'utente (*wear and tear*)

Un'installazione **appena fatta** è sospetta. Il malware sofisticato controlla:

- **file aperti di recente**;
- **cronologia di navigazione**;
- applicazioni e loro **date di installazione** (tutte nello stesso giorno?);
- **dispositivi USB collegati di recente**: Windows ne tiene la lista nel registro;
- **numero e tipo di file** in Documenti e Desktop.

Le sandbox dovrebbero mostrare un **"usura" realistica**. Paper *Spotless Sandboxes* (IEEE S&P 2017): con soli **3 controlli** di questo tipo si rilevava oltre il **95%** dei sistemi di analisi.

### 2.6 Attacchi basati sul tempo (timing)

*"Giocare con il tempo è uno dei modi più vecchi, e ancora più efficaci, per rilevare i sistemi di analisi."*

| Tecnica | Idea | Contromisura e contro-contromisura |
|---|---|---|
| **Cronometrare** una sequenza e confrontarla con una baseline | Red pill per hypervisor (`cpuid`). Rileva anche la **binary instrumentation** (istruzioni di monitoraggio iniettate nel flusso) | — |
| **Esaurire il budget** con `Sleep` | Le sandbox eseguono il campione per **3–10 minuti** | La sandbox accorcia gli Sleep → il malware usa **tanti Sleep brevi** invece di uno lungo, più difficili da patchare |
| **Verificare l'accelerazione** del tempo | Dopo gli Sleep il malware controlla se è davvero trascorso il tempo atteso, e se le **diverse sorgenti di tempo sono coerenti** (`GetTickCount`, `QueryPerformanceCounter`, `GetSystemTime`, `rdtsc`, data da Internet…) | Emulare il tempo in modo coerente su **tutte** le sorgenti è difficile |
| **Calcoli lunghi** all'inizio | Ad esempio calcolare milioni di cifre di π: il tempo scade senza azioni sospette | Molto difficile da patchare. Un'idea di ricerca è riconoscere il calcolo inutile e "saltarlo" |

---

## 3. Cosa monitorare: riconoscere una sequenza evasiva

*"Non esiste una sandbox trasparente."* Ci sarà sempre un'imperfezione, e l'attaccante punterà proprio a quella: è il gioco del gatto e del topo.

Quando analizzi a mano un campione evasivo, presta attenzione a:

| Fonte | Esempi |
|---|---|
| **Istruzioni speciali** | `cpuid`, `rdtsc`, `int` (anti-debug), `in` (porte I/O), `sidt`/`sgdt` |
| **Chiamate di libreria** | file, **registro**, eventi della GUI (finestre visibili, movimenti del mouse), **caratteristiche hardware**, **driver**, **processi**, pipe, gestione delle DLL, rete, oggetti IPC, **sorgenti di tempo** |
| **System call dirette** | il campione "parla" con il kernel senza passare dalle API |
| **WMI** | query all'OS tramite *Windows Management Instrumentation* |
| **Ambiente del processo** | strutture come il **PEB**: **numero di core**, presenza del **debugger** (BeingDebugged, NtGlobalFlag), letti **senza alcuna API** |

### 3.1 WMI (Windows Management Instrumentation)

Supporta **query in stile SQL** sull'hardware e sul software, **senza API specifiche**. Così si aggirano gli hook sulle API "classiche".

```sql
SELECT * FROM Win32_BIOS                    -- SerialNumber (VirtualBox, VMware, Xen, Virtual PC…)
SELECT * FROM Win32_PnPEntity               -- DeviceId
SELECT * FROM Win32_NetworkAdapterConfiguration  -- MACAddress
SELECT * FROM Win32_Processor               -- NumberOfCores, ProcessorId
SELECT * FROM Win32_LogicalDisk             -- Size
SELECT * FROM Win32_ComputerSystem          -- Model, Manufacturer
SELECT * FROM Win32_NTEventLogFile          -- FileName (tracce di VBOX)
SELECT * FROM MSACPI_ThermalZoneTemperature -- CurrentTemperature
```

Con WMI si ottengono anche la lista dei processi e degli **antivirus installati**. Se un campione usa WMI, **ispeziona le query**.

### 3.2 Anti-debugging (richiamo)

La presenza di un debugger altera il processo, e l'OS ne riflette gli effetti direttamente e indirettamente:

- funzioni di libreria: `IsDebuggerPresent()`, `CheckRemoteDebuggerPresent()`;
- system call: `NtQueryInformationProcess`;
- flag del PEB: **`BeingDebugged`** (letto da `IsDebuggerPresent`) e **`NtGlobalFlag`** (`0x70`, anche nel **PEB a 64 bit** sotto WoW64);
- `int 2d` e altri trucchi di basso livello (ad esempio `sti`);
- semantica delle API: **`CloseHandle` su un handle invalido**;
- Peter Ferrie ha scritto una guida con **circa 80 red pill** per smascherare i debugger.

I dettagli sono nel **Capitolo 5, §8**.

---

## 4. Contromisure: dagli agenti nel guest alla VM Introspection

### 4.1 Blue pill: correggere gli artefatti noti

È l'approccio difensivo storico: conosco le query tipiche del malware e **falsifico le risposte**. Cambio il MAC, nascondo le chiavi VBOX, azzero il bit hypervisor nel VMM, accorcio gli Sleep in modo coerente… Il sistema **BluePill** del gruppo del docente (Black Hat Europe 2019) neutralizza le sequenze evasive classiche durante la dissezione.

!!! esame "Il limite fondamentale"
    **Il difensore deve coprire tutti i casi, l'attaccante deve trovare un solo buco.** Correggere gli artefatti noti funziona fino alla prossima tecnica sconosciuta. Serve quindi anche un **design** che sia intrinsecamente poco esposto.

### 4.2 Agenti nel guest

- Storicamente le sandbox usavano **agenti dentro la VM**, spesso in **user space** come **DLL iniettata** nel processo analizzato. È così anche per molti antivirus.
- Agenti nel **kernel**: oggi più rari, per **PatchGuard** (che rileva modifiche al kernel con oltre 200 controlli e genera un BSoD), per i driver firmati obbligatori e perché Windows offre meccanismi standard (ETW, *Event Tracing for Windows*; eBPF for Windows).
- Si può studiare il fingerprinting e **correggere o randomizzare** l'implementazione. **Ma alla fine l'agente condivide sempre il contesto di esecuzione con il campione**: chi convive con l'attaccante è destinato a essere scoperto.

### 4.3 Virtual Machine Introspection (VMI)

**Idea**: fare l'analisi **dall'esterno** della VM guest. Nata per gli IDS, perché offre più resistenza agli attacchi mantenendo la visibilità. Richiede la cooperazione del **VMM** dell'hypervisor.

Tre capacità essenziali:

| Capacità | Significato |
|---|---|
| **Isolation** | Il programma **non può accedere** al codice o allo stato del sistema di monitoraggio |
| **Inspection** | Il monitor ha **accesso completo** allo stato della macchina analizzata (memoria, registri) |
| **Interposition** | Il monitor può **intervenire su operazioni specifiche**, ad esempio le transizioni al kernel causate da una system call |

### 4.4 Ether (ACM CCS 2008)

È stato il primo a usare le estensioni **Intel VT-x** per un analizzatore **trasparente** che risiede nel VMM. Definisce **5 requisiti** per nascondere le modifiche a memoria e CPU inevitabilmente causate dalla sua presenza:

1. **Higher privilege**: l'analizzatore gira a un livello di privilegio irraggiungibile per il codice analizzato;
2. **Privileged access to side effects**: gli eventuali effetti collaterali sono visibili solo a quel livello di privilegio;
3. **Same basic instruction semantics**: effetti collaterali ammessi solo durante le eccezioni;
4. **Transparent exception handling**: in caso di eccezione l'analizzatore ricostruisce il contesto atteso;
5. **Identical timing information**: l'accesso alle sorgenti di tempo viene controllato, per falsificare i valori.

**Limite pratico**: le **imperfezioni di VT-x**, progettato per le prestazioni (cloud), **non per la sicurezza**. Nel 2008 nessuno immaginava i **side channel di cache**, che rompono il requisito 2 senza violare formalmente nessuna regola.

### 4.5 Il semantic gap

Con la VMI vedi solo **byte grezzi** di memoria e registri. Devi **ricostruire i concetti di alto livello** del guest: dov'è il kernel, la lista dei processi, i thread, le chiamate API… È il **semantic gap**. Oggi gli strumenti sono molto migliorati: puoi elencare i processi del guest dall'host, perfino iniettare un thread nel guest per eseguire codice. La **complessità implementativa** resta però altissima, soprattutto su Windows (closed source).

### 4.6 Analisi automatica e manuale

| | In-guest agent | VMI |
|---|---|---|
| Complessità di implementazione | Bassa: puoi usare le API di Windows | **Alta** |
| Trasparenza | Bassa | **Migliore** |
| Adozione | Storica | I vendor di sandbox migliori stanno adottando approcci VMI o **ibridi**. **DRAKVUF** è il sistema di riferimento nella ricerca (usato anche in industria, ad esempio dal CERT polacco) |

**Ma l'analisi automatica è solo metà della storia.** Quando serve la **dissezione manuale**, l'analista lavora sul proprio laptop con la virtualizzazione classica e il debugger, e deve **smontare di nuovo, a mano, le stesse evasioni** che la sandbox aveva aggirato. È il problema che BluePill affrontava. **Ultimo trend**: il **debugging out-of-VM** di un processo che gira nella VM, cioè VMI applicata anche alla dissezione manuale.

---

## Formule, sintassi e schemi chiave

| Artefatto | Indicatore / API |
|---|---|
| Hypervisor bit | `mov eax,1; cpuid` → **bit 31 di ECX** |
| Brand dell'hypervisor | `mov eax,40000000h; cpuid` → EBX/ECX/EDX = `"VMwareVMware"`, `"VBoxVBoxVBox"`, `"KVMKVMKVM"`, `"Microsoft Hv"`, `"XenVMMXenVMM"` |
| Latenza | `rdtsc` … `cpuid` … `rdtsc`: nativo ~100 cicli, VM ~1000 |
| MAC | `08:00:27` VirtualBox; `00:0C:29`, `00:50:56`, `00:05:69`, `00:1C:14` VMware; `00:1C:42` Parallels |
| Registro VBox | `HARDWARE\Description\System` (`SystemBiosVersion = VBOX`, data BIOS `06/23/99`), `SOFTWARE\Oracle\VirtualBox Guest Additions`, `Services\VBox*` |
| Hardware | numero di core, dimensione del disco, scheda audio (TeslaCrypt), sensori di temperatura e ventola |
| Installazione | uptime, data di installazione, fuso orario, lingua, product key, guest additions |
| Utente | file recenti, cronologia, USB, documenti (wear and tear) |
| Applicazioni | IDA, x64dbg, Process Hacker, Wireshark, LordPE, antivirus (Furtim: 29 strumenti) |
| Timing | Sleep (lunghi o tanti brevi), coerenza delle sorgenti di tempo, calcoli lunghi |
| WMI | `SELECT * FROM Win32_BIOS / Win32_Processor / Win32_LogicalDisk / MSACPI_ThermalZoneTemperature …` |
| Ambiente | PEB: numero di core, `BeingDebugged` (+0x2), `NtGlobalFlag` (+0x68 = 0x70) |
| VMI | isolation · inspection · interposition; Ether (5 requisiti, VT-x); semantic gap; DRAKVUF |

---

## Domande di autoverifica

1. Quali sono le **sei categorie di discrepanze** tra un sistema di analisi e una vittima reale? Fai almeno un esempio concreto per ciascuna.
2. Cos'è una **red pill**? Spiega i due usi di `cpuid` (hypervisor bit e brand string) e come si misura la latenza di `cpuid` con `rdtsc`. Perché sotto hypervisor è più lenta?
3. Descrivi le tecniche di evasione **basate sul tempo** (sleep, verifica dell'accelerazione, calcoli lunghi) e spiega perché è difficile per una sandbox neutralizzarle tutte in modo coerente.
4. Cosa insegnano i casi **TeslaCrypt** (audio via DirectShow) e **Furtim** (controlli sugli strumenti e crash ritardato) sul rapporto tra difensore e attaccante? Cos'è il *wear and tear* e perché bastano pochi controlli per smascherare una sandbox?
5. Confronta gli **agenti nel guest** con la **Virtual Machine Introspection**: quali sono le tre proprietà richieste dalla VMI, quali i requisiti di Ether e i suoi limiti pratici, e cos'è il **semantic gap**? Perché la VMI non risolve il problema dell'analisi **manuale**?


<div style="page-break-before: always"></div>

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


<div style="page-break-before: always"></div>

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


<div style="page-break-before: always"></div>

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


<div style="page-break-before: always"></div>

# Capitolo 10 — Network Communications e Command & Control

<p class="footer-src">Fonti: slide <em>11-Network_communications</em> · Lab08 (Network communications, Lab11-01 = esercizio del cap. 14 del libro) · Lezione del 26/11 e lab del 27/11 · Prof. L. Querzoni</p>

## Panoramica dell'argomento

Quasi tutto il malware moderno, una volta installato, deve **parlare con il suo operatore**: annunciarsi (beacon), ricevere comandi, esfiltrare dati. Questo canale di **Command & Control (C2)** è insieme il punto di forza e il **tallone d'Achille** del malware: individuarlo permette di trovare le macchine infette e di bloccare l'attacco. Gli attaccanti lo nascondono (mimetizzazione nei protocolli, servizi web legittimi, TLS, DNS tunneling) e lo rendono **resiliente** (DGA, fast-flux, redirector, P2P). Qui impari i paradigmi del C2, come estrarre **IoC di rete** e scrivere regole (Snort), come osservare il C2 **in sicurezza** (OPSEC, FakeNet/INetSim) e come si fa il reverse di un protocollo o di un DGA.

---

## 1. Fondamenti del C2

### 1.1 Che cos'è

Il **C2** è il canale con cui l'**operatore** guida un **implant** (malware o bot) dopo la compromissione iniziale.

```
Host infetto ──beacon in uscita (HTTP/S, DNS…)──► Redirector ──► C2 server ──► Operatore
(implant/bot)  ◄──── le risposte trasportano i comandi ────     (VPS, CDN,    (team server,   (botmaster,
                                                                host comp.)   pannello)        red team)
```

L'operatore **non interagisce mai direttamente** con la rete della vittima.

**Funzioni tipiche:**

| Funzione | Contenuto |
|---|---|
| **Check-in** | **Fingerprint** dell'host (hostname, utente, OS, privilegi, prodotti di sicurezza…) in risposta ai beacon |
| **Tasking** | Eseguire comandi (screenshot, clipboard…), **scaricare ed eseguire moduli**, aggiornarsi, disinstallarsi |
| **Esfiltrazione** | Invio dei dati raccolti |
| **Configurazione** | Cambiare lo sleep, la lista dei C2… |

### 1.2 Paradigmi di interazione

| Paradigma | Funzionamento | Note |
|---|---|---|
| **Pull (polling)** | L'implant **contatta periodicamente** il C2 chiedendo nuovi comandi | Solo connessioni **in uscita**: funziona dietro **NAT, proxy e firewall**. Latenza dei comandi = intervallo di polling. *"Low and slow"* è più stealth. **È il caso più comune** |
| **Push** | L'implant **ascolta** connessioni in ingresso (bind shell, alcuni bot IoT) | Richiede raggiungibilità da Internet: **raro nelle reti aziendali** |
| **Sessioni interattive** | Long-polling, TCP persistente, WebSocket | Per le fasi *hands-on-keyboard* |
| **Canali di fallback** | Lista ordinata di alternative se il primario cade (**MITRE T1008**) | Restano dormienti finché il canale principale non viene interrotto |

### 1.3 Beacon, sleep e jitter

- Il **beacon** annuncia che la compromissione è riuscita: è un **pacchetto periodico** verso il C2, che risponde con il check-in. Serve a comunicare informazioni di base sulla macchina e a **chiedere i comandi successivi**. Il malware sta quasi sempre **dietro un firewall**, quindi deve chiedere proattivamente se ci sono nuovi comandi.
- **Sleep**: il tempo tra due beacon. **Jitter**: una percentuale casuale aggiunta o tolta.

$$
\text{sleep} = 60\,\text{s},\ \text{jitter} = 30\% \;\Rightarrow\; \text{prossimo beacon} \in [42\,\text{s},\ 78\,\text{s}]
$$

- Il jitter sconfigge le regole ingenue del tipo "esattamente ogni N secondi", **ma non la statistica**: su ore di traffico, i tempi di inter-arrivo e le dimensioni dei payload restano **molto raggruppati**. Il **beacon scoring** (ad esempio **RITA**) misura la regolarità di tempi e dimensioni per ogni coppia (sorgente, destinazione). I beacon possono anche essere limitati a certe fasce orarie.
- Nella matrice **MITRE ATT&CK** il C2 è la tattica **TA0011**.

### 1.4 IoC di rete: un esempio

Un campione fa tre cose in rete:

1. **query DNS** per `www.badsite.com`;
2. **HTTP GET** sulla porta 80 verso l'IP restituito;
3. dopo 30 s, **beacon** verso un **IP fisso**, senza query DNS.

Ne ricavi tre indicatori: **dominio + IP associato**, **IP isolato**, **richiesta HTTP con URI e contenuto**.

---

## 2. Osservare il C2 in sicurezza

### 2.1 Osservazione "nel suo habitat"

Prima di eseguire qualcosa, raccogli ciò che c'è già: **log, alert e catture di pacchetti** generati dal malware nel suo ambiente originale.

- I dati catturati dal vivo sono **i più accurati**.
- Alcuni malware **rilevano gli ambienti di laboratorio**.
- Il traffico reale contiene informazioni su **entrambi gli estremi** (host infetti e C2).
- Il **monitoraggio passivo** non è rilevabile dall'attaccante.

### 2.2 Rilevamento di rete (difesa)

- **Firewall e router**: filtrano per IP e porte TCP/UDP.
- **DNS**: risolvono i domini malevoli verso un host interno (**sinkholing**).
- **Proxy**: rilevano o bloccano l'accesso a domini specifici.

### 2.3 OPSEC (Operational Security)

L'obiettivo è **impedire all'avversario di ottenere informazioni sensibili** su chi lo sta analizzando. Eseguire il malware da casa può allertare un attaccante che si aspettava di girare in un'azienda.

**Come può identificarti l'attaccante:**

- manda **spear-phishing** con un link a una persona specifica e guarda chi lo apre;
- controlla gli **accessi da aree geografiche inattese**;
- progetta un exploit che **registra le infezioni** (in un commento di un blog, su Twitter, su Pastebin…);
- **inserisce nel malware un dominio inutilizzato** e osserva chi prova a risolverlo: gli analisti!

**Tattiche di indirezione:**

- proxy, **Tor**, anonimizzatori web: funzionano ma **non sono sottili**, si vede che ti stai nascondendo;
- **VM dedicata** alla ricerca, con posizione nascosta da una connessione **cellulare o VPN**;
- **macchina cloud effimera** (ad esempio un'istanza Amazon EC2).

**Ricerca di informazioni su domini e IP:**

- i **motori di ricerca** sono di solito sicuri. Però, se il dominio era **sconosciuto** al motore, la tua ricerca può **farlo scoprire**; cliccare sui risultati attiva link secondari, e perfino le risorse in cache;
- **`whois` e `dig` espongono il tuo IP**: meglio i **siti che fanno la query per te**;
- fonti utili:
    - **DomainTools, Robtex**: storico DNS, lookup IP, reverse whois;
    - **Passive DNS** (VirusTotal, CIRCL): a quali IP si è risolto un dominio, e quando;
    - **Certificate Transparency** (crt.sh): certificati emessi per domini sospetti;
    - **Shodan, Censys**: pivot su banner, certificati TLS, fingerprint JARM/JA4;
    - **ThreatFox**, threatminer: IoC collegati a un dominio o IP.

!!! esame "Collegamento con il capitolo 2"
    È la versione estesa del warning *"non contattare mai gli IP che trovi nel malware"*. Nel lab si usa **FakeNet-NG**, che intercetta ogni connessione verso gli adattatori di rete di Windows e la **devia verso sé stesso** (DNS finto, listener HTTP…), rispondendo con contenuti standard. Si avvia dal prompt **come amministratore** e va chiuso tutto ciò che fa traffico (Chrome!). **Attenzione**: FakeNet va bene per il malware giocattolo del corso. Per il malware reale serve una **rete isolata** con un host dedicato ai servizi finti (INetSim).

### 2.4 Snort: regole di rilevamento

Snort applica regole basate su header TCP/IP, dimensione del payload, **stato della connessione** (ad esempio ESTABLISHED) e **payload di livello 7**.

```
alert tcp $HOME_NET any -> $EXTERNAL_NET $HTTP_PORTS (
    msg:"TROJAN Malicious User-Agent";
    content:"|0d 0a|User-Agent|3a| Wefa7e";   # cerca contenuto nel payload
    classtype:trojan-activity;
    sid:2000001; rev:1; )
```

| Opzione | Significato |
|---|---|
| `msg` | Messaggio dell'alert |
| `content` | Contenuto da cercare nel payload |
| `classtype` | Categoria della regola |
| `sid` / `rev` | Identificativo unico della regola e revisione |
| `flow` | Caratteristiche del flusso TCP (ad esempio `established,to_server`) |
| `isdataat` | Verifica che esistano dati in una certa posizione |
| `distance` | Byte da saltare rispetto al match precedente |
| `pcre` | Espressione regolare Perl |
| `reference` | Riferimento esterno |

Il traffico catturato può rivelare comportamenti **non ovvi**, ad esempio uno User-Agent che **cambia casualmente a ogni flusso**: la regola va generalizzata (pcre).

---

## 3. Nascondere il canale

### 3.1 Protocol mimicking

- Gli attaccanti imitano protocolli esistenti, **soprattutto HTTP, HTTPS e DNS**, perché il traffico di navigazione è ovunque:
    - **HTTP** per il beaconing (richiesta di istruzioni);
    - **HTTPS** nasconde natura e intento della comunicazione;
    - **DNS**: informazioni trasmesse nelle richieste, ad esempio in nomi di dominio lunghi.
- **User-Agent**:
    - il malware vecchio usava stringhe strane, facili da bloccare (gli esempi del libro oggi sono superati: la deep packet inspection cerca proprio quelle);
    - oggi usa stringhe **variabili ma credibili**: copia lo **User-Agent del browser della vittima** o le stringhe correnti di Chrome ed Edge;
    - anche la **risposta del C2** può essere nascosta, ad esempio dentro una pagina HTML o un'immagine apparentemente normali.

### 3.2 Servizi web legittimi (MITRE T1102)

| Tecnica | Esempio |
|---|---|
| **Dead drop resolver** | L'implant legge una pagina pubblica che **nasconde l'indirizzo del vero C2**. **BLACKCOFFEE** (APT17) nascondeva IP del C2 codificati nei **profili Microsoft TechNet** |
| **Canali bidirezionali** | Comandi e risultati tramite le **API del servizio**: bot **Telegram**, webhook **Discord/Slack**, **Dropbox**, **Google Drive**, **OneDrive** |
| **Blockchain dead drop** ("**EtherHiding**", dal 2023) | Dati memorizzati in **smart contract**: impossibili da rimuovere |

- **Perché funzionano**: è TLS verso **domini con ottima reputazione**, e il servizio non si può semplicemente bloccare (tutta l'azienda usa Google Drive).
- **Rilevamento**: guardare **quale processo** parla con l'API. Un processo che non è un browser e contatta `api.telegram.org` è sospetto.

### 3.3 C2 cifrato e TLS

Anche nel C2 cifrato restano visibili **SNI**, **parametri dell'handshake** e **certificato del server**.

- **Fingerprint del client**: **JA3** (2017) è l'hash del ClientHello; **JA4** (2023) ordina i campi per resistere alla randomizzazione.
- **Fingerprint del server**: JA3S/JA4S (ServerHello), **JA4X** (struttura del certificato), **JARM** (scansione attiva).
- **Certificati**: quelli **self-signed** o **di default dei framework C2** (ad esempio Cobalt Strike) sono indicatori forti.
- **Limiti**:
    - gli implant che usano lo **stack TLS del sistema operativo** (WinHTTP/SChannel) sembrano traffico legittimo;
    - **TLS 1.3** cifra il certificato, **ECH** nasconde lo SNI, **DNS-over-HTTPS** nasconde le query.

### 3.4 DNS tunneling

**Dove si codificano i dati:**

- nel **nome di dominio richiesto**: `h39d/hd09JW78.evil.com`;
- nei **campi della risposta**: IP restituiti (record A/AAAA), testo dei record **TXT** (il più usato per testo arbitrario), CNAME, MX…;
- nelle **latenze delle risposte**: un canale temporale.

**Flusso:**

1. il malware genera una query con il payload codificato in formato adatto alle etichette DNS;
2. la query arriva al **server autoritativo dell'attaccante**, perché il dominio è suo;
3. il server decodifica e risponde con un record DNS che contiene il comando;
4. il malware esegue e prosegue il ciclo.

**Segnali per il rilevamento**: etichette **lunghe e ad alta entropia**, **molti sottodomini unici** sotto un solo dominio, volumi anomali di TXT.

**Esempi reali:**

- **DNSMessenger** (2017): backdoor PowerShell con C2 bidirezionale via TXT;
- **OilRig / APT34**: uso ripetuto del DNS tunneling per C2 ed esfiltrazione;
- **SUNBURST** (SolarWinds, 2020): il **dominio Active Directory della vittima** veniva codificato nei sottodomini di `avsvmcloud.com`.

Strumenti di laboratorio per generare traffico di test: **iodine**, **dnscat2**.

---

## 4. Trovare il C2: rendezvous resilienti

### 4.1 Il problema del rendezvous

L'implant deve **trovare il C2 senza esporlo**. Un indirizzo hard-coded è un **single point of failure**: lo scopri, lo blocchi o lo sequestri, e la botnet muore. Ogni meccanismo cambia **cosa è memorizzato nel binario** e **cosa il difensore deve neutralizzare**.

### 4.2 DGA (Domain Generation Algorithm)

È un algoritmo **deterministico** che genera una lista di domini candidati per il C2.

- **Perché si usa:** **resilienza**, **anti-blacklisting**, **asimmetria** a favore dell'attaccante, **offuscamento** (nessun dominio nel binario).
- **Funzionamento**: genera la lista → la scorre → prova a risolvere o contattare ogni dominio finché uno risponde.
    - **Input/seed**: timestamp corrente, chiavi hard-coded, seed di PRNG, valori di sistema…
    - **Output**: un grande insieme di domini candidati (centinaia o migliaia al giorno).

!!! semplice "L'asimmetria"
    L'**attaccante** registra **uno** (o pochi) degli N domini del giorno, magari solo per qualche ora. Il **difensore** deve bloccare, fare sinkhole o pre-registrare **tutti gli N, ogni giorno, in ogni TLD**. **Conficker** aumentò il numero di domini (da 250 a **50.000 al giorno** su 110 TLD) proprio in risposta al *Conficker Working Group*. Lo stesso giorno produce la stessa lista su ogni host infetto, senza coordinamento. Chi conosce **algoritmo + seed** può calcolare la lista di qualsiasi giorno, **difensore compreso**.

**Tassonomia:**

| Tipo | Caratteristiche | Esempi |
|---|---|---|
| **Time-based** | Domini generati dalla data o dall'ora di sistema. Facili da replicare per l'analista, resilienti su larga scala | Conficker, Bebloh |
| **PRNG-based** | Generatori pseudo-casuali (LCG, Mersenne Twister, xorshift). Seed statici, condivisi o derivati da valori esterni. Grande spazio di ricerca, bassa prevedibilità senza reverse | — |
| **Seed-and-key (crittografici)** | HMAC, SHA-2, AES, CRC. Alta entropia, difficili da prevedere senza la chiave | Bamital, Matsnu |
| **Wordlist-based** | Concatenazione di **parole del dizionario**: sembrano domini normali, ingannano i classificatori sull'entropia. **Ibridi**: wordlist + PRNG | Matsnu, Suppobox |

**Offuscamento lato rete:**

- **ago nel pagliaio**: ogni bot risolve centinaia di nomi, tutti **NXDOMAIN** tranne uno;
- **registrazioni just-in-time** e di breve durata: il dominio esiste per poche ore, i feed di reputazione arrivano tardi;
- **nessun endpoint stabile**: gli IoC di ieri sono inutili oggi;
- **domain flux + IP flux**: i domini generati puntano a reti **fast-flux**;
- **distribuzione su TLD e registrar** diversi (ccTLD con gestione degli abusi lenta);
- **fallback silenzioso**: il DGA si usa solo se i canali primari falliscono (ad esempio **Gameover Zeus**: P2P prima, DGA come riserva).

**Offuscamento lato analista:**

- **nessun IoC nel binario**: strings ed estrazione della config danno un **algoritmo**, non indirizzi;
- **seed dipendenti dal tempo**: un'esecuzione in sandbox vede solo i domini di oggi, spesso tutti già morti;
- **seed imprevedibili**: dati esterni come i **trending topic di Twitter** (Torpig) o i **tassi di cambio della BCE**;
- **codice del DGA offuscato**: costanti e tabelle di TLD cifrate, API risolte per hash;
- **comandi autenticati**: i bot verificano firme (ad esempio i comandi firmati RSA di Conficker), quindi anche registrando un dominio non puoi impartire ordini.

**Fare il reverse di un DGA:**

- **dinamico**: esegui con un **DNS finto** (INetSim, FakeNet-NG) e osservi la raffica di query. **Sposta l'orologio del guest**: se i nomi cambiano, il seed è temporale;
- **statico**: parti dalle **API di risoluzione** (`DnsQuery_A`, `getaddrinfo`, `gethostbyname`) e risali. Cerca la fonte del seed, le **costanti del PRNG**, pattern come **`% 26 + 'a'`** (generazione di lettere) e le **tabelle di TLD**;
- **reimplementa o emula** la routine (Python, emulatori);
- **risultato**: i **domini futuri**, quindi blocco preventivo, sinkholing, attribuzione della famiglia.

**Rilevare il traffico DGA:**

- **volume**: raffiche di **NXDOMAIN** da un host, molti domini mai visti;
- **caratteristiche lessicali**: lunghezza, entropia dei caratteri, probabilità degli n-grammi, sequenze di consonanti, rapporto di cifre;
- **comportamento di gruppo**: gli host infetti dalla stessa famiglia interrogano gli **stessi NXDOMAIN** (sistema Pleiades);
- **ML sulla stringa** (LSTM/CNN a livello di carattere): debole sui DGA a wordlist;
- **threat intel**: domini DGA precalcolati (**DGArchive**).

**Contrastare i DGA:**

- **prevedere e poi pre-registrare o bloccare** (Conficker Working Group + ICANN);
- **sinkholing per misurare**: un dominio DGA registrato dai ricercatori rivela gli host infetti. Con **Torpig** (2009) i ricercatori registrarono i domini futuri e **controllarono la botnet per dieci giorni**;
- **takedown coordinato**: **Operation Tovar** (2014) contro Gameover Zeus (sinkhole del P2P + DGA);
- **limiti**: costi e coordinamento tra registry, seed non deterministici, collisioni con domini legittimi.

### 4.3 DNS fast-flux

- **Rotazione rapida degli IP**: un dominio malevolo è associato a **centinaia o migliaia di IP**. I record **A** cambiano ogni pochi minuti o secondi, e ogni risposta restituisce un sottoinsieme diverso.
- **TTL molto bassi** (≤ 60 s): costringono a riinterrogare spesso.
- Gli IP restituiti sono **host compromessi che fanno da reverse proxy** verso pochi **backend nascosti** (*mothership*).

| Tipo | Cosa ruota | Difficoltà del takedown |
|---|---|---|
| **Single-flux** | Solo i record **A** (dominio → IP) | Si può agire sul DNS |
| **Double-flux** | Record **A e NS** (name server) | Molto più difficile: **ruota anche l'infrastruttura DNS** |

### 4.4 C2 a strati, redirector e fronting

- **Layered C2**: un'infrastruttura su più livelli (ad esempio **Emotet** ne aveva due).
- **Redirector**: front-end **usa e getta** che inoltrano il traffico dell'implant a un **backend nascosto**. Filtrano su URI, User-Agent o cookie: **scanner e analisti ricevono una pagina esca**. Un redirector "bruciato" si sostituisce senza toccare il core.
- **Domain fronting**: due nomi diversi nella stessa richiesta HTTPS. Lo **SNI TLS** (visibile) nomina un sito ad alta reputazione ospitato su una **CDN**, l'**header `Host` HTTP** (cifrato) nomina l'endpoint dell'attaccante sulla stessa CDN. Oggi la maggior parte delle grandi CDN **rifiuta le discrepanze** SNI/Host, quindi la tecnica è in declino.

### 4.5 C2 peer-to-peer

- **Nessun server centrale**: ogni bot ha una **lista di peer** e i comandi si propagano nella rete.
- Esempi: **Storm** (2007, basato su Kademlia), ZeroAccess, Sality, **Gameover Zeus** (P2P + DGA di riserva).
- **Cosa estrarre**: peer di bootstrap, formato dei messaggi, crittografia e **verifica delle firme**.
- **Takedown**: sinkholing e **avvelenamento della lista dei peer** (Rossow et al., *SoK: P2PWNED*, IEEE S&P 2013).
- **Rilevamento**: molti flussi in uscita verso **IP residenziali**, UDP su porte alte, alto *fan-out* da un singolo host.

---

## 5. Analizzare il protocollo C2

### 5.1 Obiettivi dell'analisi approfondita

- **Copertura completa** delle funzionalità: fornisci **nuovi input** per portare il malware su percorsi non usati, con **INetSim, FakeNet-NG o script custom** che imitano il C2.
- **Capire le funzionalità**, compresi input e output:
    - l'**analisi statica** trova **dove e come** viene generato il contenuto (ad esempio il beacon);
    - l'**analisi dinamica** **conferma** il comportamento atteso.
- **Evita l'over-analysis.**

### 5.2 Trovare il codice di rete

- Cerca le funzioni che usano **API di rete** (`send`/`recv`, `InternetOpenUrl`, `URLDownloadToCacheFileA`, `HttpSendRequest`, `DnsQuery`…) e guarda il **codice attorno**.
- **All'indietro** dalla chiamata: come viene **costruito** l'URL o il beacon (sprintf, encoding).
- **In avanti**: come viene **usata la risposta** (parsing dei comandi).
- Parti dalle **stringhe** (URL con segnaposto, format string) e usa le **cross-reference** per arrivare al codice che le usa.

!!! esempio "Lab08: Lab11-01.exe (cap. 14 del libro)"
    | Passo | Osservazione |
    |---|---|
    | **Import** | API di rete ad **alto livello** (urlmon/WinINet: **`URLDownloadToCacheFileA`**). `GetCurrentHwProfileA` e `GetUserNameA` raccolgono identificativi della macchina e dell'utente |
    | **Stringhe** | URL `http://www.practicalmalwareanalysis.com/%s/%c.png` (**segnaposto**: il percorso non è statico, viene calcolato), `%c%c:%c%c:%c%c:…` (**formato tipo MAC address/GUID**), `%s-%s`, un **alfabeto di 64 caratteri** (encoding tipo **Base64**) |
    | **Esecuzione con FakeNet-NG** | Query DNS per `www.practicalmalwareanalysis.com` (intercettata dal DNS di FakeNet e risolta in locale), poi `GET /<stringa>/<carattere>.png HTTP/1.1` ricevuta dal listener HTTP. La stringa **non cambia** tra un'esecuzione e l'altra (a pochi secondi di distanza) |
    | **Interpretazione** (analisi statica dalla `URLDownloadToCacheFileA` all'indietro) | Il beacon codifica **GUID del profilo hardware + nome utente** (`%s-%s`), codificati in **Base64 (anche custom)**. Il **nome del file `.png`** è l'ultimo carattere della stringa codificata. Il malware poi si aspetta di scaricare un file: la risposta standard di FakeNet non è quella attesa, quindi la parte successiva non si attiva |
    | **Signature** | Dominio, struttura dell'URI (`/<base64 stabile>/<un carattere>.png`), stringa stabile per ogni host (fingerprint della vittima). Va **generalizzata** con una `pcre` in Snort |

    Le domande del lab sono il **modello per l'esame**: *"Quali attività di rete osservi? Che strategia usa per il beacon? Come è costruito il beacon? C'è un encoding? Cosa si aspetta dal C2?"* Anche i piccoli dettagli (la stringa costante tra esecuzioni) vanno nel report.

---

## Formule, sintassi e schemi chiave

| Concetto | Da ricordare |
|---|---|
| Funzioni del C2 | check-in (fingerprint), tasking, esfiltrazione, configurazione |
| Paradigmi | **pull** (comune, passa NAT e firewall) · push (bind shell) · interattivo · fallback (T1008) |
| Jitter | sleep ± jitter% → [sleep·(1−j), sleep·(1+j)]. Battuto dalla statistica (RITA) |
| OPSEC | mai `whois`/`dig` dal proprio IP; VM dedicata + VPN/cellulare/cloud; attenzione ai motori di ricerca; domini esca degli attaccanti |
| Snort | `content`, `pcre`, `flow`, `isdataat`, `distance`, `msg`, `sid`, `rev`, `classtype` |
| Nascondere | mimicking HTTP/S e DNS · User-Agent credibile · servizi legittimi T1102 (dead drop, Telegram, Drive, EtherHiding) · TLS (JA3/JA4, JARM, certificati) · DNS tunneling (TXT/A/latenza) |
| Rendezvous | **DGA** (time / PRNG / crypto / wordlist) · **fast-flux** (single: A; double: A+NS) · redirector · domain fronting · **P2P** |
| Reverse di un DGA | DNS finto + cambio dell'orologio; statico da `DnsQuery_A`/`gethostbyname`, `% 26 + 'a'`, tabelle di TLD; reimplementazione in Python |
| Contromisure | sinkholing, pre-registrazione, takedown coordinati (Conficker WG, Torpig, Operation Tovar) |

---

## Domande di autoverifica

1. Descrivi le **funzioni** di un canale C2 e confronta i paradigmi **pull** e **push**. Perché il pull è il più diffuso, e che ruolo hanno **sleep** e **jitter**? Perché il jitter non basta contro l'analisi statistica?
2. Cos'è l'**OPSEC** nell'analisi del malware? Elenca almeno tre modi in cui un attaccante può accorgersi di essere analizzato e tre tattiche per evitarlo. Perché `whois`/`dig` vanno usati con cautela?
3. Spiega come il malware **nasconde il canale C2**: protocol mimicking, servizi web legittimi (dead drop resolver, API di Telegram e Drive), TLS e **DNS tunneling**. Quali indicatori restano comunque osservabili?
4. Cos'è un **DGA** e perché crea un'**asimmetria** a favore dell'attaccante? Descrivi la tassonomia dei DGA, come se ne fa il reverse (statico e dinamico) e come si contrastano (casi Conficker, Torpig, Gameover Zeus).
5. Confronta **fast-flux** single e double, **redirector**, **domain fronting** e **C2 P2P**. Nel Lab11-01, come si arriva dalle stringhe e da FakeNet a capire come è costruito il beacon, e come scriveresti una regola Snort generalizzata?


<div style="page-break-before: always"></div>

# Capitolo 11 — La Cyber Kill Chain e l'Intelligence-Driven Defense *(solo MAIF)*

<p class="footer-src">Fonti: slide <em>MAIF-01-killchain</em> · Lezioni del 01/10 (pt. 1, registrazione dell'anno precedente), 08/10 (pt. 2) e 22/10 (pt. 3) · Prof. L. Querzoni</p>

## Panoramica dell'argomento

La parte MAIF del corso guarda gli attacchi dal punto di vista di chi deve **difendere un'organizzazione**: chi sono gli attaccanti, cosa vogliono, come si sono evoluti, e soprattutto **come organizzare le informazioni** su un incidente per trasformarle in decisioni. La **Cyber Kill Chain** di Lockheed Martin è il modello più usato per descrivere le fasi di un'intrusione. Non è solo descrittivo: è uno **strumento operativo** per ricostruire un incidente a partire da un indizio, scegliere le contromisure (*courses of action*) e studiare **campagne** di un attaccante persistente. All'esame MAIF questa parte compare nel **questionario Vero/Falso**.

!!! esame "Formato della prova scritta MAIF"
    **10 domande Vero/Falso** sugli argomenti delle lezioni del giovedì. Servono **almeno 6 risposte corrette su 10**. La prova **non fa media** (il voto viene solo dalla parte pratica) ma è **obbligatoria** per registrare il voto. Di solito si sostengono le due parti insieme, ma si possono separare.

---

## 1. Il contesto: perché la sicurezza informatica conta

### 1.1 Definizioni

- **Cyber security**: *"preservazione di confidenzialità, integrità e disponibilità dell'informazione nel Cyberspace"* (ISO 27000).
- **Cyberspace**: *"l'ambiente complesso risultante dall'interazione di persone, software e servizi su Internet tramite dispositivi e reti, che non esiste in alcuna forma fisica"* (NIST).

### 1.2 Casi emblematici

| Anno | Evento | Lezione |
|---|---|---|
| 2016–17 | **Yahoo**: nel 2017 Verizon rivela che **tutti i 3 miliardi** di account sono stati probabilmente compromessi | Dimensione dei data breach |
| 2016 | **Mirai**: botnet di dispositivi **IoT** usata per DDoS enormi | Dispositivi insicuri come armi |
| 2017 | **Equifax**: dati di 143 milioni di consumatori, **vulnerabilità nota non patchata** | Patch management |
| 2016–17 | **Shadow Brokers** pubblicano gli strumenti dell'**Equation Group** (NSA), compresi degli 0-day | Armi da stato in mano a tutti |
| 2017 | **WannaCry** (EternalBlue) e **NotPetya** (ransomware trasformato in **malware distruttivo** contro l'Ucraina) | Crescita del ransomware, exploit avanzati |
| 2017 | La **FDA** richiama **pacemaker** vulnerabili | Impatto fisico e sanitario |
| 2019– | **LockBit**: Ransomware-as-a-Service, tripla estorsione (cifratura, pubblicazione dei dati, pressione con DDoS o sugli utenti finali), bug bounty, customer care, **modello basato sulla fiducia** | Il crimine come business |
| 2020 | **SolarWinds / SUNBURST**: il software Orion compromesso inietta la backdoor in decine di migliaia di sistemi (poi TEARDROP e beacon Cobalt Strike) | **Sicurezza della supply chain** |
| 2021 | **Log4j** (CVE-2021-44228) | L'open source **non è garanzia** di sicurezza |
| 2024 | **xz Utils**: backdoor fortemente offuscata introdotta da uno sviluppatore malevolo infiltrato nella comunità open source | Attacchi alla supply chain open source |

**Mercato nero dei dati** (prezzo per record, fonte CNBC): numeri di previdenza sociale 2–25 $, patenti 10–20 $, dati bancari 15–25 $, carte di credito 10–20 $, dati sanitari 10–1000 $, **passaporti > 1000 $**. I mercati neri offrono anche strumenti avanzati di ricerca nei dati.

**Rilevanza politica**: piano nazionale di cybersecurity di Obama (2016); Juncker (2017) indica la cybersecurity come **seconda sfida più importante** per l'UE. La **cyberwarfare** è una realtà di ogni conflitto moderno (rapporto Microsoft sull'Ucraina).

### 1.3 Le 5W di un attacco

| Domanda | Risposte |
|---|---|
| **WHO** (bersagli) | Singoli utenti; industrie (finanza, sanità, energia, IT, manifattura); **pubblica amministrazione**; militare e difesa |
| **WHO** (minacce) | Hacker, **attivisti**, operazioni sotto copertura, **spionaggio industriale**, cyberterroristi, **cyberwarfare** |
| **WHO** (altri attori) | Ricerca (accademia, agenzie, individui), aziende ed esperti di sicurezza, **white-hat hacker**, **CERT** e agenzie governative |
| **WHAT** | Furto di dati, controllo delle macchine, frode finanziaria, interruzione dell'operatività, *defacing*, **danni fisici** |
| **WHY** | **Guadagno economico**, politica e **hacktivism**, **doxing**, terrorismo e cyberwarfare, vendetta |
| **WHEN/WHERE** | Ovunque e continuamente (mappe live come cybermap.kaspersky.com) |

### 1.4 Evoluzione del malware (tappe da ricordare)

| Anno | Malware | Caratteristica |
|---|---|---|
| 1998 | **CIH (Chernobyl)** | Studente taiwanese. ~1 KB, infetta i PE senza farli crescere. **Sovrascrive il primo MB dei dischi** e prova a **riscrivere il BIOS flash** (danno hardware). 60 milioni di PC, 1,6 miliardi $ |
| 1998 | — | Primo **DDoS distribuito** |
| 2001 | **Code Red** | Bug di Microsoft IIS, defacing, colpisce siti del governo USA (sito della Casa Bianca fermato). 359.000 host al picco |
| 2003 | **Slammer** | Il worm **più veloce di sempre**: >75.000 host (90% dei bersagli) in **meno di 10 minuti**. Buffer overflow in MS SQL Server. Nessun payload dannoso ma **saturazione della banda** (bancomat di Bank of America, 911, una centrale nucleare in Ohio) |
| 2004 | **MyDoom** | Primo worm serio **via spam**. DDoS contro sco.com + backdoor |
| 2005 | **Poison Ivy** | Primo esempio di **RAT** (Remote Access Trojan): sorveglianza, esfiltrazione |
| 2007 | **Zeus** | **Keylogger** per credenziali bancarie, via phishing, nascosto con certificato fidato. Botnet più grande dell'epoca (~3,6 milioni di PC solo negli USA) |
| 2008 | **Agent.btz** | Furto di dati via **chiavette USB** (la prima lasciata nel parcheggio di una base militare USA). Primo spyware? |
| 2010 | **Stuxnet** | Prima **cyber-arma** di complessità senza precedenti. Sabota l'arricchimento dell'uranio in Iran: fa girare le centrifughe fuori specifica **mostrando valori normali** alle console SCADA. Attribuita (non confermato) a USA e Israele |
| 2011 | **DigiNotar** | Prima volta che il bersaglio è una **Certification Authority root**: centinaia di certificati validi emessi, CA messa in blacklist, **bancarotta** |
| 2012 | **Flame** | Malware modulare per spionaggio mirato (Iran). Firmato con un certificato fraudolento ottenuto con una **collisione MD5** |
| 2017 | **WannaCry, NotPetya** | Ransomware + exploit avanzati (EternalBlue). NotPetya usato come arma distruttiva |

**Evoluzione dell'attaccante**: dal "ragazzino nerd" agli **esperti** fino alle **organizzazioni criminali strutturate**. Sono cambiate soprattutto le **motivazioni**: dal *"sono un hacker, figo eh?"* alla dimostrazione o protesta, fino a **profitto**, **spionaggio** e monitoraggio.

### 1.5 Il panorama attuale (dati Verizon DBIR e altri)

- **Costi** crescenti (Accenture 2019): il malware è l'attacco più frequente e costoso. Phishing e social engineering colpiscono l'85% delle organizzazioni.
- **Attori**: prevalentemente **esterni**, soprattutto **criminalità organizzata**, poi attori statali. Tra gli interni spiccano gli **amministratori di sistema**. Motivazione dominante: **economica**, poi **spionaggio**.
- **Asimmetria temporale**: la compromissione richiede spesso **minuti o meno** (87%), mentre la scoperta richiede **mesi o più** (68%), e spesso è una **terza parte** ad accorgersene (forze dell'ordine, partner, clienti).
- Il denominatore comune di quasi il 90% degli incidenti sono **le persone** (*"I am the problem"*).
- **Vulnerabilità vecchie** ancora sfruttate: il **99,9%** delle vulnerabilità sfruttate era stato compromesso **più di un anno** dopo la pubblicazione della CVE (DBIR 2015). **10 CVE** coprono quasi il **97%** degli exploit. Allo stesso tempo, **metà** delle CVE sfruttate passa dalla pubblicazione all'exploit **in meno di un mese**: il tempo di weaponization è critico.
- **Consapevolezza e organizzazione aiutano**: il Cyber Security Report italiano 2014 (CIS) mostra che le PA con **risk assessment, piano di risposta e ISMS** hanno risultati nettamente migliori in *Defense*, *Organization* e *Awareness*.

---

## 2. Anatomia di un attacco moderno

Gli attacchi più pericolosi oggi sono caratterizzati da:

- **targeting preciso** (campagne di massa contro bersagli precisi);
- **controllo completo** del bersaglio (RAT, accesso remoto + **privilege escalation**);
- attacchi e compromissioni **multi-step**: l'attaccante punta al controllo totale;
- **persistenza a lungo termine** (**APT**, *Advanced Persistent Threat*): **più backdoor**, alcune **silenti** per avere un accesso di riserva dopo la bonifica;
- **offuscamento** dell'attività: aggiramento delle misure di sicurezza ed **evasione**.

---

## 3. La Intrusion Kill Chain (Lockheed Martin)

Modello in **7 fasi**, preso in prestito dal gergo militare. Le slide dell'intro del capitolo 1 lo presentano in una variante a 8 passi (persistence, callback, exfiltration, lateral spread): la versione canonica è questa.

| # | Fase | Contenuto | Durata tipica |
|---|---|---|---|
| 1 | **Reconnaissance** | Definizione della superficie d'attacco, ricerca della strategia migliore. **Profilazione** del bersaglio tramite social media, fonti pubbliche, **doxing**. *Fase molto sottovalutata* | giorni / mesi |
| 2 | **Weaponization** | Un attacco teorico (o un PoC) diventa **codice funzionante**. Richiede **forti competenze tecniche** e spesso è **"esternalizzata"**. Gli **0-day** sono preziosissimi (venduti sui mercati neri) e valgono **finché restano segreti** | giorni / mesi |
| 3 | **Delivery** | L'exploit arriva tramite un **vettore**: **phishing**, **spear phishing** (mirato), **watering hole** (si compromette un sito frequentato dalle vittime). Formati: EXE, ZIP, documenti Office, PDF, JavaScript, Flash… L'**email** è il vettore dominante (92,4%) e i file di primo stadio sono soprattutto **.js** (37%), .vbs, Office e PDF, che poi scaricano il secondo stadio (EXE) | minuti / ore |
| 4 | **Exploitation** | Metodo d'attacco: **0-day**, vulnerabilità nota, **misconfiguration**, **comportamento scorretto dell'utente** | millisecondi |
| 5 | **Installation** | Download del payload, che deve restare **offuscato** mentre attraversa le difese perimetrali: canali sicuri, **offuscamento e polimorfismo**, cifratura, **steganografia**, "usa la fantasia" (tweet, messaggi Facebook…) | millisecondi |
| 6 | **Command & Control (C2)** | Il payload **ripulisce le tracce** dell'infiltrazione, può usare exploit locali per **elevare i privilegi**. Da qui **rilevare l'intrusione è difficilissimo**. Contatta il C2 per istruzioni e moduli, in modo offuscato. Esempi: *downloader.BMP.exe* (comandi cifrati nell'**header di un BMP**), *TROJAN.MSIL.BERBOMTHUM.AA* (comandi nascosti in **immagini JPG su Twitter**: `/print` screenshot, `/processos`, `/clip`, `/username`, `/docs`) | **anni** |
| 7 | **Actions on Objectives** | **Esfiltrazione** (password, chiavi private, documenti, informazioni sulla rete. Con privilegi di admin: installare software, **impersonarti**, fare da **proxy**, **spiarti con la webcam**…). **Lateral spread**: il tuo PC è solo un punto d'accesso a una rete più ampia, e l'attaccante esplora con calma per **restare il più a lungo possibile** | **anni** |

!!! semplice "Cos'è una vulnerabilità?"
    Immagina tre insiemi: i **requisiti** (cosa il software dovrebbe fare), le **funzionalità implementate** (cosa fa davvero) e, dentro queste, **bug** e **feature non desiderate, non progettate o non documentate**. Le **vulnerabilità potenziali** stanno in quella zona di comportamenti non previsti.

!!! esame "Concetti da ricordare per il V/F"
    - La **reconnaissance** è una fase **sottovalutata**, e la **weaponization** è quella che richiede **più competenze tecniche** (spesso esternalizzata).
    - **Delivery, exploitation, installation** durano **minuti, ore, millisecondi**. **C2 e actions on objectives** possono durare **anni**.
    - Uno **0-day** vale finché resta **segreto**. Le vulnerabilità **vecchie** restano largamente sfruttate.

---

## 4. Intelligence-driven defense: usare la kill chain per difendersi

La kill chain non è solo un modo per **descrivere** un incidente: è uno **strumento operativo** per **analizzare** le informazioni raccolte, nella fase di *analysis & production* del ciclo di intelligence (capitolo 12).

### 4.1 Gli indicatori

Un **indicatore** è qualsiasi informazione che descrive **in modo oggettivo** un'intrusione.

| Tipo | Definizione | Esempi |
|---|---|---|
| **Atomico** | Non si può scomporre senza perdere significato | **Indirizzo IP**, email, dominio |
| **Calcolato** (*computed*) | Derivato dai dati dell'incidente tramite elaborazione | **Hash** di un file, **espressione regolare** |
| **Comportamentale** (*behavioral*) | Combinazione di indicatori atomici e calcolati con **logica combinatoria** e quantificatori | *"L'intruso usa inizialmente una backdoor (hash) che genera traffico che corrisponde a una regex, a una certa frequenza, verso un certo IP"* |

Atomici e calcolati sono indicatori di **basso livello** (*raw*), ma non tutti allo stesso modo: un **dominio** porta con sé più informazioni (IP associati, dati di registrazione) di un semplice hash.

### 4.2 Il ciclo di vita di un indicatore

```
REVEALED ──(corrisponde a un PIR? lo sfrutto)──► MATURE ──(viene "colpito")──► UTILIZED
   ▲                                                                              │
   └──────────── l'analisi dell'evento genera NUOVI indicatori ◄──────────────────┘
```

1. **Revealed**: ne vieni a conoscenza (dalla tua analisi, da un report esterno, da un feed CTI).
2. **Mature**: lo **sfrutti**, perché corrisponde a un **PIR** (*Priority Intelligence Requirement*, capitolo 12): lo inserisci nella configurazione dell'**EDR** o del firewall, oppure valuti l'impatto di quel comportamento sul business. A questo punto è già **intelligence azionabile**.
3. **Utilized**: viene effettivamente usato, cioè **"colpito"**. Ad esempio il firewall registra un tentativo di connessione verso l'IP del C2 da un PC che non sapevi compromesso: hai **bloccato** l'esfiltrazione **e** scoperto un nuovo host da analizzare, che genera **nuovi indicatori**.

Molti indicatori maturi **non vengono mai utilizzati**: non rivedrai più quel malware, che è una buona notizia.

### 4.3 Il valore di un indicatore

Il valore **reale** si conosce solo **a posteriori** (dopo l'uso), ma serve stimarlo **prima** per decidere le priorità. Si usa come **proxy** il **costo imposto all'attaccante** per aggirare la contromisura basata su quell'indicatore: è la **Pyramid of Pain** (capitolo 12).

- **IoC** (*Indicator of Compromise*): descrive accuratamente **una specifica intrusione** (hash, dominio del beacon). Uso **reattivo**: blocco, **sinkhole** (il DNS interno risolve il dominio del C2 verso una macchina tua: l'attaccante non se ne accorge e tu osservi il comportamento). Lo usa il **SOC**.
- **IoA** (*Indicator of Attack*): i **TTP**, cioè **come si comporta abitualmente** un attaccante. Uso **proattivo**: cercare segni di un attaccante non ancora rilevato (**threat hunting**).
- **Tool** e **network/host artifact** stanno al confine tra le due categorie.

!!! semplice "Perché si punta al costo per l'attaccante"
    L'attaccante razionale agisce in modo **cost-effective**. L'unico modo per fermarlo è fare in modo che **il costo del successo superi la ricompensa**. Non si tratta tanto di **bloccarlo** quanto di **scoraggiarlo**, come con la serratura di casa: basta che la tua sia migliore di quella del vicino, e il ladro passa oltre.

---

## 5. Kill chain analysis: ricostruire un incidente

**Scenario** (lezione): un dipendente nota il PC lentissimo, l'help desk vede un **processo sconosciuto al 100% di CPU**, la macchina viene isolata. Il primo indicatore è l'**hash del file**, che si mappa sulla fase di **Installation**.

**Metodo:**

1. **Àncora**: piazza l'indicatore iniziale sulla fase corrispondente.
2. **Analisi all'indietro** (verso la reconnaissance): *"per installare questo campione, cosa deve aver fatto prima l'attaccante?"*
    - Formula **ipotesi**: l'utente ha installato software? (No, non ha i diritti.) È stata sfruttata una **vulnerabilità** nel software installato? Elenca il software e le versioni, cerca CVE compatibili. Come è arrivato il codice? Link malevolo (controlla la cronologia del browser) o allegato email (controlla la casella)?
    - **Ogni ipotesi deve avere una regola di falsificazione**: un fatto che, se vero, la **smentisce**. Così escludi quelle non credibili.
    - Per le ipotesi credibili: *"se è andata così, dovrei trovare queste tracce"*. Questo ti spinge a ispezionare **altri asset** e log.
    - Esempio: trovi un'**email con un Excel pieno di macro offuscate**, cioè un nuovo indicatore sulla fase di Delivery.
3. **Analisi in avanti**: il malware ha contattato un C2? Ha fatto altro su questa o altre macchine?
4. A ogni fase identifica i **gap** e cerca **evidenze** per colmarli. Se le trovi, il gap si chiude con un nuovo indicatore. **L'assenza di prove non falsifica un'ipotesi**: l'attaccante nasconde le tracce, e il gap resta aperto ma possibile.

**Risultato tipico**: file installati, IP contattato via HTTP, **CVE del 2009 non patchata**, email (oggetto, IP e indirizzo mittente, corpo), allegato **cifrato** con algoritmo e chiave noti, **lista dei destinatari ricavata da un PDF dimenticato sul sito aziendale** (`tcnom.pdf`): reconnaissance! Ogni elemento è un **IoC**, già **azionabile** a basso livello: patch dei PC vulnerabili, blocco del mittente, hash nell'EDR, regola firewall sull'IP.

---

## 6. Courses of Action (CoA): la matrice delle contromisure

Per ogni **fase** della kill chain e per ogni **indicatore** si sceglie un'**azione**:

| Azione | Significato | Esempio |
|---|---|---|
| **Detect** | **Sapere** che l'indicatore viene usato di nuovo | Regola sul mail server che **dà l'allarme** per email con quelle caratteristiche (delivery); **IDS/EDR** per l'exploitation; **web analytics** per accessi sospetti a file poco usati (reconnaissance: il PDF dimenticato) |
| **Deny** | **Impedire** che l'incidente avvenga | **Eliminare l'allegato** (delivery); **patchare** la vulnerabilità (exploitation); firewall sull'IP del C2 |
| **Disrupt** | **Interrompere** l'attacco in corso | L'EDR **termina** il processo che scrive nella memoria di un altro processo; **DEP** (Data Execution Prevention) |
| **Degrade** | **Ridurre l'efficacia** dell'attacco | Contro un DDoS: il load balancer dirotta le richieste di un certo autonomous system su una sola macchina. L'attaccante deve spendere di più |
| **Deceive** | Far credere all'attaccante di **avere successo**, deviandolo su un'infrastruttura finta | L'email viene aperta in un ambiente simulato (**honeypot**) con **dati falsi**: si osserva cosa fa senza impatto reale |
| **Destroy** | **Eliminare la capacità** dell'avversario | DDoS o intrusione nel C2. **In Italia ed Europa è illegale** per privati e aziende: è riservata alle **forze dell'ordine**. Negli USA alcune modifiche legislative la consentono, con autorizzazione. Esiste una zona grigia per i servizi acquistati all'estero |

La matrice serve a **pianificare gli investimenti**: cosa si implementa subito cambiando una configurazione, cosa richiede budget. Poi va **monitorata l'efficacia** delle misure adottate.

---

## 7. Campaign analysis e altri usi della kill chain

### 7.1 Studiare una campagna

Contro un attaccante **persistente** non si studia più il singolo incidente ma la **campagna**: si mappano **affiancati** sulla kill chain gli indicatori di più tentativi di intrusione.

- **Tentativo 1** (riuscito) → ti difendi. **Tentativo 2** (bloccato al delivery): stesso mittente e stesso algoritmo di cifratura, ma oggetto, destinatari e IP diversi. L'attaccante cambia **dettagli minimi**: è motivato ma investe poco. **Tentativo 3**: cambia mittente, oggetto e corpo, e soprattutto **passa da una vecchia CVE a uno 0-day di PowerPoint** scoperto 3 giorni prima, cambiando la chiave ma **non l'algoritmo**. È **molto motivato** (lo 0-day costa).
- L'attaccante cambia prima gli indicatori **in basso** nella Pyramid of Pain (costano meno) e poi, se non basta, quelli più in alto.
- **Inflection point**: gli indicatori che restano **stabili** da un'intrusione all'altra. L'attaccante, per qualche motivo, non vuole investire nel cambiarli: diventano un **profilo dell'attaccante**, utile per **attribuire** nuovi tentativi allo stesso attore.

!!! esame "Trappole nell'attribuzione"
    - Stesso **IP del C2** ≠ stesso attaccante: potrebbe essere una macchina compromessa le cui **credenziali sono vendute** sul mercato nero a più attori.
    - Stessa **vulnerabilità** ≠ stesso attaccante: dopo la pubblicazione di una CVE **tutti** corrono a sfruttarla (oggi anche generando l'exploit con l'AI e scansionando tutto IPv4).
    - Ciò che caratterizza davvero un attore sono i **comportamenti (TTP)**, in cima alla piramide.

### 7.2 Altri usi della kill chain

- **Pianificazione delle contromisure** a livello operativo (la matrice CoA).
- **Coverage assessment**: le difese coprono tutte le fasi e tutti gli indicatori noti? Ci sono **gap**?
- **Valutazione dell'efficacia** delle contromisure: quali hanno funzionato contro i tentativi ricevuti?
- **Analisi post-mortem**: dopo un attacco riuscito, cosa si poteva fare meglio in ogni fase?
- **Pianificazione degli investimenti**.

### 7.3 Limiti della kill chain

- Dà **una sola vista**: l'**evoluzione temporale** fase per fase. **Non correla** natura dell'attaccante, natura della vittima e asset usati.
- Organizza **IoC**, che sono **conseguenze** dell'uso di una tecnica: evidenze spesso **incomplete** per ricostruire i TTP. Per questo è così difficile risalire la Pyramid of Pain.
- È centrata sugli **attacchi basati su malware**: un DDoS si può mappare, ma forzando lo strumento.
- Assume che l'attaccante segua un **playbook** preciso, mentre a volte devia per opportunità.

Per questo gli analisti la **affiancano** ad altri modelli, primo fra tutti il **Diamond Model** (capitolo 12), dove il legame temporale scompare e ogni evento è descritto da **adversary, capability, infrastructure, victim**.

---

## Formule, sintassi e schemi chiave

```
RECON → WEAPONIZATION → DELIVERY → EXPLOITATION → INSTALLATION → C2 → ACTIONS ON OBJECTIVES
giorni/mesi  giorni/mesi   min/ore      ms              ms          anni        anni
```

| Concetto | Da ricordare |
|---|---|
| Indicatori | **atomico** (IP, email) · **calcolato** (hash, regex) · **comportamentale** (combinazione + logica) |
| Ciclo di vita | **revealed → mature → utilized** (e nuovi indicatori) |
| IoC e IoA | IoC = specifico, reattivo (SOC); IoA = TTP, proattivo (threat hunting) |
| Kill chain analysis | àncora → all'indietro (ipotesi + falsificazione) → in avanti → colmare i gap |
| CoA | **Detect, Deny, Disrupt, Degrade, Deceive, Destroy** (Destroy illegale per i privati in Italia/UE) |
| Campaign analysis | indicatori affiancati; **inflection point** = indicatori stabili → profilo / attribuzione |
| Usi | contromisure, coverage assessment, efficacia, post-mortem, investimenti |
| Limiti | solo vista temporale, solo IoC, centrata sul malware, assume un playbook |

---

## Domande di autoverifica

1. Elenca le **7 fasi** della Cyber Kill Chain con la loro durata tipica. In quale fase un attaccante ha più bisogno di competenze tecniche, e quale è considerata più sottovalutata?
2. Distingui indicatori **atomici**, **calcolati** e **comportamentali**. Descrivi il **ciclo di vita** di un indicatore e la differenza tra **IoC** e **IoA**.
3. Partendo dall'hash di un processo sospetto, descrivi come si conduce una **kill chain analysis** all'indietro e in avanti. Che ruolo hanno le **regole di falsificazione** e come vanno trattati i gap senza evidenze?
4. Illustra la matrice delle **Courses of Action** (Detect, Deny, Disrupt, Degrade, Deceive, Destroy) con un esempio per ciascuna. Perché *Destroy* non è praticabile da un'azienda italiana?
5. Cos'è un **inflection point** nell'analisi di una campagna e perché aiuta l'**attribuzione**? Perché lo stesso IP di C2 o la stessa CVE non bastano ad attribuire due attacchi allo stesso attore? Quali sono i **limiti** della kill chain?


<div style="page-break-before: always"></div>

# Capitolo 12 — Modelli per la Cyber Threat Intelligence *(solo MAIF)*

<p class="footer-src">Fonti: slide <em>MAIF-02-models_for_threat_intelligence</em> · Lezione del 15/10 (Models for threat intelligence) e seconda parte della lezione del 22/10 (Killchain pt. 3: Pyramid of Pain e Diamond Model) · Prof. L. Querzoni</p>

## Panoramica dell'argomento

Contro attaccanti motivati e persistenti (**APT**) non basta reagire agli incidenti: bisogna **conoscere l'avversario**, cioè chi è, cosa vuole, come agisce e quali contromisure funzionano. La **Cyber Threat Intelligence (CTI)** trasforma **dati** grezzi in **intelligence** che **riduce l'incertezza di una decisione** di qualcuno nell'organizzazione. Qui impari cos'è (e cosa **non** è) la CTI, chi la usa e a quali livelli, il **ciclo di intelligence** con i **PIR**, le fonti, la **Pyramid of Pain** per valutare gli indicatori, e il **Diamond Model** per analizzare gli incidenti, complementare alla kill chain del capitolo 11.

---

## 1. Che cos'è la CTI

### 1.1 Cosa cerchiamo

Gli attacchi più pericolosi sono caratterizzati da **targeting preciso**, tecniche avanzate di intrusione e offuscamento, **controllo completo** (RAT) e **persistenza a lungo termine** (APT). L'attaccante ha **motivazioni, risorse e competenze** sufficienti per provarci a lungo, con più approcci. Per proteggerci dobbiamo sapere:

- **chi** sono;
- **quali obiettivi** hanno. Le motivazioni cambiano il modo di agire: un attaccante politico che vuole danneggiare la reputazione potrebbe lanciare una campagna di fake news invece di compromettere i sistemi;
- **come** agiscono contro di noi;
- quali **misure preventive** sono più efficaci.

!!! esame "Definizione"
    **La Cyber Threat Intelligence è informazione analizzata sugli avversari che riduce l'incertezza di una specifica decisione presa da uno specifico consumatore.**

### 1.2 Cosa la CTI **non** è

| Non è… | Perché |
|---|---|
| **Un feed** | Un abbonamento che consegna flussi di indicatori fornisce **dati sulle minacce, non intelligence**: nessuno li ha analizzati per te, e nessuno conosceva le tue decisioni. Non è **contestualizzato** sul tuo caso |
| **Uno strumento** | Una piattaforma memorizza e instrada l'intelligence, **non la produce**. *"Installare un'istanza di MISP non crea una capacità di CTI."* |
| **Le notizie** | Sapere che c'è stato un breach è **awareness**. Sapere **cosa implica per la tua esposizione** è intelligence |
| **"Teatro dell'attribuzione"** | Nominare un attore statale è l'output **più visibile** e quasi mai **il più utile**. La maggior parte del valore si produce molto più in basso |

### 1.3 Dato, informazione, intelligence

Lo stesso oggetto, ad esempio un IP, ha significati diversi a seconda di **quanto è elaborato**:

| Livello | Esempio | Caratteristiche |
|---|---|---|
| **Dato** | `185.220.101.47` | Fatto isolato. Nessun contesto né significato. **Non supporta decisioni** |
| **Informazione** | *"Exit node Tor, visto in 12 sessioni contro il portale VPN"* | Il fatto è messo **in contesto e correlato**. Utile, ma **non ancora azionabile** |
| **Intelligence** | *"Probabile ricognizione di credential stuffing, coerente con la campagna X"* | Un **giudizio con incertezza dichiarata**. **Cambia una decisione**: imporre l'**MFA** sul portale |

!!! esempio "Due organizzazioni, lo stesso dato"
    | Organizzazione A | Organizzazione B |
    |---|---|
    | **Blocca l'IP** | **Chiede chi c'è dietro** |
    | Ticket chiuso in 4 minuti | Fa *pivoting* sull'IP e trova **9 domini fratelli** |
    | L'avversario **ruota l'infrastruttura** lo stesso giorno | Riconosce una **campagna contro il proprio settore** |
    | Non si è imparato nulla: il lavoro si ripete la settimana dopo | **Cambia una decisione di controllo degli accessi**, non solo una regola del firewall |

---

## 2. Chi usa la CTI e a che livello

| Consumatore | Decisione | Prodotto di cui ha bisogno | Orizzonte |
|---|---|---|---|
| **SOC L1/L2** | Escalare o chiudere | Indicatori **arricchiti e contestualizzati** | **Minuti** |
| **Incident Response** | Contenere e delimitare l'intrusione | Profilo TTP dell'attore, indicatori correlati | Ore–giorni |
| **Threat Hunting** | Quale ipotesi testare | TTP prioritizzati, *hunt package* | Giorni |
| **Detection Engineering** | Quale rilevamento scrivere | Analisi dei gap di copertura **ATT&CK** | Settimane |
| **Vulnerability Mgmt** | Cosa patchare prima | **Evidenze di sfruttamento attivo** | Settimane |
| **Red/Purple Team** | Quale avversario emulare | Piano di emulazione | Mesi |
| **Risk / CISO** | Dove investire | Profilo di minaccia dell'organizzazione | Trimestri |
| **Board / executive** | Budget e priorità | Executive brief in formato **BLUF** (*Bottom Line Up Front*) | Anni |
| **Legal / Compliance** | Se notificare | Ricostruzione **datata e fattuale** | Scadenze legali |

### 2.1 I tre livelli di intelligence

**Esempio**: una campagna di phishing contro l'ufficio finanza, raccontata a tre consumatori diversi.

| Livello | Destinatario | Obiettivo | Contenuto | Validità |
|---|---|---|---|---|
| **Tattico** | **SOC** (operatori di sicurezza) | Bloccare e rilevare | Domini mittenti e pattern di URL, **hash** degli allegati e regola **YARA** | **Giorni**. Leggibile dalle macchine |
| **Operativo** | **IR e Hunting** (manager e analisti) | Capire la campagna | *"L'attore usa phishing con consenso OAuth, non allegati"*. Comportamento post-accesso: regole e inoltri nella casella | **Mesi**. Leggibile dagli umani |
| **Strategico** | **CISO** ed executive | Decidere dove investire | *"Il nostro settore è preso di mira sistematicamente"*. *"Il terreno conteso è l'identità, non l'endpoint"* | **Anni**. Orientata alle decisioni |

Obiettivi della "**actionable intelligence**" (iSIGHT Partners): **strategico** = capire le minacce credibili in relazione all'**impatto sul business**; **operativo** = formulare approcci e **prioritizzare** le attività del team; **tattico** = capire come mitigare e **far fare il lavoro pesante agli strumenti**.

!!! semplice "Più si sale, più dura (e più è difficile da ottenere)"
    L'informazione tattica decade in fretta: l'IP del C2 vale per giorni, e le decisioni del SOC si prendono in minuti. Quella strategica vale per anni ma richiede molta più analisi. La CTI ben fatta serve a **tutti** i livelli, e il suo valore più alto è **ai vertici**, dove si prendono le decisioni più importanti.

---

## 3. Il ciclo di intelligence

Un processo di threat intelligence efficace ha lo scopo di **caratterizzare le minacce** per identificare **controlli preventivi** utili: identificare gli attaccanti → profilarli → identificare le tattiche chiave → **ricostruirne il playbook** → riprodurlo → usare i risultati. Il riferimento sono i manuali militari (US Army FM 2-0, Joint Publication 2-0).

| # | Fase | Input e output |
|---|---|---|
| 1 | **Direction** (planning & direction) | I decisori dichiarano **cosa devono sapere**. Si scrivono requisiti e **PIR** e si produce un **piano di raccolta** |
| 2 | **Collection** | Si raccolgono dati secondo il piano: telemetria interna, fonti aperte, feed commerciali, comunità di condivisione |
| 3 | **Processing** | I dati grezzi diventano utilizzabili: **normalizzati, de-duplicati, tradotti, arricchiti, invecchiati** |
| 4 | **Analysis** (& production) | L'informazione elaborata diventa **intelligence**, con modelli e tecniche strutturate (kill chain, Diamond…) |
| 5 | **Dissemination** | L'intelligence arriva al consumatore **nel formato e nei tempi** in cui può agire |
| 6 | **Feedback** | Il consumatore dice se è servita. La decisione è stata efficace? La domanda è ancora valida? I requisiti vengono **rivisti** e il ciclo riparte |

Il ciclo non è solo una sequenza di azioni sui dati: produce anche feedback per **migliorare il processo CTI stesso**.

### 3.1 Priority Intelligence Requirement (PIR)

!!! esame "Definizione di PIR"
    Un **PIR** è **una domanda la cui risposta cambia una decisione che una persona con nome deve prendere entro una data.**

Un PIR:

- **deve essere una domanda**, non un argomento generico. *"Ransomware"* è sbagliato perché non chiarisce l'intento. *"Quali dei primi cinque gruppi ransomware il nostro EDR non rileverebbe all'accesso iniziale?"* è una domanda con intento chiaro;
- **deve appartenere al suo consumatore**: il proprietario definisce il PIR, il team CTI lo serve, il proprietario consuma gli output;
- **deve essere legato a una decisione**: senza decisione produce intelligence non azionabile;
- **deve essere legato a un tempo**: solo le decisioni con una scadenza sono utili.

**Gerarchia dei requisiti:**

| Livello | Cos'è | Esempio | Chi lo scrive |
|---|---|---|---|
| **IR** (*Intelligence Requirement*) | Un tema ampio da capire | *"Capire le minacce alle nostre operazioni di pagamento europee"* | CTI lead con gli stakeholder |
| **PIR** (*Priority IR*) | Domanda prioritizzata, legata a una decisione, con scadenza | *"Quali gruppi ransomware hanno colpito i processori di pagamento UE negli ultimi 12 mesi, e come ottengono l'accesso iniziale?"* | CTI lead, approvato dal consumatore |
| **SIR** (*Specific IR*) | Sotto-domanda che risponde in parte a un PIR | *"Quali di questi gruppi usano account validi per l'accesso iniziale?"* | Analista |
| **EEI** (*Essential Elements of Information*) | L'**osservabile concreto** da raccogliere | Liste delle vittime sui leak site, report di IR, annunci di **IAB** (*Initial Access Broker*) per il nostro settore | Analista / collector |

**Le 5 proprietà di un buon PIR:**

1. **Legato a una decisione**: sai nominare la decisione e chi la prende;
2. **Specifico**: delimitato per settore, area geografica, tecnologia o tempo;
3. **Rispondibile**: con i dati che hai o che puoi ragionevolmente ottenere;
4. **Con scadenza**, perché la decisione ne ha una;
5. **Falsificabile**: si può dire quale evidenza lo risolverebbe, **anche contro** la risposta attesa.

| ❌ Scritto male | ✅ Ben formato |
|---|---|
| *Quali sono le minacce attuali?* | *Quali attori hanno colpito i processori di pagamento retail UE da gennaio 2026, e con quale vettore di accesso iniziale?* |
| *APT29 è una minaccia per noi?* | *Un attore con i TTP attribuiti ad APT29 è stato osservato contro organizzazioni che usano il nostro stack di identità, negli ultimi 18 mesi?* |
| *Monitorate il dark web.* | *Credenziali dei nostri domini sono in vendita sui mercati dei log di infostealer, e in che volume, mese per mese?* |
| *Siamo sicuri contro il ransomware?* | *Quali dei primi cinque gruppi ransomware per numero di vittime il nostro EDR non rileverebbe all'accesso iniziale?* |
| *Dateci intelligence sulla supply chain.* | *Quali dei nostri 20 fornitori più critici hanno dichiarato un breach o sono apparsi su un leak site negli ultimi 24 mesi?* |

**Da dove nascono i PIR:**

- **Crown jewel analysis**: cosa farebbe davvero male se fosse perso, divulgato o fermato?
- **Threat modelling** dell'organizzazione: settore, geografia, dimensione, stack tecnologico, profilo pubblico, partner. Determinano **chi può essere plausibilmente interessato a te**.
- **Lezioni dagli incidenti passati**: la propria storia degli incidenti è la fonte di requisiti **più sottoutilizzata** in quasi tutte le organizzazioni.
- **Stakeholder**: chiedi con quale decisione sono in difficoltà. La maggior parte non sa cosa chiedere finché non glielo chiedi.

!!! esame "L'errore comune"
    La maggior parte dei team CTI **raccoglie ciò che è facile raccogliere** e poi cerca una domanda a cui potrebbe rispondere. Il sintomo è misurabile: il **volume di indicatori cresce** trimestre dopo trimestre e **nessuno stakeholder sa nominare una decisione** guidata dalla CTI.

### 3.2 Fonti dei dati

| Fonte | Cosa dà | Punto di forza | Debolezza |
|---|---|---|---|
| **Telemetria interna** | Cosa ti è successo davvero | *Ground truth*, alta rilevanza | Limitata alla tua visibilità |
| **Storia dei propri incidenti** | Chi ti ha già preso di mira | **La fonte più predittiva** che hai | Campione piccolo, spesso non documentato |
| **Comunità di condivisione** | Osservazioni dei pari, allerta precoce | Rilevanza per il settore, fiducia | Richiedono **reciprocità** e impegno |
| **Report dei vendor** | Analisi approfondite di attori e campagne | Competenza, telemetria su larga scala | **Incentivo di marketing**, caos dei nomi |
| **Feed aperti** | Indicatori in volume | Gratuiti, immediati | **Rumorosi, vecchi**, raramente contestualizzati |
| **Feed commerciali** | Indicatori curati, report finiti | Copertura, SLA | Costo, sovrapposizioni, metodologia opaca |
| **Underground / dark web** | Access broker, leak, chiacchiere | Segnale precoce sulle intenzioni | **Esposizione legale ed etica** |
| **Honeypot, sinkhole, scansioni** | Infrastruttura avversaria su larga scala | Osservazione originale | Costo operativo |

Le organizzazioni scelgono livelli di maturità diversi: CTI fatta in casa (costosa ma su misura), acquistata da un fornitore (molto costosa), o soluzioni intermedie.

### 3.3 Pre-elaborazione (processing)

- **Normalizzazione**: una sola rappresentazione per tipo di oggetto. Indicatori **defanged** (ad esempio `hxxp://evil[.]com`), **timestamp in UTC**, nomi degli attori coerenti.
- **De-duplicazione**: lo stesso indicatore arriva da più feed. Va unificato per avere metriche pulite.
- **Arricchimento**: geolocalizzazione, WHOIS, passive DNS, reputazione, first/last seen. **È l'arricchimento a trasformare il dato in informazione.**
- **Invecchiamento e decadimento** (*ageing & decay*): un indicatore non è vero per sempre. Un modello di decadimento **riduce la confidenza nel tempo** e alla fine lo ritira automaticamente.
- **Controllo qualità**: i feed contengono **sinkhole dei difensori stessi**, **resolver DNS pubblici**, indirizzi di **CDN**. Bloccarli farebbe danni.

### 3.4 Rendere l'intelligence azionabile: l'economia dell'attaccante

L'attaccante sceglie gli attacchi **meno costosi e più redditizi** in base a chi sono i bersagli, al tasso di successo richiesto e alla velocità di conversione.

| Economici, redditizi, scalabili o ripetibili | Costosi, poco redditizi, non scalabili o irripetibili |
|---|---|
| Phishing | Vulnerabilità web |
| Riuso di credenziali | **0-day** |
| Vulnerabilità note **con exploit pubblico** | Vulnerabilità note **senza** exploit pubblico |
| Macro di Office | Dispositivi embedded |
| Spyware | Debolezze crittografiche |
| Compromissione di fornitori | Insider threat |

---

## 4. La kill chain come metodo di analisi (richiamo)

La kill chain (Hutchins et al., *"Intelligence-Driven Computer Network Defense Informed by Analysis of Adversary Campaigns and Intrusion Kill Chains"*, 2011) **non è solo un modo per rappresentare gli attacchi, ma una metodologia per analizzare i tentativi di intrusione ed estrarne intelligence azionabile**. Indicatori, ciclo di vita, ricostruzione, Courses of Action e campaign analysis sono nel **Capitolo 11**.

**Ricostruzione in 5 passi (slide):**

1. **Anchor**: piazza l'osservazione sulla catena (hash dell'implant = installation; beacon = C2);
2. **Work backwards**: cosa doveva essere vero perché succedesse?
3. **Work forwards**: cosa viene dopo se l'avversario non viene fermato? È ciò che **cerchi ora**;
4. **Mark the gaps**: ogni fase senza evidenza è un **gap di raccolta** oppure un passo **non avvenuto**: decidi quale, e dichiaralo;
5. **Extract indicators**: per ogni fase registra ciò che puoi **riconoscere di nuovo**, e a che livello della piramide si trova.

**Caso Hutchins et al. (2009, settore difesa USA)**: tre tentativi con PDF o PPT malevoli.

| Fase | Intrusione 1 | Intrusione 2 | Intrusione 3 |
|---|---|---|---|
| Recon | PDF benigno `tcnom.pdf` (lista destinatari dal sito AIAA) | PDF benigno `MDA_Prelim_09.pdf` | PPT benigno |
| Weaponization | Cifratura banale, **chiave 1** | Cifratura banale, **chiave 1** | Cifratura banale, **chiave 2** |
| Delivery | `dn…etto@yahoo.com`, IP 60.abc.xyz.215 | **stesso mittente**, IP **216.abc.xyz.76** | `ginette.c…@yahoo.com`, **stesso IP 216…76** |
| Exploitation | CVE-2009-0658 | CVE-2009-0658 | **0-day PowerPoint** (poi CVE-2009-0556) |
| C2 | 202.abc.xyz.7 | 202.abc.xyz.7 | 202.abc.xyz.7 |
| Objectives | N/A | N/A | N/A |

Grazie agli indicatori maturi, la **terza intrusione fu bloccata al delivery nonostante lo 0-day**: l'attaccante aveva riusato algoritmo, installer, backdoor e C2. *"Qualsiasi componente ripetuto dall'attaccante è una debolezza"*: la **persistenza** dell'avversario diventa un vantaggio per il difensore.

**Campagne: regole pratiche:**

- tabula le intrusioni affiancate (una colonna per intrusione, una riga per fase);
- cerca gli IoC ripetuti: sono le potenziali **invarianti** dell'avversario;
- **pesa per costo del cambiamento**: un IP condiviso prova poco, una stranezza condivisa nel protocollo C2, lo stesso packer o lo stesso approccio operativo provano molto;
- attenzione all'**infrastruttura condivisa**: due attori diversi che usano lo stesso hosting *bulletproof* o lo stesso RAT commerciale non sono lo stesso attore;
- produci un'**ipotesi di campagna** con confidenza e con l'evidenza che la falsificherebbe.

**Limiti della kill chain** (slide): centrata sull'utente, descrizione di basso livello degli osservabili, troppo centrata sul malware, molte varianti, gli attaccanti non sempre seguono un playbook.

---

## 5. La Pyramid of Pain

Serve a stimare il **valore di un indicatore prima di usarlo**, attraverso il **costo ("dolore") imposto all'attaccante** quando il difensore lo neutralizza.

```
                ▲  difficile per l'attaccante cambiarlo / alto valore
           ┌─────────┐
           │  TTPs   │   Tough!         ← IoA (Indicators of Attack)
          ┌┴─────────┴┐
          │   Tools   │   Challenging
         ┌┴───────────┴┐
         │Network/Host │   Annoying
         │  Artifacts  │
        ┌┴─────────────┴┐
        │ Domain Names  │   Simple
       ┌┴───────────────┴┐
       │  IP Addresses   │   Easy
      ┌┴─────────────────┴┐
      │   Hash Values     │   Trivial      ← IoC (Indicators of Compromise)
      └───────────────────┘
                ▼  facile da ottenere / basso valore
```

| Livello | Definizione | Costo di un cambio per l'attaccante |
|---|---|---|
| **Hash** (MD5, SHA1…) | Identificano campioni specifici | **Banale**: cambia una riga e ricompila. Ce ne sono **enormi quantità** (feed automatici negli EDR) |
| **IP** | Indirizzi o netblock dell'attaccante | Facile: un altro provider o una macchina compromessa comprata sul dark web |
| **Domini** | Anche sotto-domini (`this.is.sooooo.evil.net`) | Semplice, ma costa registrazione e configurazione |
| **Network artifact** | Pattern di URI, info di C2 nel protocollo, **User-Agent** o SMTP Mailer distintivi | Fastidioso: deve **riprogettare il protocollo** (codice nel malware e nel C2) |
| **Host artifact** | Chiavi di registro, file e directory creati, nomi di servizi | Fastidioso |
| **Tool** | Software portato dall'attaccante (framework di exploit, RAT) | Impegnativo: deve trovarne o comprarne un altro, e sono asset rari |
| **TTP** | **Come** l'avversario raggiunge l'obiettivo. Esempio: *"dump delle credenziali in cache e riuso in attacchi Pass-the-Hash"* | **Durissimo**: deve **rivedere da zero** il proprio modo di attaccare |

- **IoC** (in basso) e **IoA** (in alto, i TTP comportamentali). Tool e artifact stanno a cavallo. Vedi il Capitolo 11 §4.3 per SOC e threat hunting.
- Gli indicatori in basso sono **economici** da ottenere e gestire (automazione) ma **poco efficaci**, quelli in alto sono **molto efficaci** ma difficili da estrarre. **Tutti sono utili**, a livelli diversi. Le tecniche di analisi servono a **distillare indicatori di alto livello a partire da quelli di basso livello**.

---

## 6. Il Diamond Model of Intrusion Analysis

Riferimento: Caltagirone, Pendergast, Betz, 2013. Guida l'analisi attraverso passi predefiniti che, **partendo dagli indicatori**, cercano di identificare **fatti di alto livello** sugli incidenti. È **complementare** alla kill chain: qui **il legame temporale tra le fasi scompare**.

- Descrive gli **eventi** di sicurezza tramite pochi aspetti fondamentali.
- Collega gli eventi di una stessa intrusione tramite **activity thread**.
- Identifica i punti in comune tra thread, formando **activity group** utili alla pianificazione strategica. È oggi l'approccio standard per l'**attribuzione**.

### 6.1 L'evento e le quattro feature fondamentali

> *"Per ogni evento di intrusione esiste un **avversario** che compie un passo verso un obiettivo usando una **capacità** su un'**infrastruttura** contro una **vittima** per produrre un risultato."*

```
                 ADVERSARY
                 /       \
                /         \          Meta-feature: Timestamp, Phase, Result,
     CAPABILITY ─────────── INFRASTRUCTURE    Direction, Methodology, Resources
                \         /
                 \       /
                  VICTIM
```

Gli archi sono **adversary–capability**, **adversary–infrastructure**, **infrastructure–capability**, **infrastructure–victim**, **capability–victim**. **Manca l'arco adversary–victim**: l'avversario raggiunge la vittima solo **tramite** capacità e infrastruttura. Per questo il modello di base **non aiuta a studiare le motivazioni** (per quello c'è l'estensione socio-politica).

| Feature | Definizione | Sotto-elementi |
|---|---|---|
| **Adversary** | Attore o organizzazione responsabile dell'uso di una capacità contro la vittima. Spesso **vuoto** al momento della scoperta | **Operator**: chi esegue materialmente l'intrusione. **Customer**: chi ne beneficia (può coincidere o no) |
| **Capability** | Strumenti e/o tecniche usati nell'evento | **Capability capacity**: tutte le vulnerabilità ed esposizioni sfruttabili da quella capacità. **Adversary arsenal**: l'insieme delle capacità. **Il C&C è tipicamente una capacità** |
| **Infrastructure** | Strutture fisiche e/o logiche usate per consegnare una capacità, mantenerne il controllo e ottenere risultati | **Tipo 1**: controllata direttamente. **Tipo 2**: controllata da un intermediario (ad esempio host compromessi). **Fornitori di infrastruttura pubblica** |
| **Victim** | Bersaglio contro cui si sfruttano vulnerabilità e si usano capacità | **Persona**: individuo o organizzazione. **Asset**: superficie d'attacco (reti, host, email, IP, account social…). **Victim susceptibilities**: le sue vulnerabilità sfruttabili |

Formalmente un evento è una **n-upla etichettata** in cui **ogni feature ha una propria confidenza**: ⟨Adversary, conf⟩, ⟨Capability, conf⟩, ⟨Infrastructure, conf⟩, ⟨Victim, conf⟩, timestamp, phase, result, direction, methodology, resources. Le feature si possono espandere in sotto-tuple (ad esempio Victim → organizzazione, IP, hostname, applicazione, porta). **Le feature vuote sono gap di conoscenza** che spingono a ulteriore pivoting.

**Meta-feature:**

- **Timestamp** (inizio e fine);
- **Phase**: il ruolo logico nell'activity thread (si può usare il gergo della kill chain);
- **Result**: qualitativo ⟨Success, Failure, Unknown⟩, informativo (C, I o A compromessa), dettagli sugli asset;
- **Direction**: Victim→Infrastructure, Infrastructure→Victim, Infrastructure→Infrastructure, Adversary→Infrastructure, Infrastructure→Adversary, bidirezionale, sconosciuta;
- **Methodology**: classe generale di attività (spear-phish, content delivery, SYN flood…), meglio da una tassonomia esistente;
- **Resources**: elementi di supporto (software, conoscenza, informazioni, hardware, fondi, strutture, accessi).

**Estensioni** (*Extended Diamond*):

- **Social-political** (asse adversary–victim): la **relazione** tra avversario e vittima, con **intento** e **persistenza**. Utile a definire uno *threat space* condiviso con altre vittime;
- **Technology** (asse capability–infrastructure): la tecnologia che collega e abilita infrastruttura e capacità.

### 6.2 Analytical pivoting

Si parte da un indicatore e si usano **gli archi del diamante** per trovarne altri.

!!! esempio "Pivoting (slide)"
    1. **Victim**: malware trovato sul PC `192.168.60.211`.
    2. → **Capability**: il malware ha hash `0606c10388c306f…` (lo si mappa sulla capacità). Il reverse engineering rivela un URL di C&C.
    3. → **Infrastructure**: l'URL `info.officelatest[.]com` si risolve nell'IP `142.91.132.23`, che è stato contattato.
    4. → **Adversary**: il dominio risulta registrato da `tommy.bibber…@ddd.com`, un indizio sull'avversario.

**Approcci:**

- **victim-centered** (il più comune: **si parte quasi sempre dalla vittima**): i dati sulla vittima rivelano capacità e infrastrutture;
- **capability-centered**: dalla capacità si risale ad altre vittime, all'infrastruttura, alla tecnologia, ad altre capacità e a indizi sull'avversario;
- **infrastructure-centered**: dall'infrastruttura malevola ad altri elementi. L'accesso è **difficile**;
- **adversary-centered**: riservato soprattutto alle **forze dell'ordine**.

### 6.3 Activity thread, adversary process e activity group

- **Activity thread**: eventi collegati da **archi causali** ("questo evento è avvenuto a causa di, e dopo, quell'altro"), ordinati per fase. Linee **piene** = evidenza, **tratteggiate** = ipotesi.
    - **Correlazione verticale** (dentro una coppia avversario–vittima): identifica i gap, li colma, stabilisce relazioni causali;
    - **Correlazione orizzontale** (tra thread di vittime diverse): gap comuni, conoscenza di un thread usata per colmare i gap di un altro, **feature comuni** tra vittime che portano a un activity group.
- **Adversary process**: si **tolgono i dettagli** e si tengono gli elementi ricorrenti (ad esempio ricerca web "network administrator" → email con allegato trojanizzato → exploit locale specifico → HTTP POST dalla vittima). È un sotto-processo da confrontare con altri thread.
- **Activity-attack graph**: si sovrappongono gli activity thread (i percorsi che l'avversario **ha preso**) a un attack graph tradizionale (i percorsi che **potrebbe prendere**), per prevedere i percorsi futuri e quelli preferiti.
- **Activity group**: cluster di eventi e thread simili. Processo in **6 passi**:
    1. **Analytic problem**: il problema da risolvere raggruppando;
    2. **Feature selection**: le feature e i processi avversari su cui basare la classificazione (ad esempio processo A→B→C + MD5 della capacità + IP dell'infrastruttura);
    3. **Creation**: si creano i gruppi (con un'*activity group creation function*). Gli eventi che non corrispondono restano **outlier**;
    4. **Growth**: i nuovi eventi vengono classificati nei gruppi esistenti;
    5. **Analysis**: si analizzano i gruppi per rispondere al problema;
    6. **Redefinition**: i gruppi vanno ridefiniti periodicamente per restare accurati.

!!! semplice "Kill chain e Diamond insieme"
    Ogni **diamante** descrive un singolo **evento** e si mappa su una fase. Mettendo i diamanti in sequenza temporale lungo la **kill chain** ottieni la storia completa dell'intrusione. La kill chain dà il **quando** e l'ordine, il diamante il **chi, cosa, con cosa, contro chi**.

---

## Formule, sintassi e schemi chiave

| Concetto | Da ricordare |
|---|---|
| CTI | informazione **analizzata** sugli avversari che **riduce l'incertezza di una decisione specifica di un consumatore specifico** |
| Non è | un feed, uno strumento (MISP), le notizie, teatro dell'attribuzione |
| Dato → informazione → intelligence | fatto isolato → contesto e correlazione → giudizio con incertezza che **cambia una decisione** |
| Livelli | **tattico** (SOC, giorni, machine-readable) · **operativo** (IR/hunting, mesi) · **strategico** (CISO/board, anni) |
| Ciclo | **Direction → Collection → Processing → Analysis → Dissemination → Feedback** |
| PIR | domanda + decisione + persona con nome + scadenza. Proprietà: decision-tied, specific, answerable, time-bound, **falsifiable**. Gerarchia **IR → PIR → SIR → EEI** |
| Processing | normalizzazione (defang, UTC), de-duplicazione, **arricchimento** (dato → informazione), ageing/decay, controllo qualità |
| Pyramid of Pain | Hash < IP < Domini < Network/Host artifact < Tool < **TTP** |
| Diamond | **Adversary, Capability, Infrastructure, Victim** + meta-feature; manca l'arco adversary–victim; pivoting (si parte dalla vittima); activity thread (verticale/orizzontale) → adversary process → **activity group** (6 passi) |

---

## Domande di autoverifica

1. Dai la definizione di **Cyber Threat Intelligence** e spiega perché un feed di indicatori o un'istanza di MISP non sono CTI. Qual è la differenza tra dato, informazione e intelligence? Usa l'esempio dell'IP del nodo Tor.
2. Descrivi i livelli **tattico, operativo e strategico** dell'intelligence (destinatari, contenuti, validità) e almeno quattro consumatori della CTI con il relativo orizzonte temporale.
3. Elenca e spiega le fasi del **ciclo di intelligence**. Cos'è un **PIR**, quali sono le sue cinque proprietà, e qual è la differenza tra IR, PIR, SIR ed EEI? Riscrivi *"Monitorate il dark web"* come PIR ben formato.
4. Cos'è la **Pyramid of Pain**? Elenca i livelli dal basso all'alto e spiega perché bloccare un TTP impone all'attaccante un costo molto maggiore che bloccare un hash. Come si collegano IoC e IoA alla piramide?
5. Descrivi il **Diamond Model**: le quattro feature, le meta-feature, il significato dell'arco mancante adversary–victim, l'**analytical pivoting** con un esempio, e come si passa da eventi ad **activity thread** e **activity group**.


<div style="page-break-before: always"></div>

# Capitolo 13 — Regole YARA *(MAIF)*

<p class="footer-src">Fonti: slide <em>MAIF-03-Yara_rules</em> · Lezione del 29/10 (Yara rules) · Prof. D. C. D'Elia</p>

## Panoramica dell'argomento

**YARA** è lo strumento standard per descrivere famiglie di malware (o qualsiasi contenuto) tramite **regole** fatte di **stringhe, pattern esadecimali, espressioni regolari e condizioni logiche**. È il ponte tra l'analisi di un campione e la **difesa su larga scala**: quello che scopri analizzando (una stringa offuscata, una costante crittografica, un pattern di import) diventa una regola con cui cercare altri campioni in file, memoria o dataset. È anche uno dei prodotti **tattici** della CTI (capitolo 12). Qui impari la sintassi, i moduli (`pe`, `hash`, `math`) e, soprattutto, **come derivare firme robuste dal codice**.

---

## 1. Che cos'è YARA

- È una sorta di **"grep potenziato"**:
    - per verificare **rapidamente** se un nuovo osservabile corrisponde a caratteristiche sospette note;
    - per **cercare una nuova informazione** in un grande dataset (file, dump di memoria, dati sullo stack…);
    - ma soprattutto per mantenere una **libreria organizzata di regole** per minacce diverse, basate sugli **IoC** osservati: comportamenti, tattiche di offuscamento, firme di famiglie.
- **Non è un antivirus né un IDS host-based.**
- È **facile da usare, flessibile e molto potente**: le condizioni sono "programmabili", con logica annidata e moduli.

### Uso da riga di comando

```text
yara [OPZIONI] FILE_REGOLE... FILE_O_DIR
  -t <tag>     solo le regole con questo tag
  -i <id>      solo la regola con questo nome
  -n           stampa le regole NON soddisfatte (negazione)
  -g / -m / -s stampa tag / metadati / stringhe che hanno fatto match
  -d id=val    definisce una variabile esterna
  -r           ricorsivo nelle directory
  -f           fast matching mode
```

---

## 2. Struttura di una regola

**Il minimo indispensabile**: un **nome** e una **condizione**.

```yara
rule dummy        { condition: false }        // non fa match su nulla
rule dummy        { condition: true }         // fa match su qualsiasi cosa
rule over_500kb   { condition: filesize > 500KB }
```

**Struttura standard:**

```yara
rule silent_banker : banker              // nome : tag
{
    meta:                                // coppie chiave-valore descrittive
        description  = "This is just an example"
        threat_level = 3
        in_the_wild  = true
    strings:                             // variabili con il contenuto da cercare
        $a = {6A 40 68 00 30 00 00 6A 14 8D 91}          // pattern esadecimale
        $b = {8D 4D B0 2B C1 83 C0 27 99 6A 4E 59 F7 F9}
        $c = "UVODFRYSIHLNWPEJXQZAKCBGMT"                // stringa di testo
    condition:                           // logica di match
        all of them
}
```

| Sezione | Contenuto |
|---|---|
| **meta** | Coppie arbitrarie chiave-valore (stringhe, interi, decimali, booleani) che **descrivono** la regola e il contenuto. L'applicazione che usa YARA le vede quando c'è un match (author, date, description, reference, **tlp**, confidence, **killchain_phase**…) |
| **strings** | **Pattern esadecimali** tra `{ }` (con wildcard e salti: spesso usati per identificare **codice unico**, ad esempio un meccanismo di unpacking). **Stringhe di testo** tra `" "`. **Espressioni regolari** tra `/ /` |
| **condition** | Espressione booleana che combina stringhe, operatori logici (`and`, `or`, `not`), conteggi, posizioni, funzioni dei moduli |

### 2.1 Modificatori delle stringhe di testo

| Modificatore | Effetto |
|---|---|
| `ascii` | Cerca la versione ASCII (default) |
| `wide` | Cerca la versione **UTF-16** (wide char, con `00` intercalati): fondamentale su Windows |
| `nocase` | Senza distinzione tra maiuscole e minuscole |
| `fullword` | Solo come parola intera (delimitata da caratteri non alfanumerici) |

Si combinano: `"<a " ascii wide nocase`.

### 2.2 Pattern esadecimali

```yara
$h1 = { 4D 5A }                    // byte esatti
$h2 = { 6A ?? 68 }                 // ?? = un byte qualsiasi (wildcard)
$h3 = { C6 45 [2] C6 45 }          // [n]   = salto di esattamente n byte
$h4 = { E8 [4-6] 5B }              // [x-y] = salto variabile da x a y byte
$h5 = { 75 ( 0E | 10 ) }           // alternative
```

I **salti** `[x-y]` servono quando ci sono pezzi di contenuto e lunghezza variabili tra parti note: evitano di scrivere tutte le combinazioni.

### 2.3 Condizioni

| Condizione | Significato |
|---|---|
| `any of them` | Almeno una delle stringhe definite |
| `all of them` | Tutte le stringhe |
| `3 of them` | Almeno tre |
| `2 of ($a, $b, $c)` | Almeno due tra quelle indicate |
| `$a and 3 of ($s*)` | `$a` **e** almeno tre stringhe il cui **nome** inizia con `$s` |
| `$a at 0` | `$a` all'**offset 0** del file |
| `$a in (0..1024)` | `$a` in un intervallo di offset |
| `#a == 1` | **Numero di occorrenze** di `$a` uguale a 1 |
| `@a[1]` | Offset della prima occorrenza di `$a` |
| `filesize < 200KB` | Dimensione del file |
| `uint16(0) == 0x5A4D` | Lettura di interi dal file (`uint8/16/32`, little endian; `uint32be` big endian) |
| `for any i in (0..N) : ( … )` | Ciclo sugli elementi (ad esempio le sezioni PE) |
| `RULE_A and RULE_B` | **Riferimento ad altre regole** |

---

## 3. Esempi commentati

### 3.1 PDF con pochi link (phishing)

```yara
rule pdf_1_7_contains_few_links {
    meta:
        author = "Sean Whalen"   tlp = "white"   confidence = "medium"
        killchain_phase = "exploit"
        description = "A PDFv1.7 that contains one or two links - a common phishing tactic"
    strings:
        $pdf_magic    = {25 50 44 46}                    // "%PDF"
        $s_anchor_tag = "<a " ascii wide nocase
        $s_uri        = /\(http.+\)/ ascii wide nocase
    condition:
        $pdf_magic at 0 and (#s_anchor_tag == 1 or (#s_uri > 0 and #s_uri < 3))
}
```

Il magic number all'offset 0 verifica che sia un PDF, poi si richiede **esattamente un tag `<a`** oppure **1 o 2 URI**. Un PDF con pochissimi link è tipico del phishing: si scansiona con priorità.

### 3.2 Moduli: `import "pe"`

```yara
import "pe"
rule suspicious_pe {
    strings:  $str = "procmon"
    condition:
        pe.imports("kernel32.dll", "CreateProcessA") and
        pe.imports("wininet.dll",  "HttpSendRequestA") and
        $str
}
```

Il modulo **`pe`** analizza il formato PE: import, export, sezioni, entry point, timestamp… senza dover calcolare a mano gli offset. Altri moduli: `hash`, `math`, `elf`, `dotnet`, `cuckoo`…

### 3.3 Riferimenti tra regole

```yara
import "hash"
rule RULE_EVILMD5  { condition: hash.md5(0, filesize) == "3bb34a700e8d21acfdfe0f09208a7c01" }
rule RULE_EVILPATH { condition: path icontains "/appdata/roaming/" }   // variabile esterna (-d)
rule RULE_SUSP_BHV { condition: RULE_EVILMD5 and RULE_EVILPATH }
```

`path` non è una keyword nativa: è una **variabile esterna** passata con `-d path=…`. La slide lo usa come "zucchero sintattico". Il docente piazzava spesso il malware d'esame proprio in `AppData\Roaming` durante la fase di persistence.

### 3.4 Zeus 1.1.3.4: dal protocollo HTTP

```yara
import "pe"
rule Windows_Malware_Zeus : Zeus_1134 {
    meta:  author = "Xylitol"  date = "2014-03-03"
    strings:
        $mz = {4D 5A}
        $protocol1 = "X_ID: "
        $protocol2 = "X_OS: "
        $protocol3 = "X_BV: "
        $stringR1 = "InitializeSecurityDescriptor"
        $stringR2 = "Mozilla/4.0 (compatible; MSIE 7.0; Windows NT 5.1; SV1)"
    condition:
        $mz at 0 and all of ($protocol*) and ($stringR1 or $stringR2)
}
```

Gli **header HTTP custom** del C2 (`X_ID`, `X_OS`, `X_BV`) sono **network artifact**, più in alto nella Pyramid of Pain di un hash.

### 3.5 Riconoscere un file PE

```yara
rule is_PE_file {
    strings:  $mz = "MZ"   $pe = "PE"
    condition:
        ($mz at 0) and ($pe at (uint32(0x3c)))
}
```

`uint32(0x3c)` legge il campo **`e_lfanew`** del DOS header, cioè l'offset del PE header (capitolo 2). Così si verifica che `"PE"` stia proprio lì. In alternativa: `uint16(0) == 0x5A4D and uint32(uint32(0x3C)) == 0x00004550`.

---

## 4. Derivare firme dal codice (casi avanzati)

### 4.1 Stringhe offuscate con `mov` di un byte

Nel dump esadecimale si vede un pattern ripetuto: `C6 45 CC 53  C6 45 CD 6F  C6 45 CE 66 …` (`.E.S.E.o.E.f`). Disassemblato:

```nasm
mov [ebp+SubKey],    'S'   ; C6 45 CC 53
mov [ebp+SubKey+1],  'o'   ; C6 45 CD 6F
mov [ebp+SubKey+2],  'f'   ; C6 45 CE 66
...                        ; → "Software\Microsoft\Windows\CurrentVersion\Run"
```

Lo **stack string**, cioè la stringa costruita carattere per carattere sullo stack, la nasconde a `strings`. È una chiave di **persistence**!

**Anatomia dell'istruzione** (dal manuale Intel, `MOV r/m8, imm8` = opcode **`C6 /0`**):

| Byte | Significato | Variabile? |
|---|---|---|
| `C6` | opcode `MOV r/m8, imm8` | costante |
| `45` | ModR/M = `[ebp + disp8]` | costante |
| `CC`, `CD`, `CE`… | **disp8**: offset sullo stack (cresce di 1) | variabile, 1 byte |
| `53`, `6F`, `66`… | **imm8**: il carattere | variabile, 1 byte |

**Firma**: `C6 45 ?? ?? C6 45 ?? ?? C6 45 …`. Meglio con i salti:

```yara
rule single_byte_mov {
    strings:
        $a = { C6 45 [2] C6 45 [2] C6 45 }     // solo pochi caratteri
        // $a = /(\xc6\x45..){3,}/             // regex: l'intera sequenza (3 o più)
    condition:  $a
}
```

### 4.2 Costanti di algoritmi

Le **costanti tipiche di un algoritmo** sono ottime firme, e più la sequenza è lunga meno falsi positivi ci sono:

- la **S-box** di DES (o di AES);
- le costanti di inizializzazione e trasformazione di **MD5** (ad esempio `0x67452301`), SHA…;
- il **polinomio del CRC** (ad esempio `0xEDB88320`).

**Attenzioni:**

- **endianness**: `0x1234` può essere memorizzato come `12 34` o `34 12`. Nel codice x86 gli immediati sono **little endian**;
- numeri lunghi **spezzati**, caricati in registri diversi, **ottimizzazioni del compilatore**: conviene avere sia la versione ottimizzata sia quella non ottimizzata del pattern.

**Esempio: LCG di Poison Ivy** ($x_{n+1} = (a \cdot x_n + c) \bmod m$):

```nasm
rdtsc                        ; 0F 31  — seed dal contatore di cicli
xchg eax, edx
xor  ecx, ecx
rand_loop:
imul eax, 2891336453         ; costante a = 0xAC564B05 → byte { 05 4B 56 AC } (little endian)
add  eax, 1                  ; c = 1, m = 2^32
mov  [esi+ecx*4+8D9h], eax
add  ecx, 1
cmp  ecx, 34
jb   rand_loop
```

```yara
rule has_rng {
    strings:
        $a = { 0F 31 }          // rdtsc
        $b = { 05 4B 56 AC }    // costante dell'LCG
    condition:  $a and $b
}
```

⚠️ **Attenzione ai falsi positivi**: `0F 31` da solo compare ovunque.

### 4.3 Import e comportamenti

```yara
import "pe"
rule potential_keylogger {
    strings:
        $autorun = "Software\\Microsoft\\Windows\\CurrentVersion\\Run" wide ascii
    condition:
        pe.imports("User32.dll", "SetWindowsHookExA") and
        pe.imports("User32.dll", "RegisterHotKey") and
        $autorun
}
```

Combina **capacità** (hook della tastiera + hotkey, capitolo 2) e **persistence** (chiave Run).

### 4.4 Software packed (collegamento con il capitolo 7)

```yara
import "pe"
import "math"
rule possibly_packed {
    meta:
        description = "Big difference between section size and vsize, high entropy and executable flag"
    condition:
        for any i in (0..pe.number_of_sections - 1) : (
            pe.sections[i].virtual_size > pe.sections[i].raw_data_size * 2 and
            pe.sections[i].characteristics & pe.SECTION_MEM_EXECUTE and
            math.entropy(pe.sections[i].raw_data_offset,
                         pe.sections[i].raw_data_size) >= 7
        )
}

rule UPX {
    strings:  $upx = "UPX"
    condition:
        pe.sections[0].name contains "UPX0" and
        pe.sections[1].name contains "UPX1" and
        $upx
}
```

Traduce in regola gli **indicatori di packing**: Virtual size ≫ Raw size, sezione **eseguibile**, **entropia ≥ 7** (massimo 8).

!!! esame "Come si scrive una buona regola"
    1. Parti da ciò che hai scoperto analizzando: stringhe uniche (anche **wide**), **header di protocollo**, **costanti** di algoritmi, **sequenze di codice** caratteristiche (con **wildcard e salti** per le parti variabili), **import** distintivi.
    2. Aggiungi un **controllo sul tipo di file** (`uint16(0) == 0x5A4D`, `$pdf_magic at 0`) per ridurre i falsi positivi e velocizzare.
    3. Combina più indizi con **logica** (`2 of`, `all of ($proto*)`) invece di affidarti a uno solo.
    4. Preferisci indicatori **alti nella Pyramid of Pain** (pattern di codice, protocollo) agli hash: un hash cambia ricompilando.
    5. Compila i **meta** (autore, data, riferimento, confidenza, fase della kill chain) e **testa** la regola anche su file legittimi.

---

## Formule, sintassi e schemi chiave

```yara
import "pe"   import "hash"   import "math"
rule Nome : tag1 tag2 {
  meta:      chiave = "valore"
  strings:   $t = "testo" ascii wide nocase fullword
             $h = { 4D 5A ?? [2-4] ( 90 | CC ) }
             $r = /reg(ex)?/ nocase
  condition: uint16(0) == 0x5A4D and filesize < 1MB and
             ( $t or #h > 2 or $r at 0x100 ) and
             pe.imports("kernel32.dll", "VirtualAlloc") and
             for any i in (0..pe.number_of_sections-1) : ( math.entropy(...) >= 7 )
}
```

| Elemento | Sintassi |
|---|---|
| Wildcard / salto | `??` · `[n]` · `[x-y]` · alternative `( A | B )` |
| Conteggio / offset | `#a` (occorrenze) · `@a[i]` (offset i-esimo) · `$a at N` · `$a in (x..y)` |
| Insiemi | `any of them`, `all of them`, `N of ($s*)` |
| Interi dal file | `uint8/16/32(off)` (LE), `uint32be` |
| PE | `pe.imports(dll, fn)`, `pe.sections[i].name/virtual_size/raw_data_size/characteristics`, `pe.number_of_sections` |
| Stack string | `{ C6 45 [2] C6 45 [2] C6 45 }` oppure `/(\xc6\x45..){3,}/` |

---

## Domande di autoverifica

1. Cos'è YARA e cosa **non** è? Descrivi le tre sezioni di una regola (meta, strings, condition) e i tipi di stringa supportati.
2. Spiega i modificatori `ascii`, `wide`, `nocase`, `fullword` e perché `wide` è importante sui campioni Windows. Che differenza c'è tra `??`, `[4]` e `[2-6]` in un pattern esadecimale?
3. Scrivi una regola che riconosca un file PE controllando sia `MZ` all'offset 0 sia `PE` all'offset indicato da `e_lfanew`. Perché si usa `uint32(0x3c)`?
4. Un campione costruisce la stringa di una chiave di registro con una serie di `mov byte ptr [ebp+disp8], imm8` (`C6 45 xx yy`). Spiega perché `strings` non la vede e come scriveresti una firma YARA robusta per questo pattern.
5. Come useresti le **costanti di un algoritmo** (ad esempio l'LCG di Poison Ivy) in una regola, e a quali problemi bisogna stare attenti (endianness, ottimizzazioni, falsi positivi)? Scrivi una regola che segnali i binari probabilmente packed usando i moduli `pe` e `math`.


<div style="page-break-before: always"></div>

# Capitolo 14 — Condivisione della Cyber Threat Intelligence *(solo MAIF)*

<p class="footer-src">Fonti: slide <em>MAIF-04-CTI_sharing</em> · Lezione del 26/11 (CTI Sharing) · Prof. L. Querzoni</p>

## Panoramica dell'argomento

Un'organizzazione da sola vede solo gli attacchi che ha subito. Condividendo intelligence con altre (aziende dello stesso settore, ISAC, CSIRT nazionali) può **anticipare** attacchi già visti altrove. La condivisione però si scontra con **incentivi** sfavorevoli (ammettere un incidente danneggia la reputazione, e i concorrenti non vogliono aiutarsi), che leggi come la **direttiva NIS** cercano di superare. Inoltre servono **standard** comuni per rappresentare (**STIX**) e trasportare (**TAXII**) l'intelligence in modo automatizzabile, e **tassonomie** condivise (**CAPEC**, **MITRE ATT&CK**). Questo capitolo copre modelli di condivisione, STIX 2.x, TAXII 2.x e le tassonomie.

---

## 1. Perché e come condividere

### 1.1 Definizione e obiettivi

La **condivisione dell'intelligence** è la pratica di condividere CTI, vulnerabilità, configurazioni, best practice, conoscenze e suggerimenti con una **comunità esterna** più ampia.

- **Obiettivo**: migliorare la sicurezza della **singola organizzazione** e quella **dell'intera comunità**.
- **Per le aziende**: un grande flusso di informazioni che può essere **molto mirato** sulla propria infrastruttura, sui sistemi e sul software.
- **Per la comunità**: l'intelligence, le conoscenze e l'esperienza messe in comune permettono una difesa **molto più efficace**.

```
     (1) l'attaccante colpisce B   (2) B condivide con l'ISAC/CSIRT   (3) l'ISAC elabora e distribuisce
 👹 ──► Company B ──────────────► [ ISAC / CSIRT ] ──────────────► Company A, C, D, E
                                                     (4) C, se attaccata, è già 🛡 pronta
```

### 1.2 Fonti di intelligence esterna e problema degli incentivi

- Un'organizzazione **simile** alla tua (stesso settore, stessa tecnologia) sarebbe la fonte migliore: le stesse minacce la colpiscono. Ma spesso è un **concorrente**, e l'incentivo a condividere informazioni utili con lui è debole.
- I **fornitori commerciali** di CTI fanno questo di mestiere, ma i loro dati sono **generici**.
- Le fonti **giornalistiche** sono gratuite, ma non sai quanto un'informazione ti serva finché non la usi.
- **Condividere un incidente equivale ad ammettere di non essersi saputi proteggere**: danno reputazionale, possibili conseguenze legali, valori sensibili (IP interni, utenti, diritti di accesso) da **sanificare**. Le aziende hanno come missione primaria fare profitto, quindi condividere spontaneamente non conviene.
- **Soluzione**: **obblighi legislativi** e **comunità di fiducia**. Esempio: il settore bancario. Le banche sono concorrenti sul mercato, ma vittime delle **stesse organizzazioni criminali**, quindi non hanno motivo di non cooperare. Da collaborazioni "fatte in casa" sono nati i **CERT di settore** e gli **ISAC**.

### 1.3 Obblighi legislativi: la direttiva NIS

- La **direttiva europea NIS** (*Network and Information Security*, oggi **NIS2**) obbliga gli **Operatori di Servizi Essenziali** e i **Fornitori di Servizi Digitali** a **notificare** gli incidenti significativi all'**Autorità Competente** o al **CSIRT** nazionale. In Italia il CSIRT Italia fa capo all'**ACN** (Agenzia per la Cybersicurezza Nazionale), e la notifica è poco più che compilare un modulo, per abbattere le barriere.
- Gli altri soggetti possono fare **notifiche volontarie**.
- In cambio, autorità e CSIRT condividono con la comunità informazioni **sanificate e anonimizzate** (misure difensive, rischi, incidenti) e coordinano la risposta. Va garantito il **trattamento dei dati personali** (privacy).

### 1.4 Modelli di condivisione

| | **Centralizzato** (Hub & Spoke / Subscriber) | **Diretto** (Peer-to-Peer) |
|---|---|---|
| Funzionamento | Un **hub centrale** (ISAC, CSIRT nazionale) raccoglie, analizza e redistribuisce | Accordi **punto a punto** tra organizzazioni |
| Vantaggi | **Arricchimento** dei dati e analisi aggiuntiva; analisi dei **macro-trend**; applicazione di regole e accordi; **anonimizzazione e pulizia dei dati**; **bassi costi tecnici** per i nuovi partecipanti | Progettato per **efficienza e velocità**; **requisiti di fiducia minori** (solo verso il partner) |
| Svantaggi | Richiede **fiducia diffusa** verso l'hub: per un CSIRT nazionale è la fiducia "di default" nel proprio governo, per le comunità di settore è già esistente | Richiede **operazioni di sharing mature e sofisticate**. **Difficile da scalare**, adatto alla condivisione ad hoc |
| Uso tipico | Comunità nazionali o di settore | Le organizzazioni mature preferiscono **partnership private e personalizzate**, soprattutto nello stesso settore o con la propria **supply chain** (clausole cyber nei contratti con i fornitori) |

I due modelli sono **ortogonali ma compatibili**.

### 1.5 Tecnologie

Condividere pone due problemi: **come rappresentare** l'informazione, in modo non ambiguo e leggibile dalle macchine, e **come trasportarla**.

| Linguaggi per l'informazione sulle minacce | Protocolli di condivisione |
|---|---|
| **STIX** (*Structured Threat Information Expression*) | **TAXII** (*Trusted Automated eXchange of Intelligence Information*) |
| IODEF (*Incident Object Description Exchange Format*) | RID (*Real-time Inter-network Defense*) |
| OpenIOC | |
| MAEC (*Malware Attribute Enumeration and Characterization*) | |

Ci sono poi convertitori di formato, plugin e API, di solito **incapsulati nelle piattaforme CTI** (ad esempio MISP, OpenCTI). Nessuna piattaforma domina nettamente: spesso ognuna ha un modello dati interno e un **connettore** che traduce verso lo standard.

---

## 2. STIX (Structured Threat Information Expression)

### 2.1 Caratteristiche

- **Linguaggio e formato di serializzazione** per scambiare CTI: facile da usare, molto diffuso e noto, **leggibile dalle macchine** (supporta l'automazione), ma anche dagli umani, perché i processi CTI sono ancora guidati da persone.
- Guidato dalla comunità tramite **OASIS**: vendor, utenti, governi, privati, accademia, open source.
- **Modello a grafo**: **oggetti di dominio** collegati da **oggetti di relazione**, per cui è facile aggiungere informazioni. **Indipendente dagli strumenti**.
- **Versione 2.x**: semplificata e più comprensibile, **usa JSON** (la 1.x usava XML).
- Casi d'uso: analisi delle minacce, specifica di pattern di indicatori, gestione della risposta, condivisione. Gli stessi oggetti servono a persone diverse (SOC, hunter, IR, management) in modo coerente.

### 2.2 Oggetti

**12 STIX Domain Objects (SDO):**

| SDO | Descrizione |
|---|---|
| **Attack Pattern** | Un tipo di **TTP**: modi in cui gli attori cercano di compromettere i bersagli |
| **Campaign** | Insieme di comportamenti avversari nel tempo contro un insieme specifico di bersagli |
| **Course of Action** | Azione per **prevenire** un attacco o **rispondere** |
| **Identity** | Individui, organizzazioni, gruppi (o classi di essi) |
| **Indicator** | Contiene un **pattern** per rilevare attività sospette o malevole |
| **Intrusion Set** | Insieme di comportamenti e risorse con proprietà comuni, ritenuti orchestrati da **un solo attore** |
| **Malware** | Tipo di TTP: codice malevolo che compromette C, I o A |
| **Observed Data** | Informazioni osservate su un sistema o una rete (ad esempio un IP) |
| **Report** | Raccolta di intelligence su uno o più temi, con contesto |
| **Threat Actor** | Individui, gruppi, organizzazioni ritenuti operare con intento malevolo |
| **Tool** | Software **legittimo** che può essere usato dagli attori: il **"living off the land"**, l'uso di utilità già presenti sulla macchina per non farsi notare |
| **Vulnerability** | Un errore nel software sfruttabile direttamente per accedere a un sistema |

**2 STIX Relationship Objects (SRO):**

- **Relationship**: collega due SDO e descrive **come** sono collegati (`uses`, `indicates`, `attributed-to`, `targets`…);
- **Sighting**: indica la convinzione che un elemento di CTI (indicatore, malware…) **sia stato visto**.

Relazioni **comuni a tutti gli oggetti**: `derived-from` (il target si basa sulla sorgente), `duplicate-of` (semanticamente duplicati), `related-to` (relazione arbitraria). Ogni SDO ha poi **relazioni specifiche** (ad esempio `indicates` per Indicator).

!!! esempio "Scenario: Adversary Bravo (slide)"
    *"Adversary Bravo usa attacchi di phishing per consegnare malware di accesso remoto, una variante di Poison Ivy."*

    - **Threat Actor** "Adversary Bravo": `labels: [spy, criminal]` (vocabolario aperto *threat-actor-label-ov*);
    - **Identity** "Adversary Bravo Identity" (`identity_class: unknown`, oppure *crime-syndicate*), collegata con **Relationship `attributed-to`**;
    - **Malware** "PoisonIvy Variant C6": `labels: [remote-access-trojan]`, `kill_chain_phases: initial-compromise`, con **Relationship `uses`** dal Threat Actor;
    - **Attack Pattern** "Phishing", con `external_references` verso **CAPEC-98**, e **`uses`** dal Threat Actor;
    - la fase della kill chain si può indicare sia sul Malware sia sull'Attack Pattern.

    Altri esempi delle slide: un **Indicator** (MD5) che `indicates` un **Tool** "nmap" (*"usato dagli avversari per mappare le reti locali"*); una **Campaign** "Blue Group Attacks on Small Banks" `attributed-to` un Intrusion Set e che `targets` una Identity (`sectors: financial-services`).

### 2.3 Rappresentazione JSON e proprietà comuni

```json
{
  "type": "indicator",
  "spec_version": "2.0",
  "id": "indicator--8e2e2d2b-17d4-4cbf-938f-98ee46b3cd3f",
  "created": "2016-04-06T20:03:48.000Z",
  "modified": "2016-04-06T20:03:48.000Z",
  "created_by_ref": "identity--3abeab36-4ac0-…",
  "labels": ["malicious-activity"],
  "pattern": "[file:hashes.'SHA-256' = '4bac27393bdd9777ce02453256c5577cd02275510b2227f473d03f533924f877']",
  "valid_from": "2016-01-01T00:00:00Z"
}
```

- **Proprietà comuni** a tutti gli oggetti (obbligatorie in grassetto): **`type`**, **`id`**, **`spec_version`**, `created_by_ref`, **`created`**, **`modified`**, `revoked`, `labels`, `external_references`, `object_marking_refs`, `granular_markings`.
- **`id`**: identifica **univocamente e universalmente** SDO, SRO, Bundle o Marking Definition, con sintassi **`tipo--UUIDv4`**.
- Le proprietà che finiscono in **`_ref`** sono **riferimenti** ad altri oggetti tramite il loro id. La risoluzione dei riferimenti non è definita dallo standard: possono puntare a oggetti che il consumatore non ha.
- **Creare un oggetto valido** = popolare le proprietà comuni obbligatorie **+** quelle obbligatorie specifiche dell'oggetto (per Indicator: `labels`, `pattern`, `valid_from`).

### 2.4 Versioning

- **Solo l'Object Creator** (l'entità, rappresentata da una Identity, che ha generato l'`id`) può creare **nuove versioni** di un oggetto. Gli altri producer devono creare un **nuovo oggetto** con un nuovo id.
- Motivi per una nuova versione: aggiornare, aggiungere o rimuovere informazioni.
- La versione è identificata da **`id` (immutabile) + `modified` (mutabile)**. Nella **prima** versione `created == modified`.
- Se la modifica è **sostanziale** (cambia il significato dell'oggetto), si raccomanda un **nuovo oggetto** con nuovo id.
- **Revoca**: `revoked: true` è **permanente**, e non si possono più creare versioni successive.
- Vantaggio di versioning e relazioni: **più utenti possono referenziare un oggetto senza crearne nuove versioni**. Joe Analyst può collegare il "suo" Cryptolocker al PoisonIvy di Foo Org con una Relationship propria.

### 2.5 Data marking

- L'oggetto **`marking-definition`** rappresenta un requisito di **gestione o condivisione** dei dati. Si applica tramite **`object_marking_refs`** (all'**oggetto intero**) o **`granular_markings`** (a **singole proprietà**: ad esempio `name` marcato diversamente da `description`).
- Le marking definition **non sono versionabili**: altrimenti cambierebbero indirettamente le marcature degli oggetti. Non si possono creare SRO da o verso un marking.
- **Tipi:**
    - **statement**: testo libero, ad esempio un copyright;
    - **TLP** (*Traffic Light Protocol*), predefiniti nello standard:

| TLP | Significato |
|---|---|
| **RED** | Solo per i destinatari diretti, **non divulgabile** oltre |
| **AMBER** | Condivisibile **solo all'interno dell'organizzazione** del destinatario (e clienti, se necessario: *AMBER+STRICT* = solo l'organizzazione) |
| **GREEN** | Condivisibile con la **comunità** (peer, partner), ma non pubblicamente |
| **WHITE** (dal TLP 2.0: **CLEAR**) | **Pubblico**, senza restrizioni |

### 2.6 STIX Patterning

- Linguaggio standard per descrivere **cosa cercare**. In STIX 2.x è un **linguaggio separato** con grammatica propria, usato nell'Indicator.
- **A differenza di YARA o Snort**, permette pattern su dati **host e di rete insieme**. Ad esempio: *"un malware che corrisponde alla firma X farà beacon con traffico Y prima di depositare Z"*.
- Gli **STIX Cyber Observable (SCO)** sono i "sostantivi" (ciò che hai visto: file, ip-addr, url, windows-registry-key, network-traffic…), il **patterning** è il "linguaggio" per descrivere ciò che potresti vedere.

```
[ipv4-addr:value = '198.51.100.1']
[url:value MATCHES '^(?:https?:\/\/)?(?:www\.)?example\.com\/.*']
[windows-registry-key:key = 'HKEY_CURRENT_USER\\Software\\CryptoLocker\\Files'
 OR windows-registry-key:key = 'HKEY_CURRENT_USER\\…\\Run\\CryptoLocker_0388']

// Necurs botnet: payload SEGUITO DA beacon HTTP
[file:name = 'rekakva32.exe' AND
 file:parent_directory_ref.path MATCHES 'C:\\Users\\[\\w\\s]+\\AppData\\Local\\Temp']
FOLLOWEDBY
[network-traffic:protocols[*] = 'http' AND
 network-traffic:extensions.'http-request-ext'.request_method = 'post' AND
 network-traffic:extensions.'http-request-ext'.request_header.'User-Agent' = 'Windows-Update-Agent']
```

- Se lo strumento non supporta STIX Patterning, il pattern va **convertito** nella sintassi nativa, ad esempio da un **TIG** (*Threat Intelligence Gateway*).
- Strumenti con **visibilità parziale** (un **HIDS** vede i file, non il traffico) richiedono di **spezzare** il pattern in sottoinsiemi. Un **SIEM**, che ha tutti i tipi di osservabili, può valutarlo per intero.

---

## 3. TAXII (Trusted Automated eXchange of Intelligence Information)

- **Protocollo applicativo** per scambiare CTI **su HTTPS** (TLS 1.2 o superiore), pensato soprattutto per **STIX**. Esistono implementazioni open source in più linguaggi.
- Definisce un'**API RESTful** (servizi e scambi di messaggi) e requisiti per client e server. Usa **JSON**.

**Due servizi principali:**

| Servizio | Modello | Descrizione |
|---|---|---|
| **Collection** | **Request-response** (client ↔ server) | Interfaccia verso un **repository logico** di oggetti CTI ospitato dal server. Il producer pubblica un insieme di dati che i consumatori **richiedono** |
| **Channel** | **Publish-subscribe** (client ↔ client tramite server) | Il server mantiene un canale su cui i producer **pubblicano** (push) verso molti consumatori e i consumatori **ricevono** da molti producer |

I modelli si possono **combinare** tra server in confini di fiducia separati. Scenari: comunicazione tra dispositivi interni, tra analisti nella stessa rete, pubblicazione da organizzazione a organizzazione, gruppi di lavoro di analisti esterni (*circle of trust*).

**Endpoint principali (TAXII 2.x):**

| Richiesta | Scopo |
|---|---|
| `GET /taxii2/` | **Server discovery**: informazioni sul server e lista delle **API Root** |
| `GET /{api-root}/` | Informazioni su un'API Root (titolo, versioni supportate, `max_content_length`) |
| `GET /{api-root}/collections/` | Lista delle collection disponibili |
| `GET /{api-root}/collections/{id}/` | Dettagli di una collection (`can_read`, `can_write`, `media_types`) |
| `GET …/collections/{id}/manifest/` | **Manifest**: riepilogo degli oggetti (id, date_added, version). Filtri: `?added_after=`, `?match[id]=`, `?match[type]=`, `?match[version]=` |
| `GET …/collections/{id}/objects/` | Oggetti della collection (un **bundle** STIX) |
| `GET …/collections/{id}/objects/{object-id}/` | Un oggetto specifico per id |
| `POST …/collections/{id}/objects/` | **Pubblica** oggetti nella collection. Risposta: uno **status** (`complete`, `success_count`, `failure_count`, `pending_count`) |

---

## 4. Tassonomie: CAPEC e MITRE ATT&CK

Le tassonomie servono a descrivere in modo condiviso **motivazioni, comportamenti (TTP) e capacità** dell'attaccante, la **superficie colpita**, l'**impatto potenziale**, e **come rilevare e mitigare** la minaccia. Esempi: **CAPEC** (pattern di attacco), **MAEC** (caratterizzazione del malware), **CybOX** (osservabili, alla base di CAPEC e MAEC, oggi confluito in STIX).

### 4.1 Attack pattern e CAPEC

Un **attack pattern** è un **progetto** (*blueprint*) per realizzare un certo tipo di attacco: un'astrazione degli approcci comuni ricavata dagli exploit noti, che cattura il **punto di vista dell'attaccante** per aiutare sviluppatori, acquirenti e operatori a migliorare la sicurezza dei sistemi.

**Usi nel ciclo di sviluppo (SDLC):**

- definire **policy** e **requisiti di sicurezza** (positivi e negativi);
- dare contesto all'**analisi architetturale del rischio**;
- guidare la **code review** basata sul rischio e i **test di sicurezza**;
- caratterizzare i TTP per il **red teaming**;
- **fare da ponte tra SecDev e SecOps**: gli sviluppatori imparano dalle operazioni la frequenza e il successo reali degli attacchi e quali debolezze evitare per prime; le operazioni ricevono dal mondo dello sviluppo il contesto per interpretare enormi quantità di dati.

**CAPEC** (*Common Attack Pattern Enumeration and Classification*, capec.mitre.org) è uno sforzo comunitario per **standardizzare** la descrizione degli attack pattern e **raccoglierli** in un'enumerazione integrata (secondo le slide: 519 pattern, 49 categorie, 9 viste). Usi: abuse case, analisi di resistenza architetturale, penetration testing, test white e black box, correlazione operativa.

- **Schema di un pattern**: identificazione (ID, nome); descrizione (debolezze e vulnerabilità correlate, metodo, esempi); mitigazioni; ambito (severità tipica, probabilità di sfruttamento, prerequisiti, **competenze e risorse richieste**, motivazioni e conseguenze); vettore di iniezione, payload, impatto; diagnosi (tecniche di probing, **indicatori e allarmi**, offuscamento); pattern e requisiti correlati.
- **Organizzazione**: per **dominio** (software, hardware, comunicazioni, supply chain, social engineering, sicurezza fisica) e per **meccanismo** (interazioni ingannevoli, abuso di funzionalità esistenti, manipolazione di strutture dati o risorse, iniezione di elementi inattesi, tecniche probabilistiche, timing e stato, raccolta e analisi di informazioni, aggiramento del controllo degli accessi).

### 4.2 MITRE ATT&CK

**MITRE ATT&CK™** è una **base di conoscenza globale** di **tattiche e tecniche** degli avversari, basata su **osservazioni reali**. Ha maggiore fedeltà sulle fasi **post-exploit** (a destra dell'exploit) e descrive i comportamenti indipendentemente dagli strumenti.

**Quattro livelli di astrazione:**

| Livello | Domanda | Esempio |
|---|---|---|
| **Tactic** | il **perché**: l'obiettivo tattico del momento | *Persistence* |
| **Technique** | il **come**: il metodo generale | *Scheduled Task/Job* (**T1053**) |
| **Sub-technique** | il come, **specializzato** | *Scheduled Task* (**T1053.005**) e *Cron* (T1053.003) |
| **Procedure** | **questo avversario, questa volta**: l'implementazione concreta osservata (riga di comando, nome del task) | È **ciò contro cui si scrivono i rilevamenti** |

**Le 15 tattiche della matrice Enterprise** (versione delle slide):

Reconnaissance (TA0043) · Resource Development (TA0042) · Initial Access (TA0001) · Execution (TA0002) · Persistence (TA0003) · Privilege Escalation (TA0004) · Stealth (TA0005, ex *Defense Evasion*) · Defense Impairment (TA0112) · Credential Access (TA0006) · Discovery (TA0007) · Lateral Movement (TA0008) · Collection (TA0009) · **Command and Control (TA0011)** · Exfiltration (TA0010) · Impact (TA0040).

**Oggetti di ATT&CK e uso nella CTI:**

| Oggetto | Contenuto | Uso nella CTI |
|---|---|---|
| **Group** | Cluster di attività con nome e tecniche attribuite | Profilo di minaccia, emulazione |
| **Software** | Malware e strumenti legittimi con le tecniche che implementano | Dal campione al **comportamento atteso** |
| **Campaign** | Attività delimitata nel tempo con un obiettivo | Cosa ha fatto un attore **di recente** |
| **Data Source / Component** | La telemetria necessaria per osservare una tecnica | **Gap analysis**: *ciò che non vedi non lo puoi rilevare* |
| **Mitigation** | Configurazione o controllo che impedisce una tecnica | Decisioni di **hardening**, non solo rilevamento |
| **Detection Strategy / Analytic** | Come rilevare una tecnica (oggetto di prima classe dalla v18) | Input diretto alla **detection engineering** |

### 4.3 CAPEC e ATT&CK a confronto

| | **CAPEC** | **ATT&CK** |
|---|---|---|
| Focus | **Sicurezza applicativa** | Difesa di **rete e sistemi** |
| Astrazione | Attack pattern: **come si sfrutta una debolezza** | Comportamento avversario: **cosa fa un operatore** |
| Posizione nel ciclo di vita | Soprattutto **pre-exploit** | Pre e, soprattutto, **post-exploit** |
| Pubblico | Sviluppatori, architetti, threat modeller | Difensori, hunter, detection engineer |
| Collegato a | **CWE** (debolezze) | Gruppi, software, campagne, rilevamenti |
| Uso tipico | Secure design, abuse case, requisiti di sicurezza | Copertura dei rilevamenti, emulazione, reporting |

---

## Formule, sintassi e schemi chiave

| Concetto | Da ricordare |
|---|---|
| Perché condividere | difesa più efficace per singolo e comunità. Ostacoli: reputazione, concorrenza, sanificazione. Leve: **NIS/NIS2** (notifica a CSIRT/ACN) e comunità di settore (ISAC) |
| Modelli | **Hub & spoke** (arricchimento, anonimizzazione, bassi costi, richiede fiducia diffusa) e **P2P** (veloce, meno fiducia richiesta, poco scalabile, richiede maturità) |
| Linguaggi e protocolli | STIX, IODEF, OpenIOC, MAEC · TAXII, RID |
| STIX | grafo JSON; **12 SDO** + **2 SRO** (Relationship, Sighting); id = `tipo--UUIDv4`; `_ref`; versioning con id + modified, solo dal creator; `revoked` permanente; marking object e granular, statement e **TLP** (RED/AMBER/GREEN/WHITE→CLEAR); Patterning host+rete, `FOLLOWEDBY` |
| TAXII | REST su HTTPS e JSON; **Collection** (request-response) e **Channel** (publish-subscribe); discovery → api-root → collections → manifest/objects; POST per pubblicare |
| CAPEC | attack pattern (pre-exploit, sicurezza applicativa, CWE), ponte SecDev–SecOps |
| ATT&CK | Tactic (perché) → Technique (come, T1053) → Sub-technique (T1053.005) → Procedure (rilevamenti). 15 tattiche Enterprise, C2 = **TA0011** |

---

## Domande di autoverifica

1. Quali sono i vantaggi della condivisione della CTI, e perché le aziende sono spesso restie a condividere i propri incidenti? Come interviene la **direttiva NIS** e quale ruolo hanno CSIRT e ISAC?
2. Confronta il modello di condivisione **centralizzato (hub & spoke)** con quello **peer-to-peer**: vantaggi, svantaggi, requisiti di fiducia e scenari tipici d'uso.
3. Cos'è **STIX**? Elenca almeno 8 dei 12 SDO e i 2 SRO, e rappresenta lo scenario "Adversary Bravo usa phishing per consegnare una variante di Poison Ivy" con oggetti e relazioni STIX.
4. Spiega le regole di **versioning** in STIX (chi può versionare, id e modified, revoca) e i **data marking** (object e granular, statement e TLP). Cosa significano TLP:RED, AMBER, GREEN e WHITE/CLEAR?
5. Cos'è **TAXII**, quali sono i suoi due servizi e i rispettivi modelli di comunicazione? Che differenza c'è tra **CAPEC** e **MITRE ATT&CK**, e quali sono i quattro livelli di astrazione di ATT&CK?


<div style="page-break-before: always"></div>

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


<div style="page-break-before: always"></div>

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


<div style="page-break-before: always"></div>

# Capitolo 17 — Seminario: Fuzzing

<p class="footer-src">Fonti: slide <em>Fuzzing - MSc seminar</em> (Sapienza, Fall 2026) · Nessuna registrazione disponibile: le spiegazioni ampliano le slide · Riferimenti: documentazione di AFL++, The Fuzzing Book (Zeller et al.), M. Payer, SS3P cap. 6</p>

## Panoramica dell'argomento

Il **fuzzing** è una tecnica di **testing dinamico automatizzato** che genera ed esegue moltissimi input, spesso mutati in modo casuale, per far emergere **comportamenti inattesi** (crash, eccezioni, hang, violazioni di proprietà) che possono rivelare **bug di sicurezza**. È la tecnica con cui oggi si trova la maggior parte delle vulnerabilità di memoria (OSS-Fuzz). Il seminario spiega il ciclo di un fuzzer **coverage-guided** e **mutation-based** (stile AFL/AFL++), il ruolo di **seed**, **mutatori**, **feedback di copertura** e **oracoli** (sanitizer), le metriche di performance e come passare da migliaia di crash a **bug unici** (deduplicazione e triage). Si collega al capitolo 9: i bug di memoria trovati con il fuzzing sono quelli che shellcode e ROP sfruttano.

---

## 1. Verso un testing efficace

- **Testing funzionale**: verifica che ogni funzionalità rispetti i requisiti. **Richiede una specifica.**
- **Testing strutturale**: deriva o valuta i test rispetto alla **struttura del programma** (ad esempio la **copertura del codice**).
- **Nessuno dei due basta**, soprattutto per i **bug rilevanti per la sicurezza**. Il seminario guarda al **testing dinamico automatizzato** come mezzo per esplorare il comportamento del programma.

### 1.1 I limiti della copertura

```c
int func(int elem, int *inp, int len) {
    int ret = -1;
    for (int i = 0; i <= len; ++i) {      // bug: <= invece di <  (off-by-one)
        if (inp[i] == elem) { ret = i; break; }
        else { ; }
    }
    return ret;
}
```

- La suite `elem = 2, inp = {1, 2}, len = 2` ottiene la **statement coverage** completa, ma non trova il bug.
- Con `elem = 5` il loop legge **`inp[2]`, fuori dall'array**. Il programma crasha? **Non necessariamente**: la lettura fuori limite può restituire dati adiacenti in silenzio.
- La **branch coverage** è utile ma incompleta. La **path coverage** migliora la situazione ma **non scala** (troppi percorsi). Un compromesso pratico è aggiungere alla branch coverage dei **contatori** che distinguono quante iterazioni fanno i loop (0, 1, n).
- Strumenti per misurare la copertura di una suite: **gcov/lcov**, **SanitizerCoverage**.

### 1.2 Generare i casi di test

Generare una suite con buona copertura è difficile. Il black-box testing con misura della copertura è un'opzione, ma le decisioni di controllo e di flusso dati del codice possono **guidare la generazione automatica**:

- **ragionare esplicitamente sulle condizioni**: l'**esecuzione simbolica** modella i percorsi come **formule sugli input simbolici** e chiede a un **solver** di produrre valori concreti. **Spesso scala male**;
- **eseguire il programma molte volte** e sfruttare le differenze tra le esecuzioni: è il **fuzzing**.

---

## 2. Che cos'è il fuzzing

- Il **fuzz testing** genera ed esegue automaticamente **molti input di test**, spesso con **mutazioni casuali** o strategie di generazione.
- **Obiettivo**: esporre comportamenti inattesi (**crash**, **eccezioni** non previste, **hang**, violazioni di proprietà a runtime) che possono rivelare bug con implicazioni di sicurezza.
- **Il fuzzer non sa come il programma dovrebbe comportarsi.** Genera input inattesi, dall'aspetto casuale, a ritmo altissimo per vedere se compare uno dei comportamenti indesiderati. Il testing convenzionale guarda ai **casi d'uso attesi**, il fuzzing esplora attivamente quelli **inattesi** (input insoliti o malformati) e trova bug che gli sviluppatori non avevano mai considerato.

### 2.1 Dai bug alle vulnerabilità

| Categoria | Esempi |
|---|---|
| **Errori di memory safety** | Letture e scritture **fuori limite** (out-of-bounds), **use-after-free** e altri accessi invalidi |
| **Altri errori** | Calcoli di **dimensione** sbagliati, **esaurimento di risorse**, violazioni della **logica applicativa** |

- **Il crash è solo una delle manifestazioni possibili**: una lettura fuori limite può restituire dati adiacenti senza crashare, e una scrittura può **corrompere lo stato in silenzio**.
- **Non ogni bug è una vulnerabilità**: impatto sulla sicurezza e **sfruttabilità** richiedono analisi aggiuntiva.

---

## 3. Come funziona un fuzzer coverage-guided e mutation-based

Ciclo automatico guidato dal feedback, con una **coda** (*corpus*) di casi di test:

```
          ┌──────────────────────────────────────────────┐
          ▼                                              │ input "interessanti"
   Queue (corpus) ──► Mutazione input ──► Programma sotto test ──► Crash (oracolo)
      ▲ seed                                     │
      └──────────── Feedback di copertura ◄──────┘
```

1. **Inizializza** la coda con un insieme di input (**seed corpus**).
2. **Muta** gli input della coda per crearne di nuovi.
3. **Esegue** il programma con essi.
4. **Osserva** i fatti dell'esecuzione (ad esempio i crash) e raccoglie **feedback**.
5. **Conserva gli input interessanti** per mutarli ancora.

### 3.1 Feedback e oracolo: due ruoli distinti

| | **Feedback** | **Oracolo di test** |
|---|---|---|
| Domanda | *Questo input ha esercitato qualcosa di **nuovo**?* | *È andato storto qualcosa?* |
| Strumenti | **Copertura del codice** o altre caratteristiche dell'esecuzione: decidono se **conservare** l'input | **Crash, timeout, asserzioni, sanitizer**, invarianti specifici dell'applicazione |

Un test può dare **nuova copertura senza trovare bug**, o trovare un **bug senza coprire codice nuovo**. **Un fuzzer ha bisogno di entrambi**: esplorazione efficace **e** rilevamento efficace degli errori.

### 3.2 Seed corpus

- La coda si inizializza con **seed**: input **validi o semi-validi**. I seed guidano il fuzzer su **percorsi realistici**, oltre la **validazione di base** dell'input, nella logica interessante del programma.
- **Anche un solo buon seed** può sbloccare una copertura profonda se il mutatore è efficace. **Senza seed** il fuzzer genererà molti input che terminano subito, finché non "impara" da solo a superare le prime fasi.
- **Fonti di seed:**
    - **file minimi** del formato di input: esistono per la maggior parte dei formati comuni e vengono condivisi tra gli utenti di fuzzer;
    - seed derivati da una **campagna di fuzzing conclusa**, con tecniche di **minimizzazione** dei singoli input e del corpus;
    - con software sconosciuto, il **reverse engineering** del codice per abbozzare un input che superi i primi controlli del parser.

### 3.3 Mutazione

Il **mutatore** genera un nuovo input partendo da uno o più input della coda, applicando funzioni come:

- **bit flip**, inserimento ed eliminazione di **byte**;
- **operazioni aritmetiche** sugli interi (ad esempio ±1, valori limite);
- **splicing**: unire porzioni di input diversi.

Può combinare strategie **deterministiche** e **non deterministiche** per scegliere e schedulare le mutazioni.

### 3.4 Feedback di copertura

- Per ogni caso di test si costruisce un **profilo d'esecuzione** e lo si confronta con tutte le esecuzioni fatte fino a quel momento. Se rivela **novità** (e nessun fallimento), il caso è **interessante** ed entra nella coda.
- **Razionale**: mutare input interessanti ha più probabilità di rivelare altra novità rispetto a generare input dai soli seed iniziali.

**Coverage map**: durante l'esecuzione il fuzzer aggiorna una mappa a ogni porzione di programma coperta. Alla fine la confronta con una **mappa globale**, che riassume tutte le esecuzioni, per rilevare novità.

**Edge coverage** (la metrica di feedback più usata):

- traccia le **transizioni tra basic block** (gli archi). Ad esempio `0x41414141: jmp 0x42424242` incrementa la cella `hash_edge(0x41414141, 0x42424242)`;
- gli archi si identificano con un **hash dei due blocchi** oppure, meglio, con **ID assegnati a compile time**;
- spesso si traccia anche **quante volte** viene percorso ogni arco, con **bucket grossolani** (1, 2, 3, 4–7, 8–15…). I *hit count* aggiungono un po' di sensibilità ai percorsi;
- è un buon **compromesso tra sensibilità** (efficacia del testing) e **overhead** di raccolta (throughput).

### 3.5 Sensibilità

- La **sensibilità** è la capacità del feedback di **riconoscere una differenza significativa** tra due esecuzioni.
- **Troppa sensibilità**: **esplosione della coda**. Il fuzzer tiene troppi casi quasi identici per "novità apparenti", e i costi di gestione della coda lo rallentano.
- **Feedback troppo costoso** da raccogliere: **crolla il throughput**.
- Non tutti i fuzzer sono coverage-guided: i fuzzer **black-box** generano casi senza osservare l'esecuzione interna. Un esempio notevole è la **generazione basata su grammatica**.

---

## 4. Ottimizzazione dell'esecuzione e harness

- I fuzzer si basano su **esecuzioni ripetute**:
    - **forkserver** (sui sistemi derivati da Unix): evita di ripetere l'inizializzazione del processo, facendo fork da un processo già inizializzato;
    - **persistent mode**: riusa **un processo per più input**, purché si azzeri lo stato rilevante.
- **Harness**: quando si testano **librerie** e applicazioni complesse, scrivere un harness è **critico**. È una funzione che **legge l'input del fuzzer**, prepara le strutture dati richieste dall'applicazione e **invoca il codice sotto test**. Esempio per **libxml2**: il fuzzer chiama la funzione (`LLVMFuzzerTestOneInput(data, size)`) a ogni esecuzione, e il codice dello sviluppatore "dà in pasto" i dati al parser.

**Integrare l'esecuzione con il fuzzer:**

- con il **sorgente**: si usano le estensioni dei compilatori (clang, gcc) per generare binari instrumentati (ad esempio `afl-clang-fast`);
- con target **solo binari**: feedback tramite **instrumentazione dinamica** (**QEMU** user-mode, **DynamoRIO**) o altre tecniche di tracing (collegamento con la DBI del capitolo 16).

**Applicazioni di rete**: sono più complesse da fuzzare, perché setup dei socket, scambi di protocollo e attese riducono il throughput.

- Si possono **sostituire le funzioni di rete** con stub emulati veloci;
- oppure scrivere un harness che **salta lo strato di rete** e passa l'input direttamente al codice che elabora i messaggi;
- se l'applicazione è **stateful** servono tecniche apposite: oltre alla copertura si tracciano **variabili di stato** e **codici di risposta**.

---

## 5. AFL e AFL++

- **American Fuzzy Lop (AFL)** (2013, **Michał Zalewski**) ha reso popolare il fuzzing coverage-guided. Efficace e leggero, ha ispirato moltissimi fuzzer successivi.
- **AFL++** ne è il successore attivamente sviluppato, nato per incorporare le migliori funzionalità della famiglia AFL:
    - molti **backend** di instrumentazione, sia da sorgente sia da binario;
    - diverse **strategie di mutazione** e **scheduler**;
    - utilità per **elaborare la coda**.
- **Output** di una campagna: le directory **`crashes/`**, **`hangs/`**, **`queue/`**. La coda contiene gli input interessanti. Un sottoinsieme di input **favored** viene scelto e prioritizzato per preservare **tutta la copertura osservata**, un'approssimazione del problema del **set cover**.

### 5.1 Metriche di performance

La metrica definitiva sono i **bug unici trovati entro un budget**. I "motori" della performance sono:

| Metrica | Significato | Attenzione |
|---|---|---|
| **Throughput** (exec/sec) | Casi di test completati per unità di tempo | Più esecuzioni significano più probabilità di trovare un bug, ma esecuzioni **troppo brevi** possono ingannare (input rifiutati subito) |
| **Dimensione della coda** | Numero di input interessanti conservati | **Non** misura direttamente l'esplorazione: una coda piccola può indicare esplorazione superficiale, una troppo grande **diluisce lo sforzo di mutazione**. Conta anche il numero di **cicli completati** sulla coda |
| **Copertura** | Numero di archi coperti | Dice **quanto** e **quali parti** del programma sono state esplorate. AFL++ calcola le prime due, la copertura si ricava **rielaborando la coda** (rieseguendo gli input con un binario instrumentato per la copertura) |

Tutte e tre **dipendono dal programma**.

### 5.2 Più prove indipendenti

- Il fuzzing è un **processo altamente stocastico**: esecuzioni diverse possono dare risultati molto diversi anche con condizioni iniziali identiche, e la scoperta di bug è particolarmente variabile.
- **Esegui più prove indipendenti** (ad esempio da 24 o 48 ore), poi impara dai risultati cosa cambiare. Per confrontare fuzzer diversi **mantieni lo stesso setup**.
- Fuzzer diversi spesso **si completano a vicenda**: con questo approccio **OSS-Fuzz** ha esposto un numero impressionante di bug in molti progetti.

---

## 6. Sanitizer: oracoli più forti

I **sanitizer** instrumentano l'esecuzione per rilevare errori che altrimenti resterebbero **silenti**. Gran parte dei bug di sicurezza oggi si trova grazie al **"sanitized fuzzing"**.

| Sanitizer | Rileva | Note |
|---|---|---|
| **AddressSanitizer (ASan)** | Molti accessi **out-of-bounds** e **use-after-free** | L'overhead a runtime spesso vale la pena nel fuzzing |
| **UndefinedBehaviorSanitizer (UBSan)** | Alcune forme di **undefined behavior**, come l'**overflow di interi con segno** | — |
| **MemorySanitizer (MSan)** | Uso di **dati non inizializzati** | Bisogna instrumentare adeguatamente anche le dipendenze |

- Nell'esempio off-by-one, la lettura oltre l'array **potrebbe non causare un fault**, ma **ASan la segnala** appena viene eseguita.
- I sanitizer aiutano anche il **triage**: la natura del bug segnalato da ASan (tipo di errore, sito di allocazione dell'oggetto) dà ottimi indizi.

---

## 7. Dai crash ai bug unici

- **I crash sono indizi di possibili bug**, ma **non** ne stabiliscono **unicità, causa radice o sfruttabilità**.
- **Bug triaging**: analizzare i crash per trovare bug unici. I crash possono essere **migliaia**, quindi le tecniche automatiche li **raggruppano** e ne presentano solo un sottoinsieme: è la **crash deduplication**. Criterio tipico: **indirizzo del crash + identità dei top-k stack frame**. I crash si possono **rieseguire nel debugger**.
- **Stack hashing**: si prende il backtrace al sito del crash e se ne estraggono i **top-k frame**:
    - **k troppo grande**: si possono **separare** crash causati dallo stesso bug (sovrastima);
    - **k troppo piccolo**: si possono **unire** crash causati da bug diversi (sottostima);
    - **k = 3 o k = 5** sono euristiche comuni, **non garanzie** di unicità. Esistono strumenti pronti (ad esempio **AFLTriage**).
- La deduplicazione riduce molto l'insieme, ma **lì finisce l'automazione**: per trovare i bug serve **triage manuale**, esaminando il codice per capire la **causa radice** di ogni crash, che a volte sta in una regione di codice lontana. La ricerca prova ad automatizzare questa fase, ad esempio mutando ulteriormente i crash per trovarne proprietà comuni e divergenze.

---

## Takeaway (dalla slide finale)

- Il fuzzing espone bug che sviluppatori e testing convenzionale trascurano.
- Il feedback di copertura guida l'esplorazione **anche senza una specifica completa**. La struttura dell'input e la conoscenza del dominio possono aiutare.
- L'efficacia dipende da molti fattori di cui l'utente deve essere consapevole (seed, mutatori, scheduling, ottimizzazioni, sensibilità).
- **Un crash è un sintomo**: servono riesecuzione, deduplicazione e analisi della causa radice.
- **Copertura, throughput e dimensione della coda** sono le metriche chiave.
- I **sanitizer** potenziano molto la capacità di rilevare bug.
- *Domanda aperta*: quali differenze significative tra esecuzioni sono **invisibili** all'edge coverage? Ad esempio l'ordine degli archi, i valori dei dati, lo stato dell'applicazione…

---

## Formule, sintassi e schemi chiave

| Concetto | Da ricordare |
|---|---|
| Ciclo | seed → mutazione → esecuzione → feedback (copertura) e oracolo (crash) → conserva gli input interessanti |
| Feedback e oracolo | "c'è qualcosa di nuovo?" (copertura) e "è andato storto qualcosa?" (crash, timeout, sanitizer) |
| Mutazioni | bit flip, inserimento/eliminazione di byte, aritmetica sugli interi, splicing |
| Edge coverage | hash(blocco A, blocco B) o ID a compile time; hit count a bucket 1, 2, 3, 4–7, 8–15 |
| Sensibilità | troppa → esplosione della coda; feedback costoso → throughput basso |
| Ottimizzazioni | forkserver, persistent mode, **harness** (`LLVMFuzzerTestOneInput`); binari: QEMU/DynamoRIO |
| AFL++ | `crashes/`, `hangs/`, `queue/` (input favored ≈ set cover) |
| Metriche | throughput (exec/s), dimensione della coda (+ cicli), copertura (dalla coda); più prove da 24–48 h |
| Sanitizer | **ASan** (OOB, UAF), **UBSan** (overflow con segno…), **MSan** (memoria non inizializzata) |
| Triage | deduplicazione con stack hashing top-k (k = 3–5), poi analisi manuale della causa radice |

---

## Domande di autoverifica

1. Perché la statement coverage o la branch coverage non bastano a trovare i bug di sicurezza? Usa l'esempio dell'off-by-one. Che differenza c'è tra fuzzing ed esecuzione simbolica?
2. Descrivi il ciclo di un fuzzer **coverage-guided** e **mutation-based**. Qual è la differenza tra **feedback** e **oracolo di test**, e perché servono entrambi?
3. Che ruolo hanno i **seed** e da dove si possono ottenere? Come funziona l'**edge coverage** e cosa sono gli *hit count*? Cosa succede con un feedback troppo sensibile o troppo costoso?
4. A cosa servono **forkserver**, **persistent mode** e **harness**? Come si fuzza un'applicazione di rete o un binario senza sorgente?
5. Quali **metriche** di performance usa AFL++ e quali cautele servono nell'interpretarle? Perché si usano i **sanitizer**, e come si passa da migliaia di crash a **bug unici** (stack hashing, scelta di k, triage manuale)?
