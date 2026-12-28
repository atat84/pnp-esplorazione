// Dati della mappa dei traguardi: da sinistra (dove siamo) a destra (i traguardi).
// Si modifica solo questo file. La mappa ad albero resta in mappa_dati.js.
//
// COLONNE: 0 = punto di partenza, 1 = strade percorse da noi, 2 = tecniche note,
//          3 = ponti teorici, 4 = traguardi.
// STATI: "chiusa" (morta), "corso" (la stiamo percorrendo), "aperta" (nessuno
//        l'ha chiusa), "promettente" (ricerca attiva altrui), "traguardo".

const TRAGUARDI = {
  titolo: "Dove portano le strade: dalla nostra ricerca ai traguardi",
  sottotitolo:
    "Si legge da sinistra a destra. A sinistra da dove siamo partiti, al centro le strade percorse e le " +
    "tecniche note, a destra i traguardi. Una freccia dice \"se questa strada arrivasse in fondo, porterebbe lì\".",
  aggiornata: "28 dicembre 2026",

  colonne: ["Da dove siamo partiti", "Le nostre strade", "Le tecniche note",
            "I ponti teorici", "I traguardi"],

  nodi: [
    // ---------------------------------------------------------------- col 0
    { id: "idea", col: 0, stato: "corso", titolo: "L'idea di partenza",
      testo: "Provare tutte le strade in parallelo, con una conoscenza che riduce il dominio.",
      a: ["parallelo", "conoscenza"] },

    // ---------------------------------------------------------------- col 1
    { id: "parallelo", col: 1, stato: "chiusa", titolo: "Esplorazione parallela",
      testo: "È la definizione stessa di NP: descrive la domanda, non la risolve. Servono 2ⁿ esploratori.",
      a: [] },
    { id: "conoscenza", col: 1, stato: "corso", titolo: "Conoscenza che riduce il dominio",
      testo: "Vera (Shannon), ma serve tutto tranne log n bit. Misurata: backdoor 16-83% su ogni famiglia.",
      a: ["instradatore", "layer", "metacompl"] },
    { id: "instradatore", col: 1, stato: "chiusa", titolo: "Instradatore: riconoscere e scegliere il metodo",
      testo: "Funziona sulle scritture note, cade sui mascheramenti. Cinque giri di campagna rosso contro blu.",
      a: ["porta1"] },
    { id: "layer", col: 1, stato: "corso", titolo: "Layer di riduzione + normalizzatori + generatori",
      testo: "39 formule su 39 certificate. Ogni normalizzatore annulla una famiglia di riscritture; le riscritture sono infinite.",
      a: ["porta1", "applicazioni"] },
    { id: "metacompl", col: 1, stato: "corso", titolo: "Quanto costa trovare la conoscenza breve",
      testo: "La nostra domanda, nella forma in cui la studiano gli specialisti: meta-complessità.",
      a: ["mcsp", "owf"] },
    { id: "casuali", col: 1, stato: "aperta", titolo: "Le casuali insoddisfacibili",
      testo: "Nessuna trasformazione standard le cattura. Polinomiali solo con circa n^1,5 vincoli.",
      a: ["res"] },

    // ---------------------------------------------------------------- col 2
    { id: "res", col: 2, stato: "chiusa", titolo: "Risoluzione e CDCL",
      testo: "Limiti inferiori esponenziali su cassetti (Haken 1985), parità (Urquhart 1987), casuali (Chvátal-Szemerédi 1988).",
      a: ["npconp"] },
    { id: "ext", col: 2, stato: "aperta", titolo: "Risoluzione estesa e sistemi di prova forti",
      testo: "Nessun limite inferiore noto. Automatizzarla romperebbe RSA (Krajíček-Pudlák 1998).",
      a: ["npconp"] },
    { id: "porta1", col: 2, stato: "chiusa", titolo: "Riconoscere la struttura dell'istanza",
      testo: "Nella sostanza è coNP-difficile (nostro lemma). Alla lettera, un cambio di scrittura vince sempre.",
      a: ["npconp"] },
    { id: "circuiti", col: 2, stato: "aperta", titolo: "Limiti inferiori sui circuiti",
      testo: "Il meglio pubblicato per circuiti generali: circa 3,1·n porte (Li-Yang 2022). Serve superpolinomiale.",
      a: ["pnonnp"] },
    { id: "naturali", col: 2, stato: "chiusa", titolo: "Prove naturali",
      testo: "Un metodo facile da controllare e valido per molte funzioni non può dare limiti forti, se la crittografia esiste (Razborov-Rudich 1994).",
      a: ["circuiti"] },
    { id: "relativ", col: 2, stato: "chiusa", titolo: "Relativizzazione e algebrizzazione",
      testo: "I metodi che valgono anche con un oracolo non possono decidere P vs NP (Baker-Gill-Solovay 1975; Aaronson-Wigderson 2008).",
      a: ["pnonnp"] },
    { id: "applicazioni", col: 2, stato: "corso", titolo: "Usi pratici fuori da questa ricerca",
      testo: "Certificati verificabili per solver, pre-processamento con prova, scelta del metodo. Vedi applicazioni.md.",
      a: [] },

    // ---------------------------------------------------------------- col 3
    { id: "mcsp", col: 3, stato: "promettente", titolo: "MCSP è NP-difficile?",
      testo: "Il problema simbolo della meta-complessità. Aperto da decenni; una prova con i metodi usuali darebbe limiti inferiori oggi fuori portata (Kabanets-Cai 2000).",
      a: ["pnonnp", "medio"] },
    { id: "owf", col: 3, stato: "promettente", titolo: "Esistono le funzioni a senso unico?",
      testo: "Equivale a: trovare la descrizione più breve è difficile in media (Liu-Pass 2020). Decide il confine tra due dei cinque mondi.",
      a: ["mondi"] },
    { id: "medio", col: 3, stato: "promettente", titolo: "Caso peggiore = caso medio dentro NP?",
      testo: "Seguirebbe dalla NP-difficoltà di versioni approssimate dei problemi di descrizione minima (Hirahara 2018).",
      a: ["mondi"] },
    { id: "amplif", col: 3, stato: "promettente", titolo: "Amplificazione della difficoltà",
      testo: "Un limite inferiore appena più che lineare su certe versioni di MCSP implicherebbe NP ⊄ P/poly (Oliveira-Santhanam 2018).",
      a: ["pnonnp"] },
    { id: "npconp", col: 3, stato: "aperta", titolo: "NP = coNP?",
      testo: "Esiste un sistema di prova in cui ogni formula insoddisfacibile ha una prova corta? Se no, P ≠ NP. Programma di Cook-Reckhow, 1979.",
      a: ["pnonnp"] },
    { id: "tempospazio", col: 3, stato: "promettente", titolo: "Tempo contro spazio",
      testo: "Ogni calcolo in tempo t si simula in spazio circa radice di t (Williams 2025). Primo movimento sui confini dopo quarant'anni.",
      a: ["pnonnp"] },
    { id: "algoritmi", col: 3, stato: "promettente", titolo: "Algoritmi che danno limiti inferiori",
      testo: "Un algoritmo un po' più veloce della forza bruta per una classe di circuiti dà un limite inferiore (Williams 2011). Aggira le prove naturali.",
      a: ["circuiti", "pnonnp"] },

    // ---------------------------------------------------------------- col 4
    { id: "pnp", col: 4, stato: "traguardo", titolo: "P = NP",
      testo: "Un algoritmo polinomiale per SAT, con dimostrazione di correttezza su ogni istanza. Nessuna strada nota ci punta: chi ci crede è una minoranza.",
      a: [] },
    { id: "pnonnp", col: 4, stato: "traguardo", titolo: "P ≠ NP",
      testo: "Un limite inferiore superpolinomiale per un problema di NP. È dove puntano quasi tutte le strade vive.",
      a: [] },
    { id: "mondi", col: 4, stato: "traguardo", titolo: "Sapere in quale dei cinque mondi viviamo",
      testo: "Traguardo intermedio reale: Algorithmica, Heuristica, Pessiland, Minicrypt o Cryptomania (Impagliazzo 1995). Più vicino dei due grandi.",
      a: [] },
    { id: "solver", col: 4, stato: "traguardo", titolo: "Solver verificati più forti",
      testo: "Traguardo pratico, alla nostra portata: certificati per famiglie dove i solver falliscono. È dove il nostro layer è già arrivato.",
      a: [] },
  ],

  // archi aggiuntivi verso i traguardi pratici
  extra: [["layer", "solver"], ["applicazioni", "solver"], ["ext", "solver"]],
};
