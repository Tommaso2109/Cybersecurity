# Capitolo 10 — Attacchi multi-step e Attack Graphs

> **Fonti:** `16_3-multi-step.pdf` (72 pag.; formule ed esercizio d'esame letti dalle slide renderizzate) · Homework `06_3-multi-step-HW.pdf` + `05_network.json` · esercizio d'esame Ex3 in `17_3-exercises-1.pdf`
> **Docente:** Alessandro Palma
> Collegamento: gli **attack tree** del capitolo 06 scompongono **un obiettivo** in modo concettuale; gli **attack graph** sono generati **automaticamente** dalla rete reale (topologia + vulnerabilità + privilegi) e calcolano **percorsi** e **rischio**. Riusano **CVSS** (capitolo 02).

---

## 🎯 Panoramica dell'argomento

L'approccio classico alla sicurezza degli host è "identifica gli asset → scansiona le vulnerabilità → analizza e patcha", **un host alla volta**. Ma i sistemi moderni raramente cadono per **una** vulnerabilità: l'attaccante **concatena** più passi (accesso iniziale → escalation → movimento laterale → obiettivo). Gli **attack graph** modellano tutti questi percorsi multi-step a partire da topologia, raggiungibilità e vulnerabilità, permettendo di rispondere alla domanda giusta: non *"questo componente è vulnerabile?"* ma *"**cosa può raggiungere** un attaccante dopo averlo sfruttato?"*. Il capitolo copre: definizioni e formalizzazione, i 4 passi di generazione (reachability, modeling privileges, algoritmi **MultiGraph / TVA / NetSPA / MulVAL**, uso), i problemi di **scalabilità**, il calcolo del **rischio di un percorso** (MTAO, likelihood, impact) e un **esercizio d'esame svolto**.

---

## 1. Attacchi multi-step

### 1.1 Esempio introduttivo
**GitLab, CVE-2024-45409:** permette di **aggirare l'autenticazione SAML** sfruttando un difetto nella gestione delle risposte SAML → accesso non autorizzato da Internet. Da lì, l'attaccante può proseguire verso altri sistemi interni.

> **Definizione:** un **attacco multi-step** è una strategia complessa che si sviluppa in **fasi distinte**, spesso progettate per **eludere il rilevamento** e massimizzare l'impatto. Invece di una singola azione, procede attraverso più fasi pianificate, **ognuna costruita sulla precedente**, per infiltrarsi, controllare e sfruttare il target.

### 1.2 Motivazione
- I sistemi moderni **raramente** cadono per una sola vulnerabilità.
- Catena tipica: **accesso iniziale → discovery/ricognizione → privilege escalation → lateral movement → accesso ai dati, disruption o persistenza**.
- I controlli che valutano i componenti **indipendentemente** possono **non vedere** il rischio creato dalle loro **interazioni**.

### 1.3 ⭐ Single-step vs Multi-step
*Esempio:* un endpoint web vulnerabile è una **singola debolezza**; usarlo per rubare credenziali cloud, accedere ad API interne ed esfiltrare record del database è un **attacco multi-step**.

| | **Single-step** | **Multi-step** |
|---|---|---|
| Scope | Un asset o vulnerabilità | Più asset, servizi e controlli |
| Obiettivo dell'attaccante | Compromissione o disruption immediata | Movimento **progressivo** verso un obiettivo strategico |
| Conoscenza richiesta | Spesso limitata | **Cresce** con ricognizione e discovery |
| Difese tipiche | Patch, validazione dell'input, filtering | **Defense in depth**, segmentazione, controlli d'identità, monitoraggio |
| Difficoltà di rilevamento | Spesso visibile sul componente colpito | Le singole fasi possono sembrare **innocue o scollegate** |
| Risk assessment | **Vulnerability-centric** | **Path- e reachability-centric** |

### 1.4 Ciclo di vita di un attacco multi-step
| Fase | Cosa fa l'attaccante |
|---|---|
| 1. **Reconnaissance** | Identifica servizi esposti, versioni software, identità, endpoint, **relazioni di fiducia** |
| 2. **Initial access** | Sfrutta un'applicazione pubblica, ruba credenziali, abusa di un cloud mal configurato, compromette un fornitore |
| 3. **Execution & persistence** | Esegue codice malevolo, installa una backdoor, crea token, modifica i meccanismi di autenticazione |
| 4. **Privilege escalation** | Ottiene permessi più alti (servizi vulnerabili, ruoli deboli, **riuso di credenziali**) |
| 5. **Lateral movement** | Si sposta tra host, container, servizi, zone di rete, account cloud |
| 6. **Collection & impact** | Accede a dati sensibili, altera operazioni, ransomware, disruption, manipolazione dei processi |

### 1.5 I sistemi distribuiti aumentano l'attack surface
Molti servizi che interagiscono; RPC, API, code di messaggi, service mesh, **identity provider condivisi**; dati replicati, cache, eventi asincroni; più domini (on-prem, cloud, edge, mobile, SaaS); workload **effimeri** (container, serverless); assunzioni di **fiducia** complesse tra servizi e unità organizzative.
→ *L'attack surface è definita dai **percorsi di comunicazione e autorizzazione** tra i componenti.*

---

## 2. ⭐ Attack Graph: definizioni

> **Definizione:** un **attack graph** rappresenta i **possibili modi** con cui un attaccante può intrudersi nella rete target **sfruttando una serie di vulnerabilità** su vari host e **ottenendo certi privilegi a ogni passo**. Rappresenta l'insieme dei possibili attacchi multi-step in una rete.

In un attack graph tipico:
- i **nodi** rappresentano i **privilegi** ottenuti dall'attaccante sugli host;
- gli **archi** rappresentano gli **exploit** di vulnerabilità usati per ottenerli.

Calcolarlo richiede: le **condizioni di raggiungibilità** tra host (su tutti i livelli di protocollo), la modellazione di attacchi e percorsi, e un metodo **efficiente** per gestire un numero potenzialmente **enorme** di percorsi.

### 2.1 Formalizzazione (attack graph a stati)
$$
AG = (S,\ \tau,\ S_0,\ S_G,\ L)
$$
| Simbolo | Significato |
|---|---|
| $S$ | Insieme finito di **stati** rilevanti per la sicurezza |
| $\tau \subseteq S \times S$ | Relazione di **transizione** tra stati |
| $S_0 \subseteq S$ | Stati **iniziali** dell'attaccante/sistema |
| $S_G \subseteq S$ | Stati **obiettivo** (successo dell'attacco) |
| $L: S \to 2^{AP}$ | **Funzione di etichettatura**: associa a ogni stato le proposizioni atomiche vere |

**Esempio:** $s_0 \xrightarrow{\texttt{exploit\_web}} s_1 \xrightarrow{\texttt{steal\_service\_token}} s_2 \xrightarrow{\texttt{access\_database}} s_3$
| Stato | Significato |
|---|---|
| $s_0$ | L'attaccante ha solo accesso a **Internet** |
| $s_1$ | Ha **esecuzione** sul web server |
| $s_2$ | Possiede un **token di servizio privilegiato** |
| $s_3$ | Può **accedere al database** dei clienti |

### 2.2 ⭐ Precondizioni e postcondizioni
Ogni azione d'attacco $a$ (transizione $s_i \xrightarrow{a} s_j$) è descritta da:
$$
a = \big(\text{Pre}(a),\ \text{Post}(a)\big)
$$
- **Pre(a)**: fatti **richiesti** per eseguire $a$ (raggiungibilità, autenticazione, privilegi, condizioni speciali);
- **Post(a)**: fatti resi **veri** dopo l'esecuzione (accesso ai dati, modifica, disruption, più controllo).

$$
a \text{ è abilitata in } s \iff \text{Pre}(a) \subseteq L(s) \qquad\qquad L(s') = L(s) \cup \text{Post}(a)
$$

> 💡 **In parole semplici:** ogni exploit è una "chiave" che apre una porta solo se hai già in mano certe cose (precondizioni: "raggiungo l'host", "sono già utente"). Una volta aperta, ottieni nuove cose (postcondizioni: "sono root su quell'host") che ti permettono di aprire altre porte. L'attack graph è la mappa di **tutte** le porte apribili a catena.

---

## 3. ⭐ Generazione di un attack graph

**Input necessari:** topologia e connettività · host, servizi e versioni software · vulnerabilità note · identità di utenti e servizi · policy di controllo accessi e privilegi · **relazioni di fiducia**.

$$
\text{Fatti di sistema} + \text{Regole d'attacco} + \text{Capacità iniziali dell'attaccante} \;\to\; \text{Attack graph} \;\to\; \text{Risk assessment}
$$

**I 4 passi:**
| # | Passo | Cosa si fa |
|---|---|---|
| 1 | **Reachability Analysis** | Raccogliere le informazioni di raggiungibilità e le vulnerabilità della rete |
| 2 | **Attack Template Determination** (*modeling privileges*) | Decidere come **collegare** le vulnerabilità tra loro e come modellare il grafo |
| 3 | **Attack Graph Core Building** (*modeling algorithms*) | Calcolare i possibili **percorsi d'attacco**, affrontando la **scalabilità** |
| 4 | **Uso** dell'attack graph | **Cyber risk assessment**, **network hardening**, **intrusion detection**… |

### 3.1 Passo 1 — Reachability Analysis
Studia le condizioni di raggiungibilità nella rete: in sostanza, **se due host possono comunicare**.
- **Reachability scope:** l'insieme di host tra cui si calcolano le condizioni prima di costruire il grafo.
- **Reachability content:** quali **oggetti di sicurezza** (firewall, ACL, IDS, trust…) si considerano nel calcolo.

**La reachability matrix:**
- righe e colonne = host della rete;
- ogni cella = condizione di raggiungibilità tra i due host: **booleana** oppure con i **protocolli** usati;
- può rappresentare qualsiasi tipo di connessione: **fiducia, fisica, rete, trasporto, applicazione**.

**Informazioni di configurazione da raccogliere:** topologia, applicazioni sugli host, regole di filtering e controllo accessi, configurazioni IDS/IPS, relazioni di fiducia. → *Più informazioni = attack graph più accurato.*

| Dato | Strumenti |
|---|---|
| Topologia | Configurazioni, reachability analyzer (**Batfish**, Minesweeper, Tiros, AWS Reachability Analyzer) |
| Applicazioni sugli host | **Nessus, OpenVAS, nmap** |
| Regole di filtering | Batfish, Margrave, Fireman |
| Relazioni di fiducia | Configurazioni |

### 3.2 ⭐ Esempio guida "NetSec"
- **Due firewall** proteggono una **DMZ** con un **Web Server (H1)** e un **Login Server (H2)**.
- **Firewall-1** separa la DMZ dalla rete esterna (attaccante su **H0**): permette solo **http e ssh** verso H1 e H2.
- **Firewall-2** separa la DMZ dalla rete interna con il **Database Server (H3)**: permette l'accesso al DB **solo dal Web server**.
- Vulnerabilità:
  - H1: Apache vulnerabile **CVE-2023-37941** → un attaccante **remoto** ottiene **privilegi user** sul web server;
  - H2: ssh vulnerabile **CVE-2021-34718** → attaccante remoto ottiene **user**;
  - H3: MySQL **CVE-2023-48712** (remota) → **user**; kernel Linux **CVE-2019-3819** (locale) → **root**.

**Reachability matrix (link bidirezionali, tutti i dispositivi fidati):**
| | H0 | H1 | H2 | H3 |
|---|---|---|---|---|
| **H0** | | 1 (http, ssh) | | |
| **H1** | 1 (http, ssh) | | 1 | 1 |
| **H2** | | 1 | | |
| **H3** | | 1 | 1 | |

> ⚠️ **Lezione chiave:** dalla matrice sembra che **H0 non possa comunicare con H3** (e quindi attaccarlo)… almeno **con un attacco single-step**. *Se non analizzi la rete con un attack graph, concluderai che H3 è al sicuro dagli attaccanti esterni.* In realtà: H0 → (CVE-2023-37941) → user su H1 → (CVE-2023-48712, H1 raggiunge H3) → user su H3 → (CVE-2019-3819 locale) → **root su H3**.

### 3.3 ⭐ Passo 2 — Modeling privileges (attack template)
Un **attack template** specifica le **condizioni richieste** per eseguire certi attacchi (pre) e le **condizioni ottenute** dopo (post).

**Esempi di privilegi:** livelli di accesso (**guest, user, root**), diritti di accesso/modifica di file, di memoria; oppure privilegi specifici per applicazione (cookie del browser, file di sistema o del web server).

> ⚖️ **Trade-off:** più i privilegi sono **dettagliati**, più le catene di exploit sono **precise**, ma crescono **tempo e spazio** di calcolo.

**3 approcci per stimare i privilegi:**
| Approccio | Pro | Contro |
|---|---|---|
| **Manuale**, leggendo le descrizioni delle CVE | Preciso, basato sull'esperienza | Complesso e **lento** |
| **Metriche CVSS** | Facile | **Alta approssimazione** |
| **NLP** sulle descrizioni delle CVE | Il più **veloce**; i modelli **predicono** i privilegi anche per vulnerabilità nuove (accuracy ~**90%**) | Complesso da modellare, accuratezza potenzialmente più bassa |

*(Alternativa a CVSS: stimare i privilegi dagli **alert** storici.)*

**⭐ Algoritmo CVSS v2:**
```
preCondition(AV, AC, Au):
  reachability = REMOTE se AV=N | ADJACENT_NETWORK se AV=A | LOCAL_HOST_ACCESS se AV=L
  privilege    = NONE   se Au=N | USER se Au=S (single)  | ROOT se Au=M (multiple)
  return (reachability, AC, privilege)

postCondition(C, I, A):
  impact = max(C, I, A) con ordine N < P < C
  NONE se impact=N | USER se impact=P (partial) | ROOT se impact=C (complete)
```

**⭐ Algoritmo CVSS v3.1 / v4:**
```
preCondition(AV, PR):
  reachability = REMOTE (N) | ADJACENT_NETWORK (A) | LOCAL_HOST_ACCESS (L) | PHYSICAL_ACCESS (P)
  privilege    = NONE (PR:N) | USER (PR:L) | ROOT (PR:H)

postCondition(S, C, I, A):
  CIA_max = max(C, I, A) con ordine N < L < H
  N            → NONE
  L            → USER
  H e S=U      → USER      (impatto alto ma scope invariato)
  H e S=C      → ROOT      (impatto alto che attraversa un confine di sicurezza)
```

**Esempio svolto — CVE-2023-37941** (`CVSS:3.1/AV:N/AC:H/PR:H/UI:N/S:U/C:H/I:H/A:H`):
| Passo | Metrica | Valore | Output |
|---|---|---|---|
| Firewall-1 | HTTP permesso H0→H1 | H1 raggiungibile | — |
| Attack Vector | AV:N | Raggiungibile da remoto | reachability = **REMOTE** |
| Attack Complexity | AC:H | Condizioni difficili | complexity = HIGH |
| Privileges Required | PR:H | Servono privilegi alti | privilege = **ROOT** |
| User Interaction | UI:N | Nessuna interazione | — |
| **Pre** | preCondition(N, H) | | **(REMOTE, ROOT)** |
| Impatto | C:H, I:H, A:H → CIA_max = **H** | | |
| Scope | S:U | Non attraversa confini | |
| **Post** | CIA_max=H e S=U | | **USER** |

> 📝 *Esercizio suggerito dal docente:* prendere ~10 vulnerabilità da cve.org e modellarne i privilegi con gli algoritmi. *"È importante capirlo prima di andare avanti."*

### 3.4 ⭐ Passo 3 — Modelli di attack graph
| Famiglia | Modello | Focus |
|---|---|---|
| **Topologici** (stati dell'attaccante secondo la topologia) | **MultiGraph** | Catene di vulnerabilità |
| | **TVA** (*Topology Vulnerability Analysis*) | Topologia di rete |
| | **NetSPA** (*Network Security Planning Architecture*) | Prerequisiti della topologia |
| **Logici** (dipendenze tra stati tramite assiomi logici) | **MulVAL** (*Multihost, Multistage Vulnerability Analysis*) | Dipendenze tra passi d'attacco |

#### MultiGraph
- **Nodi** = coppie **⟨privilegio, host⟩** (es. ⟨user, H0⟩);
- **Archi** = vulnerabilità che permettono l'escalation (es. ⟨H0, H1, V1⟩: sfruttando V1 si passa da H0 a H1);
- sorgente dell'arco = precondizione sull'host sorgente; destinazione = postcondizione sull'host target;
- può avere **più archi** tra gli stessi due nodi (da qui "multi"-graph).
- *Esempio:* ogni host ha nodi root/user/guest; da user su H1, CVE-2023-48712 porta a user su H3; CVE-2019-3819 da user su H3 porta a root su H3.

#### TVA — Exploit Dependency Graph
Due tipi di nodi:
- **Security condition** (pre/post-condizioni): es. ⟨http(H0,H1)⟩ (servizio web di H1 raggiungibile da H0), ⟨user(H0)⟩;
- **Exploit**: es. ⟨V1(H0,H1)⟩.

Archi condizione → exploit = **precondizioni**; archi exploit → condizione = **postcondizioni**.

**Algoritmo TVA:**
1. **Forward phase:** dalle condizioni iniziali $S_{init}$, trova le condizioni le cui precondizioni corrispondono alle postcondizioni già ottenute (usando i link topologici); itera **senza rivisitare** nodi → grafo $G_{init}$.
2. **Backward phase:** dagli obiettivi $S_{goal}$ fa una **traversata all'indietro** di $G_{init}$ → attack graph con gli insiemi di exploit **necessari e sufficienti**.
3. **Percorsi:** traversata backward dagli obiettivi sostituendo ogni exploit con la **congiunzione delle sue precondizioni** → una **disgiunzione di congiunzioni** (forma DNF).

#### NetSPA — Multiple Prerequisite Graph
Tre tipi di nodi:
- **State**: livello d'accesso su un host (es. ⟨user@H0⟩);
- **Prerequisite**: **gruppi di raggiungibilità** (sottoreti), es. ⟨can reach H1, H2⟩;
- **Vulnerability**: un'istanza di vulnerabilità (es. ⟨V1⟩).

Archi: state → prerequisite (capacità abilitate), prerequisite → vulnerability (precondizioni), vulnerability → state (stati ottenuti).

**Algoritmo NetSPA:** (1) raggruppa gli host per topologia (es. stessa LAN) → **reachability group**; (2) dagli stati iniziali in una **coda**, aggiunge iterativamente i nodi raggiungibili; (3) grafo con tutti gli exploit + info sui gruppi. **Percorsi:** **BFS** dagli stati iniziali → un percorso è un **cammino nel grafo**.

#### MulVAL — Logical Attack Graph
**Prerequisito: Datalog** — linguaggio **dichiarativo e logico** fatto di **fatti** e **regole**, interrogabile (risposta vero/falso). Il motore **XSB** risolve automaticamente il ragionamento.
```prolog
parent(alice, bob).            % fatti
parent(bob, charlie).
ancestor(X, Y) :- parent(X, Y).                 % regole
ancestor(X, Y) :- parent(X, Z), ancestor(Z, Y).
?- ancestor(alice, charlie).   % query → true
```
Notazione **Conjunct ⇒ Fact**: es. `parent(X,Y) AND parent(Y,Z) => grandparent(X,Z)`.

MulVAL esprime in Datalog configurazione di rete, policy e vulnerabilità, più **regole d'interazione**. Due tipi di nodi:
- **Fact node**: stato di un asset o condizione di rete, es. ⟨execCode(H3, root)⟩;
- **Derivation node**: la regola d'interazione che l'attaccante deve applicare, es. ⟨local exploit of OS kernel⟩.

Archi = relazione logica **"depends on"**.

**Regole e fatti:** host ACL (condizioni d'accesso) · policy (come i principal accedono ai dati) · binding (account ↔ host) · **multi-hop connection rule** · **exploit rule** (come si sfrutta una vulnerabilità) · access rule (come si accede ai file).

**Algoritmo MulVAL:** (1) traduce gli obiettivi in **trace step** della forma *Conjunct ⇒ Fact*; (2) per ogni passo individua i derivation node; (3) iterando, costruisce il grafo **concatenando le clausole**; (4) risultato: tutte le clausole da soddisfare per l'obiettivo. **Percorsi:** calcolati con **XSB** (Prolog) → un percorso è una **formula logica**.

| Modello | Nodi | Un percorso è… | Calcolo |
|---|---|---|---|
| **MultiGraph** | ⟨privilegio, host⟩ | Sequenza di archi-vulnerabilità | Visita del grafo |
| **TVA** | Condition + Exploit | **Disgiunzione di congiunzioni** | Forward + backward |
| **NetSPA** | State + Prerequisite + Vulnerability | **Cammino** nel grafo | **BFS** |
| **MulVAL** | Fact + Derivation | **Formula logica** | Datalog / **XSB** |

### 3.5 ⭐ Il problema della scalabilità
**Caso peggiore:** rete completamente connessa con $n$ host e $m$ vulnerabilità per host.
$$
R_P(n,k) = \frac{n!}{(n-k)!} \qquad\qquad A_P(n,m,k) = R_P(n,k) \cdot m^k = \frac{n!\, m^k}{(n-k)!}
$$
dove $R_P$ = numero di percorsi **senza ripetizioni** di lunghezza $k$, $A_P$ = numero di **attack path**.

**Esempio:** rete minuscola, $n=10$, $m=5$, $k=5$:
$$
A_P = \frac{10!}{5!} \cdot 5^5 = 30\,240 \cdot 3\,125 = \mathbf{94\,500\,000} \text{ percorsi} \quad \Rightarrow \text{ SCALABILITY PROBLEM}
$$

**Studio sperimentale (Palma & Bonomi, 2025):** generatore di reti vulnerabili sintetiche → **24.000 reti** (1–1000 host, 1–500 vulnerabilità; topologie star, ring, tree, mesh, LAN, random, power-law; diversità e distribuzioni diverse delle vulnerabilità) testate con TVA, NetSPA, MulVAL misurando spazio (nodi, archi, densità…) e tempo (generazione, calcolo dei percorsi). **Risultati:**
- numero di host e di vulnerabilità influenzano la scalabilità in modo **comparabile**;
- la **topologia** può cambiare i risultati fino a **4 volte**;
- la **diversità** delle vulnerabilità fino a **6 volte**, e può rendere il calcolo **impraticabile**;
- l'effetto della **distribuzione** delle vulnerabilità è comparabile a quello della diversità.

**Soluzioni alla scalabilità:**
| Categoria | Tecnica | Idea |
|---|---|---|
| Distributed computing | **Distributed** / **Parallel** | Dividere la generazione tra agenti e unire i sotto-grafi; CUDA o algoritmi paralleli |
| Heuristic | **Path pruning** | **Limitare la lunghezza** dei percorsi |
| | **Asset priority** | Calcolare i percorsi solo verso host **prioritari** |
| | **Vulnerability priority** | Solo per vulnerabilità **ad alto rischio** |
| Real-time | **Alert-based** | Aggregare gli alert IDS e ricostruire i percorsi da essi |
| AI-based | **GNN** | Imparare come si distribuiscono le vulnerabilità e predire le successive |
| | **NLP** | Estrarre dalle CVE le informazioni per collegare vulnerabilità e host |
| Storage-based | **Graph database** (es. Neo4j) | Usare il linguaggio di query per estrarre i percorsi |

> ⚠️ **Nota:** con queste tecniche si lavora su attack graph **INCOMPLETI** (trade-off accuratezza/scalabilità).

---

## 4. ⭐⭐ Risk assessment sugli attack path (FORMULE D'ESAME)

Si calcola il rischio di **ogni singolo percorso** (*elementary risk*), modellando il percorso come una **catena di Markov**.

### 4.1 Sojourn time e MTAO
- $\lambda_k$ = **tasso** associato all'exploit del passo $k$ (legato al **sojourn time**, il tempo che l'attaccante passa nello stato $H_k$ per riuscire nell'exploit; $1/\lambda_k$ è il tempo medio del passo).
- Si ricava dalle metriche di **exploitability** CVSS (con i loro valori numerici):

$$
\text{CVSS v2: } \lambda_k = AV \cdot AC \cdot Au \qquad\qquad \text{CVSS v3: } \lambda_k = AV \cdot AC \cdot PR \cdot UI
$$

- **MTAO** (*Mean Time to Attack Objective*): tempo medio per completare **l'intero** attacco multi-step del percorso:

$$
\boxed{MTAO = \sum_{k} \frac{1}{\lambda_k}}
$$

> 💡 Più un exploit è facile, più $\lambda$ è alto e più è breve il tempo $1/\lambda$. Un percorso con passi facili ha **MTAO basso** → è più probabile.

### 4.2 Likelihood, Impact, Risk
1. **Likelihood** = **magnitudo** dell'MTAO (quanto è probabile l'attacco in base a tempo e sforzo):
$$
\boxed{Likelihood = -20 \cdot \log_{10}\!\left(\frac{MTAO - MTAO_{min}}{MTAO}\right)}
$$
con $MTAO_{min}$ = MTAO minimo (il singolo passo più facile), **di default 1**.

2. **Impact** = proprietà CIA del **target** (cioè dell'**ultima** vulnerabilità del percorso, passo $n$):
$$
\boxed{Impact = C_n + I_n + A_n}
$$

3. **Risk**:
$$
\boxed{Risk = Likelihood \times Impact}
$$

**Esempio (NetSec, H1 → H2 → H3):** $\lambda_1 = 0.09$ (CVE-2023-37941), $\lambda_2 = 0.34$ (CVE-2023-48712)
$$
MTAO = \frac{1}{0.09} + \frac{1}{0.34} = 11.11 + 2.94 = 14.04
$$
$$
Likelihood = -20 \cdot \log_{10}\!\left(\frac{14.04 - 1}{14.04}\right) = -20 \cdot \log_{10}(0.93) = 0.64
$$
$$
Impact = 1.5 + 1.5 + 1.5 = 4.5 \qquad\Rightarrow\qquad Risk = 0.64 \times 4.5 = \mathbf{2.88}
$$
*(1.5 è il valore che la slide usa per C/I/A "High" in CVSS v3.)*

### 4.3 Rischio di un target
1. Dato un sorgente $s$ e un target $t$, calcolare **tutti** i percorsi;
2. calcolare il rischio di ciascuno;
3. il rischio che $t$ sia attaccato da $s$ è il **massimo** tra i percorsi:
$$
\boxed{risk(s,t) = \max_i\, Risk(AP_i)}
$$
4. usare i rischi per **classificare** i percorsi e decidere le mitigazioni (es. **patchare prima il percorso a rischio più alto**).

**Intervalli di riferimento (CVSS):** Likelihood ∈ [0.05, 2.5]; Impact ∈ [0, 1.98] (**CVSS v2**) o [0.125, 4.5] (**CVSS v3**).

### 4.4 Problemi aperti
1. **Scalabilità** degli approcci distribuiti (considerano solo la topologia; il clustering delle vulnerabilità potrebbe aiutare);
2. **trade-off accuratezza/scalabilità**: euristiche, alert e AI introducono **incertezza** dal peso non chiaro sul rischio;
3. **calcolo del rischio**: basato su assunzioni il cui impatto sul valore finale **non è mai stato studiato** → approssimazione;
4. **mancanza di dati** reali (sensibili) → servono generatori di dataset sintetici realistici.

---

## 5. ⭐⭐ Esercizio d'esame svolto (10 ottobre 2023 / 2024)

**Testo:** *Valuta il rischio che un attaccante (nella variante 2024: **esterno**, usando **TVA**) comprometta la **disponibilità di M3**, assumendo che:*
- *M3 è raggiungibile **solo** dalle macchine della **LAN2** e da **M4**;*
- *Alice ha accesso user a **M8** e condivide le credenziali con tutti i colleghi;*
- *Bob ha accesso user a **M1** e lascia le credenziali scritte sui post-it;*
- *Charlie ha accesso a **M4**, è molto attento alle credenziali, ma a volte lascia la macchina **loggata** mentre è in pausa caffè.*

**Rete:** Internet → firewall → router → **LAN2** (M3 con **CVE-2013-3678**, M7) e **LAN3** (M8, M1, M4, con **CVE-2014-0160** e **CVE-2015-0078**).

| CVE | Descrizione | AV | AC | Au | C | I | A |
|---|---|---|---|---|---|---|---|
| **CVE-2014-0160** (*Heartbleed*, OpenSSL) | Remoto: legge dati sensibili dalla memoria del processo | N (**1**) | L (**0.71**) | None (**0.704**) | None (0) *[Partial 0.275 nella variante 2024]* | 0 | 0 |
| **CVE-2015-0078** (win32k.sys, Windows) | **Locale**: utenti locali ottengono privilegi di **amministratore** | L (**0.395**) | L (**0.71**) | None (**0.704**) | C (0.660) | C (0.660) | C (0.660) |
| **CVE-2013-3678** (SAP GRC) | Remoto, utenti **autenticati** ottengono privilegi/eseguono codice | N (**1**) | L (**0.71**) | Single (**0.56**) | C (0.660) | C (0.660) | C (0.660) |

### Soluzione

**1) Ragionamento sul percorso.** L'attaccante esterno (H0) non raggiunge M3 direttamente (M3 è raggiungibile solo da LAN2 e da M4) → deve passare da **M4**:
1. **H0 → M4** con **Heartbleed** (OpenSSL raggiungibile da Internet): legge la memoria → ottiene informazioni (es. credenziali o sessione) → **guest su M4**;
2. **su M4**, escalation locale con **CVE-2015-0078** → **root su M4**;
3. **M4 → M3** (M4 raggiunge M3 via il servizio GRC) con **CVE-2013-3678**, che richiede autenticazione singola (soddisfatta da root su M4) → **root su M3** → controllo completo (A: Complete) → **disponibilità compromessa**.

*(Le abitudini di Alice e Bob riguardano M8 e M1, che **non** raggiungono M3; quelle di Charlie su M4 aprono un percorso **insider/fisico** alternativo, ma per un attaccante esterno il percorso rilevante passa da Heartbleed.)*

**2) TVA model:**
```
Guest(H0) ──┐   openssl(H0,M4)
            ▼        │
   [CVE-2014-0160(H0,M4)] ◀┘
            ▼
        Guest(M4)
            ▼
   [CVE-2015-0078(M4)]
            ▼
        Root(M4) ──┐   grc(M4,M3)
                   ▼       │
   [CVE-2013-3678(M4,M3)] ◀┘
            ▼
        Root(M3)   ← goal (availability di M3)
```
Rettangoli = **security condition**; ovali = **exploit**.

**3) Calcoli (CVSS v2: $\lambda = AV \cdot AC \cdot Au$):**
| Passo | Exploit | λ | 1/λ |
|---|---|---|---|
| 1 | CVE-2014-0160 | $1 \times 0.71 \times 0.704 = \mathbf{0.499}$ | 2.00 |
| 2 | CVE-2015-0078 | $0.395 \times 0.71 \times 0.704 = \mathbf{0.197}$ | 5.07 |
| 3 | CVE-2013-3678 | $1 \times 0.71 \times 0.56 = \mathbf{0.397}$ | 2.52 |

$$
MTAO = 2.00 + 5.07 + 2.52 = \mathbf{9.58}
$$
$$
Likelihood = -20 \cdot \log_{10}\!\left(\frac{9.58 - 1}{9.58}\right) \approx 0.96 \qquad \text{(la slide riporta } \mathbf{1.01}\text{, presumibilmente per arrotondamenti)}
$$
$$
Impact = C_3 + I_3 + A_3 = 0.660 \times 3 = \mathbf{1.98} \quad (\text{massimo per CVSS v2})
$$
$$
Risk = Likelihood \times Impact \approx 1.01 \times 1.98 \approx \mathbf{2.0}
$$

> 📝 **Come presentarla all'esame:** (1) reachability e assunzioni → (2) privilegi pre/post di ogni CVE → (3) grafo (TVA, o NetSPA/MulVAL "lasciati come esercizio") → (4) per ogni percorso λ, MTAO, likelihood, impact, risk → (5) rischio del target = **max** sui percorsi → (6) mitigazioni sul percorso (es. patchare OpenSSL su M4 rompe l'unico percorso esterno; segmentare M4 da M3).

---

## 📝 Homework 3: Automated Threat Modeling (struttura)

Consulente per un'azienda di medie dimensioni: si riceve **network.json** (6 zone: **dmz** H01–H06, **corp-lan** H07–H12 con H11 workstation admin con credenziali di domain admin in cache, **server-lan** H13–H19, **db-zone** H20–H22 *completamente patchata = distrattore*, **dev-lan** H23–H25, **mgmt** H26–H27). **22 CVE reali** (Log4Shell, EternalBlue, Zerologon, Dirty Pipe, PwnKit, Apache 2.4.49), **2 misconfigurazioni** non-CVE (password di default della stampante, login ssh con password sul jump host), **9 relazioni di fiducia**, **18 mitigazioni** per €246.700 (incluso un EDR che **dimezza la velocità** dell'attaccante e un IDS **solo detect** che non cambia la fattibilità dei percorsi).

Le 4 domande del threat modelling guidano 5 task:
1. **System model** — parser "LOADER", grafo di host/zone/servizi/flussi, **DFD** level 0 (a mano) e level 1 (automatico) con **trust boundary**, **reachability matrix**, obiettivi di sicurezza giustificati;
2. **Threat elicitation** — script "STRIDE" per elemento DFD (id, elemento, categoria, proprietà violata, descrizione, trust boundary attraversato); discutere le **5 minacce più gravi**, evitando minacce impossibili nella rete;
3. **Mapping** — "MAPPER": **CVE → CWE → CAPEC → ATT&CK technique → tactic** (con versioni fissate), tag STRIDE, % di CVE mappate, gestione **esplicita** delle non mappate, heatmap delle tattiche ATT&CK;
4. **Attack graph e rischio** — "AG": pre/post-condizioni, un modello (MultiGraph/TVA/NetSPA/MulVAL), enumerazione dei percorsi per obiettivo (eventuale soluzione di scalabilità, conteggio e tempi), **MTAO, likelihood, impact, risk** per percorso, rischio del target = **max**, top-3 percorsi evidenziati;
5. **Selezione delle mitigazioni** — "MITIGATE" con budget del **30% e 60%**: confronto tra **greedy** (massima riduzione di rischio per costo) e metodo **esatto/quasi ottimo** (es. ILP); tabella prima/dopo; **arco/vulnerabilità critica** (quella la cui rimozione rompe più percorsi); spiegare **perché patchare la vulnerabilità con CVSS più alto non è necessariamente la scelta migliore**; rischio residuo e trattamento (accept/transfer/avoid/reduce).

> 💡 **Perché la CVE con CVSS più alto non è sempre da patchare per prima?** Perché il rischio reale dipende dalla **posizione nel percorso**: una CVE critica su un host **non raggiungibile** o non collegato ad asset di valore conta poco, mentre una CVE media che è un **punto di passaggio obbligato** (*choke point*) verso un asset critico, se rimossa, rompe molti percorsi.

---

## 📐 Formule / Schemi chiave

$$
AG = (S, \tau, S_0, S_G, L) \qquad a \text{ abilitata} \iff Pre(a) \subseteq L(s) \qquad L(s') = L(s) \cup Post(a)
$$
$$
A_P(n,m,k) = \frac{n!\, m^k}{(n-k)!}
$$
$$
\lambda_k^{v2} = AV \cdot AC \cdot Au \qquad \lambda_k^{v3} = AV \cdot AC \cdot PR \cdot UI \qquad MTAO = \sum_k \frac{1}{\lambda_k}
$$
$$
L = -20 \log_{10}\!\frac{MTAO - MTAO_{min}}{MTAO} \qquad I = C_n + I_n + A_n \qquad R = L \cdot I \qquad risk(s,t) = \max_i R(AP_i)
$$

| Concetto | Da ricordare |
|---|---|
| Multi-step | Initial access → recon → privesc → lateral movement → impatto; risk **path-centric** |
| Attack graph | Nodi = privilegi, archi = exploit |
| 4 passi | Reachability → modeling privileges → algoritmi → uso (risk, hardening, IDS) |
| Reachability matrix | Host × host; booleana o con protocolli |
| Privilegi da CVSS | Pre: AV → reachability, PR/Au → privilegio richiesto. Post: max(C,I,A) (+ Scope in v3) |
| Modelli | MultiGraph ⟨priv,host⟩ · TVA condition/exploit (DNF) · NetSPA state/prerequisite/vuln (BFS) · MulVAL fact/derivation (Datalog/XSB) |
| Scalabilità | 94,5 milioni di percorsi con 10 host; topologia ×4, diversità ×6; le soluzioni danno grafi **incompleti** |
| Lezione chiave | Un host "irraggiungibile" in single-step può esserlo in **multi-step** |

---

## ❓ Domande di autoverifica

1. Che differenza c'è tra un attacco **single-step** e uno **multi-step**? Perché un risk assessment *vulnerability-centric* non basta, e cosa si intende per *path- e reachability-centric*? Usa l'esempio NetSec per mostrare perché H3 non è sicuro.
2. Dai la definizione formale di attack graph $(S, \tau, S_0, S_G, L)$ e spiega precondizioni e postcondizioni. Quando un'azione è abilitata e come cambia lo stato?
3. Descrivi i 4 passi di generazione di un attack graph. Applica l'algoritmo CVSS v3 di *modeling privileges* a `AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:H`: quali sono pre e postcondizione?
4. Confronta **MultiGraph, TVA, NetSPA e MulVAL** (tipi di nodi, come si rappresenta un percorso, come si calcola). Perché il numero di percorsi esplode e quali soluzioni esistono? Qual è il loro limite?
5. Scrivi le formule di $\lambda$, **MTAO**, **Likelihood**, **Impact** e **Risk** di un attack path e calcola il rischio di un percorso con due exploit CVSS v2: (AV=1, AC=0.71, Au=0.704) e (AV=0.395, AC=0.71, Au=0.704), con target a impatto Complete su C, I, A. Come si ottiene il rischio di un target con più percorsi?
