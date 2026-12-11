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
