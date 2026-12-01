# Malware Analysis (and Incident Forensics) — Lezione 1
## Parte I: Introduzione · Parte II: x86 Assembly

> **Nota sulle fonti.** La trascrizione arriva fino alla *memory map* di un processo (slide “Memory map of a process”). Le sezioni successive (memory protection → anti-disassembly) seguono il contenuto delle slide e aggiungono spiegazioni tecniche standard dell’ISA x86. Sono segnate con 📑.

---

# PARTE I — INTRODUZIONE

## 1. Informazioni generali sul corso

| | **MAIF** (M.Sc. Cyber Security) | **MA** (M.Sc. Engineering in CS) |
|---|---|---|
| CFU | **9** = 6 (Malware Analysis) + 3 (Incident Forensics) | **6** (solo Malware Analysis) |
| Periodo | I semestre, 25 settembre – 22 dicembre | idem |
| Martedì 14–16 | ✔ (Aula 101, Ed. D, V.le Regina Elena 295) | ✔ |
| Giovedì 14–17 | ✔ solo MAIF: incident forensics + seminari (Aula 201) | ✘ |
| Venerdì 14–17 | ✔ Lab 16, Via Tiburtina 205 | ✔ |

- **Docenti:** Daniele Cono D’Elia, Leonardo Querzoni (co-docenza su tutti i 9 CFU).
- **Libro di riferimento:** Sikorski & Honig, *Practical Malware Analysis* (No Starch Press). È datato e alcuni tool sono superati, ma **i principi e il metodo di dissezione del malware sono rimasti gli stessi**. Non è indispensabile: slide, registrazioni ed esercizi su Classroom bastano.
- **Materiale su Classroom:** slide, paper, sample, codice, tool e **VM “MAIF”**.

### La VM di analisi
- Windows 10 (build iniziale, di circa 6 anni fa) **volutamente obsoleta**: aggiornamenti disabilitati, **Defender disattivato**. Così le protezioni di Windows non ostacolano l’analisi.
- ⚠ Non va usata per nient’altro: è vulnerabile per costruzione.
- Hypervisor consigliato: **VirtualBox** (su Linux va bene anche **KVM**). Su Mac ARM serve l’emulazione: funziona, ma è lenta (accettabile da M3 in su).
- Se le prestazioni sono scarse, controlla che la **virtualizzazione sia abilitata** nel BIOS e che l’hypervisor di Windows 10/11 (Hyper-V) non vada in conflitto con VirtualBox.
- **Fai uno snapshot pulito** e ripristinalo spesso: l’analisi di malware corrompe lo stato della macchina (anche il sample d’esame cambia lo sfondo o mostra messaggi).

## 2. Formato d’esame

1. **Prova pratica** (MAIF e MA), fino a circa 3 ore:
   - si analizza un **sample sintetico** creato dai docenti, diverso a ogni appello per tecniche e comportamento;
   - si risponde a domande sul sample;
   - **voto 18–30**: è la parte che determina il voto finale.
2. **Questionario** (solo MAIF): domande **Vero/Falso**, **obbligatorio, Pass/Fail**, non influisce sul voto.
- Le due parti si possono superare in appelli diversi e l’esito positivo resta valido, **purché l’altra parte sia stata affrontata seriamente**. Un compito consegnato quasi vuoto per “giocare col sistema” fa perdere il diritto a conservare l’esito.

## 3. Obiettivi formativi

**Malware** = *malicious software*, software progettato per arrecare danno. È l’**arma principale dei cyber attacchi**. Storicamente esisteva anche prima, come “scherzo” che si propagava nelle reti.

Al termine del corso bisogna:
- comprendere le **caratteristiche di base di un cyber attacco**;
- conoscere la **struttura di base di un sample** malware;
- eseguire **analisi statica e dinamica di base**, combinando tool automatici e reverse engineering manuale;
- comprendere gli ostacoli posti dalle **tecniche anti-analisi**;
- *(solo MAIF)* conoscere i concetti base di **threat intelligence**;
- *(solo MAIF)* estrarre **IoC (Indicators of Compromise)** dagli incidenti per caratterizzare le minacce.

### Tipi di analisi

| | **Statica** (non esegue il sample) | **Dinamica** (esegue il sample) |
|---|---|---|
| **Di base** | Si ispeziona l’oggetto con vari tool senza eseguirlo | Si esegue e si osserva il comportamento, es. **sandbox** che “detonano” il sample in ambiente controllato e ne tracciano le azioni |
| **Avanzata** | Si legge e si comprende **il codice** (assembly) senza eseguirlo | Si esegue in un **debugger**, tracciando passo passo, anche istruzione per istruzione |

- Il malware può essere progettato **contro** questi strumenti: può accorgersi di essere in una sandbox e comportarsi in modo innocuo, per poi agire davvero sulla macchina della vittima. Per questo servono le tecniche avanzate.
- **IoC:** tracce che caratterizzano una minaccia, come domini o famiglie di IP contattati e artefatti lasciati sulla vittima. Riconoscere una minaccia nota permette di consultare i report esistenti su come affrontarla.

### Perché Windows
- Il malware Windows è **predominante** per diffusione e **il più sofisticato**: ha una storia dagli anni ’90 e un’offuscazione tipicamente molto più forte rispetto a IoT e alla maggior parte del mobile.
- I **metodi sono generali**: debugger, sandbox e analisi statica esistono per ogni piattaforma, cambia solo l’implementazione. All’università si insegna un **metodo**, mostrato su una classe concreta di sistemi.

## 4. Disclaimer etico e di sicurezza

- Le tecniche studiate sono quelle usate per **costruire** malware. **Sviluppare e diffondere malware è reato.**
- La ricerca in sicurezza ha linee guida etiche: chi trova vulnerabilità le segnala al vendor (**responsible disclosure**) invece di sfruttarle o vantarsene. Anche dopo un progetto che trova bug, il lavoro non è finito finché non li si segnala.
- Analizzare malware di autori sconosciuti è **rischioso** (dati cancellati o rubati). Con malware reale servono macchine dedicate, da ripristinare a uno stato sicuro dopo ogni analisi. I sample del corso sono **innocui**: al massimo fanno scherzi.

## 5. Contesto storico: come è cambiato lo scenario

| Data | Evento | Lezione |
|---|---|---|
| 2016–ott. 2017 | **Yahoo!**: data breach. Inizialmente si parlò di ~500 milioni di account, attribuiti ad hacker **state-sponsored**; a ottobre 2017 fu ammesso che **tutti i 3 miliardi** di account erano stati compromessi | Esistono gruppi sponsorizzati da stati con altissima sofisticazione. Tensione tra **costi della sicurezza** e decisioni di business: i problemi erano noti internamente |
| set. 2017 | **Equifax**: esposti dati finanziari molto sensibili di oltre 160 milioni di persone (più di metà degli adulti USA) | Sfruttata una **vulnerabilità nota su un server non patchato**; un audit interno del 2015 aveva già segnalato problemi |
| ago. 2016 → 14/4/2017 | **Shadow Brokers** mettono all’asta tool di penetrazione attribuiti all’**Equation Group** (presumibilmente legato all’NSA). L’asta fallisce, forse era una dimostrazione; poi rilasciano tutto pubblicamente | Il pacchetto conteneva exploit per **0-day**, cioè vulnerabilità scoperte e **armate** invece che segnalate. La sofisticazione rendeva credibile l’origine |
| mag. 2017 | **WannaCry**: ransomware che si propaga a migliaia di PC, inclusi ospedali UK | Usa l’exploit **EternalBlue** (vulnerabilità del protocollo **SMB**) trapelato dall’NSA. Si diffondeva in modo indiscriminato su ogni macchina in rete, cifrava i file e chiedeva un riscatto modesto. Era **progettato male**: conteneva un controllo su un dominio (**kill switch**) e, quando un ricercatore registrò il dominio, la propagazione si fermò |

**Morale:** quando tecnologie molto avanzate diventano accessibili a chiunque abbia budget (e oggi c’è anche la **GenAI**, con una produttività enorme), nascono minacce gravi. WannaCry è andata “bene” solo perché era poco sofisticata.

### Evoluzione del ransomware: LockBit
- Dal riscatto semplice si è passati a un **modello di business** strutturato.
- **LockBit**: **Ransomware-as-a-Service (RaaS)** dal 2019, alla terza iterazione della piattaforma. Si “noleggia” un ransomware, anche personalizzato su un bersaglio, come si noleggiano CPU in cloud.
- **Tripla estorsione:**
  1. **cifratura** dei dati (“paga per riaverli”);
  2. minaccia di **pubblicare** i dati sensibili, efficace anche contro chi ha i backup (es. studio legale);
  3. **pressione su terze parti**, contattando direttamente i clienti della vittima.
- Organizzazione aziendale: **customer care** e persino un **bug bounty program**, cioè pagano chi segnala bug nel ransomware.

### Mercato del lavoro
Il mercato della malware analysis è cresciuto di circa **4–5 volte** tra il 2017 e il 2024. All’inizio era concentrato in Nord America ed Europa, oggi è rilevante anche nel resto del mondo, con forte domanda di specialisti.

## 6. Anatomia di un attacco: la **Intrusion (Cyber) Kill Chain**

Modello di origine militare, formalizzato da **Lockheed Martin**, che descrive le fasi con cui un attaccante conduce un cyber attacco. È utile anche per comunicare con figure non tecniche ed è applicabile a domini diversi, compresi quelli fisici.

```
Reconnaissance → Weaponization → Delivery → Exploitation → Persistence
                                                   → Callback → Lateral spread → Data exfiltration
```

| Fase | Descrizione |
|---|---|
| **Reconnaissance** | Esplorare i confini della vittima e sondarne i punti deboli: software vulnerabile o persone, tramite social engineering, phishing, scam |
| **Weaponization** | Trasformare il punto debole in un’arma: spesso serve **concatenare più vulnerabilità** (es. buffer overflow) in un exploit |
| **Delivery** | Consegnare l’arma: email di phishing, chiavetta USB infetta, … |
| **Exploitation** | Ottenere un *foothold* ed eventualmente elevare i privilegi (es. bypass **UAC – User Account Control**, il prompt di conferma per operazioni da amministratore) |
| **Persistence** | Sopravvivere nel tempo sul sistema |
| **Callback** | Contattare l’attaccante (beaconing, C2) |
| **Lateral spread** | Movimento laterale verso altre macchine della rete |
| **Data exfiltration** | Sottrazione dei dati |

> Il corso si concentra sulle **ultime 5 fasi** (l’exploitation solo in parte). Il delivery non viene approfondito.

## 7. Comportamenti attesi del malware (*Expected behaviors*)

### 7.1 Persistence
- Il malware **si installa** nel sistema e agisce per **sopravvivere a riavvii e altri cambiamenti**: blackout, reboot, crash dovuti a bug del malware stesso. Così, dopo mesi spesi per entrare in una macchina, l’attaccante non perde l’accesso.
- Si ottiene **modificando la configurazione del sistema operativo**: dal semplice collegamento nella cartella di *autostart* a meccanismi più sofisticati con librerie e percorsi.
- Le modifiche sono spesso **nascoste**: si può essere “rumorosi” oppure molto attenti a passare inosservati.

### 7.2 Uniqueness (“single-instance”)
- Controlli all’avvio garantiscono che giri **una sola copia**.
- Più esecuzioni concorrenti sono inutili e spesso **dannose per il malware stesso**: nel caso migliore spreco di CPU e lavoro ripetuto (es. doppia cifratura), nel peggiore **interferenze** che rompono la logica. Esempio: due istanze di ransomware che competono per le stesse risorse.
- Se la macchina risulta già infetta, il sample tipicamente non parte, oppure si limita ad **aggiornare** l’istanza esistente.

### 7.3 Targeting
- Malware come WannaCry colpiscono **indiscriminatamente**; altri vogliono colpire **solo vittime specifiche**.
- Il sample verifica di essere sulla **vittima giusta** tramite:
  - informazioni di **regione/lingua**: classico per i *banking trojan*. Esempio del docente: **Retefe**, che si attivava solo in **Svizzera** con **layout di tastiera francese**;
  - caratteristiche **HW/SW** (es. un modello di CPU acquistato in blocco da un ente governativo);
  - presenza di **configurazioni specifiche**, **dispositivi esterni**, **documenti noti**, …
- Se non è sul bersaglio giusto, può **terminare**, fare qualcosa di **benigno**, oppure **fingersi un’altra famiglia di malware** nota, così l’analista lo rimuove senza approfondire.

### 7.4 Obfuscation & evasion
L’autore vuole **proteggere i propri asset**. Se un’analisi rivela il funzionamento, si possono scrivere **signature** (es. una stringa che identifica il malware) o **decryptor** per la cifratura usata. L’obiettivo è **scoraggiare o rallentare** il reverse engineering, che con tempo e abilità infiniti riesce sempre.
- **Offuscamento:** trasformazione di codice e dati che li rende difficili da analizzare per umani e algoritmi (“scrambling” di codice e strutture dati).
- **Code injection:** iniettare codice in altri processi per nascondere la propria identità; spezzare la logica tra più entità, ciascuna offuscata, rende difficile ricomporre il quadro.
- **Evasione:** riconoscere l’ambiente di analisi e comportarsi diversamente. Il codice **non è tutto presente dall’inizio**: può essere estratto a runtime, come nel *packing* che si vedrà più avanti.
- **Obiettivo tipico:** restare nascosti agendo il più a lungo possibile.
  - **Eccezione: il ransomware**. Deve essere **veloce** e cifrare quanti più documenti possibile in poco tempo, prima di essere interrotto. Offusca comunque il codice.

### 7.5 Fingerprinting & beaconing
- Il malware **ispeziona il sistema** infetto: modello, regione, IP, username, lista processi, … (spesso la stessa logica del targeting).
- Invia questa descrizione a un **server remoto** dell’attaccante per notificare l’infezione. Questa fase si chiama **beaconing**.

### 7.6 Communication (Command & Control)
Il malware dialoga con server **C2 / C&C (Command & Control)** per:
- ricevere **istruzioni e comandi**, come i **RAT (Remote Access Trojan)**: un “desktop remoto” malevolo su migliaia di macchine, usato per scaricare software o coordinare attacchi;
- **aggiornare** i propri componenti;
- **esfiltrare** dati.

Canali usati, molto eterogenei:

| Canale | Esempio / vantaggio |
|---|---|
| **Link diretti** | Connessione HTTP, SSH, ecc. verso un IP |
| **Cloud storage** | L’attaccante deposita comandi in una cartella cloud e il malware li legge: il difensore non vede con chi si comunica |
| **Social network** | Account fake su Twitter/X che pubblicano comandi o dati a pezzi (tweet, commenti); client e C2 postano su due handle diversi |
| **Servizi di rete (DNS)** | Query a domini inesistenti che codificano il beacon negli attributi: sembra un typo, in realtà è un leak di informazioni |

I dati scambiati sono spesso **offuscati**.

---

# PARTE II — x86 ASSEMBLY

> Obiettivo: **saper leggere** assembly x86, non scriverlo. Leggere un linguaggio e scriverlo correttamente sono competenze diverse; scrivere è più lungo ed error-prone e non è richiesto.
> Si usa la **sintassi Intel**, dominante nel mondo Windows e nell’analisi malware. Chi conosce la sintassi AT&T di Linux deve fare attenzione (vedi §20).

## 8. Analizzare codice binario

- Il reverse engineering di codice binario è il lavoro quotidiano dell’analista.
- La **maggior parte del malware è binaria**: compilata per eseguire nativamente, senza VM applicative come la JVM o interpreti. Esiste malware in linguaggi di scripting, offuscato ma testuale.
- Per fortuna **solo alcune porzioni** del sample richiedono l’analisi istruzione per istruzione.

### Fatto chiave: **codice malevolo ≉ codice generato da compilatore**
- **Offuscamento** dei flussi di controllo e dei dati.
- **Semantica sottile**, es. un’istruzione che salta **nel mezzo di un’altra istruzione**.
- **Sequenze scritte a mano** (es. algoritmi di **API hashing**) e istruzioni che un compilatore non userebbe perché poco efficienti, ma compatte e utili al malware.
- **Codice auto-modificante (self-modifying code)**: il codice in esecuzione riscrive i byte di altro codice.
- Altri **decoy** (esche).

#### Perché è possibile “saltare nel mezzo” di un’istruzione
Un **disassembler** parte dall’**entry point** dichiarato nell’eseguibile e interpreta i byte come istruzioni. Su x86 il significato di ogni byte **dipende da quanto letto finora**, perché le istruzioni hanno lunghezza variabile (ARM è più semplice).

> **Analogia del libro:** togli gli spazi da un libro e comincia a leggere da metà parola. Le “parole” che vedi cambiano. Se il codice salta a un indirizzo che, nella lettura corrente, sta a metà di un’istruzione, l’interpretazione cambia sotto i tuoi occhi.

Con codice offuscato o auto-modificante, l’unico modo per essere davvero rigorosi è **eseguire un’istruzione alla volta** in un debugger, e per farlo bisogna conoscere l’assembly.

## 9. Decompilazione

- I **decompilatori** (es. **Ghidra**, **Hex-Rays**) ricostruiscono una rappresentazione di alto livello simile al C.
- Processo **tutt’altro che perfetto**:
  - **la compilazione perde informazione**: **identificatori** (nomi come `index`, `counter`, `length` diventano registri o locazioni di memoria) e **tipi** (struct, array, puntatori tipizzati). Per la CPU *la memoria è memoria* e la si può leggere col tipo che si vuole, come un cast da `void*` in C. I sample non contengono **simboli di debug**;
  - **decompilare codice offuscato restituisce sorgente offuscato** (solo l’offuscamento banale viene rimosso);
  - esistono **tecniche anti-analisi che rompono la decompilazione**.
- Tuttavia sono **molto utili ai professionisti**: riconoscono pattern verbosi (es. 8 istruzioni che costruiscono una stringa carattere per carattere sullo stack) che un principiante impiega minuti a capire.
- ⚠ Il docente segnala molte “**allucinazioni**” negli elaborati d’esame di chi si fida ciecamente del decompilatore. Prima si impara l’assembly, poi si usano i tool e **se ne validano i risultati**.

## 10. CPU e memoria: ISA

- Il programmatore ha astrazioni comode (variabili illimitate, tipi, strutture); la CPU ha **pochi registri** e una memoria lineare.
- **ISA (Instruction Set Architecture)** = modello astratto di ciò che il programmatore deve sapere per programmare la macchina: registri disponibili, istruzioni di movimento dati, aritmetiche, logiche, ecc.
- È un **contratto / interfaccia tra SW e HW**:
  - l’HW può implementare il “registro A” come vuole sul silicio (CPU Intel diverse lo fanno in modi diversi), purché rispetti le garanzie dell’ISA;
  - il programmatore o il compilatore produce **assembly** conforme all’ISA, e l’**assembler** lo codifica nel formato binario che l’hardware capisce.
- **x86** fu definita da Intel per l’**8086 (1976–78)**; le estensioni successive (16 → 32 → 64 bit) hanno **preservato la retrocompatibilità**.
  - **x86 = IA-32** (32 bit); **x86-64 (x64)** è il successore a 64 bit.
  - Le CPU odierne sono a 64 bit ma eseguono codice a 32 bit.

### Perché studiare x86 a 32 bit
- **La maggior parte del malware Windows è ancora a 32 bit**:
  1. esiste ancora una quota (in calo) di sistemi Windows a 32 bit, a volte anche su CPU a 64 bit;
  2. Windows supporta i programmi a 32 bit su OS a 64 bit tramite il sottosistema **WoW64 (Windows on Windows 64)**, che offre molte **opportunità di evasione** e operazioni covert che sfuggono agli antivirus.
- Il passaggio a x64 sarà trattato in una lezione dedicata: quanto si impara su 32 bit è sufficiente.

## 11. Word size ed endianness

### Word size
- **Word** = unità di dato naturale per una specifica CPU. Per x86 la word size nativa è **32 bit**.
- **Terminologia assembly (retrocompatibilità):** l’8086 era a 16 bit, quindi nelle istruzioni “word” indica ancora **16 bit**.

| Tipo | Dimensione |
|---|---|
| **byte** | 8 bit |
| **word** | 16 bit |
| **dword** (double word) | 32 bit (la più usata nel corso) |
| **qword** (quad word) | 64 bit (x64) |

- Perché crescere: con 16 bit si indirizzano $2^{16} = 65\,536$ locazioni; con 32 bit $2^{32}$ byte = **4 GB**. Con 64 bit lo spazio è enorme: in pratica oggi se ne usano **48**.

### Endianness
- La **memoria opera sempre a livello di byte**: è un grande array di celle da 1 byte, con indirizzi da 0 a circa 4 miliardi su 32 bit.
- Per scrivere un valore multi-byte (es. `short` da 2 byte, `int` da 4) serve una regola sull’**ordine dei byte**: l’**endianness** (il termine viene dai *Viaggi di Gulliver*).

Esempio: scrivere la dword `0xABADCAFE` all’indirizzo `0x1000`.

| Indirizzo | 0x1000 | 0x1001 | 0x1002 | 0x1003 |
|---|---|---|---|---|
| **Big Endian** (byte più significativo prima, “come scrivono gli umani”) | AB | AD | CA | FE |
| **Little Endian** (byte meno significativo prima) — **x86** | FE | CA | AD | AB |

- `AB` è il byte **più significativo** (potenze più alte), `FE` il **meno significativo**.
- ⚠ Si invertono i **byte** (coppie di cifre esadecimali), **non** le singole cifre: i bit di ogni byte restano identici e vengono solo “traslati”.
- Nel debugger: i numeri **in memoria** appaiono “rovesciati”, mentre i **registri** sono mostrati in ordine umano. **L’endianness riguarda solo la memoria**; i registri non ce l’hanno.

## 12. Registri

- **I programmatori usano molte variabili, le CPU lavorano su pochi registri.**
- I registri sono **locazioni temporanee velocissime**: i dati usati spesso in una funzione conviene tenerli lì, quelli usati una volta si leggono dalla memoria. Sono pochi perché costosi da realizzare; con 8 registri x86 trovò un compromesso.
- Categorie:
  - **GPR (General-Purpose Registers):** contengono **dati o indirizzi** (puntatori);
  - **Status register (EFLAGS):** valori di verità sullo stato del processore **dopo l’ultima istruzione** (es. **overflow**: 2 mld + 3 mld non sta in 32 bit). Li imposta la CPU; si possono leggere ma non modificare direttamente;
  - **Program counter (EIP):** indirizzo dell’istruzione in esecuzione. È come il dito del bambino che segue la riga mentre legge;
  - molti altri: debug, controllo dell’OS (CR0…), vettoriali/SIMD per la multimedialità, irrilevanti per il malware.
- I GPR x86 sono larghi **32 bit**.

### Accesso ai registri

8 GPR: **EAX, EBX, ECX, EDX, ESI, EDI, ESP, EBP**.

```
              32 bit
 ┌────────────────────────────────┐
 │              EAX               │
 │                ┌───────────────┤
 │                │      AX       │   (16 bit bassi)
 │                ├───────┬───────┤
 │                │  AH   │  AL   │   (8 bit: High / Low)
 └────────────────┴───────┴───────┘
```

| Registro 32 bit | 16 bit | 8 bit | Note |
|---|---|---|---|
| EAX | AX | AH, AL | accumulatore / valore di ritorno |
| EBX | BX | BH, BL | |
| ECX | CX | CH, CL | contatore (rep, loop) |
| EDX | DX | DH, DL | |
| ESI | SI | — | source index |
| EDI | DI | — | destination index |
| ESP | SP | — | **stack pointer**: punta alla cima dello stack |
| EBP | BP | — | **base/frame pointer**: spesso `EBP := ESP` all’inizio di una funzione, altrimenti libero |

- Il prefisso **E** = *Extended*: estensione da 16 a 32 bit. In x64 diventa **R** (RAX, …) e compaiono R8–R15.
- Senza E si manipolano solo i **16 bit meno significativi**. Per A, B, C, D si accede anche ai singoli due byte bassi (**L** = low, **H** = high).
- La **metà alta** a 32 bit **non** è accessibile separatamente: o la si usa con il registro intero o niente.
- **Registri realmente disponibili:**
  - **ESP** è di fatto **riservato** (puntatore allo stack);
  - **EBP** è spesso riservato dal compilatore come **frame pointer** (supporto a debug e monitoraggio). Con ottimizzazioni aggressive il compilatore lo usa per i dati, per ridurre gli accessi in memoria;
  - restano quindi **6–7 registri** per i dati.
- **EIP** ed **EFLAGS** **non sono accessibili direttamente**.
- Curiosità: alcune protezioni software usano **ESP come variabile normale**, poi ripristinano il valore. Questo manda in crisi i decompilatori, che assumono ESP sia usato per indicizzare lo stack.

## 13. Ciclo di istruzione (fetch–decode–execute)

1. **Fetch:** la CPU legge l’istruzione all’indirizzo contenuto in **EIP**.
2. **Decode:** l’unità di controllo ne determina il significato.
3. **Execute:** calcolo tramite ALU o movimento dati.
4. EIP avanza **all’istruzione adiacente successiva**, a meno che l’istruzione abbia alterato esplicitamente il flusso (es. jump).

- Le istruzioni x86 hanno **lunghezza variabile: 1–15 byte** (a lezione il docente ha detto “17”, ma il limite architetturale corretto è **15**, come nella slide).
- Non si sa dove inizia la prossima istruzione **finché non si decodifica la corrente**. La codifica però è **non ambigua**: una sequenza di byte determina univocamente la lunghezza.
- Internamente l’hardware aggiorna già EIP all’istruzione successiva (EIP + lunghezza) mentre esegue la corrente; al programmatore e al debugger EIP appare come l’istruzione **corrente**.
- Le istruzioni sono memorizzate consecutivamente insieme agli eventuali **operandi immediati** (costanti/indirizzi), posti **subito dopo** l’opcode in **little endian**. Gli **operandi registro** sono invece **codificati nell’opcode** stesso, con un opcode diverso per ogni combinazione.

```
b8 01 00 00 00      mov eax, 0x1     ; B8 = mov in EAX; 01 00 00 00 = 1 in little endian
bf 01 00 00 00      mov edi, 0x1     ; BF = mov in EDI
```

Le tabelle di traduzione sono nel manuale Intel; l’assembler le applica automaticamente.

## 14. Memory map di un processo (Windows 32 bit, vista semplificata)

```
0x00000000  ┌───────────────────────────────┐
            │  Stack del main thread        │  ← lo stack cresce verso indirizzi BASSI
            │  Heap                         │
0x00400000  ├───────────────────────────────┤
            │  Program image                │  PE header, .text (codice), .rdata,
            │                               │  .data, .rsrc (risorse), imports
            ├───────────────────────────────┤
            │  Allocabile come stack per    │
            │  altri thread o heap          │
            │  DLL                          │
            │  DLL                          │
0x7FFDE000  ├───────────────────────────────┤
            │  TEB, PEB, shared user page   │
0x7FFFFFFF  └───────────────────────────────┘
            (0x80000000–0xFFFFFFFF: kernel, non mostrato)
```

- `0x7FFFFFFF` = `0111` seguito da 1: sono **2 GB**, il limite dello **user space**.
- Da `0x80000000` a `0xFFFFFFFF`: **kernel space** (2 GB), residente e non accessibile direttamente dai programmi.
  - Su Windows 32 bit esiste un’opzione di boot per ripartire **3 GB user / 1 GB kernel** (feature avanzata).
- **Program image** = PE header + `.text` + `.rdata` (dati read-only, es. stringhe letterali) + `.data` + `.rsrc`. La base tipica di un EXE è `0x00400000`.
- Le **DLL (Dynamic Link Library)** hanno aree proprie.
- **Indirizzi fissi** per il primo **TEB (Thread Environment Block)**, il **PEB (Process Environment Block)** e una pagina speciale che il kernel condivide con lo userland (*shared user page*).
- **Heap:** memoria allocata on demand (es. `malloc`).
- **Stack e heap crescono in direzioni opposte**; lo **stack cresce verso indirizzi più bassi**. Più lo stack “si espande”, più gli indirizzi **diminuiscono**: controintuitivo nei primi laboratori.
- Layout e posizionamento differiscono tra Windows e Linux.

---

> 📑 *Da qui in poi la trascrizione si interrompe: contenuto dalle slide con spiegazioni integrative.*

## 15. Memory protection 📑

- **Paging:**
  - determina se un indirizzo è **valido**;
  - impone permessi **read/write/execute** per regione;
  - le pagine del kernel sono accessibili **solo da codice kernel**.
- Meccanismi di alto livello del SO contro lo sfruttamento di vulnerabilità di memoria:
  - **DEP (Data Execution Prevention):** le regioni di dati (stack, heap) non sono eseguibili;
  - **ASLR (Address Space Layout Randomization):** randomizza gli indirizzi base di immagine, DLL, stack e heap;
  - **randomizzazione delle allocazioni heap** e altre protezioni in Windows 10+.

## 16. Indirizzamento della memoria 📑

- Le **modalità di indirizzamento** esprimono l’indirizzo dei dati da leggere o scrivere.
- Le espressioni possono usare **immediati, registri o entrambi**, e calcolare indirizzi che dipendono dallo stato del programma.
- In genere un’istruzione ha **al massimo un operando in memoria**: `mov [eax], [ebx]` non esiste.
- Notazione Intel: le **parentesi quadre** indicano la **dereferenziazione**.

| Modalità | Sintassi Intel | Indirizzo calcolato |
|---|---|---|
| Immediate (indirizzo assoluto) | `mov eax, [0x1000]` | `0x1000` |
| Register | `mov eax, [esi]` | `ESI` |
| Register + offset | `mov eax, [esp-8]` | `ESP − 8` |
| Register·width + offset | `mov eax, [ebx*4+0xff]` | `EBX·4 + 0xFF` |
| Base + Reg·width + offset | `mov eax, [edx+ebx*4+8]` | `EDX + EBX·4 + 8` |

Forma generale: $\text{addr} = \text{base} + \text{index} \cdot \text{scale} + \text{disp}$, con *scale* ∈ {1, 2, 4, 8}. Negli ultimi due casi l’offset è opzionale. È tipica degli accessi ad array: `base + i*sizeof(elem)`.

## 17. Istruzioni di base 📑

Tre categorie: **movimento dati**, **aritmetica e logica**, **controllo di flusso**.

### Movimento dati
- `mov dest, src`: copia {registro, contenuto di memoria, immediato} in {registro, locazione di memoria}. Memoria → memoria non è ammesso.
- `push src` / `pop dest`: manipolazione dello stack (§21).

### Aritmetiche
Rilevanti per calcolare **offset e indirizzi di funzioni**, modificare lo **stack pointer**, muovere dati o **aggiornare EFLAGS**.

| Istruzione | Semantica |
|---|---|
| `add dest, src` | `dest += src` |
| `sub dest, src` | `dest -= src` |
| `inc dest` | `++dest` |
| `dec dest` | `--dest` |
| `not dest` | complemento a 1 (inverte tutti i bit) |
| `neg dest` | complemento a 2 (`dest = -dest`) |

### Logiche (bitwise)
| Istruzione | Semantica |
|---|---|
| `and dest, src` | AND bit a bit |
| `or dest, src` | OR bit a bit |
| `xor dest, src` | XOR bit a bit |

Usi comuni:
- **azzerare un registro:** `xor eax, eax` (x ⊕ x = 0; più compatto di `mov eax, 0`);
- **estrarre bit** e verificare condizioni (maschere con `and`);
- **offuscamento**, es. cifratura XOR di stringhe.

⚠ Sono operazioni **bit a bit**: `&&` e `||` del C hanno una semantica molto diversa (valutazione booleana e short-circuit, implementata con salti condizionali).

### Shift e rotate
| Istruzioni | Tipo |
|---|---|
| `shr` / `shl` | shift logico (unsigned) destra/sinistra: i bit entranti sono 0 |
| `sar` / `sal` | shift aritmetico (signed): `sar` replica il bit di segno; `sal` ≡ `shl` |
| `ror` / `rol` | rotazione: i bit usciti rientrano dall’altro lato |
| `rcr` / `rcl` | rotazione **attraverso il carry flag** (CF fa da bit aggiuntivo) |

- Senza `src`, il default è 1.
- `shl x, n` ≡ $x \cdot 2^n$; `shr x, n` ≡ $\lfloor x / 2^n \rfloor$ (unsigned); `sar` è la divisione con segno (arrotondata verso −∞).
- `ror`/`rol` sono frequentissimi negli algoritmi di **API hashing** e di cifratura custom.

## 18. Controllo di flusso 📑

Tre modalità:
1. **Salto incondizionato:** EIP viene sostituito con l’indirizzo desiderato.
2. **Salto condizionato:** EIP viene sostituito **se** uno o più bit di EFLAGS hanno certi valori.
3. **Chiamata e ritorno da funzione:** salti incondizionati speciali.

Servono due primitive: un modo per **specificare il target** (statico o dinamico) e un modo per **valutare una condizione** sullo stato. Le posizioni nel codice si annotano con **label**.

### Salti incondizionati (`jmp`)
Destinazione possibile:
- un **offset**, relativo all’EIP corrente (cioè all’indirizzo dell’istruzione **successiva** al jmp) oppure assoluto rispetto alla base del segmento di codice;
- un **indirizzo assoluto** in un **registro** o in **memoria**.

```asm
jmp 0x4        ; offset
jmp L          ; label → codificata come offset relativo
sub eax, 0
jmp eax        ; indirizzo assoluto in registro (target dinamico)
L:
add eax, 0
jmp [eax]      ; indirizzo assoluto letto in memoria all'indirizzo EAX
```

> Gli indirizzi assoluti sono immediati da leggere, gli offset meno. Nell’esempio la slide annota `[7+5=c]`: il target è l’**indirizzo dell’istruzione successiva al jmp (7) + offset codificato (5) = 0xC**.

### Salti condizionati e flag di EFLAGS
| Flag | Significato |
|---|---|
| **CF** (Carry) | riporto/prestito: errore in aritmetica **unsigned** |
| **OF** (Overflow) | overflow in aritmetica **signed** |
| **SF** (Sign) | risultato negativo (bit più significativo = 1) |
| **ZF** (Zero) | risultato uguale a zero |

- `cmp dest, src` calcola `dest − src` **senza modificare dest** e imposta i flag.
- `jcc L` controlla la condizione indicata dal suffisso *cc* e salta a un **offset** (**mai indirizzi assoluti**).

Dopo `cmp D, S`:

| Salta se | Istruzione (sinonimi) | Negazione | Istruzione negata |
|---|---|---|---|
| D == S | `je` / `jz` | D != S | `jne` / `jnz` |
| D > S (signed) | `jg` / `jnle` | D <= S | `jng` / `jle` |
| D >= S (signed) | `jge` / `jnl` | D < S | `jnge` / `jl` |
| D > S (**unsigned**) | `ja` / `jnbe` | D <= S | `jna` / `jbe` |
| D >= S (**unsigned**) | `jae` / `jnb` | D < S | `jnae` / `jb` |

**Mnemonico:** *greater/less* = con segno; *above/below* = senza segno.

### Altre comparazioni
- `test a, b`: calcola l’**AND bit a bit** senza alterare gli operandi e imposta i flag.
  - Idioma: `test D, D` imposta **ZF sse D == 0**, poi si usa `jz`/`jnz`.
- Il malware (e anche i compilatori ottimizzanti) non usa solo `cmp` e `test`: qualunque istruzione aritmetica imposta i flag. Per esempio si decrementa con `dec`/`sub` e poi si usa `jz` per vedere se si è arrivati a zero.

## 19. Sintassi Intel vs AT&T 📑

| | **Intel** (Windows, IDA) | **AT&T** (GNU/Linux) |
|---|---|---|
| Ordine parametri | **destinazione, sorgente** | sorgente, destinazione |
| Dimensione parametri | dedotta dal registro usato | suffisso (`b`, `w`, `l`) |
| Sigilli | nessuno (autodetect) | `$` per immediati, `%` per registri |
| Indirizzi | `[espressione]`; si aggiunge `byte/word/dword ptr` se ambiguo | `offset(base, idx, width)` |

```asm
; Intel                          ; AT&T
mov eax, 5                       movl $5, %eax
mov eax, [ebx+ecx*4+8]           movl 8(%ebx,%ecx,4), %eax
mov dword ptr [eax], 1           movl $1, (%eax)
```

## 20. Funzioni e stack frame 📑

- **Funzione ≈ unità di codice che controlla i valori dei registri e la propria porzione di stack indipendentemente dalle altre.**
  - Se una funzione ne chiama un’altra, la chiamata **non deve sovrascrivere (clobber) i registri in uso**.
  - Con pochi registri si fa **spilling**: si salvano valori sullo stack e li si recupera dopo.
- Lo stack è diviso concettualmente in **frame**, uno per funzione attiva. Un frame contiene di solito:
  - gli **argomenti** della chiamata;
  - **variabili locali** e altro spazio;
  - l’**indirizzo di ritorno** (dove riprendere l’esecuzione all’uscita).

## 21. Stack: local storage, push e pop 📑

### Storage temporaneo
Esempio: aggiungere a EDX la differenza EBX − ECX senza registri liberi. Si “prende in prestito” EAX salvandone il valore:

```asm
; con locazione temporanea         ; con lo stack
mov TMP, eax                       push eax
mov eax, ebx                       mov  eax, ebx
sub eax, ecx                       sub  eax, ecx
add edx, eax                       add  edx, eax
mov eax, TMP                       pop  eax
```

### Semantica di push/pop (lo stack cresce verso il basso)
- `push src`: **ESP −= 4**, poi copia l’operando (immediato o registro) all’indirizzo puntato dal **nuovo** ESP.
- `pop dest`: copia i 4 byte puntati da ESP in `dest`, poi **ESP += 4**.

Equivalenze con `sub`/`add` + `mov`:

```asm
push ebp          ≡   sub esp, 4
                      mov [esp], ebp
xor ecx, ecx          xor ecx, ecx
pop edx           ≡   mov edx, [esp]
                      add esp, 4
```

Dopo `pop` il valore **resta fisicamente in memoria**: cambia solo ESP.

## 22. Uso del base pointer (EBP) 📑

Accedere alle variabili locali via ESP è come **inseguire un bersaglio mobile**, perché ESP cambia a ogni push/pop. Si fissa allora EBP all’ingresso e si usano **offset fissi**:

```asm
mov ebp, esp
sub esp, 8                  ; spazio per 2 variabili locali da 4 byte
mov [ebp-8], 0x1111
mov [ebp-4], 0xabadcafe
...
mov eax, [ebp-8]            ; legge la prima variabile locale
```

```
indirizzi alti
        0x3424         ← (contenuto preesistente)
EBP →   0xabadcafe     [ebp-4]
ESP →   0x1111         [ebp-8]
indirizzi bassi
```

Se il codice usa EBP per altro (es. con ottimizzazioni), l’unica opzione è dereferenziare **ESP + offset**.

## 23. `call` e `ret` 📑

- `call target`: prima del trasferimento **salva sullo stack l’indirizzo dell’istruzione successiva**, cioè l’**indirizzo di ritorno**, poi salta. È come `push <next_eip>` + `jmp target`.
- `ret`: preleva l’indirizzo in cima allo stack e lo mette in **EIP** (come `pop eip`), riprendendo l’esecuzione nel chiamante.
- ⚠ **Le funzioni esistono solo a livello logico:**
  - in memoria il codice è disposto **senza separatori**;
  - gli avversari possono **rimescolare il layout**, rendendo difficile identificare i **confini delle funzioni**.

```asm
push eax
add  eax, 1
call myfun          ; push indirizzo di "sub eax, 1"; jmp myfun
sub  eax, 1         ; ← qui riprende dopo ret
```

## 24. Calling conventions 📑

Regolano:
- **come** si passano i parametri (registri o stack) e **in che ordine**;
- **quali registri** il chiamato deve preservare per il chiamante;
- **chi riallinea ESP** al ritorno.

Il malware può usare convenzioni **custom** per le proprie funzioni, ma deve seguire quelle standard per invocare le **API di Windows**. Nello stesso programma possono coesistere convenzioni diverse.

### cdecl (programmi C)
- Argomenti sullo stack, ordine **da destra a sinistra**.
- **Caller-save:** EAX, ECX, EDX. Sono liberi per il chiamato; il chiamante li salva se gli servono dopo.
- **Callee-save:** EBP, EBX, EDI, ESI. Il chiamato li preserva se li usa.
- **Il chiamante** riallinea ESP dopo il ritorno (`add esp, N`). Questo permette funzioni variadiche come `printf`.
- Valore di ritorno a 32 bit in **EAX**.

### stdcall (Win32 API)
- Argomenti, registri caller/callee-save e valore di ritorno **come cdecl**.
- **Il chiamato** riallinea lo stack con `ret N`: dopo aver aggiornato EIP aggiunge a ESP **N + 4** byte in totale (4 per l’indirizzo di ritorno, N per gli argomenti).

### Esempio cdecl

```asm
; --- chiamante ---                ; --- chiamato ---
mov  ecx, 20                       subtract:
...                                push ebp
push ecx          ; salva ECX      mov  ebp, esp
push 10           ; arg2           mov  eax, [ebp+8]    ; arg1 = 30
push 30           ; arg1           mov  edx, [ebp+12]   ; arg2 = 10
call subtract                      sub  eax, edx        ; EAX = 20
add  esp, 8       ; pulizia (cdecl) pop ebp
pop  ecx          ; ripristina ECX  ret
cmp  eax, ecx     ; 20 == 20 → jnz non preso
jnz  ErrorLabel
```

```c
int __cdecl subtract(int arg1, int arg2) { return arg1 - arg2; }
```

Stack dopo `push ebp` nel chiamato:

| Indirizzo | Contenuto |
|---|---|
| `[ebp]` | EBP salvato ← ESP, EBP |
| `[ebp+4]` | indirizzo di ritorno |
| `[ebp+8]` | arg1 = 30 |
| `[ebp+12]` | arg2 = 10 |
| `[ebp+16]` | ECX salvato |

**Regola pratica (frame standard):** `[ebp+8]` è il 1° argomento, `[ebp+12]` il 2°, …; `[ebp-x]` sono le variabili locali.

### Esempio stdcall
Identico, ma il chiamato termina con **`ret 8`**: ritorna e somma 8 a ESP, rimuovendo i 2 argomenti. Al ritorno ESP punta già all’ECX salvato. Quindi in stdcall il chiamante **non** deve eseguire `add esp, 8`: la pulizia è già fatta da `ret 8`. Se la slide mostra `add esp, 8` anche nel caso stdcall, è un residuo dell’esempio cdecl.

### Caller-save vs callee-save
- **Caller-save** (EAX, ECX, EDX in cdecl/stdcall): il chiamante li salva **prima della call** se ne userà i valori dopo.
- **Callee-save** (EDI, ESI, EBX): il chiamato li salva **nel prologo** se deve usarli.
- I compilatori preferiscono i **callee-save** per le prestazioni e usano i caller-save quando la *register pressure* cresce. Nel codice custom si trova di tutto.

### Altre convenzioni Windows (meno diffuse)
| Convenzione | Argomenti | Pulizia stack | Note |
|---|---|---|---|
| **cdecl** | stack, dx→sx | chiamante | default C |
| **stdcall** | stack, dx→sx | chiamato (`ret N`) | Win32 API |
| **fastcall** | 1° e 2° (sx→dx) in **ECX, EDX**; altri su stack dx→sx | chiamato | caller-save EAX, ECX, EDX |
| **thiscall** | puntatore **`this` in ECX**; argomenti su stack dx→sx | chiamato se n. argomenti fisso, chiamante se variabile | metodi non statici Visual C++ |

## 25. Prologo ed epilogo: `enter` e `leave` 📑

**Prologo** (EBP come base pointer):
```asm
push ebp
mov  ebp, esp
sub  esp, N        ; spazio per le variabili locali
```
Equivale a **`enter N, 0`**: l’immediato opzionale viene sottratto da ESP per fare spazio alle locali.

**Epilogo:** per uscire, ESP deve puntare all’indirizzo di ritorno del chiamante:
```asm
mov esp, ebp       ; scarta le variabili locali
pop ebp            ; ripristina l'EBP del chiamante
ret
```
`mov esp, ebp; pop ebp` equivale a **`leave`**.

## 26. LEA (Load Effective Address) 📑

- Valuta un’espressione che definisce un indirizzo di memoria e **scrive l’indirizzo** (non il contenuto) nel registro destinazione.
- `mov` e le istruzioni ALU **dereferenziano** l’indirizzo; **`lea` calcola soltanto**.
- Due usi: **aritmetica dei puntatori** ed **espressioni aritmetiche** generiche, svolte in una sola istruzione senza toccare i flag.

Esempio con `EBX = 0x1000` e `0xABADCAFE` memorizzato a `0x1004`:

| Istruzione | Risultato in EAX |
|---|---|
| `mov eax, [ebx+4]` | `0xABADCAFE` (contenuto) |
| `lea eax, [ebx+4]` | `0x1004` (indirizzo) |

Esempio aritmetico: con `EAX = 10`, `EBX = 4`, calcolare $C = A + 2B - 1$:
```asm
lea ecx, [eax+2*ebx-1]     ; ECX = 10 + 8 - 1 = 17
```
**Vincolo:** il fattore di moltiplicazione (scale) è limitato a valori fissi: 1, 2, 4 (dalla slide; l’ISA ammette anche 8).

## 27. Istruzioni stringa e prefisso REP 📑

Istruzioni speciali per manipolare **byte in buffer**:

| Istruzione | Operazione | Equivalente C |
|---|---|---|
| `cmpsb` | confronta il byte `[ESI]` con `[EDI]` | `memcmp` |
| `stosb` | scrive AL in `[EDI]` | `memset` |
| `movsb` | copia il byte da `[ESI]` a `[EDI]` | `memcpy` |
| `scasb` | confronta AL con `[EDI]` | `memchr` |

- Convenzioni di registro: **EDI** = buffer destinazione (primo), **ESI** = buffer sorgente (secondo), **AL** = byte da scrivere o cercare, **ECX** = contatore.
- Dopo ogni iterazione ESI/EDI avanzano di 1 (all’indietro se il Direction Flag DF = 1).
- Il prefisso **REP** ripete l’operazione **finché ECX == 0** (decrementando ECX); le varianti **REPE/REPZ** e **REPNE/REPNZ** si fermano anche secondo **ZF**.

```asm
; memset(buf, 0, n)              ; memcpy(dst, src, n)
mov edi, buf                     mov esi, src
xor eax, eax       ; AL = 0      mov edi, dst
mov ecx, n                       mov ecx, n
rep stosb                        rep movsb

; memcmp: repe cmpsb  (si ferma alla prima differenza)
; memchr: repne scasb (si ferma quando trova AL)
```

## 28. Istruzione LOOP 📑

- I loop si codificano normalmente con salti condizionati; esiste però **`loop`**, che i compilatori evitano per inefficienza ma che si trova nel codice scritto a mano.
- **ECX** fa da contatore: `loop L` **prima decrementa ECX**, poi **salta a L se ECX ≠ 0**.

```asm
mov ecx, 10
L: add eax, 1
loop L          ; il corpo viene eseguito 10 volte → EAX += 10
```

| Variante | Salta se |
|---|---|
| `loop` | ECX ≠ 0 |
| `loope` / `loopz` | ECX ≠ 0 **e** ZF = 1 |
| `loopne` / `loopnz` | ECX ≠ 0 **e** ZF = 0 |

---

## 29. Hands-on 📑

### Setup
- **IDA Freeware** è preinstallato nella VM. Su una VM propria serve IDA Free ≥ 8.3 dal sito Hex-Rays, più il **Visual C++ Redistributable** x64 (e opzionalmente x86).

### `CALLS\CDECL.EXE`
Domande, con indicazioni per ragionarci:
- Indirizzi di `main()`, `test()`, `mysum()`.
- `test()`:
  - **`sub esp, 18h`**: riserva 0x18 = 24 byte nel frame per variabili locali e spazio temporaneo;
  - **perché ESI ed EBX vengono pushati dopo il prologo**: sono **callee-save**, quindi la funzione li salva perché li userà;
  - **`lea eax, [esi+ebx]`**: uso aritmetico di LEA, calcola la somma ESI + EBX in un’istruzione;
  - istruzioni su **`[ebp-0Ch]`**: accessi a una variabile locale tramite offset fisso da EBP.
- `mysum()`: perché l’epilogo è solo **`pop ebp`** e non `leave`? Se la funzione **non modifica ESP** (nessuna variabile locale allocata, quindi niente `sub esp`), dopo il corpo ESP coincide già con EBP e `mov esp, ebp` sarebbe superfluo.

### `CALLS\POINTERS.EXE`
- Come si prende l’indirizzo di una **variabile locale**? Tipicamente con `lea reg, [ebp-x]`, perché l’indirizzo dipende dallo stack.
- E di una **globale**? È un indirizzo fisso nella sezione dati dell’immagine (es. `0x40xxxx`), usato come immediato (`push offset var` / `mov reg, offset var`).
- Cosa dicono i due indirizzi stampati? Quello locale è nell’area dello stack, quello globale nell’immagine del programma (vedi la memory map, §14).
- `mysum()`: come avviene la **dereferenziazione** del puntatore? Si carica il puntatore in un registro, poi si accede a `[reg]`.

### `CALLS\STDCALL.EXE`
- Indirizzi delle funzioni. Che calling convention seguono `test()` e `mysum()`? Indizio: `ret N` nel chiamato e assenza di `add esp, N` dopo la call indicano stdcall.
- `test()`: scopo di `sub esp, 28h` e del successivo `sub esp, 0Ch`. Qual è il **valore minimo** raggiunto da ESP? Bisogna considerare tutto ciò che lo altera: `sub`, `push` di argomenti e registri, indirizzo di ritorno delle `call`. Come ottimizzare l’allocazione dello stack usando meno byte?

### `REP\*.EXE`
Pattern compatti per operazioni comuni: riconoscerli velocizza l’analisi.
- `memcmp()` → `repe cmpsb` (la slide scrive “rep cmbp”);
- `memcpy()` → `rep movsb`;
- `memchr()` → `repne scasb`;
- `memset()` → `rep stosb`.

## 30. Anti-disassembly 📑

### `antidisassembly.exe`
Ostacola il disassemblatore in due passi:
1. **Leak dell’instruction pointer** con il pattern **`call $+5`**. Una `call` relativa è lunga 5 byte, quindi `call $+5` “chiama” l’istruzione immediatamente successiva, spingendone l’indirizzo sullo stack. Il `pop eax` che segue ottiene così il valore di EIP, che non è leggibile direttamente:
   ```asm
   call $+5        ; push indirizzo di "pop eax" (= 0x401468)
   pop  eax        ; EAX = 0x401468
   ...             ; EAX += 0x0A → 0x401472
   jmp  eax        ; salto calcolato dinamicamente
   ```
2. **Salto a un indirizzo calcolato** che il disassembler crede parte di un’istruzione iniziata qualche byte prima: ha scelto la posizione iniziale “sbagliata” da cui decodificare.

**Analisi statica:** il target è `0x401468 + 0x0A = 0x401472`. Le versioni più vecchie di IDA lo interpretano come parte dell’istruzione a `0x401470`. Soluzione in IDA: **undefine** di quell’istruzione, poi indicare che il codice inizia a `0x401472` (tasto **C**), ed eventualmente **creare una funzione** lì (tasto **P**). Un debugger aiuta, ma il caso si risolve anche staticamente.

### `smc.exe` (self-modifying code)
Porta `antidisassembly.exe` al livello successivo:
- usa `call $+5` per ricavare EIP e calcolare **due indirizzi** in EAX ed EDX;
- li usa in un **loop che scambia contenuti di memoria** invertendo l’endianness, 4 byte alla volta. Prima ha chiamato **`VirtualProtect`** per rendere scrivibile la pagina di codice;
- arrivati al `nop`, il codice è cambiato.

Con il debugger (o carta e penna) si vede che:
- la sequenza `pop ebp; ret` **è sparita**;
- i due byte successivi (indizio: undefine della dword `1400EB02h` all’indirizzo `401488`), cioè `02 EB`, dopo lo scambio diventano **`EB 02` = `jmp $+2`** accanto al `nop`;
- quel salto **scavalca** la sequenza (ora invertita) `ret; pop ebp` ed esegue il codice vero;
- il codice eseguito è **lo stesso** estratto in `antidisassembly.exe`.

> **Lezione:** l’analisi statica pura vede `pop ebp; ret` e conclude che la funzione termina lì. Solo eseguendo, o simulando a mano la modifica, si scopre il comportamento reale.

---

# 📌 Riepilogo rapido per il ripasso

- **Kill chain (variante del corso):** Recon → Weaponization → Delivery → Exploitation → Persistence → Callback → Lateral spread → Data exfiltration.
- **Comportamenti tipici:** persistence, single-instance, targeting, obfuscation/evasion, fingerprinting/beaconing, comunicazione C2.
- **x86:** 32 bit, **little endian**, istruzioni di **1–15 byte**, 8 GPR (ESP riservato, EBP spesso frame pointer).
- **byte/word/dword/qword** = 8/16/32/64 bit.
- **Stack** cresce verso il basso: `push` = ESP−4 poi scrittura; `pop` = lettura poi ESP+4.
- **Frame:** `[ebp+8]` = 1° argomento, `[ebp+4]` = indirizzo di ritorno, `[ebp-x]` = locali.
- **cdecl:** pulisce il chiamante. **stdcall:** pulisce il chiamato con `ret N`. Ritorno in EAX. Caller-save EAX/ECX/EDX, callee-save EBX/ESI/EDI/EBP.
- **Salti:** signed = greater/less (`jg`, `jl`), unsigned = above/below (`ja`, `jb`); `test x, x` + `jz` verifica x == 0.
- **LEA** calcola, non dereferenzia. **REP** + `movsb`/`stosb`/`cmpsb`/`scasb` = memcpy/memset/memcmp/memchr. **LOOP** usa ECX.
- **`call $+5; pop reg`** = leak di EIP (anti-disassembly, codice position-independent).
