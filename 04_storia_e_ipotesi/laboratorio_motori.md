# Il laboratorio dei motori (ipotesi C e F)

Preparazione: [algoritmi_limiti.md](algoritmi_limiti.md). Codice: [codice/motori.py](../codice/motori.py). Dati: [motori.csv](motori.csv).

![I quattro esperimenti](motori.png)

## Che cosa stiamo facendo, in una frase

Il metodo di Williams dimostra limiti inferiori così: *se riesco a controllare tutte le combinazioni di un circuito un po' più in fretta della forza bruta, allora quel tipo di circuito non può calcolare tutto*. Per i circuiti ACC il "più in fretta" esiste. Per i circuiti a soglia no. Abbiamo rifatto il trucco in piccolo per vedere **dove** si rompe e se un altro motore di conteggio può sostituirlo.

Nessuno di questi esperimenti dimostra qualcosa. Servono a vedere dove sta il muro e a scartare le idee che ci vanno a sbattere.

## A. Il trucco su ACC funziona

**Analogia.** Hai 10.000 lucchetti e 262.144 chiavi. Il modo ingenuo prova ogni chiave su ogni lucchetto: *chiavi per lucchetti*. Il trucco ordina le chiavi una volta sola e poi risponde per tutti i lucchetti insieme: *chiavi più lucchetti*.

| porte | ingenuo | trucco | conteggi |
|---:|---:|---:|---|
| 10 | 0,014 s | 0,004 s | identici |
| 1.000 | 1,4 s | 0,007 s | identici |
| 10.000 | 17,4 s | 0,003 s | identici |

Funziona perché ACC si può **appiattire**: dopo un teorema, il circuito diventa "una somma di tante porte E", e quella forma si conta in blocco.

## B. Perché le soglie lo rompono

Per appiattire, ogni porta va scritta come un polinomio *corto* nel mondo modulo 3.

| ingressi | "multiplo di 3" | maggioranza | soglia con pesi |
|---:|---:|---:|---:|
| 4 | 11 termini | 10 | 7 |
| 8 | 37 | 163 | 70 |
| 14 | 106 (grado sempre 2) | 8.437 | 5.189 |

"Multiplo di 3" resta di **grado 2** per qualsiasi numero di ingressi: è la formula di Fermat `1 − (somma)²`, verificata dal programma. Le soglie invece crescono verso *tutti* i termini possibili. È esattamente il teorema di Razborov e Smolensky, visto con i numeri.

## C. Altri motori: tutte le combinazioni, dalle più comuni alle più improbabili

Problema di prova: 22 interruttori e `m` soglie che devono scattare tutte. La forza bruta fa `2²² × m` passi.

| motore | idea | che fine fa |
|---|---|---|
| **Polinomi** | appiattire comunque | una soglia su 18 interruttori: 98.379 termini. **Muore**: è di nuovo l'appiattimento. |
| **Fourier** (frequenze) | scrivere la soglia come somma di onde | 95.324 frequenze su 262.144. **Muore** per lo stesso motivo. |
| **Programmazione dinamica sugli stati** | ricordare solo le somme parziali | ottima con 1 o 2 soglie; con 6 soglie **esplode**, anche con pesi piccoli. |
| **Incontro a metà strada** | dividere gli interruttori in due metà e confrontarle | il migliore dei tre, ma vedi sotto. |

L'incontro a metà strada, nei passi contati:

| soglie | forza bruta | pesi piccoli | pesi grandi | metà sinistra "utile" (su 2.048) |
|---:|---:|---:|---:|---:|
| 1 | 4,2 M | 0,006 M | 0,006 M | 1 |
| 4 | 16,8 M | 0,16 M | 0,36 M | 145 |
| 8 | 33,5 M | 1,8 M | 5,0 M | 1.673 |
| 12 | 50,3 M | 4,7 M | 5,2 M | 1.736 |

**Lettura onesta.** Con poche soglie il guadagno è enorme. Ma la colonna di destra cresce fino quasi a 2.048: quando *tutte* le metà sinistre diventano utili, il confronto equivale a provare tutte le coppie, cioè di nuovo tutte le combinazioni. In più qui un confronto tra due liste di `m` numeri conta come un passo solo: contandolo come `m` passi, con 8 soglie e pesi grandi (5,0 M × 8 = 40 M contro 33,5 M) e con 12 soglie in entrambi i casi (circa 57–62 M contro 50 M) il motore diventa **più lento** della forza bruta. È lo stesso muro dei risultati del 2013 e del 2018: si vince solo con *pochi fili*.

## D. Il cuore del trucco, e perché non sa contare

Il trucco di ACC sta tutto in un'idea: per sapere se **almeno uno** di tanti interruttori è acceso, basta fare una somma a caso modulo 3.

- tutti spenti → somma sempre 0;
- almeno uno acceso → somma diversa da 0 due volte su tre.

Ripetendo `t` volte, l'errore scende come `(1/3)ᵗ` **qualunque sia il numero di ingressi**:

| ingressi | t=1 | t=2 | t=4 | t=8 |
|---:|---:|---:|---:|---:|
| 8 | 0,163 | 0,055 | 0,007 | 0,000 |
| 512 | 0,163 | 0,053 | 0,007 | 0,000 |

Ma la stessa somma **non sa contare**: con 64 interruttori, è diversa da 0 nel 66,7% dei casi con 1 acceso, nel 66,7% con 8 e nel 66,2% con 32. Non distingue "pochi" da "metà", e una soglia è proprio quella distinzione.

## Che cosa abbiamo imparato

1. Il collo di bottiglia non è il motore di conteggio: è la **forma** che il motore riceve. Tutti i motori veloci vogliono la forma appiattita, e le soglie non ce l'hanno.
2. I motori che usano le soglie così come sono (stati, metà strada) dipendono dal **numero di soglie** e dalla **grandezza dei pesi**. È la stessa "scarsità di fili" già nota in letteratura.
3. Ipotesi C, *cambiare il motore*: **morta**, per la causa prevista nella preparazione ("se tutti gli strumenti richiedono comunque la forma a due livelli, siamo tornati all'appiattimento").
4. La domanda che resta è proprio quella aperta: **esiste un modo di "contare in blocco" che non passi da somme casuali modulo un primo?** Gli unici candidati noti sono i polinomi a soglia (ipotesi A) e le rappresentazioni a pesi piccoli, cioè proprio dove la letteratura è oggi.
