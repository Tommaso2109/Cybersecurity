# Capitolo 04 — Le sfide del Cyber-Risk Management: misure, scale, incertezza, cigni neri e grigi

> **Fonti:** `01_SG-Lecture 8-2026-2027.pdf` + `02_SG-Lecture 8-2026-2027.pptx` (30 slide; **21 slide con note del docente**, in parte in italiano: qui sono integrate e segnalate con 🗣️)
> **Docente:** Silvia Bonomi
> Prerequisiti: capitoli 02 e 03.

---

## 🎯 Panoramica dell'argomento

Nei capitoli precedenti abbiamo applicato il processo di risk assessment *come se* fosse semplice misurare il rischio. Questa lezione fa un passo indietro e mette in discussione le scelte fatte: **quale misura** del rischio usare (2, 3 o molti fattori)? **Quali scale** sono adatte, e quando conviene un approccio qualitativo o quantitativo? Come si gestisce l'**incertezza** delle stime? E come trattare i rischi a **bassissima probabilità ma conseguenze enormi** (*black swan* e *gray swan*)? È un capitolo concettuale, ricco di definizioni e confronti: ottimo materiale per domande aperte all'esame.

Le **4 sfide** della lezione:
1. Quale misura del livello di rischio usare?
2. Quali scale sono più adatte, e in quali condizioni?
3. Come gestire l'incertezza?
4. Rischi ad alta consequence e bassa likelihood.

---

## 1. Sfida 1 — Quale misura del livello di rischio?

### 1.1 Misura a due fattori (classica)
Finora il livello di rischio è stato misurato con due fattori:
- **consequence**: perdita di valore dell'asset quando l'incidente si verifica;
- **likelihood**: quanto spesso succede.

$$
\text{Risk} = f(\text{Likelihood}, \text{Consequence})
$$

### 1.2 Misura a tre fattori (NIACAP)
> **Definizione (NIACAP):** il rischio è *"a combination of the likelihood that a threat will occur, the likelihood that a threat occurrence will result in an adverse impact, and the severity of the resulting impact"*.

La likelihood si **scompone** in due parti:

| Componente | Cosa misura | Fattore corrispondente |
|---|---|---|
| Likelihood che la **minaccia si verifichi** | Quanto il target è **soggetto** a una certa minaccia | **Threat** |
| Likelihood che la minaccia **produca un impatto negativo** | Quanto il target è **vulnerabile** a quella minaccia | **Vulnerability** |
| Severità dell'impatto | Il danno all'asset | **Consequence** |

$$
\text{Risk} = f(\text{Threat}, \text{Vulnerability}, \text{Consequence})
$$

Nel modello concettuale (slide 5): **Threat**, **Vulnerability** e **Consequence** sono tutti "*Factor*" che **determinano il Risk level**, e sono tutti legati all'**Asset**.

🗣️ **Nota del docente:** pensa a un attacco di una threat source malicious su un target. Può darsi che la probabilità di successo dipenda quasi interamente dalla **motivazione e dalle capacità dell'attaccante**, oltre che dalle **vulnerabilità** del target. Se questi fattori sono **facili da misurare** con un'incertezza accettabile, si possono usare **direttamente** per calcolare il rischio, invece di passare indirettamente dalla likelihood.

### 1.3 Misura a molti fattori (es. OWASP)
Minacce e vulnerabilità vengono analizzate secondo **più fattori**, considerati indipendentemente:
- **Threat agent factors** (es. skill, motive, opportunity, size);
- **Vulnerability factors** (es. ease of discovery, ease of exploit, awareness, intrusion detection);
- la consequence si divide in **technical impact factors** e **business impact factors**.

*(È esattamente quello che abbiamo fatto nel caso AMI, capitolo 03.)*

### 1.4 ⭐ Modello a 3 fattori vs multi-fattore

| **3-factor model** | **Multi-factor model** |
|---|---|
| Semplice, **concettuale** (Threat–Vulnerability–Impact) | Scompone probabilità e impatto in **sotto-fattori misurabili** |
| Buono per **awareness** e decisioni **ad alto livello** | Punteggio più **oggettivo e ripetibile** |
| Differenziazione **limitata**: molti rischi sembrano "uguali" | Permette una **prioritizzazione** più intelligente (concentrarsi dove conta) |

> **Slogan della slide:** *multi-factor = passare dal **capire** il rischio al **gestirlo** efficacemente.*

### 1.5 Quale misura usare per il cyber-risk?
Dipende dal **contesto** e dalla situazione dell'assessment. Considerazioni:
- la **disponibilità di dati** è un parametro chiave: se hai **buoni dati** su frequenza e consequence → probabilmente **due fattori**;
- in cybersecurity cresce la popolarità delle misure **multi-fattore**, perché misurare la likelihood con un'incertezza ragionevole è spesso **difficile**;
- ⭐ *"Il problema non è la mancanza di dati, ma la mancanza del **tipo giusto** di dati rispetto ai fattori predefiniti."* I cyber-system generano automaticamente **log** su moltissimi indicatori → puoi provare a definire una **tua funzione di rischio** con fattori che corrispondono agli indicatori loggati. ⚠️ Serve **esperienza e grande attenzione**;
- se ti affidi a **opinioni di esperti/stakeholder**, i fattori devono essere **ben definiti e facili da distinguere**, e per ogni fattore va scelta la **scala giusta**.

> 💡 **In parole semplici:** 2 fattori = "quanto spesso × quanto male". 3 fattori = "quanto spesso ci provano × quanto spesso riescono × quanto male". Multi-fattore = un questionario dettagliato che dà un voto a ogni aspetto. Più fattori significano più precisione, ma anche più dati necessari e più occasioni di sbagliare.

---

## 2. Sfida 2 — Quali scale usare, e quando?

L'adeguatezza di una scala dipende da 4 cose:
1. il **fattore** in questione;
2. il **tipo** di risk assessment;
3. il **target** dell'assessment;
4. le **fonti di dati** disponibili.

### 2.1 ⭐ Classificazione delle scale (domanda tipica)
Le scale sono in una gerarchia **IS-A**: ogni livello **eredita** le proprietà del precedente e ne aggiunge una.

| Scala | Cosa permette di determinare | Definizione | Esempio dalle slide |
|---|---|---|---|
| **Nominal** | **Uguaglianza** | Rappresenta **categorie disgiunte** | *"non-human threat source", "accidental human threat source", "intentional human threat source"* |
| **Ordinal** | + **Maggiore/minore** | Nominale + **ordinamento** | *"minor", "moderate", "major"* |
| **Difference** (interval) | + **Uguaglianza di intervalli/differenze** | Ordinale in cui differenze uguali tra valori ⇒ fenomeni **ugualmente distanti** | Scala **Celsius**: 10°C di differenza valgono lo stesso tra (−10, 0) e (100, 110) |
| **Ratio** | + **Uguaglianza di rapporti** | Differenza in cui rapporti uguali ⇒ fenomeni **ugualmente distanti** (c'è uno **zero assoluto**) | *"Numero di furti d'identità in Europa all'anno"*, *"perdite in € da cyber-incidenti all'anno"* |

```
Nominal  ⊂  Ordinal  ⊂  Difference  ⊂  Ratio
└──── Qualitative ────┘ └──── Quantitative ────┘
```

> 💡 **In parole semplici:** con Celsius puoi dire "oggi ci sono 10 gradi in più di ieri", ma non "20°C è il doppio di 10°C" (lo zero Celsius è arbitrario). Con gli euro invece "€200 di perdita è il doppio di €100" ha senso: è una scala **ratio**.

🗣️ **Nota del docente (qualitativo vs quantitativo):** un assessment **qualitativo** usa scale **nominali e ordinali**, con valori espressi in **linguaggio naturale**. In pratica quasi tutte le scale saranno **ordinali**, perché la valutazione del rischio richiede un **ordinamento** (deve finire con una prioritizzazione). Nell'assessment **quantitativo** i valori sono **numeri** e le scale sono per lo più **ratio**.

🗣️ **Nota del docente:** *"in pratica la differenza tra le scuole qualitativa e quantitativa non è così fondamentale come i rispettivi sostenitori amano sostenere."*

### 2.2 ⭐ Qualitativo vs Quantitativo

| | **Quantitativo** | **Qualitativo** |
|---|---|---|
| Quando funziona meglio | Informazione da quantificare **omogenea**; assessment **tecnico**; serve **granularità fine** | Informazione **non omogenea**: es. **reputazione, impatto politico, percezione pubblica** |
| Difficoltà di quantificazione | Facile | Difficile |
| Limite | Lavorare con quantità esatte va bene in teoria ma **non è sempre pratico**; può produrre **infiniti livelli** di rischio quando ne basterebbero 3 o 5 | Da solo **non è soddisfacente**: alla fine il risultato va **convertito in una scala quantitativa** (tipicamente **costi in denaro**) |

> **Messaggio chiave (slide 16):** *ogni rischio alla fine deve essere tradotto in numeri (costo, tempo, impatto evitato). La chiave è bilanciare la **precisione** quantitativa con la **praticità** qualitativa.*

### 2.3 Scale per la likelihood
**La likelihood è difficile da stimare:**
- spesso c'è forte **incertezza** sulla vera probabilità;
- le organizzazioni possono non avere **dati storici** o esperienza per lo scenario specifico;
- le scale quantitative possono essere **scelte male** o inadatte al contesto.

**Suggerimenti:**
- **evitare probabilità precise** quando si parla con i decision maker;
- **intervalli di frequenza** o scale qualitative (Rare / Unlikely / Possible / Likely / Almost Certain) funzionano meglio;
- categorie ampie **riducono l'illusione di precisione** e rendono le decisioni più affidabili.

🗣️ **Note del docente:**
- *"Le probabilità sono ostiche agli umani."* Una probabilità è **sempre** definita implicitamente rispetto a un **intervallo di tempo o contesto**, e questo intervallo implicito viene facilmente **dimenticato o frainteso** → stime sbagliate e confusione.
- *Come definisco gli intervalli?* È **sconsigliato** usare **distribuzioni di probabilità**, perché inducono facilmente in errore.
- *"Parlare sempre fornendo un **riferimento**"*: es. "5 volte **dall'apertura della compagnia**", non "5 volte" e basta.

### 2.4 Scale per la consequence
La valutazione del rischio spesso finisce in (o alimenta) una **cost-benefit analysis**, ma a seconda dell'asset convertire in euro può non funzionare:

| Esempio | Asset | Facilità di misurare in € |
|---|---|---|
| 1 | Un **sacchetto di diamanti** | ✅ Facile: consequence = valore dei diamanti rubati |
| 2 | **Integrità di un database clienti** | ⚠️ Facile contare i **record** danneggiati, difficile dire **quanto valgono in €** |
| 3 | **Reputazione** dell'azienda | ❌ Difficile perfino caratterizzare l'impatto, ancor più tradurlo in € |

**Raccomandazioni:**
- definire scale di consequence **specializzate per ogni asset** rilevante (come nel caso AMI!);
- definire la scala in modo che si adatti all'**uso previsto**: una scala adatta a comunicare con i **decision maker** può essere inadatta per discutere con i **tecnici**.

🗣️ **Nota del docente:** un risk assessor esperto può misurare le consequence **in modi diversi per lo stesso asset**, a seconda di **chi ha davanti**.

### 2.5 Scale per il cyber-risk
- **Semplificazione:** i cyber-risk riguardano sistemi in gran parte **computerizzati** → adatti a **misurazione automatica e logging**.
- **Complicazione:** l'**apertura del cyberspazio** e la necessità di misurare **intenzioni e capacità umane**.

---

## 3. Sfida 3 — Come gestire l'incertezza?

> **Definizione (ISO 31000):** l'incertezza è *"the state, even partial, of deficiency of information related to, understanding or knowledge of an event, its consequence, or likelihood"*.

### 3.1 ⭐ Incertezza epistemica vs aleatoria

| **Epistemica** | **Aleatoria** |
|---|---|
| Dovuta alla **mancanza di conoscenza** | Dovuta alla **casualità intrinseca** |
| Se la conoscenza fosse perfetta, **scomparirebbe** | **Resta anche con conoscenza completa** |
| **Si riduce** con dati ed evidenze migliori | **Non si riduce** raccogliendo più dati |
| In pratica la conoscenza non è mai perfetta → ne resta sempre un po' | Es. l'esito del lancio di un dado |

> 💡 **In parole semplici:** non sapere *quanti* attacchi DDoS ha subito l'azienda l'anno scorso perché nessuno ha tenuto i log è incertezza **epistemica** (basta raccogliere i dati). Non sapere *se* domani arriverà un DDoS, anche conoscendo perfettamente la frequenza media, è incertezza **aleatoria**.

### 3.2 Come rappresentare l'incertezza
- **Con scale quantitative:** si usano **intervalli**; la **larghezza** dell'intervallo indica il livello di incertezza. Nella matrice di rischio, un rischio incerto si rappresenta come un'**area** (più celle) invece che come un punto.
- **Quanta incertezza è tollerabile?** Dipende da quanto incide sulla **decisione** (vedi il *consolidamento* nel capitolo 03: se tutte le celle dell'area hanno lo stesso colore, l'incertezza non conta).
- **Con scale qualitative:** l'incertezza va espressa come **attributo separato**, es. un'espressione in linguaggio naturale per ogni misura su una scala ordinale (es. incertezza "None / Some / Considerable").
- Rappresentazione **visiva** (matrice) ed **esplicita** (qualità della stima) **non sono alternative ma complementari**.

🗣️ **Nota del docente (esempio):** guardando solo le stime potremmo concludere che il *furto d'identità* è molto grave; ma con un'incertezza "**Considerable**" questa conclusione non è più scontata. Invece per il *guasto del server* non c'è incertezza → sappiamo che ha consequence **High**.

### 3.3 Come ridurre l'incertezza
Metodi diversi per sfruttare meglio i dati già acquisiti:
- **Fuzzy logic**;
- **Iterare la raccolta dati**;
- **Analisi comparativa**: testare il modello di rischio contro **dati storici** o con **sondaggi** su gruppi più ampi di stakeholder.

🗣️ **Nota del docente (umiltà del risk assessor):** per quanto accurato sia l'assessment, bisogna essere **umili** e comunicare alla party che il quadro di rischio consegnato è il migliore possibile date risorse e informazioni, ma **può essere incompleto**: deve comunque **prepararsi all'imprevisto** e **pianificare per l'ignoto**.

---

## 4. Sfida 4 — Rischi ad alta consequence e bassa likelihood

### 4.1 ⭐ Black swan vs Gray swan

| | **Black swan** 🦢⬛ | **Gray swan** 🦢 |
|---|---|---|
| Definizione | Incidente **estremamente raro e inatteso**, con conseguenze **molto significative** | Incidente con conseguenze di **vasta portata** che però **può essere anticipato** in una certa misura |
| Si scopre con il risk assessment? | **No**, difficilmente | **Sì in principio**, ma è facile **non vederlo** |
| Come gestirlo | Buoni **piani di contingenza** (contingency planning) | Farlo **emergere**, comunicarlo bene, e trattarlo se il costo lo consente |

- Il risk assessment **non rende obsoleto** il **contingency planning** (preparare e pianificare per grandi incidenti e disastri).
- 🗣️ **Nota del docente:** *"Non sono probabili ma possono verificarsi, e quindi è fondamentale individuarli."*

### 4.2 Perché i gray swan sfuggono
Per definizione, i gray swan rilevanti **sono noti da qualche parte nell'organizzazione** (se non documentati, almeno nella **conoscenza implicita** degli stakeholder o deducibili dai dati). Eppure possono sfuggire perché:
- **non compaiono nella documentazione** che il risk assessor usa come input;
- non si sta parlando con il **gruppo giusto di stakeholder**;
- non si riesce a **estrarre** l'informazione necessaria.

### 4.3 Comunicare i gray swan
- serve un **processo efficace** per far arrivare il messaggio giusto ai manager;
- **sconsigliato usare probabilità**;
- con scale quantitative usare **sempre un riferimento**;
- se c'è **incertezza considerevole**, va **comunicata** ai decision maker.

> **Messaggio chiave:** *la vera sfida dei gray swan non è stimarli, ma **assicurarsi che vengano ascoltati**.*

### 4.4 Trattare i gray swan
Siamo nella fase di **treatment**, per aiutare i decision maker a decidere:

| **Costo del trattamento basso** | **Costo del trattamento alto** |
|---|---|
| ✅ **Trattare** il gray swan: ridurre **likelihood** e/o **consequence** | 😔 Decisione difficile: trade-off tra costo e severità residua |

**Esempio conclusivo — data breach in ambito sanitario:** prevenzione **forte (e costosa)** *oppure* pianificazione di **rilevamento e risposta rapidi** (meno costosa)?

> **Conclusione:** per i gray swan la decisione è un **trade-off tra il costo del trattamento e la severità residua del rischio**.

---

## 📐 Formule / Schemi chiave

$$
\underbrace{R = f(L, C)}_{\text{2 fattori}}
\qquad
\underbrace{R = f(T, V, C)}_{\text{3 fattori (NIACAP)}}
\qquad
\underbrace{R = f(\text{threat agent}, \text{vuln}, \text{tech impact}, \text{business impact})}_{\text{multi-fattore (OWASP)}}
$$

| Tema | Da ricordare in una riga |
|---|---|
| 2 fattori | Likelihood × Consequence; ok se hai buoni dati su frequenze e danni |
| 3 fattori (NIACAP) | Likelihood minaccia + likelihood che produca impatto (vulnerabilità) + severità |
| Multi-fattore | Più oggettivo, ripetibile, migliore prioritizzazione; serve esperienza |
| Dati | Il problema è il **tipo giusto** di dati, non la quantità |
| Scale | Nominal ⊂ Ordinal ⊂ Difference ⊂ Ratio (qualitative / quantitative) |
| Qual. vs quant. | Quant. per dati omogenei/tecnici; qual. per reputazione ecc.; alla fine tutto va in € |
| Likelihood | Niente probabilità precise ai manager; intervalli di frequenza; sempre un riferimento temporale |
| Consequence | Una scala per asset; adatta al pubblico (manager vs tecnici) |
| Incertezza | Epistemica (riducibile) vs aleatoria (irriducibile); intervalli o attributo separato |
| Ridurre incertezza | Fuzzy logic, iterare la raccolta dati, analisi comparativa |
| Black swan | Imprevedibile → contingency plan |
| Gray swan | Prevedibile ma trascurato → farlo emergere e ascoltare; trattare se costa poco |

---

## ❓ Domande di autoverifica

1. Confronta la misura del rischio a **2 fattori**, a **3 fattori (NIACAP)** e **multi-fattore**. In quali condizioni sceglieresti ciascuna per un cyber-risk assessment?
2. Descrivi la gerarchia delle scale **nominal, ordinal, difference, ratio** con un esempio per ciascuna. Perché nella pratica quasi tutte le scale del risk assessment sono almeno ordinali?
3. Quando conviene un approccio **quantitativo** e quando uno **qualitativo**? Perché si dice che un approccio puramente qualitativo "non è soddisfacente da solo"? Usa gli esempi dei diamanti, del database clienti e della reputazione.
4. Distingui incertezza **epistemica** e **aleatoria**, spiega come si rappresenta l'incertezza con scale quantitative e qualitative e indica tre metodi per ridurla.
5. Che differenza c'è tra **black swan** e **gray swan**? Perché i gray swan sfuggono spesso al risk assessment, come vanno comunicati ai manager e da cosa dipende la decisione di trattarli?
