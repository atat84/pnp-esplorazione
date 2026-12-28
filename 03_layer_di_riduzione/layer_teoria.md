# Il "layer di riduzione a problemi primi": revisione teorica indipendente

*Revisore: teoria della complessità. Fonti lette: `piano_ricerca.md`, `campagna.md`, `mappa_dati.js`. Non ho modificato nessun file del progetto.*

## 0. La frase che regge tutto

Se il layer è **un algoritmo polinomiale che manda ogni formula SAT in un'istanza di uno tra k problemi risolvibili in tempo polinomiale**, allora mettendo in fila layer e risolutore si ottiene un algoritmo polinomiale per SAT, cioè **P = NP**. Vale anche il contrario: se P = NP basta un solo "primo" (SAT stesso, ormai facile). Il layer, in questa forma, *è* il problema aperto e non un passo verso la sua soluzione. Le versioni interessanti sono quelle che lo indeboliscono in modo preciso. Le elenco qui sotto.

## 1. Le formalizzazioni distinte

Legenda verdetti: **MORTA** (un teorema la chiude), **APERTA** (non sappiamo, e non equivale a P vs NP), **≡ P vs NP** (o a un problema aperto della stessa portata).

**1. Riduzione many-one a livello di istanza verso k problemi in P.**
*Definizione:* f polinomiale, φ ↦ (i, x) con x ∈ Πᵢ ⇔ φ soddisfacibile, Π₁…Π_k ∈ P. *Implica:* P = NP. *Già noto:* Cook 1971 / Karp 1972 (SAT è NP-completo); Ladner 1975: se P ≠ NP esistono infiniti gradi intermedi. *Testabile:* no, se non smentendo singoli f. *Verdetto:* **≡ P vs NP**. È l'ipotesi H-L3 del piano, giustamente segnata come morta nella forma "k primi fissati e non banali".

**2. Classificazione a livello di linguaggi di vincoli.**
*Definizione:* non si classificano le istanze ma i *tipi di vincolo* ammessi (Γ). *Già dimostrato:* Schaefer 1978: CSP(Γ) booleano è in P se Γ è 0-valido, 1-valido, Horn, duale-Horn, 2-CNF (bigiuntivo) o affine (XOR); in ogni altro caso è NP-completo. Allender, Bauland, Immerman, Schnoor e Vollmer (2009) raffinano il risultato: sei classi esatte (banale, AC⁰, L, NL, ⊕L, P) più NP-completo. Per domini finiti qualunque vale la dicotomia di Feder e Vardi (congettura del 1993), dimostrata da Bulatov 2017 e da Zhuk 2017 (JACM 2020). Lo strumento è l'algebra dei polimorfismi (Jeavons 1998), che poggia sul reticolo di Post (1941). *Implica:* niente su P vs NP. *Testabile:* sì, controllando se i vincoli sono chiusi rispetto a min, max, maggioranza, XOR a tre. *Verdetto:* **ESISTE ED È DIMOSTRATA.** È la "tavola dei primi" più vicina all'idea dell'utente, ma dice anche che 3-SAT generale sta nel cassetto NP-completo. È un atomo duro che non si scompone.

**3. Backdoor (Williams, Gomes, Selman 2003).**
*Definizione:* B è una backdoor *forte* verso la classe C se ogni assegnamento di B lascia una formula in C. È *debole* se almeno un assegnamento lascia una formula in C soddisfacibile. È *di cancellazione* se togliere B dalle clausole porta la formula in C. Con |B| = k si risolve in 2^k · poly. *Già dimostrato:* Nishimura, Ragde e Szeider (2004): trovare backdoor forti verso Horn e verso 2-CNF è FPT in k (si riduce a vertex cover / 3-hitting set). Le backdoor deboli sono W[2]-difficili. Rassegna: Gaspers e Szeider 2012. Dilkina, Gomes e Sabharwal (2007, 2009): con l'apprendimento di clausole le backdoor diventano più piccole. *Limite:* una backdoor forte di taglia k verso Horn o 2-CNF produce una refutazione per risoluzione ad albero di taglia 2^k · poly(n). Le refutazioni di 3-SAT casuale (Chvátal e Szemerédi 1988) e di Tseitin su espansori (Urquhart 1987) hanno taglia 2^Ω(n), quindi lì **k = Ω(n)**. In generale, backdoor di taglia o(n) trovate in tempo 2^o(n) per tutti i 3-CNF violerebbero l'ETH (Impagliazzo e Paturi 2001). *Testabile:* sì, è l'esperimento migliore (§3). *Verdetto:* **APERTA come misura di struttura, MORTA come garanzia universale.**

**4. Kernelizzazione e complessità parametrizzata.**
*Definizione:* il layer *comprime*, cioè porta l'istanza a un nucleo equivalente di taglia poly(parametro). *Già dimostrato:* SAT con treewidth t si risolve in 2^O(t) · poly (Alekhnovich e Razborov 2002; Samer e Szeider 2010). Calcolare la treewidth è NP-difficile (Arnborg, Corneil e Proskurowski 1987), ma è FPT (Bodlaender 1996). SAT parametrizzato da n non ha kernel polinomiali a meno che NP ⊆ coNP/poly (Fortnow e Santhanam 2008; Bodlaender, Downey, Fellows e Hermelin 2009). Dell e van Melkebeek (2010): d-SAT non si comprime sotto O(n^(d−ε)) bit, salvo lo stesso collasso. *Implica:* un layer che comprime sempre farebbe collassare la gerarchia polinomiale. *Testabile:* sì (§3). *Verdetto:* **MORTA come compressione universale (salvo collasso); viva e utile quando il parametro è piccolo.**

**5. Layer non uniforme con advice (P/poly).**
*Definizione:* per ogni n un circuito Cₙ di taglia poly(n), anche non costruibile in modo efficiente, che decide SAT. È un "layer appreso" una volta per ogni taglia. *Implica:* per Karp e Lipton (1980) la gerarchia polinomiale collassa a Σ₂. Non implica P = NP. *Già noto:* Kannan 1982 (Σ₂ ⊄ SIZE(n^k) per k fissato); non sappiamo dimostrare nemmeno NP ⊄ SIZE(n^10)… *Testabile:* solo per n minuscoli: si trova il circuito minimo per SAT su 4-6 variabili, ma da lì non si estrapola niente. *Verdetto:* **APERTA**, creduta falsa, ed è più forte di P ≠ NP da confutare (bisognerebbe dimostrare limiti inferiori sui circuiti).

**6. Layer in media (i cinque mondi di Impagliazzo 1995).**
*Definizione:* il layer funziona sulla maggior parte delle istanze di una distribuzione D. *Mondi:* Algorithmica (P = NP), Heuristica (NP difficile solo nel caso peggiore), Pessiland, Minicrypt, Cryptomania. *Già noto:* Levin 1986 (problemi completi in media); Bogdanov e Trevisan 2006: nessuna riduzione non adattiva dal caso peggiore al caso medio per NP, a meno di un collasso. *Testabile:* sì, per ogni D fissata (3-SAT casuale alla soglia ≈4,27: difficile in pratica). *Verdetto:* **APERTA**. Se esiste la crittografia a chiave pubblica (Cryptomania), il layer fallisce su distribuzioni campionabili in modo efficiente.

**7. Layer come sistema di prova.**
*Definizione:* quando dice "insoddisfacibile" il layer deve produrre un certificato breve e verificabile. *Già dimostrato:* Cook e Reckhow 1979: esiste un sistema di prova con prove sempre polinomiali ⇔ NP = coNP. Per la risoluzione esistono limiti inferiori esponenziali: Haken 1985 (piccioni), Urquhart 1987 (Tseitin), Chvátal e Szemerédi 1988 (casuali), Ben-Sasson e Wigderson 2001 (larghezza). Atserias e Müller 2019: la risoluzione non è nemmeno automatizzabile, cioè trovare una prova di taglia vicina alla minima è NP-difficile. *Testabile:* sì, sulla taglia delle prove. *Verdetto:* **≡ NP vs coNP** in generale; **MORTA** per ogni sistema concreto sotto cui l'instradatore lavora oggi (risoluzione/CDCL, e Gauss da solo sui piccioni). È esattamente l'ipotesi H-L5 del piano.

**8. Layer che apprende tra istanze, e la ricerca universale di Levin (1973).**
*Definizione:* il layer si migliora vedendo molte istanze, anche generato da un LLM. *Già dimostrato:* la ricerca universale di Levin esegue in parallelo tutti i programmi, con il programma p pesato 2^(−|p|), e verifica le soluzioni. Per i problemi di ricerca in NP è ottimale a meno di un fattore costante, anche se gigantesco. Vedi anche Hutter 2002. Conseguenza: **se P = NP, un algoritmo polinomiale esplicito per SAT-ricerca esiste già, ed è quello di Levin**. Nessun layer appreso lo batte asintoticamente oltre una costante. Imparare non crea un'informazione che manca: dice solo *quale* programma, non *se* è polinomiale. *Testabile:* no, in modo significativo. *Verdetto:* **MORTA come scorciatoia**: migliorare per iterazione non può dimostrare P = NP, al massimo trovare costanti migliori.

**9. Layer per riduzioni locali e gadget.**
*Definizione:* il layer annulla sostituzioni o gadget locali (è la campagna rosso-blu). *Già dimostrato:* SAT resta NP-completo anche sotto riduzioni minime, per proiezioni o in AC⁰ (Immerman; Agrawal, Allender, Impagliazzo, Pitassi e Rudich 2001). Il cambio di rappresentazione è quindi sempre disponibile. Un piccolo lemma rende il punto definitivo. Sia C una clausola su variabili nuove che non è Horn, per esempio (a ∨ b). Allora **φ ∧ C è equivalente a una formula Horn se e solo se φ è insoddisfacibile**. Se φ è insoddisfacibile, φ ∧ C equivale alla formula falsa, che è Horn. Altrimenti i modelli contengono (a,b) = (1,0) e (0,1) ma non la loro intersezione (0,0). Lo stesso trucco vale per 2-CNF, prendendo (a∨b∨c), che non è chiusa per maggioranza, e per affine. Quindi **riconoscere un "primo" a meno di equivalenza logica è coNP-difficile**. Lo si può fare solo sintatticamente: Horn rinominabile si riconosce in tempo lineare (Lewis 1978; Aspvall 1980). *Verdetto:* **MORTA** (è H-L1 del giro 5, ora con una dimostrazione di una riga).

**10. Layer approssimato (PCP).**
*Definizione:* il layer accetta di soddisfare "quasi tutte" le clausole. *Già dimostrato:* teorema PCP (Arora e Safra 1998; Arora, Lund, Motwani, Sudan e Szegedy 1998; Dinur 2007). Håstad 2001: un assegnamento casuale soddisfa 7/8 delle clausole di MAX-3SAT, e distinguere "soddisfacibile" da "al massimo 7/8 + ε" è NP-difficile. *Testabile:* sì, e banalmente: il caso casuale raggiunge già 7/8. *Verdetto:* **MORTA**: oltre 7/8 ≡ P vs NP.

**11. Layer con oracoli.**
*Definizione:* il layer può interrogare gratis un "primo". *Già dimostrato:* Baker, Gill e Solovay 1975: esistono oracoli A con P^A = NP^A e oracoli B con P^B ≠ NP^B. Barriere successive: prove naturali (Razborov e Rudich 1997), algebrizzazione (Aaronson e Wigderson 2009). Se i primi sono in P, l'oracolo non aggiunge nulla. Se includono un NP-completo, il layer è banale. *Verdetto:* **MORTA come metodo**, ma utile come *filtro*: ogni argomento sul layer che regge con qualunque oracolo non può decidere P vs NP (è il controllo 2 del piano).

**12. Algoritmi auto-miglioranti.**
*Definizione:* Ailon, Chazelle, Comandur e Liu (2006, SICOMP 2011) studiano algoritmi che, osservando input da una distribuzione ignota, convergono al tempo atteso ottimo *per quella distribuzione* (per l'ordinamento: l'entropia). *Già noto:* non scendono mai sotto la complessità intrinseca di D. In pratica la selezione per istanza (SATzilla: Xu, Hutter, Hoos e Leyton-Brown 2008) dà guadagni a fattore costante. *Verdetto:* **si riduce a 6** (caso medio): **APERTA**, ma niente oltre l'ottimo della distribuzione.

**13. Compilazione della conoscenza.**
*Definizione:* il layer compila φ in una forma trattabile (OBDD, d-DNNF; Darwiche e Marquis 2002) su cui le domande diventano facili. *Già dimostrato:* esistono limiti inferiori esponenziali di taglia per DNNF (per esempio Bova, Capelli, Mengel e Slivovsky 2016). La "compilabilità" con preprocessing illimitato implica collassi della gerarchia (Cadoli, Donini, Liberatore e Schaerf 2002). *Verdetto:* **MORTA come garanzia**, utile quando la treewidth è piccola.

## 2. L'analogia con la fattorizzazione

La fattorizzazione degli interi ha tre proprietà: gli atomi (i primi) esistono, ogni numero è un prodotto finito di atomi, la scomposizione è unica. Per le riduzioni polinomiali **cadono tutte e tre**, se P ≠ NP:

- **Non ci sono atomi.** Ladner 1975: tra P e qualunque problema non in P ce n'è sempre un altro strettamente in mezzo. Il risultato vale anche sopra i problemi intermedi: i gradi sono **densi**, non esiste un "primo minimo" sopra P. Un reticolo denso è l'opposto di un sistema di fattori primi.
- **La scomposizione non è unica.** Esistono coppie di problemi senza un limite inferiore comune non banale ("coppie minimali": Landweber, Lipton e Robertson 1981; Ambos-Spies 1985). La struttura somiglia più ai numeri reali che agli interi.
- **In cima c'è un solo "primo".** Tutti gli NP-completi sono inter-riducibili. Berman e Hartmanis (1977) congetturano che siano addirittura **isomorfi in tempo polinomiale**, cioè che siano lo stesso problema scritto in modi diversi. Lo sono tutti quelli naturali conosciuti, grazie al padding. Mahaney 1982: nessun NP-completo è sparso, salvo P = NP. Quindi 3-SAT, colorazione, commesso viaggiatore *non* sono fattori diversi: sono un fattore solo con nomi diversi.

**Dove una scomposizione canonica esiste davvero**, e il prezzo che costa:

| Scomposizione | Unica? | Costo di calcolo | Che cosa insegna |
|---|---|---|---|
| Componenti connesse del grafo delle variabili | sì | lineare | gratis, ma le formule difficili sono connesse |
| Tipi di vincolo / polimorfismi (Schaefer, Post) | sì, lista finita | facile da controllare | la "tavola periodica" vera, ma a livello di linguaggio |
| **Implicati primi** (Quine 1952; forma canonica di Blake) | **sì** | esponenziale in taglia, NP-difficile | in logica i "primi" esistono e sono unici, ma sono troppi |
| Nucleo *lean* rispetto alle autarchie (Monien e Speckenmeyer 1985; Kullmann 2000) | sì | decidere se una formula è lean è coNP-completo (Kullmann 2003) | unico ma difficile |
| Decomposizione ad albero (treewidth) | no (ottimo non unico) | NP-difficile, FPT | buona se t è piccolo |
| Simmetrie (gruppo di automorfismi) | sì | quasi-polinomiale (Babai 2016) | utile per rompere simmetrie (Crawford e altri 1996), non riduce SAT |
| Backbone (letterali fissi in tutti i modelli) | sì | difficile quanto SAT | — |

La lezione è uniforme: **le scomposizioni uniche esistono, ma quelle che lasciano pezzi davvero facili costano quanto risolvere il problema**. È la stessa cosa che la campagna rosso-blu ha misurato (n·c^(k−1)) e che il lemma del punto 9 dimostra.

## 3. Tre esperimenti utili e realistici, con la previsione

Famiglie: casuali 3-SAT alla soglia, piccioni (diretti e in binario), Tseitin/parità, Dubois, Pret, SATLIB bf/ssa, n crescente.

**E1. Taglia minima delle backdoor forti di cancellazione verso Horn, 2-CNF e Horn rinominabile, in funzione di n.**
*Come:* verso Horn è un vertex cover sulle coppie di letterali positivi di ogni clausola. Verso 2-CNF è un 3-hitting set. Tutti e due si risolvono in modo esatto con CP-SAT fino a n ≈ 200-300.
*Previsione:* casuali e Tseitin su espansori **Θ(n)**. Il limite inferiore è rigoroso: k ≥ log₂(taglia della risoluzione ad albero) − O(log n). Piccioni: ogni clausola "il piccione i va da qualche parte" va colpita quasi per intero, quindi Θ(numero di variabili). Dubois/Pret: grandi verso Horn/2-CNF, **circa 0 verso affine** dopo il recupero degli XOR (spiega i 22 successi su SATLIB). bf/ssa: piccole, sotto la decina. *Criterio di morte per "il layer vince sulle formule reali":* backdoor che crescono in modo lineare anche sulle famiglie strutturate.

**E2. Quanto comprime il preprocessing.**
*Come:* unit propagation, letterali falliti, eliminazione di variabili (SatELite: Eén e Biere 2005), rimozione delle autarchie. Si misura la taglia del residuo in rapporto all'originale, al crescere di n.
*Previsione:* forte riduzione su bf/ssa e circuiti, quasi nulla su casuali alla soglia e su Tseitin. In nessuna famiglia difficile il residuo scende sotto una frazione costante, in accordo con Dell e van Melkebeek. Se una famiglia "difficile" si comprimesse sempre a poly(log n), sarebbe un errore di misura o di famiglia.

**E3. Treewidth (limite superiore min-fill) del grafo delle variabili, confrontata con il tempo del solver.**
*Previsione:* casuali Θ(n) (grafi casuali di grado medio costante oltre la soglia). Piccioni Θ(n²) = Θ(#variabili): il grafo è un grafo della torre K_(n+1)□K_n. Circuiti reali molto più piccoli di n. Ci si aspetta una correlazione forte tra log(tempo) e min(treewidth, backdoor) e debole con n. È il "termometro" naturale da mettere *dentro* l'instradatore, al posto dei riconoscitori.

**Bonus, rosso definitivo:** dare al blu formule φ ∧ (a ∨ b) con φ difficile e insoddisfacibile. Ogni riconoscitore "semantico" di Horn deve prima dimostrare che φ è insoddisfacibile. La previsione è certa: è il lemma del punto 9.

## Conclusione per il piano

Su 13 formalizzazioni: una esiste ed è dimostrata (Schaefer/Bulatov-Zhuk, al livello dei linguaggi). Sette sono morte come garanzia universale (locali, approssimato, oracoli, Levin come scorciatoia, kernel, compilazione, sistemi di prova concreti). Tre sono aperte ma non equivalgono a P = NP (P/poly, caso medio, auto-miglioranti). Due coincidono con i problemi aperti (many-one = P vs NP, certificato di "non riducibile" = NP vs coNP). Il valore realistico del layer è come **misuratore di struttura** (backdoor, treewidth, compressione) che spiega *perché* certe istanze sono facili. Non può essere un decisore universale.
