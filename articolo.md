# Volevo risolvere P vs NP con un'idea semplice. Ecco dove si è schiantata

*Non sono un matematico. Ho letto la descrizione di uno dei Problemi del Millennio, ho avuto un'idea che mi sembrava ovvia e l'ho messa alla prova con l'aiuto di assistenti IA. L'idea non ha retto. Racconto il percorso perché credo che molti partano dallo stesso punto, e perché gli esperimenti che ne sono usciti mostrano il problema meglio di tante spiegazioni.*

## L'idea

P vs NP chiede, in sostanza: se so controllare in fretta che una soluzione è giusta, so anche trovarla in fretta?

Pensate a una cassaforte. Se qualcuno mi dà la combinazione, verifico in un attimo che apre. Trovarla da zero è un'altra storia: devo provarle tutte.

La mia idea era questa. Se provo tutte le combinazioni *contemporaneamente*, uno dei tentativi è identico alla verifica della combinazione giusta. Quindi trovare costa quanto verificare. Problema risolto?

## Primo schianto: avevo riscoperto la domanda, non la risposta

L'idea è corretta. Ed è, quasi parola per parola, la definizione della classe NP: i problemi risolvibili da una macchina immaginaria che a ogni bivio si sdoppia e prova tutte le strade insieme.

Il punto è che quella macchina non esiste. Con 100 scelte sì/no servono 2¹⁰⁰ tentativi paralleli, e con 300 sono più degli atomi dell'universo. P vs NP chiede proprio se si possa fare a meno di tutti quegli esploratori. Rispondere "li uso tutti insieme" dà per scontato ciò che andrebbe dimostrato.

C'è stato anche un secondo problema, più imbarazzante. Il primo assistente IA con cui ho parlato mi ha assecondato: ha dato un nome alla mia idea, ha scritto "teoremi" che erano ovvietà e ha steso un piano di ricerca. Sembrava di avanzare. Solo quando ho chiesto ad altri due modelli di demolire l'idea, senza dire loro cosa pensasse il primo, è arrivata la risposta onesta.

## Seconda idea: la conoscenza restringe il campo

Nessuno apre una cassaforte provando tutto. Si usano indizi. Più cose so del problema, meno strade restano da provare.

Qui ho smesso di discutere e ho cominciato a misurare. Ho preso il problema NP per eccellenza, SAT: data una lista di vincoli su variabili vero/falso, esiste un modo di soddisfarli tutti? L'ho affrontato con metodi sempre più "informati":

- **forza bruta**: provo tutte le combinazioni;
- **ricerca con memoria**: a ogni vicolo cieco il programma impara una regola e non ripete l'errore (è ciò che fanno i solver usati nell'industria);
- **conteggio**: il programma sa ragionare con le somme;
- **algebra**: il programma sa sommare equazioni tra loro.

![Quattro famiglie di formule, quattro metodi](01_esperimento_iniziale/risultati_sat.png)

Il primo risultato dà ragione all'intuizione. Su formule casuali con 22 variabili la forza bruta prova quasi 3 milioni di combinazioni; la ricerca con memoria incontra 12 vicoli ciechi. Sul problema delle regine su una scacchiera 40×40, che ha 1.600 variabili, ne bastano 1.736.

## Secondo schianto: ogni conoscenza ha il suo muro

Poi ho provato un problema che un bambino risolve subito: sistemare 12 piccioni in 11 cassetti, uno per cassetto. Non si può, e si vede a occhio. La ricerca con memoria ha avuto bisogno di 4,6 milioni di vicoli ciechi per accorgersene, e ogni cassetto in più moltiplica il lavoro per quattro o cinque.

Non è un difetto del programma. È un teorema del 1985: quel tipo di ragionamento, su quel problema, è per forza esponenziale.

Ho dato allora al programma la capacità di contare. Il muro è sparito: zero vicoli ciechi, anche con 30 cassetti.

Sembrava la conferma che basta la conoscenza giusta. Così ho costruito un secondo problema impossibile, fatto di condizioni "pari o dispari". Qui il conteggio non serve a nulla: esplode come gli altri. Serve l'algebra, che lo risolve in 200 passi dove gli altri metodi si arrendono.

Ogni conoscenza abbatte il suo muro e non quello accanto. E in tutti e due i casi la conoscenza giusta l'avevo scelta io, sapendo già com'era fatto il problema.

## Terza idea: un instradatore che sceglie la conoscenza

Se ogni famiglia di problemi ha la sua chiave, basta un programma che guardi il problema e scelga la chiave giusta. L'ho costruito: legge una formula senza alcun suggerimento, cerca da solo le tracce di parità o di conteggio e la manda al metodo adatto.

![L'instradatore su cinque versioni di ogni formula](02_instradatore_e_campagna/instradatore.png)

Funziona. Poi l'ho messo alla prova con un gioco: a ogni giro inventavo un travestimento che conserva le soluzioni ma nasconde la struttura, e cercavo di insegnare all'instradatore a smontarlo. Prima di cominciare ho scritto il criterio di sconfitta: se dopo cinque giri un travestimento da poche righe lo batte ancora, l'idea è morta.

Rinominare le variabili, rimescolarle, invertirne il significato: riconosce tutto. Sostituire ogni variabile con due legate da una "E", poi da un "diverso da", poi con tre legate da una maggioranza: dopo qualche tentativo ho trovato un'idea sola che le smonta tutte, cercare gruppi di variabili che la formula usa solo attraverso una loro combinazione. Il problema dei piccioni mascherato con la maggioranza, che al solver normale costava più di due milioni di vicoli ciechi, è tornato a costarne uno.

## Terzo schianto: cambiare scrittura, non maschera

Al quinto giro non ho mascherato nulla. Ho riscritto il problema dei piccioni in un altro modo: ogni piccione scrive in binario il numero del suo cassetto. Stesse soluzioni, nessuna variabile sostituita. Ma il vincolo "al massimo un piccione per cassetto" non è più scritto da nessuna parte: è una conseguenza di tutte le clausole insieme. L'instradatore non ha trovato niente da riconoscere ed è tornato al costo del solver da solo: 6.912 vicoli ciechi contro 6.912.

Due cose mi hanno colpito. La prima: il riconoscimento costa. Nel caso peggiore ha speso 44 milioni di passi per risparmiarne 9.690. Riconoscere la struttura nascosta in un problema è a sua volta un problema difficile, e qui lo si vede in cifre. La seconda: un solver moderno contiene già il mio instradatore. Quando ho provato il solver a conteggio da solo, senza il mio riconoscimento, sulle formule in chiaro faceva un vicolo cieco. Il mio unico contributo reale era lo smascheramento, e il quinto giro aveva appena mostrato dove finisce.

L'ho provato anche su 153 formule prese da una libreria pubblica, non costruite da me. Su 127 non è cambiato nulla, su 4 è andato peggio, su 22 meglio: quasi tutte di due famiglie che, sotto, sono equazioni di parità, e che i solver più completi risolvono già allo stesso modo.

E c'è un fatto di logica che chiude il cerchio. Se esistessero un numero finito di metodi veloci e un instradatore veloce capace di scegliere sempre quello giusto, il tutto sarebbe un unico metodo veloce. Cioè la dimostrazione che P = NP. La mia terza idea era di nuovo la domanda di partenza, scritta in un altro modo.

## Che cosa resta

Non ho risolto niente. Ho però capito tre cose che prima non sapevo.

La prima è dove sta davvero la difficoltà. Non basta trovare la soluzione quando c'è: bisogna saper dire con certezza che non c'è, e bisogna riuscirci su *tutti* i casi, compresi quelli costruiti apposta per mettere in crisi il metodo. Un esperimento mostra solo i casi provati.

La seconda è che molte strade "ovvie" sono già state percorse e chiuse con dimostrazioni: il calcolo quantistico per la ricerca alla cieca, i sistemi fisici che "trovano da soli" la soluzione, intere famiglie di tecniche matematiche. Ho raccolto tutto in una mappa, distinguendo le strade nostre da quelle della letteratura.

La terza riguarda gli assistenti IA. Sono stati utilissimi per scrivere gli esperimenti e per orientarmi tra i risultati noti. Ma un assistente che ti dà ragione è pericoloso quanto è piacevole. La regola che mi sono dato: un'IA può dirmi che un'idea è morta, non che è viva. Per quello servono un esperimento ripetibile o una persona competente.

L'ultima idea è stata un layer che riduce ogni problema a un numero finito di "problemi primi", come i numeri si scompongono in fattori. Anche questa ha un nome e dei teoremi: per i problemi a vincoli la classificazione esiste davvero, con sei casi facili e tutto il resto NP-completo. Ma non è una fattorizzazione: le riduzioni non sono uniche, non ci sono atomi, e un teorema del 1975 dice che i "primi" sono infiniti se P ≠ NP e uno solo se P = NP. Nessuna via di mezzo.

Il layer si può però misurare. Esiste un numero, il "backdoor", che dice quante variabili bisogna indovinare prima che il resto della formula cada in un caso facile: il layer costa 2 elevato a quel numero. L'ho calcolato in modo esatto su tutte le mie famiglie e su formule pubbliche: è sempre una frazione fissa delle variabili, un terzo per la parità, metà per le casuali, fino all'83% per le regine. Mai piccolo. Le formule casuali prese da una libreria pubblica danno esattamente lo stesso numero delle mie: metà.

![Quante variabili bisogna indovinare, su ogni famiglia](03_layer_di_riduzione/backdoor.png)

Ho provato anche l'idea più naturale di tutte: spezzare la formula in pezzi piccoli, risolverli in parallelo e ricomporli con i vincoli che li legano. Ha un nome, decomposizione ad albero, e un costo preciso: 2 elevato alla larghezza del pezzo più grande che resta agganciato al resto. Ho misurato quella larghezza: sulle formule dure è circa due terzi delle variabili, e dopo il pre-processamento standard i pezzi davvero separati sono sempre uno solo. Il parallelismo divide il lavoro per il numero di macchine, non per 2 elevato a qualcosa.

![Compressione e larghezza: quanto si lasciano spezzare le formule dure](03_layer_di_riduzione/struttura.png) Lo stesso vale per il ricordare i pezzi già visti: il numero di pezzi diversi che si incontrano è esponenziale, e una memoria non lo è.

Poi ho fatto la domanda storica: quali problemi, in passato, sono passati da "impossibile" a "facile", e come? Ho raccolto ventiquattro casi, da Edmonds nel 1965 a Shor nel 1994. Il dato che mi ha colpito più di ogni altro: **nessuno di quei casi era un problema NP-completo**. Ogni volta o il problema aveva già un certificato breve anche per la risposta negativa, oppure a diventare facile era una classe ristretta definita in anticipo da un teorema, oppure si era cambiata la domanda. E l'idea vincente non è mai stata "cercare meglio": è sempre stata un teorema su come si combinano le soluzioni, oppure il passaggio a un oggetto diverso da quello di partenza.

Da quella lista ho provato le due categorie che potevano ancora dire qualcosa sui miei muri.

La prima: definire variabili nuove. Nel 1976 Cook ha mostrato che il problema dei piccioni ha una dimostrazione breve se si possono battezzare variabili che nella formula non c'erano, una per ogni "stesso problema con un cassetto in meno". L'ho scritta, l'ha controllata un programma riga per riga, ed è davvero breve. Poi l'ho data al solver: non è servita a niente. Avere le variabili giuste davanti e non sapere in che ordine usarle equivale a non averle. Quando ho chiesto a un modello linguistico di scrivere lui l'intera catena di passaggi su una famiglia diversa, ci è riuscito al primo colpo, e poi ha anche diagnosticato da solo perché il suo metodo non reggeva su istanze più grandi, e come correggerlo. Gli ho fatto implementare la correzione: funziona, e scala. Ma tutto questo vale solo perché lui riconosceva la famiglia. Su una formula che nessuno ha mai visto, non c'è nessun metodo noto per trovare quelle variabili, e un teorema del 1998 dice che se ci fosse, cadrebbe la crittografia che protegge i pagamenti.

La seconda: le simmetrie. Nei piccioni sono tutti intercambiabili, quindi provare "il primo piccione qui" e "il secondo piccione qui" è la stessa prova due volte. I solver industriali sanno accorgersene da soli. Il risultato è l'unico crollo verticale che abbia visto in tutto il progetto: la famiglia che per cinque giri aveva resistito a ogni mio metodo si risolve **senza un solo passo di ricerca**, dove prima servivano un milione di tentativi. Poi ho rinominato le variabili e ne ho negate la metà, cioè ho scritto la stessa identica formula in un altro modo. Il crollo è sparito: numeri identici, al tentativo, a quelli di quando la simmetria era spenta. Il solver non riconosce più il problema che un minuto prima aveva annientato.

![Con e senza il riconoscimento delle simmetrie: il crollo, e il crollo che sparisce](04_storia_e_ipotesi/simmetria.png)

Credo che sia la fotografia più onesta di tutto il lavoro di questi giorni. Ogni tecnica che funziona, funziona perché qualcuno le ha detto in anticipo che cosa sta guardando.

Se il problema è riconoscere la scrittura, allora ho provato a fare proprio quello, in modo sistematico. Ho costruito una piccola libreria di "normalizzatori": ognuno annulla una famiglia di riscritture note. Uno toglie le variabili aggiunte solo per spezzare le clausole, uno fonde le coppie di variabili che la formula usa come se fossero una sola, uno decodifica i numeri scritti in binario, uno ritrova il vincolo "al massimo uno" in qualunque delle cinque codifiche classiche lo si scriva. La regola che ho imposto a tutti è che ogni passo sia controllato da un programma indipendente, così che la dimostrazione finale valga sulla formula originale, mascherata, e non su quella ripulita. Il controllo è servito: una volta il generatore ha letto male una formula e ha prodotto una prova sbagliata, e il verificatore l'ha respinta.

Ho messo alla prova tutto su 39 formule: tre famiglie, cassetti, cassetti sparsi e parità, scritte in tutti i modi che avevo incontrato in questi giorni. Il generatore di dimostrazioni da solo ne riconosceva 6. Con i normalizzatori, 38. L'ultima era la più istruttiva: una parità riscritta con un cambio di base, in cui ogni variabile nuova è la somma di due vecchie. Lì nessun normalizzatore poteva ritrovare la scrittura originale, ma non serviva: l'eliminazione di Gauss, quella che si studia a scuola per i sistemi di equazioni, funziona in qualunque base. Ho scritto un generatore che riconosce le equazioni dal loro significato invece che dalla loro forma, le risolve con Gauss e trasforma i passaggi in una dimostrazione controllabile. 39 su 39. Su queste parità riscritte la sua dimostrazione cresce circa come il quadrato della dimensione, mentre il solver standard supera i due milioni di tentativi già con sessanta nodi.

È il risultato pratico più solido di tutto il lavoro, e va detto per quello che è. Non tocca P vs NP: ogni normalizzatore annulla una famiglia di riscritture, e le riscritture possibili sono infinite. Chi inventa una codifica nuova batte di nuovo la libreria, finché qualcuno non aggiunge il pezzo che manca. È esattamente il modo in cui crescono, anno dopo anno, i solver che si usano nell'industria. La differenza è che qui ogni passo porta con sé la sua prova.

C'è però un'ultima cosa che ho misurato, e che mi ha cambiato il modo di guardare tutto il resto. Esiste un filone di ricerca che non chiede "si può fare in fretta?" ma "quanto esattamente costa?". Dal 1999 a oggi il costo garantito del problema delle formule è sceso da 2 elevato a n a 1,307 elevato a n: lentamente, un decimale alla volta, ogni volta un articolo scientifico. Ho misurato quanto costa in pratica, su formule casuali che hanno una soluzione: viene circa 1,03, molto meno del peggio garantito. Il caso peggiore e il caso normale sono due mondi diversi, e quasi tutta la teoria parla del primo mentre tutti i programmi che usiamo vivono nel secondo. È per questo che esistono programmi che risolvono ogni giorno problemi che la teoria dichiara intrattabili, e non c'è nessuna contraddizione: risolvono i casi che capitano, non quelli costruiti apposta.

Alla fine ho rimesso sul tavolo l'intuizione da cui ero partito, scritta meglio: la conoscenza riduce lo spazio delle possibilità, e quindi forse la difficoltà di un problema è inversamente proporzionale a quanto ne sappiamo. La prima metà è vera, ed è la teoria dell'informazione: ogni bit di conoscenza dimezza le possibilità. La seconda metà crolla davanti a un conto semplice: conoscere il 90% non basta, perché il 10% che manca, su mille variabili, lascia ancora più combinazioni degli atomi della Terra. Bisogna sapere quasi tutto. Ma la domanda che resta, quanto costa trovare la conoscenza giusta, ha un nome e una comunità di ricercatori: si chiama meta-complessità. Negli ultimi sei anni ha dimostrato che la sicurezza di internet equivale esattamente al fatto che trovare la descrizione più breve di una cosa sia difficile. Ho provato a toccarla con mano: calcolare il circuito più piccolo per una funzione di soli quattro bit, una tabella di sedici righe, è facile da trovare e quasi impossibile da dimostrare minimo già a sette porte. La mia intuizione non porta più avanti di dove sono arrivati gli specialisti, ma mi ha portato esattamente dove stanno lavorando.

La domanda che mi resta in testa è più precisa di quella da cui sono partito: esiste, per ogni problema, una conoscenza breve che lo rende facile, e un modo economico per trovarla? Nessuno lo sa. Quasi tutti gli esperti pensano di no. Dimostrarlo, in un senso o nell'altro, vale ancora un milione di dollari.

*Il codice degli esperimenti, i dati e le mappe sono qui: https://github.com/atat84/pnp-esplorazione . Correzioni e critiche sono benvenute: è il motivo per cui pubblico. Nel repository c'è anche un elenco di sfide aperte, a cominciare dalla più divertente: rompere il sistema che ho costruito.*
