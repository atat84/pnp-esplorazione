# Lo scopritore: una pipeline che esplora da sola

Codice: [codice/scopritore.py](../codice/scopritore.py). Registri delle prove dimostrative: [scopritore_certificati.json](scopritore_certificati.json), [scopritore_algoritmi.json](scopritore_algoritmi.json).

## Come funziona

1. **Registro delle strade:** ogni tentativo ha una ricetta, i genitori, i risultati, lo stato (viva, morta, da valutare) e la generazione. Si salva dopo ogni valutazione, quindi si può fermare e riprendere.
2. **Novità:** da ogni strada viva nascono varianti e incroci, e una ricetta già provata non si riprova mai.
3. **Giudice automatico:** dà un punteggio a ogni strada.
4. **Selezione e morte:** le migliori restano vive; le altre, se per due generazioni non migliorano, muoiono.

## I due terreni

| terreno | ricetta | giudice | che cosa può scoprire |
|---|---|---|---|
| **certificati** | normalizzatori (quali, in che ordine) + generatore | **esatto**: lunghezza del certificato verificato | certificati più corti: fatti verificabili |
| **algoritmi** | preparazione del circuito + tipo di potatura | risparmio nel **caso peggiore** e sua crescita con n, contro un **avversario** che modifica le istanze | ricette che reggono anche sulle istanze costruite per metterle in difficoltà |

## Le prove dimostrative (1 gennaio 2027)

**Certificati** (3 generazioni, 17 strade): la migliore è "accoppiamento + generatore dei cassetti" (cassetti 672, scacchiera 305, cassetti su grafo 1.211 lemmi). Due limiti di progetto emersi subito:
- si chiedeva **una sola ricetta per tutte le famiglie**, e nessuna sa fare parità e cassetti insieme;
- lo **spazio è piccolo**: si esaurisce in poche generazioni e ritrova solo combinazioni note.

**Algoritmi** (3 generazioni, 14 strade, con avversario): la migliore è "riordina + controlli singoli", con un risparmio nel caso peggiore di 0,14–0,21 interruttori a n = 16–18, in crescita di circa 0,09 per interruttore. L'avversario abbassa a ogni giro il risparmio della migliore (a n = 18: 0,55 → 0,43 → 0,36). I limiti lineari e mirati sono sempre negativi a queste taglie.

## Che cosa serve per farlo lavorare sul serio

- **Certificati:** cercare la ricetta migliore **per ogni famiglia**, e allargare lo spazio **dentro** i generatori: ordine delle variabili nelle catene di Gauss, ordine delle fusioni, quali equazioni combinare (trovare la combinazione con meno equazioni è un problema di ottimizzazione vero). Qui un miglioramento è verificabile.
- **Algoritmi:** ingredienti più ricchi (restrizioni guidate dai pesi, come nel lemma di regolarità; conteggi algebrici sulle soglie rimaste; gli ingredienti di Chen, Tal e Wang dopo averli letti) e un motore più veloce per arrivare a n abbastanza grande da vedere un risparmio di n^δ.

## Prima corsa vera sui certificati, per famiglia (1 gennaio 2027)

Manopole aggiunte dentro i generatori (senza toccarne la correttezza): ordine delle equazioni e delle fusioni e ordine delle variabili nelle catene (Gauss modulo 2), ordine dei blocchi (Gauss modulo q), equazioni privilegiate (cercatore di invarianti). Sette famiglie, 8 generazioni, 55 strade ciascuna.

| famiglia | miglior seme | migliore trovato |
|---|---:|---:|
| Parità su grafo grado 4 | 64 termini (invarianti) | 64 |
| Parità su grafo grado 4 (24) | 96 | 96 |
| Urquhart 5×5 | 100 | 100 |
| Scacchiera mutilata 8 | 216 | 216 |
| Conteggio modulo 3 | 105 | 105 |
| Cassetti densi 7 | 672 lemmi (generatore dei cassetti) | 672 |
| Cassetti su grafo grado 5 | 1.780 | 1.780 |

**Nessun miglioramento, e il motivo è istruttivo.** Dove c'è un invariante, il certificato è già il più corto possibile in quel formato: per la parità su un grafo connesso servono tutte le equazioni dei vertici. L'ordine dei blocchi di Gauss modulo q non cambia la lunghezza (il lavoro di ogni blocco dipende solo da quali oggetti tocca). Il generatore dei cassetti non ha manopole. Lo scopritore ricombina gli ingredienti che ha: per trovare qualcosa di nuovo servono **ingredienti nuovi**.

Il candidato più promettente per i cassetti è un **certificato di Farkas su vincoli di cricca**: dalle clausole "al massimo uno" si riconoscono le cricche (ogni cassetto contiene al più un piccione), e la somma dei vincoli dà n + 1 ≤ n, una contraddizione verificabile con pochi conti. È un invariante lineare **su disuguaglianze**, parente dei piani di taglio.
