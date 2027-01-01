# Auto-scienziato, casi B e C, e la potatura lineare contro l'avversario (1 gennaio 2027)

Codice: [codice/avversario_lp.py](../codice/avversario_lp.py), [codice/ctw_piccolo.py](../codice/ctw_piccolo.py), [codice/nullstellensatz.py](../codice/nullstellensatz.py). Dati: [avversario_lp.csv](avversario_lp.csv).

## La potatura lineare contro l'avversario

Nel motore veloce i limiti lineari, con il risolutore che riparte dal ramo padre, davano un risparmio **crescente** con n sulle istanze casuali critiche (circa 4, 4,9 e 7 interruttori a n = 20, 24 e 28). Il verdetto di H2 ("oltre il lineare non tagliano niente") era un artefatto del modo di contare i costi. Prova decisiva: reggono nel caso peggiore?

| istanze | risparmio della potatura lineare | cresce con n? |
|---|---|---|
| casuali critiche | 2,6 (n = 20), 4,9 (n = 24), circa 7 (n = 28) | sì |
| avversario che impara (cambia un peso alla volta, n = 24) | lo abbassa a circa 4,0–4,2, poi si ferma | resta alto, ma l'avversario è debole e le stime hanno rumore di ±0,5 |
| **market split** (Cornuéjols e Dawande, costruite per battere il branch and bound con programmazione lineare) | 1,8 (n = 20), 2,3 (n = 24), 1,9 (n = 28) | **no: piatto** |

**Verdetto.** La crescita è un effetto del caso medio. Sulle istanze progettate per il caso peggiore il guadagno resta fermo a circa 2 interruttori. Il market split fu risolto in letteratura solo cambiando strumento, con i reticoli, che funzionano sulle uguaglianze come la tecnica delle rappresentazioni. La potatura lineare resta un ottimo metodo pratico, non una strada verso la garanzia che serve al metodo di Williams.

## Caso B: certificati algebrici di grado basso

Certificati del Nullstellensatz applicati **direttamente alle clausole**, modulo 2 e 3:

| famiglia (istanza piccola) | grado minimo |
|---|---|
| Conteggio modulo 3 (4 oggetti) | 3 (modulo 3), 4 (modulo 2) |
| Cassetti (4 piccioni) | oltre 5 |
| Sassolini (piramide 3) | oltre 5 |
| Ordinamento (4 elementi) | oltre 5 |

Chiuso come strada per il layer, in accordo con i limiti noti (per i cassetti il grado cresce con n: Razborov, 1998). La lezione è che il nostro cercatore di invarianti è forte perché **prima ricava equazioni da gruppi di clausole** e poi fa l'algebra di grado 1: è quel passo, non il grado, a fare la differenza.

## Caso C: i pezzi di Chen, Tal e Wang in piccolo

**Il lemma della restrizione è stretto.** Con k interruttori vivi, una soglia resta viva con frequenza circa 0,8·k/√n per le soglie regolari (pesi ±1), per qualunque numero di soglie. Per pesi irregolari (a coda pesante) circa 0,43·k/√n: **cambia la costante, non la crescita** (misurato da n = 32 a n = 256). È uno dei due lemmi che danno il 2,5, e i dati confermano che non si migliora.

**I "tipi" si vedono solo da lontano.** Il numero di tipi è circa m^(2 log n), con m ≈ n^2,5. Supera il numero di modi di fissare gli interruttori finché 5·(log₂ n)² > n, cioè fin verso **n ≈ 400**. Sotto quella taglia i tipi sembrano tutti diversi (misurato: 20.000 su 20.000 a n = 64 e m ≥ 512). La compressione che regge il loro algoritmo è reale ma asintotica: **nessun esperimento fattibile poteva farla intuire.**

**Una candidata nuova: le approssimazioni razionali.** Approssimare una maggioranza con un polinomio costa grado circa √k (il secondo lemma stretto del 2,5). Con un **rapporto di polinomi** bastano gradi logaritmici (Newman, 1964); Beigel, Reingold e Spielman (1991) lo hanno usato per le soglie. Il conto in blocco però lavora con somme e prodotti, senza divisioni. Domanda aperta: si può usare un'approssimazione razionale nel conto in blocco? Prima di investirci va cercata in letteratura.
