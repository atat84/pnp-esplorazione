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

## Il prezzo vero dei limiti non lineari

Codice: [codice/costo_sa.py](../codice/costo_sa.py) e la versione mirata in [codice/cascata_lp.py](../codice/cascata_lp.py). Dati: [costo_sa.csv](costo_sa.csv).

**Renderli più economici.** Due accorgimenti:
- **controllo mirato:** i vincoli si moltiplicano solo per i 3 interruttori liberi più pesanti, invece che per tutti. È un sottoinsieme dei vincoli del livello 1, quindi resta valido. A n = 18 taglia quasi quanto quello pieno (risparmio ottimista 5,7 contro 7,2) con circa un terzo del costo;
- **solo se conviene:** si controlla un ramo solo se il lavoro che può salvare supera il prezzo.

Con il prezzo vero, a n = 18, il risparmio resta zero. Conviene controllare solo i rami con almeno 15 interruttori liberi, e lì nessun limite taglia ancora.

**A che n il guadagno supera il prezzo?** A profondità fissa in proporzione (ρ·n interruttori fissati), su rami presi a caso, misuriamo quanto si taglia e il rapporto "valore del taglio / prezzo". Tre istanze per punto, n^1,5 soglie dense.

| n | pesi 1, ρ = 0,5: quota tagliata | rapporto (log2) | pesi 1000, ρ = 0,5: quota tagliata | rapporto (log2) |
|---:|---:|---:|---:|---:|
| 14 | 38% | −5,6 | 90% | −5,2 |
| 16 | 62% | −4,7 | 98% | −4,5 |
| 18 | 80% | −4,0 | 89% | −4,1 |
| 20 | 94% | −3,3 | 91% | −3,4 |
| 22 | 26% | −3,6 | 84% | −2,8 |
| 24 | 30% | −2,8 | 80% | −2,1 |

Il rapporto sale di circa 0,25–0,3 per ogni interruttore in più. Estrapolando in linea retta, il pareggio sarebbe tra **n ≈ 29 e n ≈ 35**.

**Ma la quota tagliata a profondità fissa cala con n** (con pesi piccoli crolla dopo n = 20; con pesi grandi scende piano). Il taglio si sposta più in profondità, dove ogni ramo salvato vale meno. È ciò che la teoria prevede per un livello fisso della scala di Sherali e Adams sulle istanze casuali: per tenere il passo serve un livello che cresce con n, e il prezzo cresce con il livello.

**Verdetto: ferita.** Il segnale c'è, ma l'estrapolazione è probabilmente ottimista e la curva potrebbe piegarsi prima del pareggio. Per saperlo bisognerebbe arrivare a n ≈ 30–35 con il calcolo vero, oltre ciò che il nostro codice in Python regge oggi. Servirebbe un motore scritto in un linguaggio veloce, con un risolutore lineare che riparta dalla soluzione del ramo padre.
