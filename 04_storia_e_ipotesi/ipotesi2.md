# Ipotesi 2: simmetria

Aggiornato il 27 dicembre 2026. Codice in `simmetria.py`, dati in
`simmetria.csv`, grafico in `simmetria.png`.

## L'idea in parole semplici

Nei cassetti i piccioni sono tutti uguali fra loro, e i cassetti pure. Se ho
provato "il piccione A nel cassetto 1" e non funziona, provare "il piccione B
nel cassetto 1" è la stessa prova con un altro nome. Un solver che non se ne
accorge rifà lo stesso lavoro n! volte. La regola di simmetria
(Krishnamurthy 1985) dice: dimostra un caso, dichiara che gli altri sono
uguali per simmetria, e la prova dei cassetti diventa polinomiale.

Oggetto nuovo: il **gruppo di automorfismi** della formula, cioè l'insieme
delle rinomine delle variabili che lasciano la formula identica a se stessa.
Si calcola costruendo un grafo con un nodo per letterale e uno per clausola,
e cercandone le simmetrie. È il problema dell'isomorfismo di grafi, che non
si sa risolvere in tempo polinomiale (Babai 2015: quasi-polinomiale) ma in
pratica è veloce.

Non ho scritto un rilevatore mio: CP-SAT (OR-Tools) ne ha uno dentro, usato
nelle competizioni, e non sa che cosa rappresenti la formula che riceve.
Tre livelli: 0 (spento), 2 (simmetrie usate nel pre-processamento), 4
(simmetrie usate anche durante la ricerca). Un processore solo, limite 60
secondi, istanze non etichettate.

## Risultati

### Dove la simmetria vince, vince in modo schiacciante

| n | Cassetti, livello 0 | livello 2 | livello 4 |
|---|---|---|---|
| 8 | 29.833 conflitti | 29.833 | **0** |
| 10 | 754.408 (22 s) | **0** (0,03 s) | **0** |
| 11 | oltre il limite (60 s) | **0** (0,04 s) | **0** |
| 12 | oltre il limite (60 s) | **0** (0,04 s) | **0** |

Zero conflitti vuol dire che la risposta esce dal solo pre-processamento, senza
nemmeno una scelta. È il risultato di Krishnamurthy visto in pratica: la
famiglia che ha fermato ogni nostro metodo per cinque giri cade istantaneamente
quando il solver può dire "questi due piccioni sono intercambiabili".

### Ma basta cambiare i nomi e sparisce tutto

| n | Cassetti rinominati e con metà variabili negate |
|---|---|
| 8 | 12.512 conflitti a tutti e tre i livelli, identici |
| 9 | 112.074 a tutti e tre i livelli, identici |
| 10 | 507.179 a tutti e tre i livelli, identici |
| 11, 12 | oltre il limite a tutti e tre i livelli |

I numeri sono **esattamente gli stessi** ai tre livelli: il rilevatore non
trova niente. La rinomina da sola non dovrebbe bastare (le simmetrie sono
invarianti per rinomina), ma la negazione di metà delle variabili sposta le
simmetrie dal piano "scambia variabili" al piano "scambia variabili e
cambia segno", e il rilevatore industriale, dopo il suo pre-processamento,
non le ritrova più.

Sulla maschera XOR il guadagno c'è ma è un fattore 2, non un crollo:
174.209 → 70.519 conflitti a n = 5; a n = 7 tutti e tre i livelli superano
il limite.

### Sulle altre famiglie non serve a niente

Parità (299, 638, 112.367 conflitti), casuali (806, 17.749, 83.125), regine
(risolte senza conflitti a ogni livello, sono soddisfacibili): i tre livelli
danno numeri identici o quasi. Nessuna di queste famiglie ha simmetrie
sfruttabili, ed era prevedibile: le casuali per costruzione non ne hanno,
le parità hanno simmetrie che non riducono la ricerca.

## Verdetto

- **Oggetto nuovo**: c'è, è il gruppo di automorfismi, e si calcola davvero.
- **Invariante**: le orbite del gruppo, cioè le classi di casi equivalenti.
- **Certificato per il NO**: la prova con regola di simmetria, che non è
  verificabile dai controllori DRAT standard. È un limite pratico noto: una
  prova che dice "per simmetria" richiede un formato più ricco.
- **Il limite vero**: funziona su formule scritte nella forma naturale e
  sparisce con un mascheramento banale. Lo stesso comportamento del nostro
  instradatore, misurato qui su uno strumento industriale maturo invece che
  sul nostro codice. È la porta 1 (riconoscere la struttura) vista da un'altra
  angolazione: trovare le simmetrie è un problema di isomorfismo, e
  l'isomorfismo non è invariante per i mascheramenti che cambiano
  rappresentazione.
- **Dove resta utile**: nei problemi industriali scritti da un modellatore
  umano, dove la simmetria è esplicita e voluta (pianificazione, assegnazione,
  configurazione). Lì vale moltissimo, ed è per questo che sta nei solver.

La riga di fondo: la simmetria è l'unica delle sei categorie storiche che, sui
nostri muri, produce un crollo verticale invece di un miglioramento di un
fattore costante. E anche quella si annulla con una riscrittura che un
bambino saprebbe fare.
