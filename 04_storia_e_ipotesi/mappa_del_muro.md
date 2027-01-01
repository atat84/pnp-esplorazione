# La mappa del muro

Bozza di base per il prossimo articolo. Raccoglie i laboratori del 29 e 30 dicembre 2026 sul filone 2: algoritmi più veloci della forza bruta per circuiti a soglia, che con il metodo di Williams darebbero nuovi limiti inferiori.

## In una frase

Una ventina di idee diverse, provate in laboratorio, si fermano **sempre nello stesso punto**: soglie **dense**, **nessuna struttura**, **margine negativo**, **zona critica**. Ognuna vince altrove, e ognuna si ferma lì.

## Le quattro caratteristiche del muro

| caratteristica | che cosa vuol dire | perché ferma i metodi |
|---|---|---|
| **Soglie dense** | ogni soglia legge (quasi) tutti gli interruttori | niente da decomporre: la mappa vincoli × interruttori non ha caselle vuote |
| **Nessuna struttura** | pesi casuali: nessuna banda, nessun gruppo, nessuna ripetizione, nessuna simmetria | tutti i rilevatori (riordini, SVD, k-means, Fourier, simmetrie, comprimibilità) non trovano niente |
| **Margine negativo** | ogni soglia da sola è facile (scatta quasi sempre) | il punto frazionario "tutti a metà" le soddisfa tutte: ogni metodo convesso (frazioni, poliedri, somme di quadrati, spettrale) è cieco per costruzione |
| **Zona critica** | circa una soluzione attesa | si cerca un ago: i metodi "in media" (Fourier, apprendimento, propagazione di messaggi) non lo vedono, i metodi a piccoli passi si scontrano con il vuoto di sovrapposizione |

## Dove vince e dove si ferma ogni idea

| idea | dove vince | dove si ferma | laboratorio |
|---|---|---|---|
| Trucco di ACC (orologio modulo 3) | circuiti ACC: 17 s contro 0,003 s | soglie: per vedere "almeno t" serve grado almeno t | [motori](laboratorio_motori.md) |
| Tanti orologi (modulo composto) | porta O: grado k^(1/r) | soglie: grado almeno t, **dimostrato** per le formule simmetriche | [orologi](laboratorio_orologi.md) |
| Polinomi approssimati | a sorte: grado verso la radice di k | impilando livelli regge poche soglie | [approssimati](laboratorio_approssimati.md) |
| Il caso con una legge | le progressioni sostituiscono la sorte quasi gratis | non abbassa il grado | [legge](laboratorio_legge.md) |
| Cascata (fissa, butta, spegni) | pochi fili: fino al 72% | oltre il lineare: zero | [cascata](laboratorio_cascata.md) |
| Limiti combinati (frazioni) | regime lineare: dal 5% al 15% | margine negativo: "tutti a metà" accontenta tutte | [cascata](laboratorio_cascata.md) |
| Limiti non lineari (Sherali e Adams) | risparmio ottimista che cresce con n | col prezzo vero: intorno a zero fino a n = 24 (misura in corso) | [struttura](laboratorio_struttura.md) |
| Struttura contro casualità | struttura nascosta ritrovata: 64–67% | caso denso: niente | [struttura](laboratorio_struttura.md) |
| Fourier, SVD, celle, k-means | struttura, comportamento medio | caso denso critico | [semplificazioni](laboratorio_semplificazioni.md) |
| Statistica sufficiente, bisimulazione | – | la statistica minima esiste ma costa quanto risolvere | [semplificazioni](laboratorio_semplificazioni.md) |
| Percettrone: lineare, somme di quadrati, spettrale | margine positivo: refutano quasi alla soglia vera | margine ≤ 0: ciechi | [percettrone](laboratorio_percettrone.md) |
| Pipeline di appiattimento | toglie la struttura nascosta (da 120 soglie a 19) | sul denso casuale: niente | [filone 2](laboratorio_filone2.md) |
| Compressed sensing | soluzioni sparse, uguaglianze | disuguaglianze con margine negativo | [filone 2](laboratorio_filone2.md) |
| Sistema dinamico, ricerca locale, messaggi | in media trovano le soluzioni | nessuna garanzia, non dimostrano impossibilità | [filone 2](laboratorio_filone2.md), [percettrone](laboratorio_percettrone.md) |
| Apprendimento | poche soglie | molte soglie; nel caso peggiore si crede impossibile | [filone 2](laboratorio_filone2.md) |

## Due correzioni importanti dalla letteratura

**1. Il muro, nel 2026, si è mosso.** Chen, Tal e Wang (STOC 2026) hanno dimostrato che esiste una funzione che richiede circa n^2,5 porte nei circuiti a soglia di profondità 2 (THR∘THR). È oltre il lineare, la zona dove si fermavano i nostri laboratori. Lo hanno fatto con il metodo di Williams: un algoritmo che stima quanti ingressi accendono lo XOR di due circuiti di questo tipo in circa 2^(n − n^Ω(ε)) passi. Nag (agosto 2026) ha esteso il risultato ai fili, fino a circa n^3,5. Prima, i limiti per THR∘THR si fermavano sotto le n² porte (Tamaki; Alman, Chan e Williams, 2016; Kane e Williams, 2016).

**2. Il bersaglio era più basso di quello che inseguivamo.** Al metodo di Williams non serve risparmiare una **frazione** degli interruttori (2^((1−s)n)): basta 2^(n − n^δ), un risparmio che cresce come una potenza piccola di n. Le nostre percentuali misuravano un bersaglio molto più ambizioso. A taglie piccole (n ≤ 40) un risparmio di n^δ interruttori non si distingue da zero. Quindi i nostri esperimenti dicono dove **non** c'è un risparmio grande e facile, non che un risparmio piccolo sia impossibile. Chen, Tal e Wang lo hanno appena trovato.

## Come ci sono riusciti davvero (letto sull'articolo, 1 gennaio 2027)

Dall'articolo di Chen, Tal e Wang (sezioni 2, 4, 5). Teorema 1.2: un algoritmo **deterministico** che stima la probabilità di accensione dello XOR di due circuiti THR∘THR con O(n^(2,5−ε)) porte, in tempo O(2^(n − n^Ω(ε))). Basta questo, con il metodo di Williams (nella versione di Chen e Williams 2019, Bathie e Williams 2024), per il limite inferiore.

1. **Restrizione casuale** (lemma 4.1, da Kane e Williams 2016): con k interruttori lasciati vivi e gli altri fissati a caso, una soglia resta non costante con probabilità O(k/√n). Con k = n^(ε/10), da n^(2,5−ε) soglie ne restano vive meno di n^(2−ε/2) per quasi tutte le scelte degli interruttori fissati.
2. **Polinomio a sorte per la porta simmetrica in cima** (Alman e Williams 2015, reso deterministico in Alman, Chan e Williams 2016): campione a caso di metà degli ingressi, stima della somma, polinomio esatto in una finestra larga circa √m; grado circa √(soglie vive), che deve restare sotto n. È la costruzione del nostro [laboratorio A](laboratorio_approssimati.md).
3. **Conto in blocco con amplificazione del modulo** (Williams 2011): si somma sugli interruttori vivi dentro il polinomio (con i polinomi di Toda che amplificano il modulo, gli stessi del nostro generatore modulo q) e si valuta il polinomio su tutte le 2^(n − k) scelte degli altri insieme.
4. **L'idea nuova: i "tipi".** Per ogni scelta degli interruttori fissati il circuito rimasto è diverso (2^(n−k) circuiti). Ma le uscite delle soglie vive stanno in un sottocubo, e per tutti i sottocubi di quella dimensione bastano **quasi-polinomialmente pochi** polinomi, scelti con un piccolo "suggerimento" (lemma 5.1). Si calcolano una volta e si consultano come una tabella.
5. La soglia in cima si scrive come somma approssimata di poche porte simmetriche, e il caso THR∘THR si riduce a quello SYM∘THR.

**Da dove viene 2,5.** 2 è il vecchio muro: il grado √(soglie) del polinomio deve restare sotto n. Il mezzo in più viene dalla restrizione, che lascia vive solo una frazione k/√n delle soglie. Per la maggioranza quella frazione non si può migliorare: una soglia con pesi uguali resta indecisa fino quasi alla fine, come avevamo visto nella cascata. Per andare oltre n^2,5 con questo metodo servirebbe un ingrediente nuovo.

**Il confronto con i nostri laboratori.** I pezzi 1, 2 e 3 li avevamo costruiti e misurati, ma separati, e con l'obiettivo sbagliato (una frazione degli interruttori invece di n^δ). Il pezzo 4 ci mancava: è l'idea che non esce da un esperimento a n = 30. La ricostruzione scritta il 30 dicembre (restrizioni e "struttura contro casualità" dentro le soglie) era giusta per il pezzo 1, non per il resto: l'articolo non usa un lemma di regolarità esplicito.

## Come si affrontano, in letteratura, problemi con queste caratteristiche

### Casi di successo

| problema | caratteristiche | che cosa ha funzionato | risultato |
|---|---|---|---|
| **THR∘THR, circuiti a soglia di profondità 2** | dense, oltre il lineare, caso peggiore | metodo di Williams con un algoritmo nuovo per lo XOR di due circuiti (Chen, Tal e Wang, 2026) | limite di circa n^2,5 porte, poi n^3,5 fili (Nag) |
| **Zaino (subset sum) a densità 1** | un vincolo denso, nessuna struttura, zona critica (soluzione circa unica) | **tecnica delle rappresentazioni**: ogni soluzione si scrive in tantissimi modi come somma di due mezze soluzioni, e se ne cerca una sola (Howgrave-Graham e Joux, 2010; Becker, Coron e Joux, 2011) | da 2^(n/2) a circa 2^(0,291 n): esponenziale, ma molto meglio dell'incontro a metà strada |
| **Decodifica di codici lineari casuali** | equazioni dense modulo 2 con vincolo di peso, nessuna struttura, zona critica | la stessa tecnica delle rappresentazioni, con il trucco "1+1=0" (Becker, Joux, May e Meurer, 2012) | esponente da 0,0556 a 0,0494 |
| **"Market split"** (Cornuéjols e Dawande) | sistemi densi di uguaglianze 0/1, studiati apposta per essere duri per il branch and bound | **riduzione di base dei reticoli** (Aardal, Bixby, Hurkens e Lenstra, 2000); oggi enumerazione su reticolo e Schroeppel-Shamir su GPU | da 6×50 a 7×60 nel 2000; fino a 11 equazioni con le GPU |
| **0-1 ILP con c·n vincoli** | vincoli densi, regime lineare | riduzione alla "dominanza di vettori" (Impagliazzo, Lovett, Paturi e Schneider, 2014) | 2^((1 − poly(1/c)) n): risparmio fisso, come misurato nei nostri laboratori |
| **Discrepanza** (colorare ±1 contro insiemi densi) | denso, caso peggiore, esistenza dimostrata solo con argomenti non costruttivi | **cammini casuali vincolati e programmazione semidefinita** (Bansal, 2010; Lovett e Meka, 2012) | la colorazione di Spencer diventa calcolabile in tempo polinomiale |
| **Percettrone binario asimmetrico** | il nostro problema, κ = 0 | algoritmi di discrepanza (Li, Schramm e Zhou, 2025) | trovano soluzioni fino a densità α ≤ 0,1 (prima 0,005), lontano dalla capacità ≈ 0,83 |
| **Percettrone a margine negativo, sfera** | margine negativo | programmazione lineare (Montanari, Zhong e Zhou, 2021) | funziona, ma resta un buco tra la soglia della programmazione lineare e quella vera |

### Gli strumenti che spiegano dove ci si ferma

- **Proprietà del vuoto di sovrapposizione** (Gamarnik e altri): quando le soluzioni sono isolate e separate da vuoti, gli algoritmi stabili e quelli "in linea" non possono trovarle. Per il percettrone binario simmetrico la soglia del vuoto coincide, quasi, con quella degli algoritmi migliori (Gamarnik, Kızıldağ, Perkins e Xu, 2022); e un lavoro di novembre 2026 mostra che gli algoritmi in linea trovano soluzioni isolate con probabilità che tende a zero.
- **Polinomi di grado basso** (Kunisky, Wein e Bandeira; Gamarnik, Jagannath e Wein, 2020; rassegna di Wein, 2025): prevedono quali problemi casuali sono difficili per tutti gli algoritmi "di grado basso", che comprendono propagazione di messaggi e metodi spettrali.
- **Somme di quadrati sullo zaino** (Grigoriev, 2001; ottimalità di Lee, Prakash, de Wolf e Yuen): per dimostrare che uno zaino non ha soluzione, le somme di quadrati hanno bisogno di grado alto. È la versione teorica della cecità misurata nel laboratorio del percettrone.

### Che cosa se ne ricava per noi

1. **I successi veri sul caso denso, senza struttura e critico sono esponenziali**, non polinomiali: la tecnica delle rappresentazioni migliora l'esponente, i reticoli sfruttano la struttura aritmetica (uguaglianze, interi). Non c'è un caso noto di problema NP-difficile così che diventi facile.
2. **Il metodo di Williams non chiede di più.** Gli basta un risparmio piccolo, 2^(n − n^δ), nel caso peggiore. È quello che Chen, Tal e Wang hanno ottenuto per THR∘THR nel 2026. La strada sperimentale più sensata per noi è quindi **cercare risparmi piccoli che crescono con n**, non percentuali fisse, e capire su quale sottoproblema (lo XOR di due circuiti) si appoggia il loro algoritmo.
3. **Due tecniche che non abbiamo provato e che attaccano proprio il caso denso critico:** la tecnica delle rappresentazioni, generalizzata da un vincolo (zaino) a molte soglie, e la riduzione con i reticoli quando i pesi sono interi. Sono le candidate naturali per i prossimi laboratori.

## Fonti

- Chen, Tal, Wang, *Super-quadratic Lower Bounds for Depth-2 Linear Threshold Circuits*, ECCC TR26-039 / STOC 2026: <https://eccc.weizmann.ac.il/report/2026/039/>
- Nag, *Almost-Everywhere Near-Cubic Wire Lower Bounds for SYM∘THR and THR∘THR*, ECCC TR26-167: <https://eccc.weizmann.ac.il/report/2026/167/>
- Kane, Williams, *Super-Linear Gate and Super-Quadratic Wire Lower Bounds for Depth-Two and Depth-Three Threshold Circuits*, STOC 2016: <https://arxiv.org/abs/1511.07860>
- Alman, Chan, Williams, *Polynomial Representations of Threshold Functions and Algorithmic Applications*, FOCS 2016: <https://arxiv.org/abs/1608.04355>
- Impagliazzo, Lovett, Paturi, Schneider, *0-1 Integer Linear Programming with a Linear Number of Constraints*, 2014: <https://arxiv.org/abs/1401.5512>
- Howgrave-Graham, Joux, *New Generic Algorithms for Hard Knapsacks*, Eurocrypt 2010: <https://eprint.iacr.org/2010/189>
- Becker, Coron, Joux, *Improved Generic Algorithms for Hard Knapsacks*, Eurocrypt 2011: <https://eprint.iacr.org/2011/474>
- Becker, Joux, May, Meurer, *Decoding Random Binary Linear Codes in 2^(n/20)*, Eurocrypt 2012: <https://eprint.iacr.org/2012/026>
- Aardal, Bixby, Hurkens, Lenstra, Smeltink, *Market Split and Basis Reduction*, INFORMS J. Computing 2000: <https://pubsonline.informs.org/doi/10.1287/ijoc.12.3.192.12635>; *Solving the Market Split Problem with Lattice Enumeration*, 2025: <https://arxiv.org/html/2508.08702v1>
- Lovett, Meka, *Constructive Discrepancy Minimization by Walking on the Edges*, 2012: <https://arxiv.org/abs/1203.5747>
- Li, Schramm, Zhou, *Discrepancy Algorithms for the Binary Perceptron*, STOC 2025: <https://arxiv.org/abs/2408.00796>
- Montanari, Zhong, Zhou, *Tractability from Overparametrization: The Example of the Negative Perceptron*, 2021: <https://arxiv.org/abs/2110.15824>
- Gamarnik, Kızıldağ, Perkins, Xu, *Algorithms and Barriers in the Symmetric Binary Perceptron Model*, 2022: <https://arxiv.org/abs/2203.15667>; *Geometric Barriers for Stable and Online Algorithms for Discrepancy Minimization*, COLT 2023: <https://arxiv.org/abs/2302.06485>
- Gong, Huang, Li, Sellke (stabilità e soluzioni isolate): <https://arxiv.org/abs/2604.00328>; *Online Algorithms Cannot Find Isolated Perceptron Solutions*, 2026: <https://arxiv.org/pdf/2611.03397>
- Kunisky, Wein, Bandeira, *Notes on Computational Hardness of Hypothesis Testing*, 2019: <https://arxiv.org/abs/1907.11636>; Gamarnik, Jagannath, Wein, *Low-Degree Hardness of Random Optimization Problems*, FOCS 2020: <https://arxiv.org/abs/2004.12063>; Wein, rassegna 2025: <https://arxiv.org/abs/2506.10748>
- Grigoriev (somme di quadrati sullo zaino) e l'ottimalità: <https://arxiv.org/abs/1601.02311>
