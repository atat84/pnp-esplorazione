# Il layer di riduzione: lista delle esclusioni

Aggiornato il 27 dicembre 2026.

Scopo di questo documento: elencare in modo ordinato **che cosa è già escluso**
come forma del "layer di riduzione" (il passaggio che dovrebbe riportare ogni
istanza di SAT a uno di pochi problemi "primi", facili), e **perché**, così da
poter proporre approcci che escano davvero dallo schema. Ogni voce dice tre
cose: la forma esclusa, chi o cosa la esclude, e che cosa dovrebbe avere di
diverso una proposta per non ricadere nella stessa voce.

Regola pratica: se una nuova idea si lascia descrivere con una delle frasi in
corsivo qui sotto, è già coperta. Vale la pena di lavorarci solo se **nessuna**
frase la descrive.

---

## Parte I. Le sette porte chiuse

### 1. Riconoscere il "primo" guardando la formula

*"Un programma legge l'istanza e capisce a quale problema facile appartiene."*

Escluso da due lati:

- **Alla lettera** (la formula è scritta già in forma Horn, 2-SAT, affine): si
  riconosce in tempo lineare, ma basta cambiare scrittura per farlo fallire.
  Verificato nei giri 1–5 della campagna e dal secondo rosso: ogni
  riconoscitore locale è battuto da un cambio di rappresentazione (XOR
  sovrapposto, codifica binaria).
- **Nella sostanza** (la formula è equivalente a una Horn): il lemma
  φ ∧ (a ∨ b) ≡ Horn ⟺ φ insoddisfacibile rende il riconoscimento
  coNP-difficile. Riconoscere il primo è difficile quanto il problema.

Una proposta non ricade qui solo se **non tenta di classificare l'istanza** né
alla lettera né nella sostanza.

*Conferma sperimentale su uno strumento industriale, 27 dicembre 2026*
(`ipotesi2.md`): il rilevatore automatico di simmetrie di CP-SAT, che non sa
che formula riceve, risolve i cassetti con **zero** passi di ricerca dove il
solver nudo supera i 60 secondi. Rinominando le variabili e negandone metà,
cioè riscrivendo la stessa formula, il guadagno sparisce del tutto: conflitti
identici con e senza simmetrie. La tecnica più potente che abbiamo visto
cadere sui nostri muri è anche quella che un mascheramento banale annulla.

### 2. Riscrivere l'istanza in una forma più semplice

*"Prima semplifico la formula con regole, poi quello che resta è facile."*

- Il pre-processamento standard (unità, risoluzione delle variabili di
  passaggio, eliminazione per sussunzione) è in ogni solver dal 2005
  (SatELite). Comprime molto solo le famiglie "a catena" (Dubois, Pret);
  sulle famiglie dure la compressione misurata è una frazione fissa dei
  letterali (esperimento `struttura.py`, pannello A).
- Qualunque insieme **finito** di regole di riscrittura locali produce un
  sistema di prova che resta dentro la risoluzione (o poco sopra), e la
  risoluzione ha limiti inferiori esponenziali su cassetti (Haken 1985),
  parità (Urquhart 1987) e casuali (Chvátal–Szemerédi 1988).

Una proposta non ricade qui solo se le sue regole **non sono locali** (non
guardano un numero fisso di clausole alla volta) oppure **non sono in numero
finito**.

*Riscritta il 27 dicembre 2026 dopo il confronto storico (`storia_scoperte.md`):*
la porta vale per le riscritture **senza variabili nuove**. Introdurre una
variabile definita come combinazione delle vecchie (risoluzione estesa, Tseitin
1966, Cook 1976) dà prove polinomiali dei cassetti, e la regola di simmetria
(Krishnamurthy 1985) pure. Queste non sono escluse da qui; il loro limite è
un altro: scegliere le definizioni giuste per tutte le formule romperebbe
RSA (Krajíček–Pudlák 1998). Vedi ipotesi 1 e 2 in `storia_scoperte.md`.

### 3. Spezzare in pezzi piccoli tenuti insieme dai vincoli

*"Divido la formula in parti, risolvo ogni parte in parallelo, ricompongo con
i vincoli tra le parti."*

Questa è la decomposizione ad albero. Il costo è 2^(larghezza) dove la
larghezza (treewidth) è la taglia del pezzo più grande che resta agganciato al
resto. Misurata in `struttura.py` (pannello B): sulle famiglie dure cresce
come una frazione fissa di n (vedi tabella in fondo), e il limite inferiore
(degenerazione) cresce insieme, quindi **nessuna** divisione in pezzi, per
quanto astuta, scende sotto. Letteratura: le formule di Tseitin su grafi
espansori hanno treewidth lineare e la lunghezza della refutazione è almeno
2^Ω(tw) (Urquhart; Ben-Sasson–Wigderson; Galesi e altri).

Il parallelismo non cambia il conto: "cube and conquer" (Heule, Kullmann,
Marek 2016) è esattamente questo metodo, ha risolto le terne pitagoriche fino
a 7825 su 800 processori in due giorni, e la prova è di 200 terabyte. Il
lavoro totale resta esponenziale; il parallelismo lo divide per il numero di
macchine, che è un fattore costante.

Una proposta non ricade qui solo se **non si basa sulla struttura del grafo
delle variabili**: ogni metodo "a pezzi" eredita la treewidth.

### 4. Ricordare i pezzi già visti

*"Stringhe lunghe già incontrate hanno un risultato immediato, senza
ricalcolare."*

Si chiama **formula caching** (Beame, Impagliazzo, Pitassi, Segerlind 2010) e
**component caching** (è dentro i contatori di soluzioni sharpSAT e Cachet).
Tre limiti:

- il numero di sotto-formule distinte che un solver incontra è esponenziale,
  e una memoria di taglia polinomiale ne copre una frazione che tende a zero;
- i sistemi di prova "DPLL con memoria" sono stati caratterizzati: sono più
  forti della risoluzione regolare, ma restano sistemi di prova
  proposizionali, quindi la loro forza su **tutte** le formule è la domanda
  NP vs coNP, non un fatto ingegneristico;
- il riconoscimento di "questo pezzo l'ho già visto" deve essere a meno di
  rinomina delle variabili, e l'isomorfismo di formule è almeno difficile
  quanto l'isomorfismo di grafi.

Una proposta non ricade qui solo se la memoria **non è indicizzata per
sotto-formula**.

*Riscritta il 27 dicembre 2026 dopo il confronto storico:* la memoizzazione
con una **chiave grossolana** (lo stato, non la sotto-formula) è esattamente
la programmazione dinamica di Bellman, e sullo zaino funziona. Per SAT la
chiave grossolana più fine possibile è "che cosa resta da soddisfare, a meno
di equivalenza": il numero di stati distinti è la taglia di un diagramma di
decisione o di una compilazione (OBDD, DNNF), ed è esponenziale su cassetti,
parità ed espansori per teorema (Bova 2016; Mengel 2016). La porta quindi
esclude anche le memorie a chiave astratta.

### 5. Usare le ripetizioni dei simboli come vincoli

*"Se A compare molte volte, questo crea vincoli che restringono il dominio."*

È il cuore di ogni euristica di scelta dal 1990 (Jeroslow–Wang, VSIDS,
look-ahead): le variabili più frequenti si decidono prima perché propagano di
più. È già nel CDCL e nel CP-SAT che usiamo come riferimento. Sui cassetti
ogni variabile compare lo stesso numero di volte e l'euristica non ha appigli:
il limite inferiore di Haken vale per **qualunque** ordine di scelta.

Una proposta non ricade qui solo se usa le ripetizioni **per qualcosa che non
sia l'ordine di scelta**.

### 6. Indovinare poche variabili e poi usare il primo

*"Fisso le variabili giuste, il resto cade in un problema facile."*

È il backdoor. Misurato in `backdoor.py`: la frazione da indovinare è costante
in n su ogni famiglia (da 0,16 a 0,83), quindi il costo è 2^(c·n). Vale per
Horn, duale-Horn e 2-SAT; per le altre classi di Schaefer il riconoscimento
stesso del backdoor è NP-difficile (Nishimura–Ragde–Szeider 2004).

Una proposta non ricade qui solo se **non fissa variabili**.

### 7. Imparare il layer dai dati

*"Un modello (una rete, un LLM) impara a riconoscere o a riscrivere."*

- Ciò che un modello impara è un programma di taglia fissa: vale la voce 1
  (se classifica) o la voce 2 (se riscrive).
- La ricerca universale di Levin (1973) è già ottima a meno di una costante
  tra tutti i programmi che si possono trovare per tentativi; migliorare
  iterativamente un riconoscitore non può superarla.
- Verificato in strada 5: il modello che propone famiglie difficili ha
  sbagliato 5 previsioni su 8 anche di quattro ordini di grandezza; il
  valore è stato tutto nel verificatore.

Una proposta non ricade qui solo se il modello **non produce un programma
che poi gira sull'istanza**.

---

## Parte II. Le tre richieste che restano aperte (e che coincidono con i problemi noti)

Queste non sono escluse: sono riformulazioni esatte di domande aperte da
cinquant'anni. Proporle non è sbagliato, ma bisogna sapere che è lo stesso
problema con un altro nome.

| Richiesta | Problema con cui coincide |
|---|---|
| "Ogni istanza si riduce in tempo polinomiale a un primo" | P = NP |
| "Se non si riduce, lo si certifica in fretta" | NP = coNP |
| "La riduzione è unica, come i fattori primi" | Falsa per teorema: Ladner 1975 (nessun atomo nei gradi), tutti gli NP-completi sono un solo "primo", esistono coppie minimali senza fattore comune |

---

## Parte III. Che cosa resta fuori da tutte le voci

Qui sta lo spazio per proposte "fuori dagli schemi". Perché una proposta
esca da tutte le sette porte deve, allo stesso tempo:

1. non classificare l'istanza (né alla lettera, né nella sostanza);
2. non essere una riscrittura con regole locali in numero finito;
3. non appoggiarsi al grafo delle variabili (niente pezzi, niente treewidth);
4. non indicizzare per sotto-formula;
5. non ridursi a un ordine di scelta;
6. non fissare variabili;
7. non essere un programma imparato che poi gira sull'istanza.

Le tre vie note che soddisfano **alcune** di queste condizioni, e che sono
infatti le uniche linee promettenti sulla mappa:

- **Cambiare oggetto**: non lavorare sull'istanza ma sui **circuiti** che la
  risolvono (Williams 2011: algoritmi un po' migliori della forza bruta per
  classi di circuiti danno limiti inferiori). Esce dalle voci 1–6 perché
  non tocca l'istanza; produce però prove di P ≠ NP, non algoritmi.
- **Cambiare misura**: non il tempo, ma la **complessità di Kolmogorov
  limitata nel tempo** (Hirahara 2022–2025, meta-complessità). È l'unica
  linea in cui "quanta conoscenza serve per descrivere l'istanza" è una
  quantità matematica precisa; coincide col tuo "conoscenza che riduce il
  dominio", ma al livello della teoria, non dell'algoritmo.
- **Cambiare risorsa**: tempo contro spazio (Williams 2025: ogni calcolo in
  tempo t si simula in spazio √t·log t). Non parla di SAT direttamente ma
  sposta i confini tra classi, cosa che non succedeva da quarant'anni.

Dove può entrare un'idea nuova di un non specialista: non in un metodo per
risolvere SAT (le sette porte lo escludono) ma in una **misura nuova** di
quanto un'istanza è "lontana" da un primo, che non sia né il backdoor né la
treewidth né la taglia della prova. Se la misura è calcolabile in fretta e
predice la fatica del solver meglio di quelle tre, è un risultato
pubblicabile anche senza toccare P vs NP. L'esperimento `struttura.py`
(pannello C) è il banco su cui si confronta: treewidth contro conflitti.

---

## Appendice. Numeri dell'esperimento `struttura.py` (27 dicembre 2026)

56 righe in `struttura.csv`, grafico in `struttura.png`. Treewidth: limite
superiore con min-fill (una decomposizione vera), limite inferiore con la
degenerazione del grafo.

### A. Compressione del pre-processamento (letterali dopo / prima)

| Famiglia | Variabili | Compressione | Conflitti CDCL prima → dopo |
|---|---|---|---|
| Cassetti | 12 → 110 | 1,0 (fino a 1,5 per n ≤ 7: la formula **cresce**) | uguali |
| Parità di Tseitin | 15 → 150 | 1,3 (cresce) | uguali o peggio |
| Regine | 16 → 196 | 1,00 esatto | uguali |
| Casuali 4,26 | 20 → 200 | 0,98–1,00 | uguali |
| SATLIB casuali uf/uuf | 50, 100 | 1,00 | uguali |
| SATLIB colorazione flat50 | 150 | 0,88–0,93 | |
| SATLIB Dubois, Pret | 60 → 150 | 1,2–1,3 (cresce) | uguali |
| SATLIB Dubois 100 | 300 | **0** (risolta dal solo pre-processamento) | 1 → 1 |
| SATLIB parity par8, par16 | 350, 1015 | 0,28–0,50 | 19 → 2; 4911 → 4689 |
| SATLIB bf, ssa (circuiti) | 435 → 1363 | 0,06–0,74 | già facili prima |

Lettura: la compressione è grande **solo dove la formula era già facile**
(circuiti, Dubois 100, par8) e vale 1 (o più di 1) su tutte le famiglie
dure. Sulle famiglie dure il pre-processamento non trova nulla da togliere:
non esiste una "forma semplice nascosta" che una riscrittura standard faccia
emergere. Nota tecnica: dove la compressione supera 1 è perché la regola
di eliminazione accetta di non aumentare il numero di clausole, ma le
clausole risolventi possono essere più lunghe; la difficoltà non cambia.

### B. Treewidth in rapporto alle variabili

| Famiglia | Variabili | tw superiore / n | tw inferiore / n | Pezzi indipendenti |
|---|---|---|---|---|
| Cassetti | 12 → 110 | 0,62–0,77 | 0,17–0,77 (valore esatto noto: ≈ n/2) | 1 |
| Regine | 16 → 196 | 0,69 → 0,82 (cresce) | 0,20–0,56 | 1 |
| Casuali 4,26 | 20 → 200 | 0,65–0,75 (costante) | 16 variabili fisse (limite debole) | 1 |
| SATLIB casuali uf/uuf | 50, 100 | 0,68–0,70 (identico alle nostre) | | 1 |
| Parità di Tseitin | 15 → 150 | 0,13–0,33 | | 1 |
| SATLIB flat50 | 150 | 0,25–0,29 | | 1 |
| SATLIB Dubois, Pret, parity, ssa, bf | 60 → 1363 | 0,01–0,13 (tw assoluta 4–20) | | 1 (ssa7552: 2) |

Lettura:
- Su cassetti, regine e casuali la decomposizione migliore trovata ha
  larghezza pari a due terzi delle variabili, costante o crescente in n: il
  metodo "a pezzi" costa 2^(0,65·n), peggio del CDCL. Il limite inferiore
  per degenerazione è debole (sulle casuali resta a 16 perché misura solo il
  grado minimo); il risultato forte viene dalla letteratura: treewidth
  lineare per le 3-SAT casuali e per le parità su espansori, e lunghezza
  della refutazione almeno 2^Ω(tw).
- Le famiglie con treewidth piccola (Dubois, Pret, parity, circuiti) sono
  **esattamente** quelle che il pre-processamento o l'eliminazione di Gauss
  già risolvono: la treewidth bassa non è un'opportunità nuova, è la
  stessa facilità vista da un altro lato.
- Il numero di pezzi indipendenti dopo il pre-processamento è **1** su 55
  istanze su 56: non ci sono pezzi separati da risolvere in parallelo. Si
  può spezzare solo fissando variabili, e questo è il backdoor (porta 6).

### C. Treewidth contro fatica del solver

La larghezza **non** predice i conflitti del CDCL tra famiglie diverse: le
regine a treewidth 160 si risolvono in 212 conflitti (sono soddisfacibili e
il solver trova la soluzione), la parità a treewidth 27 ne costa 2 milioni.
Dentro una stessa famiglia la correlazione c'è (cassetti, parità), ma è la
taglia n a guidarla. Conclusione: la treewidth è un limite superiore al
costo della programmazione dinamica, non una misura di "distanza dal primo".
*Chiuso il 27 dicembre 2026* (`predittore.md`): cercata su 94 istanze e 15
famiglie. La larghezza delle clausole imparate in un budget fisso prevede a
+0,76 in tre millesimi di secondo; la disomogeneità del grado, gratis, a
-0,56 (più il grafo è regolare, più è dura). Backdoor +0,35, treewidth -0,03.
Ma la misura migliore senza solver è già una caratteristica di SATzilla dal
2008: non è una scoperta. Quello che resta è il verdetto negativo su backdoor
e treewidth come predittori. Questo documento non ha più punti aperti.
