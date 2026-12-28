# Quando un problema è passato da "difficile" a polinomiale: che cosa è successo davvero

Aggiornato il 27 dicembre 2026. Scritto per chi vuole formulare ipotesi nuove su SAT
senza ripetere strade note. Si legge in tre parti: il catalogo dei casi, i tratti
comuni, e lo schema per formulare un'ipotesi che non ricada nelle sette esclusioni di
`esclusioni.md`.

Una premessa che vale per tutto il documento, da leggere prima di ogni altra cosa:
**nessun problema NP-completo è mai passato in P.** Ogni caso qui sotto rientra in
una di tre categorie:

- (α) il problema era in NP ∩ coNP, cioè aveva certificati corti sia per il SÌ sia
  per il NO, e si cercava solo l'algoritmo;
- (β) il problema generale è NP-difficile, ma una **classe** di istanze, definita in
  anticipo da un teorema di struttura, è diventata polinomiale;
- (γ) si è cambiata la domanda: approssimare invece di risolvere, usare numeri
  piccoli, usare il caso, usare un calcolatore diverso.

Nessun caso è di tipo (δ): "un'idea nuova ha reso polinomiale un problema
NP-completo su tutte le istanze". Questo è il dato storico più forte che abbiamo, e
va tenuto davanti agli occhi quando si valuta una proposta.

---

## Parte I. Il catalogo

| # | Problema | Prima | Dopo | Anno, chi | Tipo | L'idea che ha sbloccato |
|---|---|---|---|---|---|---|
| 1 | Accoppiamento massimo in grafi qualsiasi | Esponenziale (enumerare) | Polinomiale | 1965, Edmonds | α | **Contrarre** i cicli dispari ("fiori") in un nodo solo; cammini aumentanti. È il lavoro che ha inventato il concetto stesso di "polinomiale = trattabile" e di "buona caratterizzazione" (certificato per il NO). |
| 2 | Programmazione lineare | Simplesso esponenziale nel caso peggiore (Klee–Minty 1972) | Polinomiale | 1979 Khachiyan (ellissoide), 1984 Karmarkar (punti interni) | α | **Smettere di seguire i vertici**: stringere un ellissoide, o muoversi dentro il poliedro. La dualità dava già il certificato per il NO. |
| 3 | Primalità | Esponenziale; probabilistico (Miller–Rabin 1976); polinomiale solo sotto ipotesi non dimostrate | Polinomiale deterministico | 2002, Agrawal–Kayal–Saxena | α | Un'**identità algebrica** (x+a)ⁿ ≡ xⁿ+a mod n, resa controllabile riducendola a un anello piccolo. Era in NP ∩ coNP dal 1975 (Pratt). |
| 4 | Flusso massimo | Pseudo-polinomiale (dipende dalle capacità) | Polinomiale forte | 1972, Edmonds–Karp | α | Scegliere il cammino aumentante **più corto**: un potenziale che cresce per forza. Dualità flusso/taglio per il NO. |
| 5 | 2-SAT | — | Lineare | 1979, Aspvall–Plass–Tarjan | β | Grafo delle implicazioni e componenti fortemente connesse. Dietro: le soluzioni sono chiuse per **maggioranza**. |
| 6 | Horn-SAT | — | Lineare | 1984, Dowling–Gallier | β | Propagazione delle unità. Dietro: le soluzioni sono chiuse per **intersezione** (AND). |
| 7 | XOR-SAT | — | Polinomiale | Gauss, 1800 circa | β | Eliminazione. Dietro: le soluzioni sono chiuse per **x+y+z**. |
| 8 | Tutte le forme di SAT con vincoli fissati | — | Classificate: o polinomiali o NP-complete, niente in mezzo | 1978, Schaefer | β | Il teorema spiega i casi 5–7: una forma è facile **se e solo se** le sue soluzioni si possono **combinare** con un'operazione non banale (polimorfismo). |
| 9 | Vincoli su domini finiti (CSP) | Congettura dal 1993 (Feder–Vardi) | Dicotomia dimostrata | 2017, Bulatov e Zhuk, indipendentemente | β | Lo stesso principio di Schaefer, con l'algebra universale: facile se e solo se esiste una simmetria "quasi-unanime" delle soluzioni. |
| 10 | Insieme stabile massimo, colorazione, clique sui **grafi perfetti** | NP-difficili in generale | Polinomiali | 1981, Grötschel–Lovász–Schrijver | β | Un **rilassamento continuo** (il numero theta, programmazione semidefinita) che su quella classe è **esatto**. Riconoscere i grafi perfetti: polinomiale nel 2005 dopo il teorema di struttura di Chudnovsky–Robertson–Seymour–Thomas. |
| 11 | Contare gli accoppiamenti perfetti nei grafi **planari** | #P-difficile in generale (Valiant 1979) | Polinomiale | 1961, Kasteleyn (FKT) | β | **Cancellazione**: orientare gli archi in modo che un determinante (che si calcola) conti esattamente quello che vuole il permanente (che non si calcola). |
| 12 | Conteggio mod 7 di formule 3-CNF planari, monotone, a lettura doppia | La stessa cosa mod 2 è ⊕P-difficile, senza modulo è #P-difficile | Polinomiale | 2006, Valiant ("algoritmi accidentali") | β | Ancora cancellazione: un **cambio di base** (algoritmi olografici) trasforma il problema in un calcolo di Pfaffiani. Il 7 funziona perché è 2³−1. Cai e Lu hanno poi spiegato perché e dove si ferma. |
| 13 | Qualsiasi proprietà esprimibile in logica MSO su grafi a **treewidth limitata** | — | Lineare | 1990, Courcelle | β | **Programmazione dinamica** sulla decomposizione ad albero: il pezzo agganciato al resto è di taglia fissa, quindi gli stati sono pochi. |
| 14 | Appartenenza a una classe di grafi chiusa per minori | — | Cubica, in modo **non costruttivo** | 1983–2004, Robertson–Seymour | β | Ogni classe del genere ha un insieme **finito** di ostruzioni (il "numero finito di primi" preso alla lettera). L'algoritmo esiste, ma il teorema non dice quali sono le ostruzioni. |
| 15 | Fattorizzare polinomi a coefficienti razionali | Esponenziale (Zassenhaus) | Polinomiale | 1982, Lenstra–Lenstra–Lovász (LLL) | α | **Geometria dei reticoli**: trovare un vettore corto approssimato basta. Stessa idea rompe crittosistemi a zaino (Shamir 1982): istanze NP-difficili "di nome" ma con struttura nascosta. |
| 16 | Programmazione intera in **dimensione fissa** | — | Polinomiale | 1983, Lenstra | β | Reticoli di nuovo. In dimensione n libera resta NP-difficile. |
| 17 | Minimizzare funzioni submodulari | — | Polinomiale | 1981 (ellissoide), 2000 combinatorio (Iwata–Fleischer–Fujishige; Schrijver) | α | **Convessità nascosta**: l'estensione di Lovász è convessa. |
| 18 | Isomorfismo di grafi | Esponenziale | Quasi-polinomiale (non polinomiale) | 2015, Babai | α (è in NP ∩ coAM) | **Teoria dei gruppi**: le simmetrie dell'oggetto, non l'oggetto. Luks 1982 per grado limitato. |
| 19 | Zaino, somma di sottoinsiemi | NP-completi | Pseudo-polinomiali | 1957, Bellman | γ | Memoizzazione con **chiave grossolana** (la capacità residua, non il sottoinsieme): funziona perché gli stati distinti sono tanti quanto i numeri, non quanto i sottoinsiemi. |
| 20 | Commesso viaggiatore euclideo | NP-difficile | Approssimazione (1+ε) in tempo polinomiale | 1996, Arora | γ | Cambiare la domanda: una griglia che "quantizza" lo spazio. |
| 21 | Fattorizzazione di interi | Sub-esponenziale (crivello) | Polinomiale su calcolatore quantistico | 1994, Shor | γ | Cambiare la macchina: trovare un **periodo** con la trasformata di Fourier quantistica. Non funziona su NP-completi (Grover è solo radice quadrata). |
| 22 | Connettività in grafi non orientati | Spazio log solo probabilistico | Spazio log deterministico | 2005, Reingold | γ | Cambiare la risorsa (spazio, non tempo); espansori e prodotto zig-zag. |
| 23 | 3-SAT, caso peggiore | 2ⁿ | 1,308ⁿ (Schöning 1999, PPSZ, Hansen e altri 2019) | — | γ | Migliorare l'**esponente**, non eliminarlo. È la frontiera vera (ipotesi ETH e SETH). |
| 24 | Cassetti (il nostro muro) | Esponenziale per la risoluzione (Haken 1985) | Polinomiale in **risoluzione estesa** (Cook 1976) e con la **regola di simmetria** (Krishnamurthy 1985) | — | — | Non un algoritmo: una **prova** corta esiste se si possono **definire variabili nuove** o usare le simmetrie. Il problema è trovarla. |

---

## Parte II. Che cosa hanno in comune

### 1. L'idea non è mai "cercare meglio": è un teorema sull'insieme delle soluzioni

In tutti i casi α e β l'idea vincente è una proprietà **globale** dell'insieme
delle soluzioni, dimostrata prima e indipendente dall'istanza:

- le soluzioni si **combinano** in altre soluzioni (polimorfismi: casi 5–9);
- l'insieme delle soluzioni, rilassato ai numeri reali, è **convesso** e i suoi
  vertici sono interi (casi 1, 2, 4, 10, 17);
- i contributi si **cancellano** per una struttura di segni (casi 11, 12);
- la struttura ha **simmetrie** (gruppi: caso 18; regola di simmetria: caso 24);
- il problema vive in una **geometria** dove "approssimato" basta (casi 15, 16);
- lo spazio degli **stati** distinti è piccolo (casi 13, 19).

In nessun caso l'idea è stata un modo di esplorare più furbo l'albero delle
scelte. Ogni volta si è smesso di esplorare l'albero.

### 2. Ogni volta c'era già un certificato corto per il NO

Edmonds nel 1965 lo ha scritto in chiaro: i problemi che cadono sono quelli con una
"buona caratterizzazione", cioè un certificato breve anche per la risposta negativa.
Programmazione lineare (dualità), accoppiamento (teorema di Tutte–Berge), primalità
(Pratt 1975), flusso (taglio minimo), submodularità (dualità), isomorfismo (coAM):
tutti in NP ∩ coNP **prima** dell'algoritmo. L'algoritmo è arrivato dopo, da 5 a 40
anni dopo, ma la strada era aperta dal certificato.

SAT non ha un certificato corto noto per il NO: averlo per tutte le formule è
NP = coNP, e i limiti inferiori della risoluzione dicono che i certificati
"naturali" sono esponenziali. Questa è la differenza strutturale tra SAT e ogni
problema del catalogo.

### 3. Quando il problema generale è NP-difficile, la classe facile è stata definita da un teorema di struttura, non riconosciuta dall'istanza

Grafi perfetti (teorema forte, 2002), treewidth limitata (Robertson–Seymour),
planarità (Kuratowski 1930), Horn/2-SAT/affine (Schaefer): la classe è nota in
anticipo, l'istanza arriva **etichettata** come appartenente alla classe, e il
riconoscimento è un problema a parte, risolto da un altro teorema (grafi perfetti:
24 anni dopo l'algoritmo). Mai un algoritmo ha dovuto "capire da solo" a quale
classe appartiene l'istanza per poi sfruttarlo: questa è esattamente la porta 1
delle esclusioni, e la storia la conferma.

### 4. "Conoscenza che restringe il dominio" è esistita, ed era sempre un invariante matematico

Il nostro concetto di partenza ("una conoscenza in più riduce lo spazio di
ricerca") ha una controparte storica precisa: il **potenziale** o l'**invariante**
che garantisce progresso (il volume dell'ellissoide che si dimezza, la lunghezza del
cammino aumentante che non decresce, il determinante del reticolo in LLL). La
conoscenza utile non è una libreria di casi: è una quantità che si può dimostrare
decrescere a ogni passo. Nessun caso storico ha usato una conoscenza "appresa" o
accumulata tra istanze.

### 5. Il cambio di oggetto è ricorrente

Edmonds contrae cicli (cambia il grafo), Khachiyan cambia dallo spazio dei vertici
allo spazio continuo, Kasteleyn passa dal permanente al determinante, Valiant cambia
base, Babai passa dal grafo al suo gruppo, LLL passa dal polinomio al reticolo.
L'idea nuova quasi sempre **guarda un oggetto diverso** da quello dato, su cui la
difficoltà si scioglie. È il tratto più vicino a "un metodo di tipo nuovo".

### 6. La "casualità" delle scoperte è apparente

Valiant chiama "accidentali" i suoi algoritmi, ma Cai e Lu hanno poi mostrato
esattamente perché esistono e dove finiscono (teoria delle signature). Lo stesso per
Schaefer rispetto a 2-SAT e Horn. Ogni volta che un caso sorprendente è apparso, una
classificazione completa è seguita, e la classificazione ha confermato che le
sorprese erano finite.

---

## Parte III. Il confronto con le sette esclusioni

La domanda era: il passato smentisce qualcuna delle sette porte chiuse? Risposta:
nessuna viene smentita, due vanno **riscritte** con più precisione perché, prese
alla lettera, escludevano anche cose che storicamente hanno funzionato.

| Porta | Che cosa dice il passato | Verdetto |
|---|---|---|
| 1. Riconoscere il primo guardando la formula | Mai successo (Parte II, punto 3). La classe è sempre definita prima. | Confermata |
| 2. Riscrivere con regole locali finite | Vero per regole **senza variabili nuove**: restano nella risoluzione. Ma la risoluzione **estesa** (introdurre una variabile nuova definita come combinazione delle vecchie) prova i cassetti in tempo polinomiale (Cook 1976), e così la regola di simmetria (Krishnamurthy 1985). | **Da riscrivere**: la porta esclude le riscritture senza definizioni nuove. Le riscritture con definizioni nuove non sono escluse; il loro problema è un altro (Parte IV, ipotesi 1). |
| 3. Spezzare in pezzi legati da vincoli | Courcelle 1990 conferma: funziona se e solo se la treewidth è limitata. La nostra è lineare. | Confermata |
| 4. Ricordare i pezzi già visti | Bellman 1957: la memoizzazione funziona con una **chiave grossolana** (lo stato, non la sotto-formula). Per SAT la chiave grossolana è "che cosa resta da soddisfare a meno di equivalenza", e la sua taglia è quella di un diagramma di decisione (OBDD) o di una compilazione (DNNF): esponenziale per cassetti, parità ed espansori (Bova 2016; Mengel 2016). | **Da riscrivere**: la porta esclude anche le memorie a chiave astratta, per i teoremi di compilazione. |
| 5. Ripetizioni dei simboli come vincoli | Nessun caso storico; è l'euristica di scelta. | Confermata |
| 6. Indovinare poche variabili | Nessun caso storico ha indovinato variabili. Lenstra in dimensione fissa è l'unico "indovina poco", e funziona solo se la dimensione è una costante. | Confermata |
| 7. Imparare il layer dai dati | Nessun caso storico. Ogni idea era un teorema. | Confermata |

In più il passato chiude una strada che non era nelle sette e che era la tua idea
dei "numeri primi":

- **Ostruzioni finite** (Robertson–Seymour): per SAT le ostruzioni sono le formule
  minimalmente insoddisfacibili. Sono **infinite** e riconoscerle è DP-completo
  (Papadimitriou–Wolfe 1988), cioè più difficile di NP. Il "numero finito di primi"
  per SAT è falso in questa forma precisa.

---

## Parte IV. Lo schema per formulare ipotesi nuove

### Il filtro in tre domande (da applicare prima di tutto)

Un'ipotesi su SAT va scartata subito se non risponde a queste tre domande, perché
ogni caso storico vi rispondeva:

1. **Qual è l'oggetto nuovo?** Su quale cosa diversa dalla formula lavora l'idea
   (un gruppo, un reticolo, un poliedro, una base, una variabile definita)?
2. **Qual è l'invariante?** Quale quantità si può dimostrare che decresce o si
   conserva a ogni passo, per **tutte** le istanze?
3. **Qual è il certificato per il NO?** Se la formula è insoddisfacibile, che cosa
   produce il metodo che un terzo può controllare in fretta? (Se la risposta è "una
   prova per risoluzione", l'idea è morta per Haken; se è "niente", l'idea sta
   affermando NP = coNP e deve dirlo.)

### Le categorie storiche non ancora escluse per SAT, con la prima prova da fare e il criterio di morte

**Ipotesi 1. Definizioni nuove (risoluzione estesa).** I cassetti hanno prove
polinomiali se si possono introdurre variabili nuove. I solver attuali non lo fanno
quasi mai (BVA di Manthey–Heule–Biere 2012 è l'unico uso pratico). Domanda: esiste
una regola **generale** per scegliere le definizioni?
- Oggetto nuovo: la variabile definita.
- Invariante: non noto. È il punto debole.
- Certificato per il NO: la prova estesa, che si controlla in tempo lineare.
- Prima prova: sui cassetti, far proporre le definizioni a un LLM (sa la prova di
  Cook) e misurare se il CDCL con quelle definizioni scende da esponenziale a
  polinomiale; poi ripetere su cassetti mascherati, dove la prova non è "a memoria".
- Criterio di morte: la scelta delle definizioni non si generalizza fuori dalla
  famiglia su cui è stata vista.
- Barriera nota: automatizzare la risoluzione estesa romperebbe RSA
  (Krajíček–Pudlák 1998). Quindi **non può** diventare un algoritmo polinomiale per
  tutte le formule, salvo crollo della crittografia. Può però migliorare molto i
  solver su famiglie strutturate, e questa è ricerca pubblicabile.

**Ipotesi 2. Simmetria.** Cassetti e regine sono pieni di simmetrie; la regola di
simmetria dà prove polinomiali dei cassetti. Gli strumenti esistono (Shatter,
BreakID) e si usano nelle competizioni.
- Oggetto nuovo: il gruppo di automorfismi della formula.
- Invariante: le orbite.
- Certificato per il NO: prova con regola di simmetria.
- Prima prova: BreakID sui nostri cassetti e cassetti mascherati; misurare i
  conflitti.
- Criterio di morte: le casuali e la parità non hanno simmetrie (lo sappiamo:
  sono i casi duri per definizione). Trovare le simmetrie è l'isomorfismo di grafi,
  quasi-polinomiale ma non polinomiale.

**Ipotesi 3. Combinazione parziale delle soluzioni.** Schaefer dice che 3-SAT non
ha polimorfismi non banali. Ma i **polimorfismi parziali** (Jonsson, Lagerkvist,
Nordh, Zanuttini 2013–2017) ordinano i problemi NP-difficili per difficoltà e
identificano il **più facile** di tutti i SAT NP-difficili. La domanda aperta
seria: quanto vale l'esponente su quel problema?
- Oggetto nuovo: il reticolo dei cloni parziali.
- Invariante: l'ordine tra i problemi.
- Certificato per il NO: nessuno nuovo. Questa linea non promette P = NP, promette
  di capire **quanto** 3-SAT è lontano da polinomiale.
- Prima prova: solo studio. È la strada più vicina alla tua intuizione originale
  ("conoscenza che riduce il dominio") espressa in forma matematica: il polimorfismo
  parziale è esattamente "una regola di combinazione che vale su alcune soluzioni".

**Ipotesi 4. Cancellazione.** Kasteleyn e Valiant risolvono problemi di conteggio
"impossibili" facendo cancellare i termini. Per SAT: il numero di soluzioni mod 2
(⊕SAT) è ⊕P-difficile, e per Valiant–Vazirani e Toda, calcolarlo in fretta darebbe
NP ⊆ BPP. Quindi la cancellazione completa è esclusa tanto quanto P = NP.
- Prova possibile: solo sulle sottoclassi planari (dove Valiant lavora), che non
  contengono i nostri muri.
- Criterio di morte: già raggiunto per il caso generale. Resta come strumento per
  classi ristrette.

**Ipotesi 5. Rilassamento continuo.** Per i grafi perfetti il rilassamento
semidefinito è esatto. Per 3-SAT i rilassamenti a gerarchia (Sherali–Adams,
Lasserre) servono Ω(n) livelli sulle casuali (Schoenebeck 2008) e sui cassetti
(Grigoriev). Quindi: esclusa come metodo generale, con un teorema.
- Prova possibile: misurare il livello necessario sulle nostre famiglie, per
  completare il quadro come si è fatto con backdoor e treewidth. Non cambia il
  verdetto.

**Ipotesi 6. Cambiare la domanda (categoria γ).** È l'unica categoria dove il
passato è ricco di successi su problemi NP-difficili:
- migliorare l'**esponente**: ogni decimale guadagnato su 1,308ⁿ è un articolo;
- **pseudo-polinomialità**: SAT non ha numeri, ma le sue codifiche binarie sì (i
  cassetti binari del giro 5 sono un caso: con pesi piccoli si può fare DP);
- **caso medio** o distribuzioni particolari: i five worlds di Impagliazzo.
Nessuna di queste tocca P vs NP. Tutte sono ricerca reale.

### Come usare questo schema

Per proporre un'idea nuova, compila questa scheda. Se una riga resta vuota,
l'idea non è ancora un'ipotesi:

```
Oggetto su cui lavora (diverso dalla formula):
Proprietà globale delle soluzioni che sfrutta:
Invariante che decresce a ogni passo:
Certificato per il NO:
Quale delle 7 porte sembra toccare, e perché non la tocca:
Quale caso storico assomiglia di più (numero in tabella):
Prima famiglia su cui provarla e numero che deve cambiare:
Criterio di morte:
```

E per rimettere in discussione un'esclusione, serve una cosa sola: un caso in cui
il passato ha fatto quello che la porta dice impossibile. Le porte 2 e 4 sono state
riscritte oggi esattamente così (risoluzione estesa; memoizzazione di Bellman).
Le altre cinque non hanno, per ora, nessun caso storico contro.
