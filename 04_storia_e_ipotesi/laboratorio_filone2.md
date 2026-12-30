# Le idee per l'appiattimento delle soglie, ripensate per il filone 2

Il filone 2 chiede: per circuiti fatti di **soglie**, esiste un modo **garantito** di rispondere "c'è un ingresso che le fa scattare tutte?" più in fretta della forza bruta? Un guadagno così darebbe nuovi limiti inferiori, con il metodo di Williams.

Qui raccolgo tutte le idee proposte per questo scopo: che cosa vorrebbero dire per le soglie, che cosa abbiamo misurato, il verdetto. Codice nuovo: [codice/pipeline_soglie.py](../codice/pipeline_soglie.py), [codice/strumenti_soglie.py](../codice/strumenti_soglie.py).

## Il quadro di tutte le idee

| idea | sulle soglie vuol dire | misurato in | verdetto |
|---|---|---|---|
| Fourier | ogni soglia come poche onde | [semplificazioni](laboratorio_semplificazioni.md) | comprime in media, cieca sull'ago nel pagliaio |
| PCA / SVD | poche direzioni nei pesi | [semplificazioni](laboratorio_semplificazioni.md) | soglie dense: nessuna riduzione |
| Geometria delle celle | contare per cella | [semplificazioni](laboratorio_semplificazioni.md) | oltre il lineare, una cella per ingresso |
| k-means | raggruppare soglie simili | [semplificazioni](laboratorio_semplificazioni.md) | soglie dense: nessun gruppo |
| Statistica sufficiente / bisimulazione | ricordare solo il necessario | [semplificazioni](laboratorio_semplificazioni.md) | la minima esiste ma costa quanto risolvere |
| Abstract interpretation | intervalli, poliedri, livelli più fini | [cascata](laboratorio_cascata.md), [struttura](laboratorio_struttura.md) | ciechi con margine negativo |
| Grafi, clustering, programmazione dinamica | decomporre | [struttura contro casualità](laboratorio_struttura.md) | vince solo con struttura |
| Invarianti / omomorfismi | orologi modulo p | [orologi](laboratorio_orologi.md) | dimostrato: grado almeno t con formule simmetriche |
| Emergenza, propagazione di messaggi | trovare soluzioni | [percettrone](laboratorio_percettrone.md) | in media, senza garanzia |
| Minima descrizione, Kolmogorov | testimoni comprimibili | teoria | è già il lemma di Williams |
| **Pipeline della struttura nascosta** | trasformare il circuito finché la struttura emerge | **qui, parte 1** | trova tutta la struttura nascosta; sul denso casuale niente |
| **Rinormalizzazione** | fondere interruttori gemelli | **qui, parte 1** | esatta solo se le colonne di pesi coincidono |
| **Compressed sensing** | ricostruire una soluzione con pochi conti | **qui, parte 2** | funziona con uguaglianze o soluzioni sparse; il nostro caso non è nessuno dei due |
| **Sistemi dinamici** | un risolutore continuo | **qui, parte 3** | regge meglio della ricerca locale vicino alla zona difficile, ma solo in media |
| **Apprendimento** | imparare il circuito da esempi | **qui, parte 4** | più soglie, più esempi servono; nel caso peggiore si crede impossibile |
| Criticalità auto-organizzata | dove sta l'istanza rispetto alla soglia | – | strumento di diagnosi, non di soluzione |

## 1. La pipeline di appiattimento sui circuiti

Lo stesso schema della [pipeline per le formule](laboratorio_pipeline.md), sulla matrice dei pesi W (una riga per soglia, una colonna per interruttore):
- **trasformazioni:** polarità (x → 1 − x), normalizzazione delle righe (divisione per il massimo comun divisore), **aggregazione** (soglie con gli stessi pesi: basta la più severa), **rinormalizzazione** (interruttori con la stessa colonna di pesi diventano un blocco che conta quanti sono accesi), riordino;
- **controllo:** ogni trasformazione conserva esattamente il numero di soluzioni (verificato su tre tipi di circuito offuscato: 36, 1.951 e 504 soluzioni prima e dopo).

| circuito nascosto | offuscamento più forte | prima | dopo | percorso |
|---|---|---|---|---|
| banda | permuta, nega, scala, soglie ridondanti | 34 soglie × 20 | 17 × 20 | aggrega soglie |
| 4 prototipi di soglia | idem | 120 soglie × 20 | 19 × 20 | aggrega soglie |
| interruttori gemelli (a gruppi di 4) | idem | 80 soglie × 20 | 40 × 9 | aggrega → riordina → rinormalizza |
| **denso casuale (controllo)** | idem | 178 soglie × 20 | 89 × 20 (solo le copie aggiunte) | nient'altro |

La pipeline toglie tutta la struttura nascosta: da 120 soglie a 19, da 20 interruttori a 9. Sul denso casuale toglie solo le copie che avevamo aggiunto noi, e poi si ferma. Il guadagno in lavoro, a n = 16–20, è modesto (da 3 a 4 interruttori risparmiati nel caso dei prototipi), perché a queste taglie la forza bruta furba costa già poco. Però un circuito ridotto a 4 soglie si conta in tempo polinomiale, tenendo le 4 somme parziali.

Limite onesto: con gli interruttori gemelli negati a caso, la rinormalizzazione trova 8–10 blocchi invece di 4, perché la ricerca golosa non applica la polarità prima. È un limite della ricerca, non dell'idea.

## 2. Compressed sensing

Una soluzione nascosta con k interruttori accesi su 100. Il circuito contiene, per ogni "misura" w·x = w·x*, due soglie (≥ e ≤). La programmazione lineare minimizza la somma degli x.

| accesi k \ misure | 10 | 20 | 40 | 60 | 80 | 100 |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 7 | 10 | 10 | 10 | 10 | 10 |
| 10 | 0 | 0 | 10 | 10 | 10 | 10 |
| 20 | 0 | 0 | 8 | 10 | 10 | 10 |
| 50 | 0 | 0 | 0 | 10 | 10 | 10 |

(ricostruzioni esatte su 10). Con soluzioni **sparse** bastano poche misure, come dice la teoria. Con circa n/2 misure si ricostruisce qualunque soluzione 0/1, anche densa: è la transizione di fase del cubo (Donoho e Tanner).

Ma qui ogni misura è un'**uguaglianza**, cioè due soglie strette che si fronteggiano: un circuito molto speciale, con margine "infinito" in tutte e due le direzioni. Le nostre istanze difficili hanno soglie con margine negativo e soluzioni senza sparsità, quindi il compressed sensing non si applica.

## 3. Sistema dinamico

Risolutore analogico alla Ercsey-Ravasz e Toroczkai: interruttori continui, energia che pesa le soglie violate, pesi che crescono in modo esponenziale sulle soglie violate.

**Prima versione: fallita**, 0 istanze risolte su 10. Si fermava nel punto "tutti a metà", che con margine zero soddisfa già tutte le soglie in modo frazionario, quindi la forza era nulla. È di nuovo il fenomeno del margine. Correzione: un margine durante la dinamica e una piccola spinta verso ±1.

| α | n | dinamico (risolte su 10) | ricerca locale (risolte su 10) |
|---:|---:|---:|---:|
| 0,5 | 40 – 160 | 10 | 10 |
| 0,7 | 80 | 7 | 10 |
| 0,7 | 120 | 8 | 7 |
| 0,7 | 160 | **7** | **2** |

Vicino alla zona difficile e con n grande il sistema dinamico regge meglio. Un suo passo però costa circa m·n operazioni, contro circa m per un giro della ricerca locale. E resta un metodo **in media**: trova soluzioni, non dimostra che non ce ne sono.

## 4. Apprendimento

Imparare "tutte le m soglie scattano" (tarato per accendersi metà delle volte, n = 30) con una piccola rete neurale:

| soglie m | 100 esempi | 1.000 esempi | 10.000 esempi |
|---:|---:|---:|---:|
| 1 | 80% | 99% | 100% |
| 4 | 67% | 84% | 96% |
| 16 | 63% | 68% | 81% |

Più soglie ci sono, più esempi servono. Il collegamento con il filone 2 è un teorema: un algoritmo che **impara** in fretta i circuiti a soglia darebbe limiti inferiori contro di loro (Fortnow e Klivans, 2009). Ma si crede che i circuiti a soglia sappiano calcolare funzioni pseudocasuali (Naor e Reingold), e allora impararli nel caso peggiore sarebbe impossibile. Le nostre istanze casuali si imparano in media: non dice niente sul caso peggiore.

## Il bilancio

Ogni idea ha trovato il suo posto, e lo schema è sempre lo stesso:
1. **dove c'è struttura** (banda, prototipi, gemelli, soluzioni sparse, uguaglianze), gli strumenti la trovano e la usano;
2. **dove il problema ha margine positivo**, i metodi convessi funzionano;
3. **nel caso difficile** (soglie dense, nessuna struttura, margine negativo, zona critica) nessuno strumento dà una garanzia. Quelli che funzionano in media (messaggi, ricerca locale, sistema dinamico, apprendimento) trovano soluzioni o imparano il comportamento tipico, ma il metodo di Williams vuole il caso peggiore.

Il risultato di questo lavoro è la **mappa**: per ogni idea, dove vince e dove si ferma, con codice e dati. Il muro è sempre nello stesso posto.
