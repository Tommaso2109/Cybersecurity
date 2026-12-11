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
