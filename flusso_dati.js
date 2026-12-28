// Dati della mappa a flusso: la corsa verso i traguardi.
// Si legge da sinistra a destra come una linea del tempo logica.
// Ogni riga orizzontale e' un FLUSSO: una stirpe di idee, da dove e' nata a
// dove e' arrivata. Dentro un flusso, le strade nascono, vivono qualche fase,
// e poi muoiono (croce), restano aperte (punta vuota) o sfociano in un
// traguardo (freccia piena).
//
// nasce / muore: indice di fase. muore = null se la strada e' ancora viva.
// genera: strade che sono nate da questa (anche in un altro flusso).
// chi: "noi" | "altri". quando: etichetta leggibile (anno o giorno del progetto).

const FLUSSO = {
  titolo: "La corsa verso i traguardi",
  sottotitolo:
    "Da sinistra a destra, il tempo logico della ricerca. Ogni riga e' una stirpe di idee: si vede dove " +
    "ogni strada e' nata, quanto e' vissuta, in che fase e' morta o si e' trasformata, e che cosa ha generato dopo.",
  aggiornata: "28 dicembre 2026",

  fasi: [
    { nome: "L'intuizione", nota: "da dove si parte" },
    { nome: "I primi muri", nota: "cosa ferma l'idea ingenua" },
    { nome: "Riconoscere", nota: "capire che problema si ha davanti" },
    { nome: "Ridurre", nota: "riportare a qualcosa di noto" },
    { nome: "Dimostrare", nota: "produrre un certificato" },
    { nome: "I ponti", nota: "cosa collegherebbe al traguardo" },
    { nome: "Traguardi", nota: "dove si arriva" },
  ],

  flussi: [
    { id: "f_forza",   nome: "Forza bruta e parallelismo",  colore: "#b3261e" },
    { id: "f_cono",    nome: "Conoscenza che riduce",       colore: "#1a5fb4" },
    { id: "f_ricon",   nome: "Riconoscere la struttura",    colore: "#9a6700" },
    { id: "f_prove",   nome: "Sistemi di prova",            colore: "#0b6e4f" },
    { id: "f_circ",    nome: "Limiti inferiori sui circuiti", colore: "#6a3d9a" },
    { id: "f_meta",    nome: "Meta-complessità",            colore: "#0e7490" },
    { id: "f_domanda", nome: "Cambiare la domanda",         colore: "#b45309" },
  ],

  strade: [
    // ----------------------------------------------- forza bruta
    { id: "intuizione", flusso: "f_forza", nasce: 0, muore: 1, stato: "morta", chi: "noi",
      quando: "giorno 1", titolo: "Provare tutte le strade in parallelo",
      testo: "L'idea di partenza. È corretta, ma è la definizione stessa di NP: descrive la domanda, non la risolve.",
      genera: ["processori", "conoscenza"] },
    { id: "processori", flusso: "f_forza", nasce: 1, muore: 1, stato: "morta", chi: "noi",
      quando: "giorno 1", titolo: "Più processori, più agenti, quantistico",
      testo: "Il lavoro totale resta 2ⁿ. Il quantistico guadagna una radice quadrata, ed è dimostrato che non si può di più.",
      genera: [] },

    // ----------------------------------------------- conoscenza
    { id: "conoscenza", flusso: "f_cono", nasce: 1, muore: null, stato: "viva", chi: "noi",
      quando: "giorno 1", titolo: "Una conoscenza che riduce il dominio",
      testo: "Vera, ed è Shannon: ogni bit dimezza le possibilità. Ma per arrivare a polinomiale serve tutto tranne un logaritmo.",
      genera: ["quattro_muri", "instradatore", "metadomanda"] },
    { id: "quattro_muri", flusso: "f_cono", nasce: 2, muore: 2, stato: "morta", chi: "noi",
      quando: "giorno 1", titolo: "Ogni conoscenza batte solo il suo muro",
      testo: "Contare uccide i cassetti, Gauss uccide la parità, nessuna delle due tocca le casuali. Quattro pannelli, quattro curve.",
      genera: ["instradatore"] },
    { id: "instradatore", flusso: "f_cono", nasce: 2, muore: 3, stato: "morta", chi: "noi",
      quando: "giorni 2-3", titolo: "L'instradatore: riconoscere e scegliere il metodo",
      testo: "Cinque giri di campagna rosso contro blu, poi un secondo rosso indipendente. Ogni volta un cambio di scrittura lo batte.",
      genera: ["backdoor", "porta1", "layer"] },
    { id: "backdoor", flusso: "f_cono", nasce: 3, muore: 3, stato: "morta", chi: "noi",
      quando: "giorno 3", titolo: "Il layer come 'indovino poche variabili'",
      testo: "Misurato in modo esatto: dal 16% all'83% delle variabili su ogni famiglia, costante al crescere di n. Costa 2^(c·n).",
      genera: [] },
    { id: "layer", flusso: "f_cono", nasce: 4, muore: null, stato: "viva", chi: "noi",
      quando: "giorni 4-5", titolo: "Layer: normalizzatori + generatori di prove",
      testo: "Otto normalizzatori con certificato, più i generatori scritti dai modelli e il generatore di Gauss. 39 riscritture su 39.",
      genera: ["solver_cert", "catalogo"] },
    { id: "catalogo", flusso: "f_cono", nasce: 5, muore: null, stato: "corso", chi: "noi",
      quando: "oggi", titolo: "Il layer spinto su tutto il catalogo",
      testo: "26 famiglie note per sei scritture. La parte interessante è l'elenco di quelle che NON risolve e cosa hanno in comune.",
      genera: ["solver_cert"],
      scheda: {
              "difficolta": 2,
              "porta": "Solver verificati più forti",
              "chi": "noi",
              "prerequisiti": "Niente: il codice è nostro e gira.",
              "problema": "Il nostro layer copre tutte le riscritture note su tre famiglie. Quali famiglie note non riesce a certificare, e che cosa hanno in comune?",
              "stato": "In corso adesso. 26 famiglie per sei scritture.",
              "provato": [
                      "Normalizzatori per otto famiglie di riscritture: coprono 39 formule su 39 sulle tre famiglie di partenza",
                      "Generatori scritti da modelli, più il generatore di Gauss per i sistemi lineari in qualunque base"
              ],
              "serve": [
                      "Analizzare le non risolte e misurare che cosa le accomuna",
                      "Poi, se si vuole: un generatore nuovo per il principio che manca"
              ],
              "partire": [
                      "È la strada più concreta e più nostra",
                      "Il banco di prova esiste: aggiungere una famiglia è un'ora",
                      "Il risultato interessante non è quante ne risolve, è la lista di quelle che non risolve"
              ]
      } },

    // ----------------------------------------------- riconoscere
    { id: "porta1", flusso: "f_ricon", nasce: 3, muore: 3, stato: "morta", chi: "noi",
      quando: "giorno 3", titolo: "Riconoscere il problema nella sostanza",
      testo: "Nostro lemma: decidere se una formula equivale a una di forma semplice è coNP-difficile. Alla lettera si può, ma un cambio di scrittura vince.",
      genera: ["simmetrie", "npconp"] },
    { id: "simmetrie", flusso: "f_ricon", nasce: 4, muore: 4, stato: "morta", chi: "noi",
      quando: "giorno 5", titolo: "Simmetrie rilevate in automatico",
      testo: "Sui cassetti è un crollo verticale: da oltre il limite a ZERO conflitti. Ma basta negare metà delle variabili e il guadagno sparisce.",
      genera: [] },
    { id: "schaefer", flusso: "f_ricon", nasce: 2, muore: 2, stato: "nota", chi: "altri",
      quando: "1978, 2017", titolo: "Dicotomie: sei classi facili, tutto il resto difficile",
      testo: "Schaefer classifica le forme di SAT; Bulatov e Zhuk estendono a tutti i vincoli su domini finiti. Vale per i linguaggi, non per le istanze.",
      genera: ["porta1"] },

    // ----------------------------------------------- sistemi di prova
    { id: "risoluzione", flusso: "f_prove", nasce: 2, muore: 2, stato: "morta", chi: "altri",
      quando: "1985-1988", titolo: "Risoluzione e CDCL",
      testo: "Limiti inferiori esponenziali: cassetti (Haken), parità (Urquhart), casuali (Chvátal e Szemerédi). Chiusa come metodo universale.",
      genera: ["estesa", "casuali"] },
    { id: "estesa", flusso: "f_prove", nasce: 3, muore: null, stato: "aperta", chi: "altri",
      quando: "1976", titolo: "Risoluzione estesa: definire variabili nuove",
      testo: "Nessun limite inferiore noto. I cassetti hanno prove polinomiali. Ma automatizzarla romperebbe la crittografia a chiave pubblica.",
      genera: ["prove_llm", "npconp"],
      scheda: {
              "difficolta": 5,
              "porta": "P ≠ NP (passando da NP = coNP)",
              "chi": "Cook, Reckhow, Krajíček, Pudlák, Atserias, Müller",
              "prerequisiti": "Che cos'è una dimostrazione di insoddisfacibilità e come si verifica a macchina. Lo trovi in ipotesi1.md, che abbiamo scritto apposta.",
              "problema": "La risoluzione estesa permette di battezzare variabili nuove come combinazione delle vecchie. Con questa mossa i cassetti hanno dimostrazioni corte. La domanda: esiste una formula per cui ogni dimostrazione estesa è lunghissima?",
              "stato": "Nessuno lo sa, e nessuno sa nemmeno avvicinarsi. Non esiste nessun limite inferiore per questo sistema, per nessuna formula. È il muro più alto della complessità delle dimostrazioni.",
              "provato": [
                      "Tutte le tecniche che funzionano sulla risoluzione (larghezza, interpolazione, giochi) non scalano",
                      "Le formule più dure note (cassetti, parità, casuali) hanno tutte dimostrazioni estese corte",
                      "Noi: abbiamo scritto e verificato queste dimostrazioni corte, confermando che il muro è lì"
              ],
              "serve": [
                      "Una tecnica per dimostrare che una certa formula NON ha dimostrazioni corte in un sistema che può inventare variabili",
                      "Equivale a un limite inferiore per i circuiti booleani, e quindi riporta all'altro muro"
              ],
              "partire": [
                      "Leggere il programma di Cook e Reckhow (1979), che ha inquadrato tutta la questione",
                      "Capire perché l'interpolazione funziona per sistemi deboli e si rompe qui",
                      "Guardare i nostri generatori di prove: sono esempi concreti di quanto queste dimostrazioni siano potenti"
              ]
      } },
    { id: "prove_llm", flusso: "f_prove", nasce: 4, muore: null, stato: "viva", chi: "noi",
      quando: "giorno 5", titolo: "Un modello scrive la prova, un programma la verifica",
      testo: "Due famiglie nascoste riconosciute, generatori corretti anche su istanze mai viste. Si ferma quando cambia la rappresentazione.",
      genera: ["solver_cert", "layer"] },
    { id: "casuali", flusso: "f_prove", nasce: 4, muore: null, stato: "aperta", chi: "noi",
      quando: "oggi", titolo: "Le casuali insoddisfacibili",
      testo: "Pre-processamento, Gauss, rilassamento lineare, gradiente: tutti morti. Polinomiali solo con circa n^1,5 vincoli.",
      genera: [],
      scheda: {
              "difficolta": 3,
              "porta": "Capire dove vive la difficoltà",
              "chi": "Feige, Ofek, Schoenebeck, Beame, Pitassi",
              "prerequisiti": "Niente di speciale. È il nostro punto debole misurato, e il codice è in casuali.py.",
              "problema": "Le formule casuali senza soluzione sono il caso puro: nessuna struttura da sfruttare, nessuna traccia. Perché sono così dure e cosa servirebbe per certificarle in fretta?",
              "stato": "Si sa che diventano facili da certificare solo quando i vincoli crescono come n elevato a 1,5. Sotto quella soglia si congettura che nessun metodo veloce funzioni.",
              "provato": [
                      "Noi: pre-processamento, Gauss, rilassamento lineare, gradiente, tutti falliti con il loro criterio di morte",
                      "Letteratura: i metodi spettrali funzionano solo sopra la soglia; le gerarchie di rilassamenti richiedono troppi livelli"
              ],
              "serve": [
                      "Un metodo che certifichi l'assenza di soluzione sotto la soglia. Molti pensano che non esista, ed è una congettura usata per dimostrare altre cose"
              ],
              "partire": [
                      "È la strada dove un esperimento costa poco e il risultato si vede subito",
                      "Il nostro casuali.py è già il banco di prova: aggiungere una trasformazione nuova è mezza giornata",
                      "Attenzione: è anche la strada dove la teoria dice più chiaramente che non si passa"
              ]
      } },
    { id: "npconp", flusso: "f_prove", nasce: 5, muore: null, stato: "aperta", chi: "altri",
      quando: "1979", titolo: "NP = coNP? Il programma di Cook e Reckhow",
      testo: "Esiste un sistema di prova in cui OGNI formula insoddisfacibile ha una prova corta? Se no, P ≠ NP.",
      genera: ["g_pnonnp"],
      scheda: {
              "difficolta": 5,
              "porta": "P ≠ NP",
              "chi": "Cook, Reckhow, e tutta la complessità delle dimostrazioni",
              "prerequisiti": "La differenza tra trovare una soluzione e dimostrare che non esiste. È il primo tema dell'articolo.",
              "problema": "Esiste un sistema di dimostrazione in cui OGNI formula senza soluzione ha una dimostrazione corta? Se la risposta è no, allora P ≠ NP. È il programma di ricerca più lineare verso il traguardo grande.",
              "stato": "Aperto dal 1979. Si procede per gradi: si prende un sistema di dimostrazione sempre più potente e si cerca di trovargli una formula dura. Si è arrivati fino a sistemi di media potenza; i sistemi forti resistono.",
              "provato": [
                      "Risoluzione: chiusa nel 1985-1988 (tre famiglie dure)",
                      "Sistemi algebrici e a disuguaglianze: chiusi negli anni '90",
                      "Sistemi forti (Frege, risoluzione estesa): nessun risultato, in nessuna direzione"
              ],
              "serve": [
                      "Salire di un gradino: un limite inferiore per un sistema più potente di quelli già chiusi",
                      "Oppure una dimostrazione che una scala di sistemi non si ferma mai"
              ],
              "partire": [
                      "Capire la scala dei sistemi di dimostrazione, dal più debole al più forte",
                      "Studiare come è stato chiuso il gradino precedente: è il modello di come si chiude il successivo",
                      "Il nostro verificatore è un modo concreto per toccare con mano che cos'è un sistema di dimostrazione"
              ]
      } },

    // ----------------------------------------------- circuiti
    { id: "circuiti", flusso: "f_circ", nasce: 3, muore: null, stato: "aperta", chi: "altri",
      quando: "dagli anni '80", titolo: "Limiti inferiori sui circuiti",
      testo: "Serve dimostrare che un problema di NP richiede circuiti enormi. Il meglio pubblicato per circuiti generali: circa 3,1·n porte.",
      genera: ["naturali", "g_pnonnp"],
      scheda: {
              "difficolta": 5,
              "porta": "P ≠ NP",
              "chi": "Razborov, Smolensky, Williams, Li, Yang, Chen, Hirahara, Ren",
              "prerequisiti": "Che cos'è un circuito logico e perché contare le porte misura la difficoltà. C'è in approfondimenti.md, sezione 10.",
              "problema": "Dimostrare che un problema preciso di NP richiede circuiti con un numero di porte più che polinomiale. Sarebbe P ≠ NP.",
              "stato": "Il miglior risultato pubblicato per circuiti generali è circa 3,1·n porte (2022). Serve superpolinomiale. La distanza non è tecnica, è concettuale: quasi tutte le funzioni richiedono circuiti enormi, ma non sappiamo indicarne una precisa dentro NP.",
              "provato": [
                      "Eliminazione delle porte: arriva a pochi multipli di n e si ferma",
                      "Metodi algebrici: funzionano solo su classi ristrette di circuiti",
                      "Tre barriere dimostrate contro le tecniche note: relativizzazione (1975), prove naturali (1994), algebrizzazione (2008)",
                      "Noi: un modello ha scritto limiti inferiori per funzioni di 4 bit, e si vede il muro già lì"
              ],
              "serve": [
                      "Una tecnica che schivi tutte e tre le barriere. Oggi se ne conosce una sola famiglia: usare algoritmi veloci per ottenere limiti inferiori"
              ],
              "partire": [
                      "Capire bene le tre barriere: dicono quali metodi NON possono funzionare, e sono la mappa del campo",
                      "Guardare il nostro mcsp.py: il circuito minimo come formula, per vedere il problema dall'interno",
                      "Seguire la linea di Williams (2011), che è l'unica porta aperta"
              ]
      } },
    { id: "naturali", flusso: "f_circ", nasce: 4, muore: 4, stato: "morta", chi: "altri",
      quando: "1994", titolo: "Prove naturali: una barriera dimostrata",
      testo: "Un metodo facile da controllare e valido per molte funzioni non può dare limiti forti, se la crittografia esiste. Premio Gödel 2007.",
      genera: ["algoritmi"] },
    { id: "relativ", flusso: "f_circ", nasce: 2, muore: 2, stato: "morta", chi: "altri",
      quando: "1975, 2008", titolo: "Relativizzazione e algebrizzazione",
      testo: "I metodi che continuano a valere aggiungendo un oracolo non possono decidere P vs NP. Due barriere, a trent'anni di distanza.",
      genera: ["algoritmi"] },
    { id: "algoritmi", flusso: "f_circ", nasce: 5, muore: null, stato: "promettente", chi: "altri",
      quando: "2011", titolo: "Algoritmi che danno limiti inferiori",
      testo: "Un algoritmo appena più veloce della forza bruta per una classe di circuiti dà un limite inferiore. È l'unico metodo noto che schiva tutte le barriere.",
      genera: ["g_pnonnp"],
      scheda: {
              "difficolta": 4,
              "porta": "P ≠ NP",
              "chi": "Ryan Williams e la sua scuola",
              "prerequisiti": "Sapere che cosa sono le barriere ai limiti inferiori. Nella scheda sui circuiti.",
              "problema": "Scoperta sorprendente: se trovi un algoritmo anche solo un po' più veloce della forza bruta per controllare una classe di circuiti, ne ricavi automaticamente un limite inferiore per quella classe. Fare algoritmi invece di dimostrare l'impossibilità.",
              "stato": "Funziona davvero: nel 2011 ha dato il primo limite inferiore nuovo dopo decenni per una classe di circuiti. È l'unico metodo noto che schiva tutte e tre le barriere. La domanda è quanto in alto si può salire con questa leva.",
              "provato": [
                      "Applicato con successo a classi di circuiti di profondità limitata",
                      "Ogni estensione richiede un algoritmo nuovo per una classe più ampia, e lì ci si ferma"
              ],
              "serve": [
                      "Un algoritmo più veloce della forza bruta per una classe di circuiti più generale di quelle già fatte"
              ],
              "partire": [
                      "È la strada più adatta a chi ragiona da programmatore: l'obiettivo è un algoritmo, non una dimostrazione di impossibilità",
                      "Capire il meccanismo che trasforma un algoritmo in un limite inferiore",
                      "Studiare quali classi di circuiti sono già cadute e quale è la prossima"
              ]
      } },
    { id: "tempospazio", flusso: "f_circ", nasce: 5, muore: null, stato: "promettente", chi: "altri",
      quando: "2025", titolo: "Tempo contro spazio",
      testo: "Ogni calcolo in tempo t si simula in spazio circa radice di t. Primo movimento su confini fermi da quarant'anni.",
      genera: ["g_pnonnp"],
      scheda: {
              "difficolta": 4,
              "porta": "P ≠ NP (indirettamente)",
              "chi": "Ryan Williams, 2025",
              "prerequisiti": "La differenza tra quanto tempo serve e quanta memoria serve.",
              "problema": "Quanta memoria basta per simulare un calcolo lungo? Nel 2025 si è dimostrato che ogni calcolo in tempo t si può fare con memoria circa radice di t: molto meno di quanto si pensasse.",
              "stato": "È il primo movimento su confini fermi da quarant'anni, ed è recentissimo. Nessuno sa ancora quanto lontano arrivi.",
              "provato": [
                      "I limiti precedenti erano fermi dagli anni '70",
                      "Il risultato nuovo è così recente che le sue conseguenze sono ancora da esplorare"
              ],
              "serve": [
                      "Spingere il risultato fino a separare due classi di complessità, il che sarebbe un passo verso il traguardo"
              ],
              "partire": [
                      "È la strada più fresca di tutte: poca letteratura da recuperare",
                      "Capire perché la memoria si comporta diversamente dal tempo",
                      "Seguire i lavori che citano il risultato del 2025: il campo si sta muovendo adesso"
              ]
      } },
    { id: "limiti_noi", flusso: "f_circ", nasce: 4, muore: 4, stato: "morta", chi: "noi",
      quando: "oggi", titolo: "Un modello dimostra un limite inferiore (in miniatura)",
      testo: "Funzioni di 4 bit: la prova esiste, è corretta, ed è solo 2-3 volte più corta della ricerca cieca. Il ragionamento la rende spiegabile, non breve.",
      genera: [] },

    // ----------------------------------------------- meta-complessità
    { id: "metadomanda", flusso: "f_meta", nasce: 3, muore: null, stato: "viva", chi: "noi",
      quando: "oggi", titolo: "Quanto costa TROVARE la conoscenza breve",
      testo: "La riformulazione corretta dell'intuizione di partenza. Non quanta conoscenza serve, ma quanto costa ottenerla.",
      genera: ["owf", "mcsp"] },
    { id: "owf", flusso: "f_meta", nasce: 5, muore: null, stato: "promettente", chi: "altri",
      quando: "2020", titolo: "Crittografia ⇔ difficoltà di comprimere",
      testo: "Le funzioni a senso unico esistono se e solo se calcolare la descrizione più breve è difficile in media. Liu e Pass.",
      genera: ["g_mondi"],
      scheda: {
              "difficolta": 4,
              "porta": "Sapere in quale dei cinque mondi viviamo",
              "chi": "Liu, Pass, Hirahara, Impagliazzo",
              "prerequisiti": "Che cos'è una funzione a senso unico: facile da calcolare, difficile da invertire.",
              "problema": "Esistono davvero le funzioni a senso unico? Tutta la crittografia lo assume, nessuno lo ha dimostrato. Nel 2020 si è scoperto che equivale esattamente a: trovare la descrizione più breve di una sequenza è difficile in media.",
              "stato": "Aperto, ma con una svolta recente: ora la domanda è riformulata in termini di compressione, che è un terreno più maneggevole della crittografia.",
              "provato": [
                      "Decenni di tentativi di costruire funzioni a senso unico dimostrabilmente sicure: nessuno è riuscito",
                      "La riformulazione del 2020 non risolve, ma sposta la domanda su un oggetto più studiabile"
              ],
              "serve": [
                      "Dimostrare che calcolare la descrizione più breve è difficile in media, oppure trovare un modo di farlo in fretta"
              ],
              "partire": [
                      "Leggere i cinque mondi di Impagliazzo: è un articolo breve e discorsivo che inquadra tutto",
                      "Poi l'introduzione del lavoro di Liu e Pass, saltando le dimostrazioni",
                      "Il nostro esperimento sulla compressione (approfondimenti.md, sezione 8) mostra il fenomeno dal vivo"
              ]
      } },
    { id: "mcsp", flusso: "f_meta", nasce: 5, muore: null, stato: "promettente", chi: "altri",
      quando: "2018-2024", titolo: "MCSP è NP-difficile?",
      testo: "Il problema simbolo: dato il comportamento di una funzione, trovare il circuito più piccolo. Se cadesse, collegherebbe caso medio e limiti inferiori.",
      genera: ["g_pnonnp", "g_mondi"],
      scheda: {
              "difficolta": 5,
              "porta": "P ≠ NP e i cinque mondi",
              "chi": "Kabanets, Cai, Allender, Hirahara, Oliveira, Santhanam",
              "prerequisiti": "La complessità di Kolmogorov in versione semplice. La guida di studio che abbiamo scritto (guida_studio.html) copre esattamente questo.",
              "problema": "Dato il comportamento completo di una funzione, trovare il circuito più piccolo che la calcola. È il problema simbolo della meta-complessità, cioè della tua domanda: quanto costa trovare la conoscenza breve?",
              "stato": "Aperto da decenni. Si sa una cosa curiosa: dimostrare che è difficile, con i metodi usuali, darebbe automaticamente limiti inferiori oggi fuori portata. Quindi è difficile dimostrare che è difficile.",
              "provato": [
                      "Metodi usuali di riduzione: bloccati dal risultato di Kabanets e Cai (2000)",
                      "Dal 2022 cadono versioni parziali e approssimate, ma non il problema centrale"
              ],
              "serve": [
                      "Una riduzione di tipo nuovo, che non ricada nei metodi usuali. I lavori del 2022-2023 vanno in quella direzione"
              ],
              "partire": [
                      "Il nostro mcsp.py scrive il problema come formula: è il modo più concreto per capirlo",
                      "La guida di studio porta dalle basi allo stato dell'arte in un pomeriggio",
                      "È la strada più vicina all'intuizione da cui siamo partiti"
              ]
      } },

    // ----------------------------------------------- cambiare la domanda
    { id: "esponente", flusso: "f_domanda", nasce: 3, muore: null, stato: "aperta", chi: "altri",
      quando: "1999-2019", titolo: "Migliorare l'esponente invece di eliminarlo",
      testo: "Da 2ⁿ a 1,307ⁿ, un decimale alla volta. L'unica categoria con successi veri su problemi NP-completi.",
      genera: ["caso_tipico"],
      scheda: {
              "difficolta": 2,
              "porta": "Risultati pubblicabili senza toccare P vs NP",
              "chi": "Schöning, Paturi, Pudlák, Zane, Hertli, Hansen",
              "prerequisiti": "Nessuno, oltre a saper misurare. È la strada più accessibile di tutte.",
              "problema": "Dato che il costo è della forma b elevato a n, quanto vale b? Dal 1999 si è scesi da 2 a 1,307, un decimale alla volta. Ogni decimale è un articolo scientifico.",
              "stato": "Viva e produttiva. È l'unica categoria con successi veri e continui su problemi NP-completi.",
              "provato": [
                      "Passeggiata casuale con ripartenze (1999), e una lunga serie di miglioramenti fino al 2019",
                      "Noi: misurato il caso tipico, dove la base è 1,03 contro l'1,31 garantito nel caso peggiore"
              ],
              "serve": [
                      "Un'idea algoritmica che abbassi la base, anche di poco, con dimostrazione sul caso peggiore"
              ],
              "partire": [
                      "È la strada giusta per un contributo reale senza anni di studio: si misura, si confronta, si pubblica",
                      "Il nostro esponente.py è il punto di partenza: aggiungere un algoritmo e confrontarlo è lavoro di giorni",
                      "Il salto tra caso peggiore e caso tipico è un tema che quasi nessuno racconta bene: c'è spazio"
              ]
      } },
    { id: "caso_tipico", flusso: "f_domanda", nasce: 4, muore: null, stato: "viva", chi: "noi",
      quando: "giorno 5", titolo: "Caso peggiore contro caso tipico",
      testo: "Misurato: sul caso tipico la base è 1,03 contro l'1,31 garantito nel peggiore. Due mondi diversi, e la teoria parla del primo.",
      genera: ["solver_cert"] },

    // ----------------------------------------------- traguardi
    { id: "g_solver", flusso: "f_cono", nasce: 6, muore: null, stato: "traguardo", chi: "noi",
      quando: "alla nostra portata", titolo: "Solver verificati più forti",
      testo: "Certificati per famiglie dove i solver falliscono. Ci siamo già arrivati in piccolo: è il traguardo pratico.",
      genera: [] },
    { id: "g_mondi", flusso: "f_meta", nasce: 6, muore: null, stato: "traguardo", chi: "altri",
      quando: "traguardo intermedio", titolo: "Sapere in quale dei cinque mondi viviamo",
      testo: "Algorithmica, Heuristica, Pessiland, Minicrypt o Cryptomania. Più vicino dei due grandi, e deciderebbe se la crittografia esiste davvero.",
      genera: [] },
    { id: "g_pnonnp", flusso: "f_circ", nasce: 6, muore: null, stato: "traguardo", chi: "altri",
      quando: "il traguardo grande", titolo: "P ≠ NP",
      testo: "Un limite inferiore superpolinomiale per un problema di NP. È dove puntano quasi tutte le strade ancora vive.",
      genera: [] },
    { id: "g_pnp", flusso: "f_forza", nasce: 6, muore: null, stato: "traguardo", chi: "noi",
      quando: "l'altra faccia", titolo: "P = NP",
      testo: "Un algoritmo polinomiale per SAT con dimostrazione su ogni istanza. Nessuna strada nota ci punta: nessuna delle nostre, e nessuna della letteratura.",
      genera: [] },
  ],

  // archi che attraversano i flussi e che vale la pena di evidenziare
  alias: { solver_cert: "g_solver" },
};
