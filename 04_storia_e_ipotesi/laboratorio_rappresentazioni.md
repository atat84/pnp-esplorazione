# La tecnica delle rappresentazioni, dallo zaino alle soglie

Codice: [codice/rappresentazioni.py](../codice/rappresentazioni.py). Dati: [rappresentazioni.csv](rappresentazioni.csv). Contesto: [mappa del muro](mappa_del_muro.md).

## L'idea

Nello **zaino** si cercano gli oggetti la cui somma dei pesi fa esattamente T (una soglia con il segno di uguale). L'incontro a metà strada divide gli oggetti in due metà fisse e costa circa 2^(n/2).

La tecnica delle rappresentazioni (Howgrave-Graham e Joux, 2010) fa il contrario. La soluzione x, che prende n/2 oggetti, si scrive in **tantissimi modi** come somma di due mezze soluzioni y + z con n/4 oggetti ciascuna. Basta trovarne uno. Si sceglie un numero M grande quanto il numero di modi e un resto R a caso, e si cercano solo le y con "peso di y = R modulo M". Il filtro butta quasi tutto, ma in media lascia sopravvivere una rappresentazione.

Due errori miei corretti durante il laboratorio:
- con una divisione fissa delle variabili la tecnica non trovava mai la soluzione: va rimescolata a ogni tentativo;
- con i pesi più lunghi di 62 bit le somme traboccavano e davano falsi "non trovata": ora si usano interi di precisione arbitraria.

## A. Lo zaino a densità 1

| n | forza bruta | metà strada | rappresentazioni (un livello) | trovata |
|---:|---:|---:|---:|---|
| 32 | 2^32 | 2^17 | 2^16,3 | 3 su 3 |
| 40 | 2^40 | 2^21 | 2^19,1 | 3 su 3 |
| 48 | 2^48 | 2^25 | 2^21,4 | 3 su 3 |
| 56 | 2^56 | 2^29 | **2^24,8** | 3 su 3 |

Esponente misurato: **2^(0,366 n)**, contro 2^(0,5 n) dell'incontro a metà strada. Le versioni a più livelli della letteratura arrivano a 2^(0,337 n) e 2^(0,291 n).

## B1. Sistemi di uguaglianze (come il "market split")

m equazioni con pesi piccoli (0–99) su 40 variabili. Si fondono in **una sola equazione** con pesi enormi, usando una base più grande di ogni somma possibile, così la fusione non perde informazione. Poi si applicano le rappresentazioni.

| m | bit dell'equazione fusa | densità | lavoro |
|---:|---:|---:|---:|
| 1 | 7 | 5,7 | 2^20,9 (una soluzione qualsiasi: ce ne sono tantissime) |
| 4 | 43 | 0,93 | **2^16,5** |
| 8 | 91 | 0,44 | 2^19,5 |

Forza bruta 2^40, incontro a metà strada 2^21. **Sulle soglie con il segno di uguale la tecnica funziona**, anche con molte equazioni: la fusione trasforma tante equazioni deboli in una forte.

## B2. Disuguaglianze con margine negativo (il nostro caso critico)

Il filtro ha bisogno del **valore esatto** di una somma, e una disuguaglianza ("almeno t") non lo dice. Per usarlo bisogna indovinare i valori delle somme di k soglie. Il costo minimo è: tentativi × soluzioni per tentativo (n = 20, n^1,5 soglie dense).

| pesi | miglior k | tentativi | soluzioni per tentativo | costo minimo | forza bruta |
|---|---:|---:|---:|---:|---:|
| fino a 3 | 4 | 2^19,1 | circa 1 | **2^19,3** | 2^20 |
| fino a 1000 | 1 | 2^12,4 | 2^7,3 | **2^19,8** | 2^20 |

**Quello che si guadagna con il filtro si ripaga esattamente nel numero di tentativi.** Per arrivare a poche soluzioni per tentativo servono tanti tentativi quante sono le combinazioni, e il totale resta circa 2^n. È di nuovo il margine: in una disuguaglianza la somma è libera di variare sopra la soglia, e quella libertà è proprio l'informazione che manca al filtro.

## Che cosa abbiamo imparato

1. La tecnica delle rappresentazioni **funziona e l'abbiamo riprodotta**: 2^(0,37 n) contro 2^(0,5 n) sullo zaino.
2. Si estende ai circuiti di **soglie con il segno di uguale**, fondendo le equazioni: è uno dei pochi strumenti che attaccano davvero il caso denso, senza struttura e critico.
3. **Non si estende direttamente alle disuguaglianze con margine negativo**: indovinare le somme costa quanto si risparmia. È una nuova faccia dello stesso muro.
4. Domanda aperta e interessante: esiste una versione delle rappresentazioni che usi le disuguaglianze **senza** indovinare le somme? Per esempio dividendo il margine tra le due mezze soluzioni (y prende "metà del margine", z il resto) e filtrando per intervalli invece che per resti. È la candidata per il prossimo laboratorio.

## Il margine diviso (1 gennaio 2027)

Codice: [codice/margine_diviso.py](../codice/margine_diviso.py). Dati: [margine_diviso.csv](margine_diviso.csv).

**L'idea.** x = y + z, e ogni soglia "w·x ≥ t" si spezza in "w·y ≥ a" e "w·z ≥ t − a". Se valgono entrambe vale l'originale. Si costruiscono due liste corte (le y e le z) e si uniscono.

**Il punto critico.** Una rappresentazione (y, z) della soluzione sopravvive solo se, **per ogni soglia**, w·y cade in una finestra larga quanto il **margine** della soluzione su quella soglia.

**Risultati.**
- Istanze con soluzione nascosta (n = 16, 20, 24; n e n^1,5 soglie; tre modi di dividere): **nessuna rappresentazione sopravvive**, su 70–924. Costo ottimista sempre oltre 2^39, contro 2^16–2^24 della forza bruta. Queste istanze però forzano molte soglie a margine zero, e penalizzano la tecnica.
- Istanze **naturali** (soluzioni trovate con la forza bruta, n = 20), con la **miglior divisione possibile** scelta a posteriori conoscendo la soluzione: ancora **nessuna sopravvive**. Il margine mediano della soluzione è 0,3–1,3 volte la variabilità della somma di una soglia.

**Il conto.** La finestra di una soglia contiene circa una rappresentazione su due o tre, cioè circa (0,4)^m per m soglie insieme. Le rappresentazioni sono circa 2^(n/2). Già con m intorno a 0,75·n soglie le finestre vincono sulle rappresentazioni, e la tecnica costa più della forza bruta.

**Verdetto: morta nel caso difficile.** Il margine diviso potrebbe funzionare solo con poche soglie o margini larghi, cioè fuori dalla zona critica. Nello zaino la tecnica funziona perché c'è **una sola** equazione, e il filtro modulo M ha selettività esatta 1/M. Con tante disuguaglianze ogni soglia aggiunge il suo filtro, e il prodotto dei filtri uccide le rappresentazioni.
