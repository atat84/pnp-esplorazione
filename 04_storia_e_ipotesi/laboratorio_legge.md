# Il polinomio "a sorte" può seguire una legge?

Codice: [codice/legge.py](../codice/legge.py). Dati: [legge.csv](legge.csv). Laboratorio precedente: [laboratorio_approssimati.md](laboratorio_approssimati.md).

## La domanda

Il polinomio a sorte guarda un **campione** di interruttori estratto a caso. Il metodo di Williams però vuole algoritmi **deterministici**. L'idea: scegliere i campioni con una **regola fissa**, come nella ricerca binaria, e prendere il voto di maggioranza di tutti i campioni della regola. Se, per **ogni** ingresso, sbaglia meno di un terzo dei campioni, la maggioranza è sempre giusta. L'algoritmo diventa deterministico e costa "taglia della famiglia" volte di più.

Per l'orologio a 3 ore questa sostituzione è già riuscita in letteratura (Chan e Williams, 2016). Qui la misuriamo sulle soglie (maggioranza di k interruttori).

## Tre modi di scegliere i campioni

- **A sorte**: tutti i campioni possibili. È il riferimento, calcolato esattamente.
- **Progressioni**: i campioni {a·i + b} per ogni passo a e partenza b. Due posizioni qualsiasi del campione sono indipendenti tra loro: è una legge con una garanzia matematica (disuguaglianza di Chebyshev). La famiglia ha k(k−1) campioni.
- **Passo fisso**: un interruttore ogni tot, partendo da posizioni diverse. È la legge più semplice e regolare. La famiglia ha k/r campioni.

Contro le due leggi gioca un **avversario**: cerca l'ingresso peggiore con un banco di ingressi (a caso, a blocchi, periodici, allineati alle progressioni) e poi spostando gli interruttori accesi finché l'errore cresce.

## Risultati: grado minimo

| interruttori | errore ammesso | a sorte | progressioni (campioni) | passo fisso |
|---:|---|---:|---:|---:|
| 101 | 1/3 | 39 | 39 (10.100) | 63 |
| 211 | 1/3 | 59 | 68 (44.310) | 178 |
| 401 | 1/3 | 96 | 102 (160.400) | 401: nessun guadagno |
| 101 | 1/30 | 86 | 93 (10.100) | 101: nessun guadagno |
| 211 | 1/30 | 141 | 152 (44.310) | nessun guadagno |
| 401 | 1/30 | 229 | 237 (160.400) | nessun guadagno |

**Il passo fisso si frega facilmente.** Con 401 interruttori e un campione di 40, basta accendere la prima metà di ogni periodo: ogni campione vede o tutti accesi o tutti spenti, e sbaglia il **50%** dei campioni. Una legge troppo regolare ha un punto cieco regolare, e l'avversario lo trova.

**Le progressioni tengono.** Il grado resta tra lo 0% e il 15% sopra quello della sorte, contro qualunque ingresso l'avversario abbia trovato. La famiglia ha circa k² campioni: un costo polinomiale, accettabile per il metodo.

## Che cosa abbiamo imparato

1. **Sì: il "caso" si può sostituire con una legge**, se la legge ha abbastanza indipendenza interna. Una legge semplice e regolare (passo fisso, "dimezzare") non basta; una legge con passi variabili (progressioni) sì, e costa quasi niente in grado.
2. Per errori molto piccoli, quelli che servono quando si impilano tante soglie (1/(3m)), l'indipendenza a coppie scende solo come 1/r invece che in modo esponenziale. Servirebbero leggi con più indipendenza (polinomi di grado più alto al posto di a·i + b), con famiglie più grandi ma ancora polinomiali.
3. Questo toglie un ostacolo (il caso), **non il muro**: il polinomio "a legge" ha lo stesso grado di quello a sorte, quindi regge le stesse poche soglie (laboratorio A).
4. L'avversario è una ricerca, non una dimostrazione. Per le progressioni però la garanzia c'è comunque, ed è il teorema di Chebyshev.
