# Il laboratorio dei tanti orologi piccoli

Scenario illustrato: [scenario_soglie.html](../scenario_soglie.html), sezione 4b. Codice: [codice/orologi.py](../codice/orologi.py). Dati: [orologi.csv](orologi.csv).

![Quanto grado serve dentro gli orologi](orologi.png)

## La domanda

Un orologio da 3 ore non distingue "1 acceso" da "4 accesi". L'idea: usare **più orologi insieme** (2, 3, 5, 7 ore…). Ogni orologio riceve una formula e dice "la mia somma non è sullo 0"; la lampadina si accende se almeno un orologio lo dice. È un circuito ACC legittimo, di quelli che il trucco di Williams sa trattare quando gli orologi sono di taglia fissa.

Quanto devono essere complicate (di che grado) le formule dentro gli orologi, perché insieme riconoscano "almeno t accesi su k"?

## Il controllo: la porta O

Per la porta O (t = 1) il risultato è noto (Barrington, Beigel e Rudich, 1994): con r orologi di primi diversi basta un grado intorno a k^(1/r). Il programma lo ritrova:

| interruttori | solo 3 | 2 e 3 | 2, 3, 5 | 2, 3, 5, 7 |
|---:|---:|---:|---:|---:|
| 64 | 27 | 4 | 3 | 1 |
| 512 | 243 | 16 | 5 | 3 |

Con un orologio solo il grado cresce quasi come k; con due già crolla (16 invece della radice di 512, che è 22,6). **Più orologi aiutano davvero la porta O.**

## L'esperimento: la soglia

| interruttori | soglia t | solo 3 | 2 e 3 | 2, 3, 5 | 2, 3, 5, 7 | primi che crescono con k |
|---:|---:|---:|---:|---:|---:|---:|
| 64 | 32 | 54 | 36 | 32 | 32 | 32 |
| 256 | 128 | 243 | 243 | 130 | 130 | 130 |
| 512 | 256 | 486 | 256 | 256 | 256 | 256 |

Con la soglia "almeno k/4" succede lo stesso: il grado non scende mai sotto k/4. Su tutte le 36 misure il grado minimo è **almeno t**.

## Perché: una piccola dimostrazione

Una formula simmetrica di grado D è una combinazione di C(s, 0), C(s, 1), …, C(s, D), dove s è il numero di interruttori accesi.

Se D < t e la formula vale 0 per s = 0, 1, …, t−1, allora è la formula sempre nulla. Il motivo: la tabella dei C(s, j) con s, j < t è triangolare, con 1 sulla diagonale (C(s, s) = 1 e C(s, j) = 0 se j > s). Si risolve passo passo e dà tutti i coefficienti uguali a 0, **modulo qualunque numero**.

Quindi ogni orologio, per vedere la soglia, deve ricevere una formula di grado almeno t. Con t = k/2 vuol dire metà degli interruttori: la formula ha quasi tutti i termini possibili e il conto in blocco non guadagna niente. Per la porta O invece t = 1, e il vincolo non pesa: ecco perché lì gli orologi funzionano.

## Che cosa abbiamo imparato

1. **Tanti orologi piccoli, con formule simmetriche: morta**, e non per un limite della misura ma per la dimostrazione qui sopra. Vale per qualsiasi numero e taglia di orologi.
2. Resta un solo spiraglio: formule **non simmetriche** con orologi composti, come quello da 6. La dimostrazione non le copre, e nessuno sa dire se lì la soglia si possa costruire: è la domanda aperta "la maggioranza sta nei circuiti ACC?". Sappiamo solo che una costruzione, se esiste, deve rompere la simmetria.
3. Lo schema di tutta la ricerca si conferma: **vedere la soglia costa grado almeno t**, in ogni mondo che abbiamo provato (reale esatto, modulo p, tanti moduli insieme). Solo il caso probabilistico abbassa il costo (laboratorio A).

## Verificato con Lean (2 gennaio 2027)

Il lemma qui sopra è stato scritto nel linguaggio dell'assistente di dimostrazione **Lean 4** (con la libreria Mathlib) e controllato dalla macchina: [lean/Orologi.lean](../lean/Orologi.lean), progetto in [lean/orologi](../lean/orologi).

Enunciato formale: in qualunque anello commutativo R, se D < t e la somma Σ_{i ≤ D} c_i·C(s, i) vale 0 per ogni s < t, allora c_j = 0 per ogni j ≤ D. Corollario per ZMod m (un orologio a m ore).

La dimostrazione dipende solo dagli assiomi standard (`propext`, `Classical.choice`, `Quot.sound`) e non contiene passaggi lasciati in sospeso (`sorry`). È un lemma piccolo, probabilmente già noto come risultato di folklore: la novità sta nella verifica formale, prima del progetto. Per ricontrollarlo: installare Lean (elan), poi nella cartella `lean/orologi` eseguire `lake exe cache get` e `lake env lean LemmaOrologi.lean`.

## Lo spiraglio non simmetrico, chiuso in profondità 2 (2 gennaio 2027)

Riaperto con la regola della caparbietà: la dimostrazione di sopra valeva solo per le formule **simmetriche**. Una formula non simmetrica di grado basso, su un orologio composto come il 6, potrebbe riconoscere la soglia?

**No, con un lemma più forte e più semplice** ([lean/orologi/LemmaPalla.lean](../lean/orologi/LemmaPalla.lean), verificato con Lean 4 + Mathlib, solo assiomi standard). Una formula multilineare qualsiasi si scrive P(T) = Σ_{S ⊆ T} c(S). Se ha grado minore di t e vale 0 su ogni ingresso con meno di t interruttori accesi (la "palla di Hamming"), allora tutti i coefficienti sono 0, in qualunque anello commutativo. Dimostrazione: induzione sulla grandezza di S (inversione di Möbius), come una scala.

**Conseguenza.** Un circuito di profondità 2, "orologio modulo m sopra porte E", che riconosce "almeno t accesi" ha bisogno di porte E con almeno t ingressi, per ogni m e con o senza simmetria. La domanda aperta "la maggioranza sta in ACC?" riguarda quindi solo circuiti più profondi: lì la composizione di più livelli sfugge a questo argomento.

Onestà: è quasi certamente un fatto noto agli specialisti (è un'applicazione diretta dell'inversione di Möbius). Il valore sta nell'aver chiuso con un teorema verificato una strada che avevamo lasciato socchiusa.
