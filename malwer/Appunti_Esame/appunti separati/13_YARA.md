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
