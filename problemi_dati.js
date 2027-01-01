// Schede dei problemi aperti affrontabili, con la loro corsa dedicata.
// Ogni problema e' un sotto-percorso con le sue fasi e il suo traguardo.
// Si legge con problema.html?id=<id>. L'elenco sta in indice.html.
//
// stelle: quanto e' duro, da 1 a 5.
// corsa.strade: fase (indice in corsa.fasi), stato, titolo, testo, genera.
//   stati: "fatto" | "corso" | "aperto" | "chiuso" | "traguardo"

const PROBLEMI = [

// ---------------------------------------------------------------------------
{
  id: "esponente",
  titolo: "Abbassare l'esponente di SAT",
  stelle: 2,
  chi: "altri",
  porta: "Un risultato pubblicabile, senza toccare P vs NP",
  sommario: "Non chiedersi se si puo' fare in fretta, ma quanto esattamente costa. Dal 1999 la base e' scesa da 2 a 1,307, un decimale alla volta.",
  analogia: {
    titolo: "La corsa dei cento metri",
    testo: "Nessuno chiede piu' se un umano puo' correre i cento metri in cinque secondi: non succedera'. Si lavora sui centesimi. Qui e' uguale: il costo e' una base elevata al numero di variabili, e il lavoro serio e' abbassare quella base. Ogni centesimo e' un articolo scientifico."
  },
  problema: [
    "Risolvere una formula con n variabili per forza bruta costa 2 elevato a n. La domanda non e' se si puo' fare in tempo polinomiale, ma: qual e' la base piu' piccola possibile?",
    "Il metodo di Schoning del 1999 e' disarmante: parti da una risposta a caso, finche' c'e' una regola violata scegline una e cambia a caso una delle sue variabili, e dopo un po' di mosse ricomincia da capo. Nessuna intelligenza, nessuna memoria. Eppure ha una garanzia dimostrata."
  ],
  stato_attuale: [
    "La discesa e' continua e documentata: 2 con la forza bruta, 1,334 con Schoning nel 1999, 1,308 con il metodo PPSZ, 1,307 nel 2019.",
    "La congettura che la discesa si fermi sopra 1 si chiama ETH ed e' uno dei pilastri su cui si appoggiano moltissimi altri risultati. Quindi lavorare qui ha senso anche se nessuno crede che si arrivi a 1."
  ],
  provato: [
    { cosa: "Passeggiata casuale con ripartenze (Schoning 1999)", esito: "Funziona, garanzia 1,334. E' la base di tutto il filone." },
    { cosa: "Metodo PPSZ e i suoi affinamenti", esito: "Scende a 1,308. Gli affinamenti successivi guadagnano millesimi." },
    { cosa: "Hansen e altri, 2019", esito: "1,307. L'ultimo miglioramento pubblicato." },
    { cosa: "Nostro: misurare il caso tipico invece del caso peggiore", esito: "Sulle formule casuali con soluzione la base misurata e' 1,03 per il solver moderno, contro l'1,31 garantito nel caso peggiore. Due mondi diversi." }
  ],
  serve: [
    "Un'idea algoritmica che abbassi la base, anche di pochissimo, con una dimostrazione valida nel caso peggiore.",
    "Oppure, piu' alla portata: misurare bene il divario tra caso peggiore e caso tipico, che quasi nessuno racconta."
  ],
  ipotesi: [
    { nome: "Ibridare due metodi", idea: "La passeggiata casuale e il metodo PPSZ falliscono su istanze diverse. Un algoritmo che sceglie l'uno o l'altro in base a una misura rapida potrebbe ereditare il meglio.", perche: "E' il modo in cui sono nati i miglioramenti precedenti.", morte: "Se la misura rapida costa piu' del guadagno, o se le istanze difficili per uno lo sono anche per l'altro." },
    { nome: "Partire meglio invece che a caso", idea: "Schoning parte da una risposta casuale. Partire da una risposta ottenuta con una regola veloce cambia la garanzia?", perche: "La dimostrazione originale usa solo che la partenza sia casuale: cambiarla richiede rifare il conto, e forse si guadagna.", morte: "Se il conto rifatto da' una garanzia peggiore, come e' gia' successo ad altri tentativi." },
    { nome: "Misurare il divario", idea: "Costruire una scala di famiglie che vanno dal caso tipico al caso peggiore e misurare come la base sale lungo la scala.", perche: "E' alla nostra portata: abbiamo gia' il banco in esponente.py.", morte: "Nessuno: e' una misura. Il rischio e' solo di trovare numeri gia' noti." }
  ],
  prerequisiti: "Nessuno oltre al saper misurare. E' la strada piu' accessibile di tutte.",
  nostro: "Il codice e' in codice/esponente.py, i risultati in 04_storia_e_ipotesi/ipotesi6.md. Aggiungere un algoritmo e confrontarlo e' lavoro di giorni, non di anni.",
  letture: [
    { titolo: "Il nostro documento sull'esponente", dove: "04_storia_e_ipotesi/ipotesi6.md", livello: "accessibile" },
    { titolo: "L'algoritmo di Schoning, descritto in due pagine in qualunque corso di algoritmi", dove: "", livello: "accessibile" }
  ],
  corsa: {
    fasi: ["La domanda", "Il primo metodo", "I miglioramenti", "Dove siamo", "Il traguardo"],
    strade: [
      { id: "e0", fase: 0, stato: "fatto", titolo: "Quanto costa davvero?", testo: "Si smette di chiedere se e' polinomiale e si misura la base.", genera: ["e1"] },
      { id: "e1", fase: 1, stato: "fatto", titolo: "Passeggiata casuale (1999)", testo: "Base 1,334, con una dimostrazione semplice.", genera: ["e2", "e3"] },
      { id: "e2", fase: 2, stato: "fatto", titolo: "PPSZ e affinamenti", testo: "Base 1,308, poi 1,307 nel 2019.", genera: ["e4"] },
      { id: "e3", fase: 2, stato: "fatto", titolo: "Il caso tipico, misurato da noi", testo: "Base 1,03 sulle casuali con soluzione: il caso peggiore e' un altro mondo.", genera: ["e5"] },
      { id: "e4", fase: 3, stato: "aperto", titolo: "Il prossimo millesimo", testo: "Serve un'idea algoritmica nuova con garanzia nel caso peggiore.", genera: ["e6"] },
      { id: "e5", fase: 3, stato: "corso", titolo: "Misurare il divario lungo una scala", testo: "Famiglie che vanno dal tipico al peggiore, e come sale la base.", genera: ["e6"] },
      { id: "e6", fase: 4, stato: "traguardo", titolo: "Un risultato pubblicabile", testo: "Qui il traguardo e' realistico: un decimale, o una misura che nessuno ha fatto bene.", genera: [] }
    ]
  }
},

// ---------------------------------------------------------------------------
{
  id: "catalogo",
  titolo: "Il nostro layer su tutte le famiglie note",
  stelle: 2,
  chi: "noi",
  porta: "Solver verificati piu' forti",
  sommario: "Il nostro sistema certifica 39 riscritture su tre famiglie. Spinto su tutto il catalogo delle famiglie classiche, quali non riesce a certificare, e che cosa hanno in comune?",
  analogia: {
    titolo: "Il mazzo di chiavi",
    testo: "Abbiamo un mazzo di chiavi che apre molte porte. La domanda interessante non e' quante ne apre, ma quali restano chiuse e se quelle porte hanno la stessa serratura. Se ce l'hanno, manca una chiave sola."
  },
  problema: [
    "Il layer riconosce come un problema e' stato scritto, lo riporta alla forma naturale e produce una dimostrazione verificabile. Finora l'abbiamo provato su tre famiglie.",
    "Il catalogo ne contiene 26, prese dai classici della complessita' delle dimostrazioni: cassetti in sei varianti, parita', Urquhart, scacchiera mutilata, principio dell'ordinamento, formule dei sassolini, conteggio modulo k, Ramsey, somma di sottoinsiemi, fattorizzazione, casuali. Ognuna in sei scritture diverse."
  ],
  stato_attuale: [
    "La corsa e' in esecuzione adesso. Il primo risultato e' gia' arrivato: la scacchiera mutilata non passava, perche' e' un conteggio in cui ogni tessera tocca due vincoli invece di uno. Aggiunto il normalizzatore giusto, da 0 a 10 casi su 12.",
    "E' esattamente il tipo di scoperta che cercavamo: il catalogo ci ha detto quale principio mancava."
  ],
  provato: [
    { cosa: "Otto normalizzatori con certificato", esito: "Coprono 39 riscritture su 39 delle tre famiglie di partenza." },
    { cosa: "Generatori scritti da modelli linguistici", esito: "Funzionano anche su istanze mai viste della stessa famiglia." },
    { cosa: "Generatore di Gauss per i sistemi lineari", esito: "Chiude il caso del cambio di base, in qualunque base." },
    { cosa: "Normalizzatore dell'accoppiamento", esito: "Nato dal catalogo, risolve la scacchiera mutilata." }
  ],
  serve: [
    "Finire la corsa e fare l'elenco delle famiglie non risolte.",
    "Misurare che cosa hanno in comune: backdoor, regolarita' del grafo, larghezza delle clausole imparate.",
    "Se emerge un principio mancante, scrivere il normalizzatore o il generatore corrispondente."
  ],
  ipotesi: [
    { nome: "Due principi soli", idea: "Tutto quello che il layer risolve, lo risolve perche' sotto c'e' un conteggio oppure una parita'. Le non risolte saranno quelle che non ricadono in nessuno dei due.", perche: "E' il tratto comune di tutti i successi finora.", morte: "Se tra le non risolte ce n'e' una che e' chiaramente un conteggio o una parita', l'ipotesi e' sbagliata e la ragione e' un'altra." },
    { nome: "La rappresentazione, non il principio", idea: "Le non risolte potrebbero essere famiglie di cui conosciamo il principio, ma scritte in modo che il riconoscimento non scatta.", perche: "E' quello che e' successo alla scacchiera mutilata.", morte: "Se aggiungendo il normalizzatore giusto si risolvono, l'ipotesi e' confermata e il lavoro continua." },
    { nome: "L'aritmetica resta fuori", idea: "Somma di sottoinsiemi e fattorizzazione non hanno ne' conteggio ne' parita': hanno numeri. Potrebbero servire dimostrazioni di tipo aritmetico.", perche: "Sono le due famiglie piu' lontane dalle altre.", morte: "Se risultano risolte dal layer esistente, non c'e' niente di speciale." }
  ],
  prerequisiti: "Nessuno: il codice e' nostro e gira. Serve solo pazienza mentre il banco finisce.",
  nostro: "Banco finito: 156 prove su 26 famiglie, 68 certificate. Le non risolte sono di tre tipi: facili ma senza un generatore (sassolini, ordinamento, aritmetica), conteggi in un modulo diverso da 2 (ora il generatore gauss_mod_gen.py certifica il modulo 3 in 6 secondi e il modulo 4 in 10 minuti, oltre il tetto di 7 minuti del banco), davvero difficili (Ramsey, casuali). Il banco e' in codice/banco_generale.py, il catalogo in codice/catalogo.py, la libreria in codice/normalizzatori.py. La documentazione in 04_storia_e_ipotesi/normalizzatori.md.",
  letture: [
    { titolo: "La libreria di normalizzatori", dove: "04_storia_e_ipotesi/normalizzatori.md", livello: "accessibile" },
    { titolo: "Le sette porte chiuse", dove: "03_layer_di_riduzione/esclusioni.md", livello: "accessibile" }
  ],
  corsa: {
    fasi: ["Il sistema", "La prova su tre famiglie", "Tutto il catalogo", "L'analisi", "Il traguardo"],
    strade: [
      { id: "c0", fase: 0, stato: "fatto", titolo: "Normalizzatori con certificato", testo: "Otto trasformazioni che riportano una formula alla forma naturale.", genera: ["c1"] },
      { id: "c1", fase: 1, stato: "fatto", titolo: "39 riscritture su 39", testo: "Tre famiglie, tutte le riscritture note del progetto.", genera: ["c2"] },
      { id: "c2", fase: 2, stato: "fatto", titolo: "26 famiglie classiche", testo: "156 prove: 68 certificate, 69 non risolte, 9 oltre il tempo.", genera: ["c3", "c4"] },
      { id: "c3", fase: 3, stato: "fatto", titolo: "Prima scoperta: l'accoppiamento", testo: "La scacchiera mutilata e' un conteggio travestito. Normalizzatore aggiunto.", genera: ["c5"] },
      { id: "c4", fase: 3, stato: "fatto", titolo: "Che cosa hanno in comune le non risolte", testo: "Manca una struttura di conteggio riconosciuta (uno a uno o modulo 2).", genera: ["c6", "c7", "c8", "c9"] },
      { id: "c6", fase: 3, stato: "fatto", titolo: "Gauss modulo q", testo: "Nuovo generatore: conteggio modulo 3 (7.409 lemmi) e modulo 4 (66.945 lemmi) certificati.", genera: ["c5"] },
      { id: "c7", fase: 3, stato: "fatto", titolo: "Rete di sicurezza", testo: "Otto famiglie facili certificate con la prova del risolutore.", genera: ["c5"] },
      { id: "c9", fase: 3, stato: "fatto", titolo: "Cercatore di invarianti", testo: "Trova da solo parita', modulo 3, scacchiera: certificati da 7 a 62 equazioni.", genera: ["c5"] },
      { id: "c8", fase: 3, stato: "aperto", titolo: "Le davvero difficili", testo: "Ramsey e casuali grandi: nessuno conosce prove corte.", genera: ["c5"] },
      { id: "c5", fase: 4, stato: "traguardo", titolo: "Certificati dove i solver falliscono", testo: "Traguardo pratico, gia' raggiunto in piccolo.", genera: [] }
    ]
  }
},

// ---------------------------------------------------------------------------
{
  id: "casuali",
  titolo: "Le formule casuali senza soluzione",
  stelle: 3,
  chi: "noi e altri",
  porta: "Capire dove vive la difficolta'",
  sommario: "Il caso puro: nessuna struttura da sfruttare, nessuna traccia. Perche' sono cosi' dure e che cosa servirebbe per certificarle in fretta?",
  analogia: {
    titolo: "Il mucchio di sabbia",
    testo: "Tutte le altre famiglie sono costruzioni: hanno una ragione per non funzionare, come 'piu' piccioni che cassetti'. Le casuali sono un mucchio di sabbia: non c'e' soluzione per caso, non per un motivo. Non c'e' niente da raccontare, e quindi niente da dimostrare in breve."
  },
  problema: [
    "Si prendono a caso qualche centinaio di regole su cento variabili. Quasi sempre non esiste una risposta che le soddisfi tutte. Ma non c'e' nessun principio dietro: sono incompatibili per caso.",
    "Dimostrare che non c'e' soluzione richiede, per quanto si sa, un lavoro esponenziale. Ed e' dimostrato per il metodo che usano tutti i solver."
  ],
  stato_attuale: [
    "Sappiamo quando diventano facili: quando i vincoli crescono come n elevato a 1,5 circa. Sopra quella soglia esistono metodi che danno un certificato in tempo polinomiale.",
    "Sotto la soglia si congettura che nessun metodo veloce funzioni, e quella congettura si usa per dimostrare la difficolta' di altri problemi."
  ],
  provato: [
    { cosa: "Nostro: pre-processamento standard", esito: "Morto. La formula resta intera: compressione 1,00." },
    { cosa: "Nostro: eliminazione di Gauss", esito: "Morta. Zero equazioni di parita' da trovare." },
    { cosa: "Nostro: rilassamento lineare", esito: "Morto, e in modo istruttivo: mettendo ogni variabile a meta', ogni regola sembra soddisfatta." },
    { cosa: "Nostro: discesa del gradiente", esito: "Morta. Si ferma in minimi con 4-6 regole violate e non sa dire 'non c'e' soluzione'." },
    { cosa: "Metodi spettrali (letteratura)", esito: "Funzionano solo sopra la soglia di n elevato a 1,5." },
    { cosa: "Gerarchie di rilassamenti", esito: "Servono tanti livelli quanto n: esponenziale di nuovo." }
  ],
  serve: [
    "Un metodo che certifichi l'assenza di soluzione sotto la soglia. Molti pensano che non esista.",
    "Oppure, piu' modestamente: capire perche' la soglia sta proprio li'."
  ],
  ipotesi: [
    { nome: "Scendere la soglia di un soffio", idea: "I metodi spettrali funzionano da n elevato a 1,5. Abbassare quell'esponente, anche di poco, sarebbe un risultato vero.", perche: "E' il tipo di miglioramento incrementale che ha funzionato altrove.", morte: "Se ogni tentativo riporta allo stesso esponente, c'e' una ragione strutturale e va cercata quella." },
    { nome: "Misurare la transizione", idea: "Costruire la scala completa di densita' e misurare dove esattamente la fatica cambia regime.", perche: "Alla nostra portata, con il codice che abbiamo.", morte: "Nessuno: e' una misura." },
    { nome: "Cambiare oggetto", idea: "Invece della formula, guardare la matrice dei suoi coefficienti e i suoi autovalori: e' cosi' che funzionano i metodi spettrali.", perche: "E' l'unico cambio di oggetto che ha prodotto risultati su questa famiglia.", morte: "Se la matrice sotto la soglia non ha nessuna firma distinguibile dal caso, la strada e' chiusa." }
  ],
  prerequisiti: "Nessuno. E' il nostro punto debole misurato, e il codice e' in casuali.py.",
  nostro: "Tutte le trasformazioni standard provate e morte, con il loro criterio. In 04_storia_e_ipotesi/casuali.md.",
  letture: [
    { titolo: "Il nostro documento sulle casuali", dove: "04_storia_e_ipotesi/casuali.md", livello: "accessibile" }
  ],
  corsa: {
    fasi: ["Il muro", "Le trasformazioni", "La soglia", "Cosa resta", "Il traguardo"],
    strade: [
      { id: "r0", fase: 0, stato: "fatto", titolo: "Nessuna struttura da sfruttare", testo: "Insoddisfacibili per caso, non per un principio.", genera: ["r1", "r2"] },
      { id: "r1", fase: 1, stato: "chiuso", titolo: "Quattro trasformazioni standard", testo: "Pre-processamento, Gauss, rilassamento lineare, gradiente: tutte morte.", genera: ["r3"] },
      { id: "r2", fase: 1, stato: "chiuso", titolo: "Risoluzione e CDCL", testo: "Limite inferiore esponenziale dimostrato nel 1988.", genera: ["r3"] },
      { id: "r3", fase: 2, stato: "fatto", titolo: "La soglia a n elevato a 1,5", testo: "Sopra, i metodi spettrali danno un certificato veloce. Sotto, nessuno sa.", genera: ["r4", "r5"] },
      { id: "r4", fase: 3, stato: "aperto", titolo: "Abbassare la soglia", testo: "Anche di poco sarebbe un risultato vero.", genera: ["r6"] },
      { id: "r5", fase: 3, stato: "corso", titolo: "Misurare la transizione", testo: "Dove cambia regime la fatica, lungo la scala delle densita'.", genera: ["r6"] },
      { id: "r6", fase: 4, stato: "traguardo", titolo: "Capire dove vive la difficolta'", testo: "Non un algoritmo, una comprensione.", genera: [] }
    ]
  }
},

// ---------------------------------------------------------------------------
{
  id: "algoritmi",
  titolo: "Algoritmi che danno limiti inferiori",
  stelle: 4,
  chi: "altri",
  porta: "P diverso da NP",
  sommario: "Smetti di dimostrare che qualcosa e' impossibile. Scrivi un algoritmo un po' piu' veloce della forza bruta, e il limite inferiore viene da solo.",
  analogia: {
    titolo: "I libri che non si comprimono",
    testo: "Una legge dice che certi libri richiedono un giorno per essere letti. Se ogni libro si comprimesse in un file minuscolo, e tu avessi un programma che legge i file compressi in fretta, leggeresti qualunque libro in un minuto: vietato. Quindi non ogni libro si comprime. Il programma veloce ha dimostrato un'impossibilita'."
  },
  problema: [
    "Per dimostrare P diverso da NP serve far vedere che un problema richiede circuiti enormi. Dimostrare un'impossibilita' e' difficilissimo: il meglio pubblicato per i circuiti generali e' circa 3,1 porte per variabile.",
    "Questa strada capovolge la domanda: scrivi un algoritmo che decide, meglio della forza bruta, se un circuito di una certa famiglia si puo' accendere. Anche un guadagno minuscolo basta a far scattare una contraddizione che dimostra il limite."
  ],
  stato_attuale: [
    "Nel 2011 ha funzionato per i circuiti ACC, che sanno contare a modulo: primo limite inferiore nuovo dopo decenni.",
    "Dal 2011 al 2022 il risultato e' stato rafforzato tre volte: bersaglio piu' vicino a NP nel 2018, difficolta' anche in media nel 2019, validita' quasi ovunque nel 2020.",
    "Si era fermato sui circuiti a soglia, cioe' quelli che funzionano come i neuroni artificiali. Nel 2026 Chen, Tal e Wang lo hanno spinto oltre: circa n^2,5 porte per i circuiti a soglia di profondita' 2, con un algoritmo che risparmia 2^(n^delta) sulla forza bruta. Nag ha esteso il risultato ai fili (circa n^3,5).",
    "Al metodo basta un risparmio piccolo, 2^(n - n^delta), non una frazione fissa degli interruttori: un bersaglio piu' basso di quello che misuravano i nostri laboratori."
  ],
  provato: [
    { cosa: "Circuiti ACC (Williams 2011)", esito: "Riuscito. Due trucchi: un teorema li appiattisce in due livelli, poi si valutano tutte le combinazioni in blocco." },
    { cosa: "Circuiti a soglia, pochi collegamenti (2013)", esito: "Riuscito solo con collegamenti lineari. Il metodo vive sulla scarsita' dei fili." },
    { cosa: "Circuiti a soglia, piu' livelli (2018)", esito: "Esteso, ma sempre con pochi collegamenti." },
    { cosa: "Spingere oltre il caso piu' semplice", esito: "Dimostrato che non si puo', sotto un'ipotesi molto creduta." }
  ],
  serve: [
    "Un algoritmo che batta la forza bruta sui circuiti a soglia di taglia polinomiale, con collegamenti in numero qualsiasi. Anche un guadagno piccolo.",
    "Oppure, il vero collo di bottiglia: un teorema di appiattimento per le soglie, analogo a quello che esiste per i moduli."
  ],
  ipotesi: [
    { nome: "Appiattire con polinomi approssimati", idea: "Il trucco che appiattisce i circuiti ACC li trasforma in polinomi. Per le soglie esistono polinomi approssimati di grado basso: forse bastano, perche' l'algoritmo non deve essere perfetto.", perche: "Esiste gia' una versione del risultato che tollera l'errore.", morte: "Se il grado cresce troppo con la profondita', la dimensione esplode e non si guadagna piu' niente. In laboratorio: il polinomio fisso ha grado circa k/4 (morto); quello a sorte scende verso la radice di k, ma impilando livelli regge solo poche soglie (ferita)." },
    { nome: "Trovare il gradino piu' basso del muro", idea: "Tra i circuiti ACC e quelli a soglia ci sono famiglie intermedie. Trovare la piu' piccola in cui il metodo si rompe.", perche: "E' come si e' mossa tutta la complessita' delle dimostrazioni.", morte: "Se per ogni famiglia intermedia il motivo del fallimento e' sempre lo stesso, non c'e' un gradino basso." },
    { nome: "Cambiare il motore del conteggio", idea: "Il secondo trucco usa la moltiplicazione veloce di matrici. Esistono altri modi di fare conti su tutte le combinazioni insieme.", perche: "E' il pezzo meno esplorato, perche' per ACC uno strumento c'era gia'.", morte: "Se tutti gli strumenti richiedono comunque la forma a due livelli, siamo tornati all'appiattimento. MORTA in laboratorio proprio cosi': polinomi e Fourier vogliono la forma appiattita, stati e meta' strada dipendono dal numero di soglie." },
    { nome: "Abbassare il guadagno richiesto", idea: "Migliorare il lemma che collega la potenza dei circuiti alla compressione delle soluzioni, cosi' serve un algoritmo meno bravo.", perche: "E' la direzione dei risultati del 2018 e del 2020.", morte: "Se il guadagno richiesto non scende comunque sotto una soglia raggiungibile." },
    { nome: "Il laboratorio", idea: "Non dimostrare: misurare. Costruire in piccolo i due trucchi e guardare dove si rompono davvero.", perche: "E' quello che abbiamo fatto con mcsp.py, e due volte ha prodotto intuizione utile.", morte: "Nessuno: e' una misura." }
  ],
  prerequisiti: "Che cos'e' un circuito e perche' contare le porte misura la difficolta'. Nella sezione 10 di 05_conoscenza_e_metacomplessita/approfondimenti.md.",
  nostro: "Preparazione in 04_storia_e_ipotesi/algoritmi_limiti.md. Laboratorio fatto (ipotesi C e F): il trucco di ACC rifatto in piccolo funziona, le soglie lo rompono perche' crescono verso tutti i termini, quattro motori alternativi provati e tutti fermi davanti allo stesso muro. Risultati in 04_storia_e_ipotesi/laboratorio_motori.md. Poi ipotesi A (polinomi approssimati: viva solo con poche soglie) e tanti orologi piccoli (morta per le formule simmetriche, con dimostrazione). Lo scenario illustrato e' in scenario_soglie.html.",
  documento: "04_storia_e_ipotesi/algoritmi_limiti.md",
  letture: [
    { titolo: "La nostra preparazione completa", dove: "04_storia_e_ipotesi/algoritmi_limiti.md", livello: "accessibile" },
    { titolo: "Lo scenario illustrato: contare modulo soglia?", dove: "scenario_soglie.html", livello: "accessibile" },
    { titolo: "Il nostro laboratorio dei motori", dove: "04_storia_e_ipotesi/laboratorio_motori.md", livello: "accessibile" },
    { titolo: "Il nostro laboratorio dei polinomi approssimati", dove: "04_storia_e_ipotesi/laboratorio_approssimati.md", livello: "accessibile" },
    { titolo: "Il nostro laboratorio dei tanti orologi", dove: "04_storia_e_ipotesi/laboratorio_orologi.md", livello: "accessibile" },
    { titolo: "Il circuito interattivo con 4 soglie", dove: "circuito_esempio.html", livello: "accessibile" },
    { titolo: "Laboratori H e H2: la cascata e i limiti combinati", dove: "04_storia_e_ipotesi/laboratorio_cascata.md", livello: "accessibile" },
    { titolo: "Il caso con una legge", dove: "04_storia_e_ipotesi/laboratorio_legge.md", livello: "accessibile" },
    { titolo: "Struttura contro casualita'", dove: "04_storia_e_ipotesi/laboratorio_struttura.md", livello: "accessibile" },
    { titolo: "Le strade della semplificazione (Fourier, SVD, bisimulazione...)", dove: "04_storia_e_ipotesi/laboratorio_semplificazioni.md", livello: "accessibile" },
    { titolo: "Il percettrone binario e il segno del margine", dove: "04_storia_e_ipotesi/laboratorio_percettrone.md", livello: "accessibile" },
    { titolo: "La mappa del muro (con letteratura e casi di successo)", dove: "04_storia_e_ipotesi/mappa_del_muro.md", livello: "accessibile" },
    { titolo: "La tecnica delle rappresentazioni sulle soglie", dove: "04_storia_e_ipotesi/laboratorio_rappresentazioni.md", livello: "accessibile" },
    { titolo: "Tutte le idee per l'appiattimento, ripensate per il filone 2", dove: "04_storia_e_ipotesi/laboratorio_filone2.md", livello: "accessibile" },
    { titolo: "La pipeline per la struttura nascosta", dove: "04_storia_e_ipotesi/laboratorio_pipeline.md", livello: "accessibile" },
    { titolo: "Williams, Non-Uniform ACC Circuit Lower Bounds (solo l'introduzione)", dove: "", livello: "avanzato" },
    { titolo: "La rassegna Algorithms versus Circuit Lower Bounds, che elenca i problemi aperti", dove: "", livello: "intermedio" }
  ],
  corsa: {
    fasi: ["Il meccanismo", "Dove funziona", "Dove si rompe", "I tentativi", "Cosa servirebbe", "Traguardo"],
    strade: [
      { id: "a0", fase: 0, stato: "fatto", titolo: "La legge del tempo", testo: "Con piu' tempo si fa strettamente di piu'. E' la certezza su cui poggia tutto.", genera: ["a2"] },
      { id: "a1", fase: 0, stato: "fatto", titolo: "Il lemma dei testimoni facili", testo: "Se i circuiti fossero onnipotenti, anche le soluzioni si comprimerebbero.", genera: ["a2"] },
      { id: "a2", fase: 1, stato: "fatto", titolo: "Circuiti ACC, 2011", testo: "Appiattimento in due livelli, poi valutazione in blocco. Primo limite nuovo dopo decenni.", genera: ["a3", "a4"] },
      { id: "a3", fase: 1, stato: "fatto", titolo: "Rafforzato tre volte, 2018-2022", testo: "Bersaglio piu' vicino a NP, difficolta' in media, validita' quasi ovunque.", genera: ["a7"] },
      { id: "a4", fase: 2, stato: "chiuso", titolo: "Il muro delle soglie", testo: "Per i circuiti a soglia il teorema di appiattimento non esiste.", genera: ["a5", "a9", "a10", "a11", "a12", "a13"] },
      { id: "a5", fase: 3, stato: "chiuso", titolo: "Sfruttare la scarsita' dei fili", testo: "Funziona con pochi collegamenti, e si sa che oltre non si puo'.", genera: ["a7"] },
      { id: "a9", fase: 3, stato: "fatto", titolo: "Laboratorio: il trucco rifatto", testo: "ACC: 17 s contro 0,003 s. Soglie: migliaia di termini contro 106.", genera: ["a6"] },
      { id: "a10", fase: 3, stato: "chiuso", titolo: "Motori polinomi e Fourier", testo: "Vogliono la forma appiattita: una soglia su 18 ingressi fa 98 mila termini.", genera: ["a6"] },
      { id: "a11", fase: 3, stato: "chiuso", titolo: "Motori stati e meta' strada", testo: "Usano le soglie dirette, ma con 12 soglie tornano alla forza bruta.", genera: ["a6"] },
      { id: "a12", fase: 3, stato: "corso", titolo: "Polinomi a sorte", testo: "Grado verso la radice di k, ma impilando regge solo poche soglie.", genera: ["a14", "a18"] },
      { id: "a13", fase: 3, stato: "chiuso", titolo: "Tanti orologi piccoli", testo: "Dimostrato: con formule simmetriche serve grado almeno t.", genera: ["a6"] },
      { id: "a14", fase: 3, stato: "chiuso", titolo: "La cascata (H)", testo: "Pochi fili: vince. Oltre il lineare: il risparmio sparisce.", genera: ["a15", "a17"] },
      { id: "a15", fase: 3, stato: "chiuso", titolo: "Limiti combinati (H2)", testo: "Aiutano nel lineare; oltre, 'tutti a meta'' accontenta tutte.", genera: ["a16"] },
      { id: "a16", fase: 4, stato: "aperto", titolo: "Limiti non lineari", testo: "Sherali-Adams: risparmio ottimista che cresce con n. Da pagare.", genera: ["a8"] },
      { id: "a17", fase: 3, stato: "chiuso", titolo: "Struttura contro casualita'", testo: "Vince sulla struttura; il caso denso resta tutto da fare.", genera: ["a16"] },
      { id: "a18", fase: 3, stato: "fatto", titolo: "Il caso con una legge", testo: "Le progressioni sostituiscono la sorte quasi gratis.", genera: ["a16"] },
      { id: "a6", fase: 4, stato: "aperto", titolo: "Un appiattimento per le soglie", testo: "Il vero collo di bottiglia. Se cade, l'algoritmo viene dietro.", genera: ["a8"] },
      { id: "a7", fase: 4, stato: "aperto", titolo: "Abbassare il guadagno richiesto", testo: "Migliorare il lemma dei testimoni facili.", genera: ["a8"] },
      { id: "a8", fase: 5, stato: "traguardo", titolo: "P diverso da NP", testo: "E' l'unica famiglia di tecniche che schiva tutte e tre le barriere note.", genera: [] }
    ]
  }
},

// ---------------------------------------------------------------------------
{
  id: "tempospazio",
  titolo: "Tempo contro spazio",
  stelle: 4,
  chi: "altri",
  porta: "P diverso da NP, indirettamente",
  sommario: "Quanta memoria basta per rifare un calcolo lungo? Nel 2025 si e' scoperto che ne basta molta meno di quanto si pensasse da cinquant'anni.",
  analogia: {
    titolo: "Rifare i conti su un foglietto",
    testo: "Per rifare un calcolo lungo sembra servire un quaderno grande quanto il calcolo. Nel 2025 si e' scoperto che basta un foglietto grande quanto la radice quadrata: si butta via quasi tutto e si ricalcola quando serve. E' il primo movimento su confini fermi dal 1975."
  },
  problema: [
    "Un calcolo che dura un certo tempo, quanta memoria richiede per essere simulato? La risposta ovvia e' 'tanta quanto il tempo'. Dal 1975 si sapeva fare un po' meglio, ma di poco.",
    "Nel 2025 Williams ha dimostrato che basta una memoria pari circa alla radice quadrata del tempo. E' un salto enorme rispetto a mezzo secolo di immobilita'."
  ],
  stato_attuale: [
    "Il risultato e' recentissimo e poggia su un altro risultato del 2024 sulla valutazione degli alberi.",
    "Le sue conseguenze sono ancora in gran parte da esplorare: e' il campo dove c'e' meno letteratura da recuperare."
  ],
  provato: [
    { cosa: "Hopcroft, Paul e Valiant, 1975", esito: "Tempo diviso il logaritmo. Fermo li' per cinquant'anni." },
    { cosa: "Cook e Mertz, 2024, valutazione degli alberi", esito: "Il pezzo tecnico che ha reso possibile il salto." },
    { cosa: "Williams, 2025", esito: "Radice quadrata del tempo. Sorprendente anche per gli esperti, incluso l'autore." }
  ],
  serve: [
    "Spingere il risultato fino a separare due classi di complessita'.",
    "Capire fino a dove arriva la tecnica: nessuno lo sa ancora."
  ],
  ipotesi: [
    { nome: "Esplorare le conseguenze", idea: "Il risultato e' cosi' recente che molte sue conseguenze non sono state scritte. Cercarle e' lavoro di lettura, non di invenzione.", perche: "E' il momento giusto: il campo si sta muovendo adesso.", morte: "Se le conseguenze interessanti sono gia' state raccolte nei lavori che lo citano." },
    { nome: "Abbassare ancora l'esponente", idea: "Dalla radice quadrata a qualcosa di meno. Anche un piccolo miglioramento sarebbe notevole.", perche: "La tecnica e' nuova, quindi probabilmente non e' gia' ottimizzata.", morte: "Se si dimostra che la radice quadrata e' il limite del metodo." },
    { nome: "Portarlo in laboratorio", idea: "Implementare in piccolo la simulazione e misurare il compromesso vero tra memoria e tempo su calcoli concreti.", perche: "Alla nostra portata, ed e' il nostro modo di lavorare.", morte: "Nessuno: e' una misura." }
  ],
  prerequisiti: "La differenza tra quanto tempo serve e quanta memoria serve. Nient'altro.",
  nostro: "Non lo abbiamo ancora toccato. E' la strada piu' fresca del nostro elenco.",
  letture: [
    { titolo: "Williams, Simulating Time With Square-Root Space, 2025 (l'introduzione)", dove: "", livello: "intermedio" }
  ],
  corsa: {
    fasi: ["La domanda", "Mezzo secolo fermo", "La svolta", "Cosa resta", "Traguardo"],
    strade: [
      { id: "t0", fase: 0, stato: "fatto", titolo: "Quanta memoria per un calcolo lungo?", testo: "La risposta ovvia e' 'tanta quanto il tempo'.", genera: ["t1"] },
      { id: "t1", fase: 1, stato: "fatto", titolo: "Hopcroft, Paul e Valiant, 1975", testo: "Tempo diviso il logaritmo. Poi silenzio per cinquant'anni.", genera: ["t2"] },
      { id: "t2", fase: 2, stato: "fatto", titolo: "Valutazione degli alberi, 2024", testo: "Il pezzo tecnico che apre la porta.", genera: ["t3"] },
      { id: "t3", fase: 2, stato: "fatto", titolo: "Radice quadrata del tempo, 2025", testo: "Il salto. Sorprendente anche per chi lo ha dimostrato.", genera: ["t4", "t5"] },
      { id: "t4", fase: 3, stato: "aperto", titolo: "Fino a dove arriva?", testo: "Nessuno lo sa ancora: poca letteratura da recuperare.", genera: ["t6"] },
      { id: "t5", fase: 3, stato: "aperto", titolo: "Separare due classi", testo: "Sarebbe il passo che tocca il traguardo.", genera: ["t6"] },
      { id: "t6", fase: 4, stato: "traguardo", titolo: "Un confine spostato", testo: "Non P vs NP, ma un confine vicino.", genera: [] }
    ]
  }
},

// ---------------------------------------------------------------------------
{
  id: "owf",
  titolo: "Esistono le funzioni a senso unico?",
  stelle: 4,
  chi: "altri",
  porta: "Sapere in quale dei cinque mondi viviamo",
  sommario: "Tutta la crittografia assume che esistano funzioni facili da calcolare e difficili da invertire. Nessuno lo ha dimostrato. Nel 2020 si e' scoperto che equivale a una domanda sulla compressione.",
  analogia: {
    titolo: "Il frullato",
    testo: "Mescolare frutta in un frullato e' facile; ricavare le fragole dal frullato no. La crittografia assume che esistano operazioni cosi'. Il risultato del 2020 dice: esistono esattamente quando 'trovare la descrizione piu' breve di una sequenza' e' difficile in media."
  },
  problema: [
    "Una funzione a senso unico e' facile da calcolare e difficile da invertire. Senza, non esiste nessuna crittografia moderna.",
    "Nessuno ha mai dimostrato che ne esista una. Tutto il settore poggia su una scommessa tenuta da cinquant'anni."
  ],
  stato_attuale: [
    "Nel 2020 Liu e Pass hanno dimostrato l'equivalenza: esistono funzioni a senso unico se e solo se calcolare la complessita' di Kolmogorov con tempo limitato e' difficile in media.",
    "La domanda non e' risolta, ma e' stata spostata su un terreno piu' maneggevole: la compressione invece della crittografia."
  ],
  provato: [
    { cosa: "Decenni di tentativi di costruire funzioni dimostrabilmente sicure", esito: "Nessuno riuscito. Tutte le costruzioni poggiano su ipotesi non dimostrate." },
    { cosa: "Liu e Pass, 2020", esito: "Non risolve, ma riformula: ora e' una domanda sulla difficolta' di comprimere." },
    { cosa: "Hirahara, 2023", esito: "Caratterizzazione ulteriore, legata alla NP-difficolta' di un problema di descrizione minima." }
  ],
  serve: [
    "Dimostrare che calcolare la descrizione piu' breve e' difficile in media, oppure trovare un modo di farlo in fretta.",
    "Nel secondo caso crollerebbe tutta la crittografia: non e' un risultato che qualcuno insegue a cuor leggero."
  ],
  ipotesi: [
    { nome: "Studiare la riformulazione", idea: "La versione del 2020 e' piu' maneggevole dell'originale. Capirla bene e' il prerequisito di qualunque idea.", perche: "E' il punto in cui la nostra intuizione di partenza tocca la ricerca vera.", morte: "Nessuno: e' studio." },
    { nome: "Misurare la compressione", idea: "Il nostro esperimento ha gia' mostrato il fenomeno: i dati pseudo-casuali hanno una descrizione brevissima che nessun compressore trova. Si puo' misurare quanto costa cercarla.", perche: "Alla nostra portata, e illustra il concetto meglio di qualunque spiegazione.", morte: "Nessuno: e' una misura." }
  ],
  prerequisiti: "Che cos'e' una funzione a senso unico. La nostra guida di studio lo spiega da zero.",
  nostro: "L'esperimento sulla compressione e' in 05_conoscenza_e_metacomplessita/conoscenza.md, sezione 8. La guida in guida_studio.html.",
  letture: [
    { titolo: "La nostra guida di studio, che porta dalle basi allo stato dell'arte", dove: "05_conoscenza_e_metacomplessita/guida_studio.html", livello: "accessibile" },
    { titolo: "Impagliazzo, i cinque mondi (1995), breve e discorsivo", dove: "", livello: "accessibile" },
    { titolo: "Liu e Pass, 2020 (introduzione ed enunciati)", dove: "", livello: "intermedio" }
  ],
  corsa: {
    fasi: ["La scommessa", "I tentativi", "La riformulazione", "Cosa resta", "Traguardo"],
    strade: [
      { id: "o0", fase: 0, stato: "fatto", titolo: "Tutta la crittografia ci poggia sopra", testo: "Facile calcolare, difficile invertire. Mai dimostrato.", genera: ["o1"] },
      { id: "o1", fase: 1, stato: "chiuso", titolo: "Costruirne una dimostrabilmente sicura", testo: "Decenni di tentativi, nessuno riuscito.", genera: ["o2"] },
      { id: "o2", fase: 2, stato: "fatto", titolo: "Liu e Pass, 2020", testo: "Equivale a: comprimere al massimo e' difficile in media.", genera: ["o3", "o4"] },
      { id: "o3", fase: 3, stato: "aperto", titolo: "Dimostrare la difficolta' della compressione", testo: "La domanda, nella sua forma nuova.", genera: ["o5"] },
      { id: "o4", fase: 3, stato: "corso", titolo: "Misurare, per capire", testo: "I dati pseudo-casuali hanno una descrizione di quattro byte che nessun compressore trova.", genera: ["o5"] },
      { id: "o5", fase: 4, stato: "traguardo", titolo: "Sapere in quale mondo viviamo", testo: "Traguardo intermedio, piu' vicino dei due grandi.", genera: [] }
    ]
  }
},

// ---------------------------------------------------------------------------
{
  id: "mcsp",
  titolo: "Trovare il circuito piu' piccolo e' difficile?",
  stelle: 5,
  chi: "altri",
  porta: "P diverso da NP e i cinque mondi",
  sommario: "Dato il comportamento completo di una funzione, trovare il circuito piu' piccolo che la calcola. E' il problema simbolo della meta-complessita', cioe' della domanda: quanto costa trovare la conoscenza breve?",
  analogia: {
    titolo: "La ricetta piu' corta",
    testo: "Ti do l'elenco completo di che cosa fa una macchina, in ogni situazione possibile. Trova la ricetta piu' corta che la costruisce. Sembra un problema di ingegneria, ed e' invece il cuore della domanda su quanto costa comprimere."
  },
  problema: [
    "Data una tabella che descrive una funzione, esiste un circuito piccolo che la calcola? Il problema si chiama MCSP ed e' in NP, perche' se qualcuno ti mostra il circuito tu lo verifichi in fretta.",
    "Nessuno sa se sia NP-difficile, cioe' difficile quanto tutti gli altri problemi di NP messi insieme."
  ],
  stato_attuale: [
    "Aperto da decenni. C'e' una curiosita': dimostrare che e' difficile, con i metodi usuali, darebbe automaticamente limiti inferiori oggi fuori portata. Quindi e' difficile dimostrare che e' difficile.",
    "Dal 2022 cadono versioni parziali e approssimate, ma non il problema centrale."
  ],
  provato: [
    { cosa: "Riduzioni con i metodi usuali", esito: "Bloccate dal risultato di Kabanets e Cai del 2000." },
    { cosa: "Hirahara, 2022", esito: "Una versione con caselle non specificate e' NP-difficile. Primo risultato per una variante naturale." },
    { cosa: "Nostro: il problema come formula SAT", esito: "Su funzioni di 4 bit, dimostrare che non esiste un circuito piu' piccolo costa sette volte piu' che trovarlo, e a 7 porte il solver si ferma." }
  ],
  serve: [
    "Una riduzione di tipo nuovo, che non ricada nei metodi usuali. I lavori recenti vanno in quella direzione."
  ],
  ipotesi: [
    { nome: "Seguire le varianti che cadono", idea: "Dal 2022 cadono versioni parziali. Capire quale caratteristica le rende attaccabili e se si puo' estendere.", perche: "E' il fronte dove si muove la ricerca adesso.", morte: "Se ogni variante caduta ha una proprieta' che il problema centrale non ha." },
    { nome: "Il laboratorio", idea: "Spingere le nostre misure a 5 ingressi con un solver piu' forte e confrontare con le tabelle note.", perche: "E' il modo piu' concreto per capire il problema dall'interno.", morte: "Nessuno: e' una misura. Il rischio e' di rifare numeri noti." },
    { nome: "Far scrivere la dimostrazione a un modello", idea: "Come abbiamo fatto per i cassetti: chiedere a un modello la dimostrazione che una funzione non ha circuiti piu' piccoli, e verificarla.", perche: "Lo abbiamo gia' fatto una volta, e ha prodotto prove corrette ma non brevi.", morte: "Se le prove restano lunghe quanto la ricerca cieca, il che e' gia' successo." }
  ],
  prerequisiti: "La complessita' di Kolmogorov in versione semplice. La nostra guida di studio copre esattamente questo.",
  nostro: "Il codice e' in codice/mcsp.py, i risultati e la storia in 05_conoscenza_e_metacomplessita/metacomplessita.md.",
  documento: "05_conoscenza_e_metacomplessita/metacomplessita.md",
  letture: [
    { titolo: "Il nostro documento sulla meta-complessita'", dove: "05_conoscenza_e_metacomplessita/metacomplessita.md", livello: "accessibile" },
    { titolo: "La nostra guida di studio", dove: "05_conoscenza_e_metacomplessita/guida_studio.html", livello: "accessibile" },
    { titolo: "Allender, rassegna su MCSP (2020)", dove: "", livello: "intermedio" }
  ],
  corsa: {
    fasi: ["Il problema", "Il blocco", "Le crepe", "Cosa resta", "Traguardo"],
    strade: [
      { id: "m0", fase: 0, stato: "fatto", titolo: "Trovare la ricetta piu' corta", testo: "Data la tabella, esiste un circuito piccolo?", genera: ["m1", "m2"] },
      { id: "m1", fase: 1, stato: "chiuso", titolo: "Kabanets e Cai, 2000", esitoNote: "", testo: "Dimostrarlo con i metodi usuali darebbe limiti oggi fuori portata.", genera: ["m3"] },
      { id: "m2", fase: 1, stato: "fatto", titolo: "Nostro laboratorio", testo: "Il problema come formula: a 7 porte, con 4 bit, il solver si ferma.", genera: ["m4"] },
      { id: "m3", fase: 2, stato: "fatto", titolo: "Le varianti cadono, dal 2022", testo: "Versioni parziali e approssimate dimostrate difficili.", genera: ["m5"] },
      { id: "m4", fase: 3, stato: "corso", titolo: "Spingere le misure", testo: "Cinque ingressi, confronto con le tabelle note.", genera: ["m6"] },
      { id: "m5", fase: 3, stato: "aperto", titolo: "Una riduzione di tipo nuovo", testo: "Il vero passo mancante.", genera: ["m6"] },
      { id: "m6", fase: 4, stato: "traguardo", titolo: "Il ponte tra tre questioni", testo: "Crittografia, caso medio e limiti inferiori si incontrano qui.", genera: [] }
    ]
  }
},

// ---------------------------------------------------------------------------
{
  id: "estesa",
  titolo: "Esiste una formula senza dimostrazioni corte?",
  stelle: 5,
  chi: "altri",
  porta: "P diverso da NP, passando da NP = coNP",
  sommario: "Nel sistema di dimostrazione piu' potente che sappiamo scrivere non esiste nessun limite inferiore, per nessuna formula. E' il muro piu' alto della complessita' delle dimostrazioni.",
  analogia: {
    titolo: "Il vocabolario che si allarga",
    testo: "Se mentre dimostri puoi inventare parole nuove che abbreviano concetti lunghi, le dimostrazioni si accorciano moltissimo. La domanda e': esiste un'affermazione vera che resta lunghissima anche cosi'? Nessuno ne ha mai trovata una."
  },
  problema: [
    "La risoluzione estesa permette di battezzare variabili nuove come combinazione delle vecchie. Con questa mossa il problema dei piccioni, che per il metodo normale richiede passi esponenziali, ha dimostrazioni corte.",
    "La domanda: esiste una formula senza soluzione per cui ogni dimostrazione estesa e' lunghissima? Se la risposta fosse si', sarebbe un passo verso P diverso da NP."
  ],
  stato_attuale: [
    "Nessuno lo sa, e nessuno sa nemmeno avvicinarsi. Non esiste nessun limite inferiore per questo sistema, per nessuna formula.",
    "Le formule piu' dure note hanno tutte dimostrazioni estese corte. Noi le abbiamo scritte e verificate: i piccioni, le parita', le famiglie nascoste."
  ],
  provato: [
    { cosa: "Le tecniche che funzionano sui sistemi deboli", esito: "Non scalano. Larghezza, interpolazione, giochi: tutte si fermano prima." },
    { cosa: "Cercare una formula candidata", esito: "Ogni candidata proposta si e' rivelata avere dimostrazioni corte." },
    { cosa: "Nostro: scriverle e verificarle", esito: "Confermato che il muro e' li': le dimostrazioni corte esistono davvero e si controllano a macchina." }
  ],
  serve: [
    "Una tecnica per dimostrare che una formula non ha dimostrazioni corte in un sistema che puo' inventare variabili.",
    "Si sa che equivale a un limite inferiore sui circuiti, quindi riporta all'altro muro."
  ],
  ipotesi: [
    { nome: "Capire perche' l'interpolazione si rompe", idea: "La tecnica che chiude i sistemi deboli si chiama interpolazione. Capire esattamente dove e perche' smette di funzionare.", perche: "Sapere dove si rompe uno strumento e' il primo passo per costruirne un altro.", morte: "Se la ragione e' la stessa barriera dei circuiti, la strada e' la stessa." },
    { nome: "Trovare una candidata nuova", idea: "Costruire una famiglia di formule progettata apposta per non avere dimostrazioni estese corte.", perche: "E' come sono nate tutte le famiglie dure conosciute.", morte: "Se un modello o un generatore trova la dimostrazione corta, come e' sempre successo finora. E' un criterio di morte che possiamo applicare noi." }
  ],
  prerequisiti: "Che cos'e' una dimostrazione di insoddisfacibilita' e come si verifica a macchina. Lo abbiamo scritto in ipotesi1.md.",
  nostro: "Abbiamo scritto e verificato dimostrazioni estese per cassetti, parita' e famiglie nascoste. In 04_storia_e_ipotesi/ipotesi1.md.",
  documento: "04_storia_e_ipotesi/ipotesi1.md",
  letture: [
    { titolo: "Il nostro documento sulle definizioni nuove", dove: "04_storia_e_ipotesi/ipotesi1.md", livello: "accessibile" }
  ],
  corsa: {
    fasi: ["Il sistema", "La sua potenza", "I tentativi", "Cosa resta", "Traguardo"],
    strade: [
      { id: "x0", fase: 0, stato: "fatto", titolo: "Inventare parole nuove", testo: "Battezzare variabili come combinazione delle vecchie.", genera: ["x1"] },
      { id: "x1", fase: 1, stato: "fatto", titolo: "I piccioni cadono", testo: "Dimostrazione corta dal 1976. Noi l'abbiamo scritta e verificata.", genera: ["x2", "x3"] },
      { id: "x2", fase: 2, stato: "chiuso", titolo: "Le tecniche dei sistemi deboli", testo: "Larghezza, interpolazione, giochi: nessuna scala.", genera: ["x4"] },
      { id: "x3", fase: 2, stato: "chiuso", titolo: "Ogni candidata ha dimostrazioni corte", testo: "Anche quelle che sembravano dure.", genera: ["x4"] },
      { id: "x4", fase: 3, stato: "aperto", titolo: "Una formula davvero senza scorciatoie", testo: "Nessuno ne ha mai trovata una. Il muro piu' alto.", genera: ["x5"] },
      { id: "x5", fase: 4, stato: "traguardo", titolo: "Verso NP diverso da coNP", testo: "E da li', P diverso da NP.", genera: [] }
    ]
  }
},

// ---------------------------------------------------------------------------
{
  id: "npconp",
  titolo: "Ogni formula senza soluzione ha una dimostrazione corta?",
  stelle: 5,
  chi: "altri",
  porta: "P diverso da NP",
  sommario: "Il programma di ricerca piu' lineare verso il traguardo grande: si sale di un gradino alla volta nella scala dei sistemi di dimostrazione.",
  analogia: {
    titolo: "La scala dei linguaggi",
    testo: "Immagina linguaggi sempre piu' ricchi per spiegare perche' una cosa e' impossibile. Per ogni linguaggio ci si chiede: esiste un'impossibilita' che in quel linguaggio richiede un discorso lunghissimo? Finora si e' risposto si' fino a meta' scala. Sopra, silenzio."
  },
  problema: [
    "Se per ogni formula senza soluzione esistesse una dimostrazione corta in qualche sistema fisso, allora NP sarebbe uguale a coNP. Se si dimostra che non esiste, si ottiene P diverso da NP.",
    "Il programma, scritto nel 1979 da Cook e Reckhow, e' di procedere per gradi: prendere sistemi sempre piu' potenti e trovare per ciascuno una formula dura."
  ],
  stato_attuale: [
    "Chiusi i gradini bassi e medi: risoluzione negli anni ottanta, sistemi algebrici e a disuguaglianze negli anni novanta.",
    "I sistemi forti resistono: nessun risultato, in nessuna direzione."
  ],
  provato: [
    { cosa: "Risoluzione, 1985-1988", esito: "Chiuso: tre famiglie dure dimostrate." },
    { cosa: "Sistemi algebrici e a disuguaglianze, anni novanta", esito: "Chiusi." },
    { cosa: "Sistemi forti (Frege, risoluzione estesa)", esito: "Nessun risultato. E' il gradino su cui tutto si ferma." }
  ],
  serve: [
    "Salire di un gradino: un limite inferiore per un sistema piu' potente di quelli gia' chiusi.",
    "Oppure dimostrare che la scala non si ferma mai."
  ],
  ipotesi: [
    { nome: "Studiare come e' caduto il gradino precedente", idea: "Ogni gradino e' caduto con una tecnica propria. Capire il modello comune e' il modo per cercare il successivo.", perche: "E' la storia stessa del campo.", morte: "Se le tecniche non hanno niente in comune, non c'e' un modello da estendere." },
    { nome: "Costruire famiglie candidate e provarle", idea: "Alla nostra portata: proporre famiglie di formule e verificare con i nostri strumenti se hanno dimostrazioni corte.", perche: "Lo abbiamo gia' fatto con la strada dei modelli che propongono famiglie difficili.", morte: "Se ogni famiglia proposta cade subito, come e' successo cinque volte su otto." }
  ],
  prerequisiti: "La differenza tra trovare una soluzione e dimostrare che non esiste. E' il primo tema dell'articolo.",
  nostro: "Il nostro verificatore e i generatori sono strumenti concreti per toccare che cos'e' un sistema di dimostrazione.",
  letture: [
    { titolo: "Il nostro articolo divulgativo, prima parte", dove: "articolo.md", livello: "accessibile" }
  ],
  corsa: {
    fasi: ["Il programma", "I gradini bassi", "Il gradino fermo", "Cosa resta", "Traguardo"],
    strade: [
      { id: "n0", fase: 0, stato: "fatto", titolo: "Cook e Reckhow, 1979", testo: "Procedere per gradi nella scala dei sistemi.", genera: ["n1"] },
      { id: "n1", fase: 1, stato: "fatto", titolo: "Risoluzione e sistemi medi", testo: "Chiusi tra gli anni ottanta e novanta.", genera: ["n2"] },
      { id: "n2", fase: 2, stato: "aperto", titolo: "I sistemi forti", testo: "Nessun risultato, in nessuna direzione.", genera: ["n3", "n4"] },
      { id: "n3", fase: 3, stato: "aperto", titolo: "Salire di un gradino", testo: "Serve una tecnica nuova per un sistema piu' potente.", genera: ["n5"] },
      { id: "n4", fase: 3, stato: "corso", titolo: "Proporre e provare famiglie", testo: "Alla nostra portata, con i nostri strumenti.", genera: ["n5"] },
      { id: "n5", fase: 4, stato: "traguardo", titolo: "NP diverso da coNP", testo: "E quindi P diverso da NP.", genera: [] }
    ]
  }
},

// ---------------------------------------------------------------------------
{
  id: "circuiti",
  titolo: "Limiti inferiori sui circuiti",
  stelle: 5,
  chi: "altri",
  porta: "P diverso da NP",
  sommario: "Dimostrare che un problema preciso di NP richiede circuiti enormi. Si sa che quasi tutte le funzioni li richiedono, ma non si sa indicarne una.",
  analogia: {
    titolo: "Il fieno e l'ago",
    testo: "Sappiamo che quasi tutto il pagliaio e' fatto di aghi: quasi tutte le funzioni richiedono circuiti enormi, e si dimostra contando. Ma per vincere bisogna indicarne uno con il dito, e nel pagliaio che ci interessa non sappiamo indicare niente."
  },
  problema: [
    "Il conto e' impietoso: con venti variabili le funzioni possibili sono un numero con trecentomila cifre, i circuiti con mille porte un numero con settemila cifre. Quasi tutte le funzioni richiedono circuiti enormi.",
    "Ma il conto dice che esistono, non quale. Dimostrare che una funzione precisa, scelta dentro NP, richiede molte porte: questo e' il problema."
  ],
  stato_attuale: [
    "Il miglior risultato pubblicato per i circuiti generali e' circa 3,1 porte per variabile, del 2022. Serve superpolinomiale.",
    "La distanza non e' tecnica, e' concettuale: tre barriere dimostrate escludono tutte le tecniche note."
  ],
  provato: [
    { cosa: "Eliminazione delle porte", esito: "Arriva a pochi multipli del numero di variabili e si ferma. E' il metodo con cui si sono ottenuti tutti i risultati." },
    { cosa: "Metodi algebrici", esito: "Funzionano solo su classi ristrette di circuiti." },
    { cosa: "Relativizzazione, 1975", esito: "Barriera: i metodi che valgono anche con un aiutante magico non possono funzionare." },
    { cosa: "Prove naturali, 1994", esito: "Barriera: i metodi facili da controllare e validi per molte funzioni romperebbero la crittografia." },
    { cosa: "Algebrizzazione, 2008", esito: "Barriera: chiude anche i metodi algebrici." },
    { cosa: "Nostro: far scrivere limiti inferiori a un modello", esito: "Su funzioni di 4 bit le prove sono corrette ma solo 2-3 volte piu' corte della ricerca cieca." }
  ],
  serve: [
    "Una tecnica che schivi tutte e tre le barriere. Oggi se ne conosce una sola famiglia: gli algoritmi che danno limiti inferiori."
  ],
  ipotesi: [
    { nome: "Passare dalla porta aperta", idea: "L'unica tecnica che schiva le barriere e' quella degli algoritmi. Ha una sua scheda dedicata.", perche: "E' l'unica porta aperta conosciuta.", morte: "Se anche quella si rivela bloccata, non resta nessun metodo noto." },
    { nome: "Capire le barriere a fondo", idea: "Le tre barriere dicono esattamente quali metodi non possono funzionare. Sono la mappa del campo.", perche: "Senza, si rischia di reinventare un metodo gia' escluso da un teorema.", morte: "Nessuno: e' studio necessario." }
  ],
  prerequisiti: "Che cos'e' un circuito e il conto che mostra perche' quasi tutte le funzioni sono dure. Nella sezione 10 di approfondimenti.md.",
  nostro: "Prove di limiti inferiori scritte da un modello e verificate da noi, su funzioni di 4 bit. In 05_conoscenza_e_metacomplessita/limiti_inferiori/.",
  letture: [
    { titolo: "Il conto e le barriere, spiegati semplice", dove: "05_conoscenza_e_metacomplessita/approfondimenti.md", livello: "accessibile" },
    { titolo: "La scheda sugli algoritmi che danno limiti inferiori", dove: "problema.html?id=algoritmi", livello: "accessibile" }
  ],
  corsa: {
    fasi: ["Il conto", "I metodi", "Le barriere", "La porta aperta", "Traguardo"],
    strade: [
      { id: "q0", fase: 0, stato: "fatto", titolo: "Quasi tutte le funzioni sono dure", testo: "Si dimostra contando. Ma il conto non dice quale.", genera: ["q1"] },
      { id: "q1", fase: 1, stato: "aperto", titolo: "Eliminazione delle porte", testo: "Il meglio pubblicato: circa 3,1 porte per variabile.", genera: ["q2"] },
      { id: "q2", fase: 2, stato: "chiuso", titolo: "Tre barriere dimostrate", testo: "Relativizzazione, prove naturali, algebrizzazione.", genera: ["q3"] },
      { id: "q3", fase: 3, stato: "aperto", titolo: "Algoritmi che danno limiti inferiori", testo: "L'unica famiglia di tecniche che le schiva tutte e tre.", genera: ["q4"] },
      { id: "q4", fase: 4, stato: "traguardo", titolo: "P diverso da NP", testo: "Un limite superpolinomiale per un problema di NP.", genera: [] }
    ]
  }
}

];
