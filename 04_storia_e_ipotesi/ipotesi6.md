# Ipotesi 6: cambiare la domanda, misurare l'esponente

Aggiornato il 27 dicembre 2026. Codice in `esponente.py`, dati in
`esponente.csv`, grafico in `esponente.png`.

## L'idea in parole semplici

Tutte le altre ipotesi chiedono "polinomiale o no?". Questa chiede una cosa
più modesta e più produttiva: dato che il costo è della forma b elevato a n,
**quanto vale b?** Per 3-SAT nel caso peggiore la storia è una lenta discesa:

| Anno | Chi | Garanzia |
|---|---|---|
| sempre | forza bruta | 2ⁿ |
| 1999 | Schöning | 1,334ⁿ |
| 2005-2011 | PPSZ, Hertli | 1,308ⁿ |
| 2019 | Hansen e altri | 1,307ⁿ |

È l'unica categoria storica con successi veri su problemi NP-completi: ogni
decimale guadagnato è un articolo, e la congettura che la discesa si fermi
sopra 1 (ETH, Impagliazzo e Paturi) è uno dei pilastri della complessità
moderna.

Il metodo di Schöning è di una semplicità disarmante: parti da
un'assegnazione a caso; finché c'è una clausola falsa, scegline una e
inverti a caso una delle sue tre variabili; dopo 3n mosse, se non hai
trovato, ricomincia da capo. Nessuna intelligenza, nessuna memoria. La
garanzia 1,334ⁿ è un teorema sulla passeggiata casuale.

## Che cosa ho misurato

Non il caso peggiore, che è un teorema e non si misura, ma il **caso tipico**:
3-SAT casuale alla soglia 4,26, solo istanze soddisfacibili, da 20 a 90
variabili, 9 istanze per taglia. Due metodi: Schöning (passi) e CDCL
(conflitti). La base si stima dalla pendenza del logaritmo del lavoro
mediano.

| n | Schöning, passi mediani | CDCL, conflitti mediani |
|---|---|---|
| 20 | 338 | 3 |
| 40 | 1.618 | 6 |
| 60 | 186.296 | 27 |
| 80 | 1.292.568 (2 istanze su 9 oltre il limite) | 71 |
| 90 | oltre il limite di 3 milioni (5 su 9) | 88 |

**Base stimata: Schöning 1,113, CDCL 1,032.**

## Lettura, con tutte le cautele

1. **Non contraddice i teoremi.** Le garanzie 1,334 e 1,307 valgono nel caso
   peggiore, su istanze costruite apposta. Qui ci sono istanze casuali
   soddisfacibili, che sono il caso facile. Il numero misurato dice quanto
   il caso tipico è lontano dal caso peggiore, e la risposta è: molto.

2. **La stima di Schöning è falsata verso il basso.** A n = 90, cinque
   istanze su nove hanno superato il limite di 3 milioni di passi, quindi la
   mediana riportata è il limite stesso e il valore vero è più alto. La base
   reale è sopra 1,113; non so di quanto.

3. **Il confronto tra i due metodi è impietoso e istruttivo.** Il CDCL risolve
   a 90 variabili con 88 conflitti mediani, Schöning con milioni di passi.
   La passeggiata casuale ha la garanzia teorica migliore nel caso peggiore;
   il CDCL, che nel caso peggiore non ha nessuna garanzia migliore di 2ⁿ, nel
   caso tipico stravince. È esattamente il divario tra teoria del caso
   peggiore e pratica che rende questa categoria interessante e, insieme,
   difficile da usare per dire qualcosa su P vs NP.

4. **Non è una strada verso P = NP, e si vede dalla forma del risultato.**
   Anche prendendo per buono 1,032, resta una crescita esponenziale: a 1000
   variabili sarebbe 10 elevato a 13. E vale solo sulle istanze
   soddisfacibili casuali, cioè sul caso in cui esiste una soluzione da
   trovare. Sulle insoddisfacibili, dove bisogna dimostrare che non c'è, i
   numeri delle altre pagine di questo progetto parlano chiaro.

## Che cosa resta di utile

Questa è l'unica categoria dove un contributo è concretamente possibile per
chi non è uno specialista: non dimostrare teoremi, ma misurare bene. La
differenza tra garanzia del caso peggiore e comportamento tipico è il motivo
per cui i solver industriali funzionano su problemi che la teoria dichiara
intrattabili, ed è un fatto che vale la pena di spiegare a chi non lo sa.

Nell'articolo divulgativo questo entra come: "il caso peggiore e il caso
normale sono due mondi diversi, e la teoria parla del primo mentre tutti noi
viviamo nel secondo".
