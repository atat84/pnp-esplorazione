# Struttura contro casualità

Codice: [codice/dicotomia.py](../codice/dicotomia.py) (e, per la parte non lineare, [codice/nonlineare.py](../codice/nonlineare.py)). Dati: [dicotomia.csv](dicotomia.csv).

![L'arbitro sceglie il motore](dicotomia.png)

## L'idea

Dividere i circuiti in due casi.
- **Struttura**: le soglie si toccano poco e in modo ordinato. Allora si decompone: si va interruttore per interruttore e si ricordano solo le somme delle soglie ancora aperte.
- **Casualità**: tutto tocca tutto. Allora si usano limiti che guardano tutte le soglie insieme (la cascata con limiti combinati, laboratorio H2).

Un **arbitro** prova il motore della struttura con un budget piccolo; se esplode, ripiega sulla casualità. Il lavoro sprecato nel tentativo si conta.

Per non barare, la struttura è **nascosta**: i nomi degli interruttori sono rimescolati, e l'arbitro deve ritrovare l'ordine da solo (con l'algoritmo di Cuthill e McKee sul grafo "stessa soglia").

Controllo: su tre circuiti con 16 interruttori il motore della struttura conta le stesse soluzioni della forza bruta.

## Risultati

Interruttori risparmiati rispetto alla forza bruta furba (che si ferma alla prima soglia che non scatta).

| circuito | pesi | n=16 | n=20 | n=24 | n=28 | chi vince |
|---|---|---:|---:|---:|---:|---|
| banda | 1 | 46% | 54% | 60% | 64% | struttura, di molto |
| banda | 1000 | 52% | 59% | 64% | 67% | struttura |
| banda + 2 dense | 1 | 17% | 15% | 25% | 17% | quasi pari |
| banda + 2 dense | 1000 | 29% | 42% | 46% | 48% | struttura, di poco |
| banda + n/4 dense | 1 | 13% | 15% | 18% | 29% | quasi pari |
| banda + n/4 dense | 1000 | 21% | 31% | 44% | 34% | struttura, di poco |
| casuale denso (n^1,5) | 1 e 1000 | da −10% a 0% | da −6% a 0% | – | – | nessuno |

L'arbitro sceglie il motore giusto in 27 casi su 28. Nell'unico errore (banda + 2 dense, n = 28, pesi 1) ripiega sulla casualità e perde qualche punto.

## Che cosa abbiamo imparato

1. **Struttura: la dicotomia funziona benissimo.** Con la catena nascosta l'arbitro ritrova l'ordine e il risparmio cresce con n. È il caso "larghezza ad albero piccola", già noto come facile.
2. **Caso misto: si risparmia una frazione fissa**, con tutti e due i motori. Ma questi circuiti hanno circa n soglie, cioè sono nel regime lineare, dove un risparmio fisso è già dimostrato (2014).
3. **Casualità densa oltre il lineare: niente**, e il tentativo di struttura costa qualcosa. È esattamente il muro.
4. La dicotomia sposta il problema senza toglierlo. Il caso difficile, tante soglie dense e disordinate, resta tutto dalla parte "casualità", dove servirebbero limiti più forti.

## Un indizio per il lato "casualità"

Nella misura con i controlli **gratis** (limite ottimista, [nonlineare.py](../codice/nonlineare.py) e [cascata_lp.py](../codice/cascata_lp.py)), il primo gradino non lineare (Sherali e Adams, livello 1) su n^1,5 soglie dense dà:

| n | 14 | 16 | 18 | 20 |
|---|---:|---:|---:|---:|
| interruttori risparmiati | 2,7 (19%) | 4,5 (28%) | 6,5 (36%) | 7,9 (40%) |

Con il costo vero dei controlli il risparmio sparisce a queste taglie, perché ogni controllo costa decine di migliaia di operazioni. Ma la frazione cresce con n, e un costo polinomiale prima o poi perde contro un guadagno esponenziale. È l'unico segnale positivo oltre il lineare in tutta questa serie. Due avvertenze:
- le istanze sono casuali: per questi metodi la teoria conosce istanze costruite apposta che richiedono sforzo esponenziale;
- con n² soglie la misura è limitata da un tetto di calcolo che salta molti controlli.
