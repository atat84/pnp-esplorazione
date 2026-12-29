# Il laboratorio dei polinomi approssimati (ipotesi A)

Preparazione: [algoritmi_limiti.md](algoritmi_limiti.md). Codice: [codice/approssimati.py](../codice/approssimati.py). Dati: [approssimati.csv](approssimati.csv).

![I tre esperimenti](approssimati.png)

## L'idea

Il trucco di ACC vuole ogni porta scritta come una formula corta (un polinomio di grado basso). Una soglia scritta *esattamente* ha grado pieno. Ma l'algoritmo non deve essere perfetto: forse basta una formula che **sbaglia di poco**, e poi si arrotonda.

## 1. Polinomio fisso: non basta

Un polinomio che deve sbagliare meno di 1/3 su **ogni** ingresso:

| ingressi | maggioranza | porta O |
|---:|---:|---:|
| 81 | 21 | 6 |
| 289 | 73 | 12 |

Per la porta O basta circa la radice di k. Per la maggioranza il grado cresce come k (circa k/4): approssimare fa risparmiare un fattore 4, non di più. È un teorema noto (Paturi, 1992) e il laboratorio lo ritrova.

**Correzione onesta:** all'inizio avevo detto che la radice di k bastasse anche per la maggioranza. Era sbagliato: vale solo per la versione a sorte, qui sotto.

## 2. Polinomio a sorte: meglio, ma lentamente

Si estrae a caso un polinomio che, su ogni ingresso, è giusto con alta probabilità. Quando è giusto dà esattamente 0 o 1. La costruzione: si guarda un campione degli interruttori. Se la stima è lontana dalla soglia si risponde subito, altrimenti si usa una formula esatta solo vicino alla soglia. La decisione presa sul campione viene approssimata a sua volta nello stesso modo (ricorsione).

| ingressi | fisso (≈ k/4) | a sorte, un livello | a sorte, ricorsivo | radice di k |
|---:|---:|---:|---:|---:|
| 400 | 100 | 150 | 144 | 20 |
| 1.600 | 400 | 402 | 336 | 40 |
| 6.400 | 1.600 | 997 | 750 | 80 |

- Un livello: il grado cresce come k^0,68 (la teoria dice k^2/3). ✓
- Ricorsivo: k^0,63 nella nostra costruzione. La letteratura arriva a k^0,5 (Alman, Chan e Williams, 2016) con una costruzione più fine.
- Il polinomio a sorte batte quello fisso solo sopra circa mille ingressi.

## 3. Impilare due livelli: gli errori si sommano

Circuito con 9 maggioranze da 13 ingressi e sopra una maggioranza, controllato su tutti i 1.048.576 ingressi:

| versione | grado | ingressi sbagliati |
|---|---:|---:|
| ingenua (errore 1/3 sotto e sopra) | 15 | **320.264** |
| porte di sotto più precise | 39 | 0 |
| e porta di sopra robusta | 65 | 0 |

Gli errori piccoli di sotto diventano grandi sopra: con la versione ingenua un ingresso su tre è sbagliato. Per rimediare, le porte di sotto devono diventare così precise che qui sono già esatte (grado 13 su 13 ingressi). Con i polinomi a sorte il problema è più mite, perché quando sono giusti danno esattamente 0 o 1: basta che ogni porta di sotto sbagli meno di 1/(3m).

## 4. Il conto: fino a quante soglie conviene

Il trucco paga se il polinomio finale ha al massimo circa 2^(0,31 n) termini: sotto quella taglia la moltiplicazione veloce di matrici lo valuta su tutti gli ingressi in tempo quasi 2^n. Porte di sotto che leggono tutte le n variabili:

| variabili | due livelli, legge misurata | due livelli, legge ideale (radice di k) |
|---:|---:|---:|
| 10.000 | 0 soglie | 0 soglie |
| 1.000.000 | 2 soglie | 3 soglie |

È una stima, non un teorema: dipende molto dalla costante della costruzione, e circuiti con porte da pochi ingressi vanno meglio. La direzione però è chiara: **si vince solo con pochissime soglie.**

## Che cosa abbiamo imparato

1. **Ipotesi A, versione "polinomio fisso": morta.** Il grado resta proporzionale a k.
2. **Versione "a sorte": viva ma ferita.** È l'unico mondo in cui vedere una soglia costa meno di t (radice di k invece di k). Impilando livelli però il grado si moltiplica, e il conto torna a reggere solo poche soglie. È lo stesso muro dei pochi fili, raggiunto da un'altra strada.
3. Lo spiraglio che resta: **mettere in cascata** le restrizioni casuali (che spengono molte soglie) e i polinomi a sorte (che costano poco su quelle rimaste). È il laboratorio H.
