# Il layer di riduzione: tutte le forme in cui si può definire, e lo stato di ciascuna

**L'idea da esaminare.** Un algoritmo che riceve un'istanza, la riduce a uno di un numero finito di "problemi primi" risolvibili in tempo polinomiale, e la risolve lì.

**La regola per esaminarla.** Ogni forma del layer va scritta con precisione, poi si chiede: che cosa implicherebbe la sua esistenza? che cosa è già dimostrato? si può testare? Il verdetto è uno di tre: *morta* (contraddetta da un teorema o da un nostro esperimento), *equivale a P vs NP* (riscrive il problema aperto), *aperta* (nessuno l'ha chiusa).

Le forme sono numerate L1-L10. L'analisi indipendente di un secondo modello è in `layer_teoria.md` (quando arriva) e il confronto in fondo.

---

## L1. Layer a livello di istanza (la forma ingenua)

**Definizione.** R polinomiale: istanza x → (i, y), con i ∈ {1..k}, y istanza del primo Pᵢ, x soddisfacibile ⟺ y soddisfacibile. Ogni Pᵢ ha un algoritmo polinomiale Aᵢ.

**Implica.** P = NP, in una riga: Aᵢ(R(x)) è un algoritmo polinomiale per SAT.

**Verdetto: equivale a P vs NP.** Non è un passo verso la dimostrazione, è la dimostrazione con un altro nome. Non si "aggredisce": si dimostra P = NP o non si dimostra niente.

## L2. Layer a livello di problemi (dicotomie)

**Definizione.** Si classificano *linguaggi di vincoli* (quali tipi di clausole sono permessi), non istanze. Per ogni linguaggio: polinomiale oppure NP-completo.

**Stato.** **Teorema.** Schaefer 1978 (booleano, sei casi facili), Bulatov 2017 e Zhuk 2017 (alfabeti qualsiasi). Il "layer" che decide la classe esiste ed è calcolabile.

**Perché non basta.** SAT intero è un linguaggio solo, e cade nel cesto NP-completo. Il layer dice "non primo" e si ferma. Non spezza l'istanza.

**Verdetto: fatto (da altri), non applicabile alle istanze.**

## L3. Backdoor: il layer "indovina poche variabili, il resto è primo"

**Definizione** (Williams, Gomes, Selman 2003). B insieme di variabili tale che, per ogni assegnazione di B, il resto cade in una classe prima (Horn, 2-SAT, affine...). Costo: 2^|B| · poly.

**È la formalizzazione più fedele dell'idea dell'utente a livello di istanza.** Il "layer" è B; i "primi" sono le classi; la riduzione è "prova tutti i valori di B".

**Cosa si sa.**
- Trovare il backdoor minimo è NP-difficile in generale; per Horn e 2-SAT è FPT in |B| (Nishimura, Ragde, Szeider 2004).
- Per le formule casuali alla soglia i backdoor sono di taglia lineare in n (Interian 2003; osservazioni di Kilby, Slaney, Thiébaux, Walsh 2005): il layer costa 2^(cn).
- Per istanze industriali i backdoor sono spesso piccoli: è il motivo per cui i solver vanno bene "in pratica".

**Testabile: sì**, è `backdoor.py`. Previsione: cassetti, parità e casuali con backdoor proporzionale a n; regine e Dubois/Pret piccoli o nulli.

**Verdetto: aperta come strumento pratico, morta come via a P = NP** (servirebbe |B| = O(log n) su tutte le istanze, falso per le casuali).

## L4. Kernelizzazione: "comprimo l'istanza a un nucleo piccolo"

**Definizione** (complessità parametrizzata). Dato un parametro k dell'istanza (treewidth, taglia del backdoor, numero di clausole...), un pre-processamento polinomiale che riduce l'istanza a una di taglia f(k). Poi forza bruta sul nucleo.

**Cosa si sa.** Per molti problemi i kernel esistono; per SAT parametrizzato dal numero di variabili n il kernel banale è l'istanza stessa. **Teorema negativo**: molti problemi non hanno kernel polinomiali a meno che NP ⊆ coNP/poly, che farebbe collassare la gerarchia polinomiale (Bodlaender, Downey, Fellows, Hermelin 2009; Fortnow, Santhanam 2008).

**Verdetto: aperta come teoria, morta come via a P = NP.** Il "nucleo" non elimina l'esponenziale, lo confina nel parametro.

## L5. Layer non uniforme: un layer diverso per ogni taglia

**Definizione.** Si permette al layer di usare un "consiglio" (advice) di lunghezza polinomiale, diverso per ogni n, preparato da chissà chi. Classe P/poly.

**Implica.** Se NP ⊆ P/poly, la gerarchia polinomiale collassa al secondo livello (Karp, Lipton 1980). Nessuno lo crede.

**Verdetto: aperta, ritenuta falsa.** E comunque non dà un algoritmo: il consiglio non si sa calcolare.

## L6. Layer medio-caso: "funziona sulla maggior parte delle istanze"

**Definizione.** Il layer può fallire su una frazione piccola di istanze, scelte secondo una distribuzione.

**Cosa si sa.** È uno dei cinque mondi di Impagliazzo (1995): *Heuristica* è il mondo in cui NP è difficile nel caso peggiore ma facile in media. Non si sa in quale mondo viviamo. Per le formule casuali alla soglia nessun layer noto funziona in media.

**Testabile: sì.** Misurare su quante istanze casuali il layer aiuta. Il nostro dato: 0 su 80 casuali SATLIB.

**Verdetto: aperta.** Ma non parla di P vs NP: anche se Heuristica fosse il nostro mondo, P ≠ NP resterebbe.

## L7. Layer come sistema di prova

**Definizione.** Quando il layer risponde "insoddisfacibile", la sua esecuzione è una dimostrazione. Il layer è quindi un sistema di prova con dimostrazioni polinomiali per ogni formula insoddisfacibile.

**Implica.** NP = coNP (Cook, Reckhow 1979). Problema aperto, ritenuto falso.

**Cosa si sa.** Per i sistemi che corrispondono ai nostri "primi" (resolution, conteggio, algebra lineare) esistono formule con dimostrazioni per forza esponenziali (Haken 1985; Urquhart 1987; Pudlák 1997; Razborov 1998). Per Frege e Frege esteso nessun limite noto. Inoltre, anche quando le prove corte esistono, trovarle è difficile (Atserias, Müller 2019 per la resolution).

**Verdetto: equivale a NP vs coNP.** Il pezzo "il layer sa dire 'non riconducibile' in fretta e con certezza" vive qui.

## L8. Layer che apprende tra le istanze (l'idea originale dell'utente)

**Definizione.** Il layer accumula conoscenza da ogni istanza risolta e migliora: dopo abbastanza istanze, riduce tutto a primi in fretta.

**Cosa si sa.** **La ricerca universale di Levin (1973) è ottimale a meno di un fattore costante**: per ogni algoritmo A che risolve SAT in tempo T_A(n), la ricerca universale lo fa in c_A · T_A(n), senza aver imparato niente. Quindi nessun layer appreso, per quanto sofisticato, può battere Levin se non per una costante (dipendente dal layer). L'apprendimento può ridurre la costante, non l'esponente.

Esistono gli "algoritmi auto-miglioranti" (Ailon, Chazelle, et al. 2006) ma per problemi già polinomiali: migliorano le costanti rispetto alla distribuzione degli input.

**Verdetto: morta come via a P = NP.** Il miglioramento per accumulo è limitato da un teorema del 1973.

## L9. Layer a riduzioni locali (gadget, sostituzioni)

**Definizione.** La riduzione è una sostituzione locale di variabili o clausole, come i nostri smascheramenti.

**Cosa si sa.** Nostro esperimento: ogni maschera locale si smonta con un'idea sola, ma (a) il costo cresce come n·c^(k-1) con la taglia dei gruppi, (b) un cambio di rappresentazione non locale (cassetti in binario) non si smonta. In teoria: le riduzioni locali conservano "troppo" della struttura; le formule difficili per la resolution restano difficili sotto qualsiasi sostituzione locale (i limiti inferiori di Haken e Urquhart sono robusti a sostituzioni per gadget: Ben-Sasson 2002 per le formule di Tseitin).

**Verdetto: morta** (giro 5 della campagna, più i teoremi sopra).

## L10. Scomposizione canonica dell'istanza (l'analogia con i primi presa sul serio)

**Domanda.** Esiste un senso in cui un'istanza si "fattorizza" in modo unico in pezzi più semplici?

**Cosa si sa.**
- *Componenti connesse*: se la formula si spezza in parti senza variabili in comune, si risolvono separatamente. Unica, canonica, ma quasi mai presente nelle formule difficili.
- *Decomposizioni ad albero (treewidth)*: ogni formula ha una decomposizione; il costo è 2^(treewidth). Non unica. Per le casuali e per i cassetti la treewidth è lineare in n.
- *Autarchie* (Kullmann): assegnazioni parziali che soddisfano tutte le clausole che toccano; si possono eliminare in modo canonico. Esistono raramente.
- *Simmetrie*: il gruppo di simmetria di una formula è canonico e calcolabile (nel caso dei cassetti è enorme, e sfruttarlo rende il problema facile: è un'altra "conoscenza"). Ma trovare le simmetrie è equivalente all'isomorfismo di grafi, e non tutte le formule difficili ne hanno.
- *Sui problemi*, non sulle istanze: nessuna fattorizzazione. Ladner 1975: se P ≠ NP i gradi tra P e NP-completo sono infiniti e densi, senza atomi; tutti gli NP-completi sono equivalenti tra loro (non c'è "il" composto). Se P = NP c'è un solo grado.

**Verdetto: a livello di istanza esistono scomposizioni canoniche parziali (componenti, autarchie, simmetrie), tutte note, nessuna sufficiente; a livello di problemi la fattorizzazione non esiste (teorema).**

---

## Riepilogo

| Forma | Verdetto | Chi lo ha chiuso |
|---|---|---|
| L1 istanza → primo | equivale a P = NP | definizione |
| L2 dicotomia di linguaggi | teorema, non applicabile alle istanze | Schaefer; Bulatov; Zhuk |
| L3 backdoor | aperta in pratica, morta per P = NP | Williams-Gomes-Selman; **`backdoor.py`** |
| L4 kernelizzazione | morta per P = NP | Bodlaender et al.; Fortnow-Santhanam |
| L5 non uniforme | ritenuta falsa | Karp-Lipton |
| L6 medio-caso | aperta, non parla di P vs NP | Impagliazzo; nostro 0/80 |
| L7 sistema di prova | equivale a NP = coNP | Cook-Reckhow; Haken; Atserias-Müller |
| L8 che apprende | morta | **Levin 1973** |
| L9 riduzioni locali | morta | **campagna giro 5**; Ben-Sasson |
| L10 fattorizzazione canonica | esiste solo in forma parziale | Ladner; Kullmann |

**Che cosa resta da esplorare davvero.** Niente che porti a P = NP. Due cose utili restano: misurare i backdoor sulle nostre famiglie (in corso) per vedere in cifre dove il layer costa 2^(cn), e misurare le simmetrie, che sono l'unica "conoscenza" canonica che rende facili i cassetti senza il conteggio.


---

## Confronto con l'analisi indipendente (`layer_teoria.md`, scritta da un secondo modello senza vedere questa)

**Dove coincidiamo.** Sulle dieci forme comuni i verdetti sono gli stessi: L1 ≡ P vs NP; L2 teorema di Schaefer/Bulatov-Zhuk; L3 backdoor aperta come misura e morta come garanzia; L4 kernel morti salvo collasso; L5 P/poly aperta e creduta falsa; L6 caso medio aperto; L7 ≡ NP vs coNP; L8 Levin chiude l'apprendimento; L9 riduzioni locali morte; L10 nessuna fattorizzazione sui problemi. Due analisi indipendenti, stesse conclusioni.

**Cosa aggiunge il secondo modello.**

1. **Tre forme in più**, tutte morte come garanzia: layer approssimato (PCP: oltre 7/8 delle clausole ≡ P vs NP, Håstad 2001), layer con oracoli (Baker-Gill-Solovay, utile solo come filtro), compilazione della conoscenza (OBDD/d-DNNF con limiti inferiori esponenziali).

2. **Un lemma di una riga che chiude il riconoscimento "semantico" dei primi.** Sia φ una formula qualsiasi e (a ∨ b) una clausola su due variabili nuove. Allora φ ∧ (a ∨ b) è equivalente a una formula Horn **se e solo se φ è insoddisfacibile**. (Se φ è insoddisfacibile, lo è anche la congiunzione, e "falso" è Horn. Se φ è soddisfacibile, esistono modelli con (a,b) = (1,0) e (0,1); una formula Horn ha i modelli chiusi per intersezione, e l'intersezione (0,0) viola a ∨ b.) Lo stesso trucco vale per 2-SAT con (a ∨ b ∨ c) e per le equazioni affini. **Quindi riconoscere se una formula "è" un primo, a meno di equivalenza, è difficile quanto dimostrare l'insoddisfacibilità: coNP-difficile.** Il riconoscimento può essere solo sintattico, ed è per questo che un cambio di rappresentazione vince sempre. È la dimostrazione del giro 5.

3. **Il limite inferiore rigoroso sui backdoor**: la taglia del backdoor è almeno log₂ della taglia minima di una refutazione per risoluzione ad albero. Per casuali e Tseitin questa è 2^Ω(n), quindi backdoor Θ(n). I nostri numeri (0,33-0,83 di n) sono la misura di questo teorema.

4. **Le scomposizioni canoniche esistono ma costano**: implicati primi (unici, ma esponenziali), nucleo lean (unico, coNP-completo da riconoscere), backbone (unico, difficile quanto SAT). Ogni scomposizione che lascia pezzi facili costa quanto risolvere il problema.

**Dove dissento o preciso.** Nulla di sostanziale. Il "rosso definitivo" proposto (φ ∧ (a ∨ b)) non batte il nostro instradatore in pratica, perché il nostro riconoscimento è già sintattico e non proverebbe mai a dichiarare Horn una formula che non lo è alla lettera; il lemma dice che nessun instradatore *potrà mai* fare di meglio del sintattico. Il valore è teorico, e definitivo.

**Conclusione congiunta.** Il layer di riduzione non è una via a P = NP in nessuna delle tredici forme. Ha un valore reale come **misuratore di struttura** (backdoor, treewidth, compressione): spiega perché certe istanze sono facili. Gli esperimenti E1 (backdoor, fatto: `backdoor.py`), E2 (compressione dopo preprocessing) ed E3 (treewidth contro tempo del solver) sono quelli che restano da fare, e non cambiano il verdetto.


---

## Il layer misurato: risultati di `backdoor.py` (27 dicembre 2026)

Backdoor minimo per cancellazione verso Horn, duale-Horn o 2-SAT (il migliore dei tre), in rapporto al numero di variabili. Il layer "indovino B, il resto è primo" costa 2^|B|.

| Famiglia | Variabili | Backdoor / variabili | Andamento |
|---|---|---|---|
| Cassetti | 12 → 72 | 0,33 → 0,75 | cresce |
| Regine | 16 → 144 | 0,50 → 0,83 | cresce |
| Parità di Tseitin | 15 → 120 | 0,33 | costante |
| Casuali 4,26 (nostre) | 20 → 100 | 0,50 | costante |
| SATLIB casuali uf50, uuf50, uf100 | 50, 100 | **0,50** | identico alle nostre |
| SATLIB colorazione flat50 | 150 | 0,33 | |
| SATLIB Dubois, Pret | 60 → 300 | 0,33-0,50 | come la parità |
| SATLIB parity par8, par16 | 350 | **0,16-0,22** | la più bassa |

**Lettura.**
- Su nessuna famiglia il backdoor verso i tre primi classici è piccolo: la frazione più bassa è 0,16 (parity reale), che a 350 variabili vuol dire 2^56. Il layer costa esponenziale ovunque.
- Le frazioni sono **costanti e pulite** (0,33; 0,50): sono invarianti della famiglia, non rumore. Per la parità di Tseitin 1/3 è esatto (un terzo degli archi di un grafo 3-regolare), per le casuali 1/2. È la misura del teorema "backdoor ≥ log₂ della refutazione ad albero".
- Dubois e Pret hanno backdoor 0,33-0,50 verso Horn/2-SAT ma **zero verso la classe affine**: la scelta dei "primi" cambia tutto, e nessun insieme finito di primi copre tutte le famiglie (giro 5, secondo rosso, lemma).
- Le istanze reali non sono diverse da quelle costruite: le casuali SATLIB danno gli stessi numeri delle nostre.

Dati in `backdoor.csv`, grafico in `backdoor.png`. Per i valori con asterisco il solver non ha certificato l'ottimo entro 20 secondi: il backdoor vero può essere solo più piccolo di quello riportato, non più grande, e la differenza osservata è al massimo di una o due variabili.

## Il layer misurato, seconda parte: compressione e decomposizione (`struttura.py`, 27 dicembre 2026)

Due misure proposte dal secondo modello in `layer_teoria.md`, fatte su tutte le nostre famiglie e su 23 istanze SATLIB.

**Compressione.** Il pre-processamento standard (unità, eliminazione per risoluzione) riduce i letterali a una frazione tra 0,06 e 0,5 solo sulle istanze già facili (circuiti bf e ssa, Dubois 100 che viene risolta per intero, parity par8/par16). Su cassetti, regine, casuali nostre e SATLIB la compressione è 1,00 o perfino sopra 1 (le clausole risolventi sono più lunghe), e i conflitti del CDCL prima e dopo sono identici. Non c'è una forma semplice nascosta che una riscrittura locale faccia emergere.

**Treewidth.** La larghezza della decomposizione ad albero migliore trovata (min-fill) è una frazione costante o crescente delle variabili sulle famiglie dure: cassetti 0,62–0,77 (valore esatto noto ≈ n/2), regine 0,69 → 0,82, casuali 0,65–0,75 identiche tra nostre e SATLIB. È bassa (assoluta 4–20) solo su Dubois, Pret, parity e circuiti, cioè proprio dove il pre-processamento o Gauss già vincono. I pezzi indipendenti dopo il pre-processamento sono 1 su 55 istanze su 56. La treewidth non predice i conflitti del solver tra famiglie (regine: tw 160, 212 conflitti; parità: tw 27, 2 milioni).

**Che cosa chiude.** La forma del layer "spezzo in pezzi piccoli legati da vincoli e risolvo in parallelo" (è la decomposizione ad albero; in forma industriale, cube-and-conquer) costa 2^(treewidth), e la treewidth è lineare in n sulle famiglie dure sia per misura nostra sia per teorema (Tseitin su espansori, 3-SAT casuali). La forma "ricordo i pezzi già visti" (formula caching, Beame–Impagliazzo–Pitassi–Segerlind 2010) è un sistema di prova proposizionale e la sua forza su tutte le formule è NP vs coNP. Lista completa delle esclusioni in `esclusioni.md`.

Dati in `struttura.csv`, grafico in `struttura.png`.
