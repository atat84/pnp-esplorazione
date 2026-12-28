// Dati della mappa della ricerca. Per aggiornarla si modifica solo questo file.
//
// Ogni nodo ha:
//   titolo   - l'ipotesi o la strada
//   stato    - "morta" | "aperta" | "promettente" | "percorribile" | "fatto" | "nota"
//   di       - "noi" (idea o lavoro nostro) | "altri" (letteratura scientifica)
//   perche   - una frase che spiega lo stato
//   prova    - su cosa si basa (teorema, articolo, nostro esperimento)
//   prossimo - cosa fare da qui (facoltativo)
//   figli    - rami che partono da questo nodo (facoltativo)

const MAPPA = {
  titolo: "Mappa della ricerca su P vs NP",
  sottotitolo:
    "Ogni strada tentata, da noi o da altri, con il suo stato. Bordo colorato ed etichetta NOI: " +
    "idee e lavoro nostri. Bordo grigio con fascia colorata a sinistra ed etichetta ALTRI: risultati della letteratura.",
  aggiornata: "27 dicembre 2026",
  nota:
    "\"Aperta\" non vuol dire \"promettente per noi\": vuol dire che nessuno, nemmeno gli " +
    "specialisti, l'ha chiusa. I risultati della letteratura sono riportati in forma semplificata.",

  radice: {
    titolo: "Trovare una soluzione è facile quanto verificarla? (P vs NP)",
    perche:
      "Verificare è veloce, ed è dimostrato. Per trovare, i migliori metodi noti sono " +
      "esponenziali nel caso peggiore. Nessuno sa se esista di meglio.",
    figli: [
      // ------------------------------------------------------------------
      {
        titolo: "A. Provare tutte le strade in parallelo",
        stato: "morta", di: "noi",
        perche:
          "È l'idea di partenza. È corretta, ma è la definizione stessa di NP: " +
          "descrive la domanda, non la risolve. Servono 2ⁿ esploratori.",
        prova: "Definizione di NP con macchina non deterministica; curve rosse nei quattro pannelli.",
        figli: [
          {
            titolo: "Potenza di calcolo o processori illimitati",
            stato: "morta", di: "noi",
            perche: "Il lavoro totale resta 2ⁿ: si sposta il costo dal tempo al numero di macchine.",
            prova: "P vs NP misura il lavoro totale, non il tempo in parallelo.",
          },
          {
            titolo: "Agenti IA al posto dei processori",
            stato: "morta", di: "noi",
            perche: "Un agente è un programma: rientra già in ciò che la definizione di P considera.",
            prova: "Tesi di Church-Turing.",
          },
          {
            titolo: "Computer quantistico",
            stato: "morta", di: "altri",
            perche:
              "Sulla ricerca senza struttura guadagna solo una radice quadrata (da 2ⁿ a 2^(n/2)), " +
              "ed è dimostrato che non si può fare meglio. Sarebbe comunque una domanda diversa da P vs NP.",
            prova: "Grover 1996; limite di Bennett, Bernstein, Brassard e Vazirani 1997.",
          },
          {
            titolo: "Calcolo con il DNA",
            stato: "morta", di: "altri",
            perche: "Funziona su casi minuscoli, ma la quantità di materia necessaria cresce in modo esponenziale.",
            prova: "Adleman 1994 e analisi successive.",
          },
          {
            titolo: "Sistemi fisici che \"trovano il minimo da soli\" (bolle di sapone, sistemi non lineari, quasicristalli)",
            stato: "morta", di: "altri",
            perche:
              "In pratica si fermano su soluzioni quasi buone, come fanno gli algoritmi. " +
              "Nessuna evidenza che la natura risolva il caso esatto.",
            prova: "Aaronson, \"NP-complete problems and physical reality\", 2005.",
          },
        ],
      },
      // ------------------------------------------------------------------
      {
        titolo: "B. La conoscenza restringe il dominio",
        stato: "aperta", di: "noi",
        perche:
          "Vero in molti casi. Per arrivare a P = NP dovrebbe esistere sempre, costare poco " +
          "e valere anche quando la soluzione non c'è. Ogni tipo di conoscenza provato finora ha un suo muro.",
        prova: "Pannelli B, C e D del nostro esperimento.",
        figli: [
          {
            titolo: "Le casuali insoddisfacibili: tutte le trasformazioni standard, una dopo l'altra",
            stato: "morta", di: "noi",
            perche:
              "Pre-processamento (resta il 100%), Gauss (zero equazioni), rilassamento lineare (ammissibile sempre: x = ½ soddisfa ogni clausola), gradiente (minimi con 4-6 clausole violate, non certifica il NO): tutti morti per il loro criterio. Spettrali: polinomiali solo da n^1,5 clausole (Feige-Ofek). " +
              "Più clausole = più conoscenza: la base del CDCL scende da 1,043 (densità 4,26) a 1,007 (densità 40), ma resta sopra 1 a ogni densità fissa. Diventa polinomiale solo con circa n^1,5 vincoli: è la formula conoscenza-riduzione misurata sulle casuali.",
            prova: "codice/casuali.py, 04_storia_e_ipotesi/casuali.md, casuali.png; Feige 2002; Feige-Ofek; Beame-Karp-Pitassi-Saks 1998; Schoenebeck 2008.",
          },
          {
            titolo: "La conoscenza è inversamente proporzionale al dominio (memoria, esperienza, percentuale)",
            stato: "fatto", di: "noi",
            perche:
              "Quattro affermazioni in una. Vera la prima, ed è Shannon: ogni bit dimezza il dominio, quindi il calo è esponenziale, non inverso. " +
              "Morta la percentuale: per un resto polinomiale serve tutto tranne log n bit, e il backdoor misura 16-83% costante. " +
              "Memoria = tabella esponenziale; esperienza = riconoscimento (porte 1 e 7); conoscenza uguale per tutte le istanze = consiglio polinomiale, aperto (Karp-Lipton). " +
              "La comprimibilità dell'istanza non prevede la fatica (+0,02 su 94 istanze): i cassetti si descrivono in una riga e sono durissimi. Conta la conoscenza della prova, non del problema.",
            prova: "conoscenza.md, conoscenza.py, conoscenza.csv, conoscenza.png; Shannon 1948; Karp-Lipton 1980; backdoor.py.",
            figli: [
              {
                titolo: "Conoscenza già appresa e generalizzata, come nei parametri di un LLM",
                stato: "morta", di: "altri",
                perche:
                  "Un modello addestrato è un programma di taglia fissa: se risolvesse SAT su tutte le istanze sarebbe un consiglio polinomiale (problema aperto, Karp-Lipton). " +
                  "Generalizzare è comprimere, e le istanze difficili si costruiscono senza niente da comprimere: quasi tutte le funzioni sono incomprimibili (Shannon 1949), imparare classi semplici romperebbe la crittografia (Kearns-Valiant 1994). " +
                  "Misurato da noi: i modelli generalizzano dentro una famiglia nota e si fermano sui mascheramenti.",
                prova: "conoscenza.md, punto 5; Kearns-Valiant 1994; Shannon 1949; NeuroSAT (Selsam e altri 2019); ipotesi1.md.",
              },
              {
                titolo: "Sostituire con simboli i pattern ripetuti di una stringa lunga",
                stato: "morta", di: "altri",
                perche:
                  "Funziona sui dati reali (zip, LLM), non su quelli casuali: al più una stringa su 2^k si accorcia di k bit, ed è il principio dei cassetti. " +
                  "Misurato: un milione di bit casuali compressi diventano più lunghi (1,001), il testo scende al 5%. I pseudo-casuali hanno una descrizione di 4 byte che nessun compressore trova: lì vive la crittografia.",
                prova: "approfondimenti.md sezione 8; argomento di conteggio della complessità di Kolmogorov.",
              },
              {
                titolo: "Più dimensioni di conoscenza sulla serratura: suoni, tempi, chi l'ha costruita",
                stato: "nota", di: "altri",
                perche:
                  "Funziona davvero ed è come si rompe la crittografia in pratica: attacchi a canale laterale (tempo, Kocher 1996; consumo, 1999; suono, Genkin-Shamir-Tromer 2013; chiavi mal generate, Debian 2008, ROCA 2017). " +
                  "Ma cambia problema: si attacca l'apparecchio o il processo di generazione, non la funzione matematica. Una formula su un foglio non fa rumore e una chiave davvero casuale non ha costruttore con abitudini.",
                prova: "approfondimenti.md sezione 11.",
              },
              {
                titolo: "I numeri casuali non esistono, solo sequenze non ancora decifrate",
                stato: "nota", di: "altri",
                perche:
                  "Vero per i generatori dei programmi: dallo stato di 624 numeri abbiamo previsto 1.000 numeri successivi su 1.000 del generatore di Python. Il rumore classico dipende da informazione nascosta. I test di Bell (Nobel 2022) escludono le variabili nascoste locali. " +
                  "Per la matematica non cambia nulla: quasi tutte le stringhe non hanno descrizioni brevi, e deterministico non vuol dire comprimibile. La definizione informatica di pseudo-casuale è proprio \"non decifrabile da un osservatore efficiente\".",
                prova: "approfondimenti.md sezione 12; Blum-Micali, Yao (anni '80).",
              },
              {
                titolo: "Gli LLM vanno oltre la macchina di Turing?",
                stato: "nota", di: "altri",
                perche:
                  "No: girano su processori digitali a precisione finita, quindi ogni loro calcolo è simulabile da una macchina di Turing. Un passaggio di transformer sta in TC⁰ uniforme; con un ragionamento polinomiale arriva al più a P. " +
                  "Non saperli interpretare (interpretabilità, ricerca aperta) non li rende un calcolo di tipo diverso. Un LLM che risolvesse SAT in tempo polinomiale sarebbe una dimostrazione di P = NP, non un superamento di Turing.",
                prova: "conoscenza.md, punto 6; Merrill-Sabharwal 2023; tesi di Church-Turing.",
              },
              {
                titolo: "Quanto costa trovare la conoscenza breve: meta-complessità",
                stato: "promettente", di: "altri",
                perche:
                  "La forma matematica della domanda giusta. Liu-Pass 2020: la crittografia esiste se e solo se calcolare la complessità di Kolmogorov con tempo limitato è difficile in media. " +
                  "Hirahara 2022-2023: risultati di NP-difficoltà per problemi di descrizione minima, ed equivalenza con le funzioni a senso unico. La difficoltà di trovare la conoscenza è lo stesso oggetto che regge la crittografia.",
                prova: "Liu-Pass, On One-way Functions and Kolmogorov Complexity (2020); Hirahara, STOC 2023; Hirahara-Nanashima 2024.",
                prossimo: "Studio, non esperimento: leggere le rassegne di Hirahara e di Liu-Pass. Contributo possibile per un non specialista: una buona spiegazione divulgativa (metacomplessita.md).",
                figli: [
                  {
                    titolo: "Meta-complessità in laboratorio: il circuito minimo come formula SAT",
                    stato: "fatto", di: "noi",
                    perche:
                      "Taglia minima del circuito per 90 funzioni di 3 e 4 ingressi. Ogni porta in più moltiplica per 15-20 la fatica di dimostrare che non esiste un circuito più piccolo; a 6 porte dimostrarlo costa 7 volte più che trovarlo; a 7 porte il solver si ferma, con tabelle di 16 righe. " +
                      "La stessa asimmetria tra SÌ e NO di SAT, un piano più su. Conferma in miniatura un fenomeno noto, valore didattico e banco di prova.",
                    prova: "mcsp.py, mcsp.csv, mcsp.png, metacomplessita.md.",
                  },
                  {
                    titolo: "Un modello scrive la prova di un limite inferiore sui circuiti",
                    stato: "fatto", di: "noi",
                    perche:
                      "Opus dimostra, con prove verificate riga per riga, che \"tutti e 4 gli ingressi uguali\" non ha circuiti con 4 porte (7.286 lemmi) e che una funzione casuale non ne ha con 5 (108.072 lemmi). " +
                      "Argomento: collo di bottiglia su un filo, una porta divide le combinazioni in due mucchi ma la funzione deve distinguerne tre (principio dei cassetti). " +
                      "Le prove sono solo 2-3 volte più corte della ricerca cieca del solver: il ragionamento le rende spiegabili, non brevi. Gran parte è enumerazione dei collegamenti.",
                    prova: "05_conoscenza_e_metacomplessita/limiti_inferiori/, metacomplessita.md sezione 6 bis.",
                  },
                ],
              },
            ],
          },
          {
            titolo: "Regole imparate dai vicoli ciechi (CDCL)",
            stato: "morta", di: "altri",
            perche: "Come metodo universale è chiusa: su certe formule ogni dimostrazione di questo tipo è esponenziale.",
            prova: "Haken 1985 (cassetti); Urquhart 1987 (parità). Confermato dai nostri pannelli B e D.",
          },
          {
            titolo: "Saper contare (ragionamento con somme)",
            stato: "morta", di: "altri",
            perche: "Azzera i cassetti, ma ha altre formule su cui diventa esponenziale.",
            prova: "Pudlák 1997. Nel nostro pannello D non basta per la parità.",
          },
          {
            titolo: "Algebra (eliminazione di Gauss e simili)",
            stato: "morta", di: "altri",
            perche: "Risolve la parità in modo lineare, ma come metodo universale ha i suoi casi esponenziali.",
            prova: "Razborov 1998 (cassetti per il calcolo polinomiale). Nostro pannello D per il lato positivo.",
          },
          {
            titolo: "Scrivere il problema come programma lineare piccolo",
            stato: "morta", di: "altri",
            perche:
              "Era la base di alcune presunte dimostrazioni di P = NP. È dimostrato che per il " +
              "commesso viaggiatore un programma lineare di questo tipo è per forza enorme.",
            prova: "Swart 1986 (tentativo); Yannakakis 1988; Fiorini, Massar, Pokutta, Tiwary e de Wolf 2012.",
          },
          {
            titolo: "La conoscenza giusta si trova sempre a basso costo?",
            stato: "morta", di: "altri",
            perche:
              "Per le regole di tipo CDCL no: trovare in fretta una dimostrazione corta, anche quando esiste, " +
              "è a sua volta un problema difficile (a meno che P = NP). Per sistemi più forti resta aperto.",
            prova: "Atserias e Müller 2019.",
          },
          {
            titolo: "Esiste sempre una spiegazione breve del perché non c'è soluzione? (NP vs coNP)",
            stato: "aperta", di: "altri",
            perche: "È la forma precisa della nostra domanda. Problema aperto: quasi tutti pensano di no.",
            prova: "Cook e Reckhow 1979.",
          },
          {
            titolo: "Sistemi di ragionamento più potenti, senza muri dimostrati",
            stato: "aperta", di: "altri",
            perche:
              "Per i sistemi più forti (Frege, Frege esteso) nessuno ha mai dimostrato un caso esponenziale. " +
              "È la frontiera: nessuno ha chiuso questa strada, ma nemmeno saputo sfruttarla.",
            prova: "Stato dell'arte della complessità delle dimostrazioni.",
            prossimo: "Solo studio: non è attaccabile con esperimenti.",
          },
        ],
      },
      // ------------------------------------------------------------------
      {
        titolo: "C. Un numero finito di conoscenze più un instradatore",
        stato: "aperta", di: "noi",
        perche:
          "Come enunciato generale equivale a P = NP: metodi veloci più un instradatore veloce " +
          "formano un unico algoritmo veloce. Come sistema pratico invece funziona.",
        figli: [
          {
            titolo: "La lista finita esiste per classi ristrette di problemi",
            stato: "nota", di: "altri",
            perche:
              "Per i problemi a vincoli vero/falso i casi facili sono esattamente sei famiglie " +
              "(una è la parità); tutto il resto è NP-completo.",
            prova: "Schaefer 1978; esteso da Bulatov e da Zhuk nel 2017.",
            prossimo: "Da studiare: è la versione rigorosa della nostra idea.",
          },
          {
            titolo: "Un layer che riduce ogni problema a un numero finito di \"problemi primi\"",
            stato: "morta", di: "noi",
            prossimo: "Vedi anche il ramo \"La riduzione è unica come la fattorizzazione?\".",
            perche:
              "Per i problemi a vincoli è un teorema (dicotomia): o si riducono a pochi casi primi, o sono NP-completi. " +
              "Ma classifica problemi, non istanze: SAT intero finisce nel cesto NP-completo e lì resta. " +
              "E \"non primo quindi difficile\" è P ≠ NP riscritto.",
            prova: "Schaefer 1978; Bulatov e Zhuk 2017; Cook 1971.",
            figli: [
              {
                titolo: "\"O primo o NP-completo\" vale per tutto NP",
                stato: "morta", di: "altri",
                perche: "Se P ≠ NP esistono problemi intermedi, né polinomiali né NP-completi. Candidati: fattorizzazione, isomorfismo di grafi.",
                prova: "Teorema di Ladner, 1975.",
              },
              {
                titolo: "Ridurre ogni istanza di SAT a un caso primo",
                stato: "morta", di: "noi",
                perche: "Sarebbe P = NP, ma è circolare: una riduzione polinomiale di SAT a un problema polinomiale è già un algoritmo polinomiale per SAT.",
              },
              {
                titolo: "La riduzione è unica come la fattorizzazione in primi?",
                stato: "morta", di: "altri",
                perche:
                  "Nessuna delle tre proprietà dei primi vale per i problemi. Non è unica: ogni problema NP si riduce a SAT ma anche a migliaia di altri problemi equivalenti, e una stessa formula può essere insieme 2-SAT, Horn e duale-Horn. " +
                  "Non ci sono atomi: se P ≠ NP i livelli intermedi formano una gerarchia infinita e densa. " +
                  "E \"un numero finito di primi, almeno due\" è falso in entrambi i mondi: se P ≠ NP sono infiniti, se P = NP è uno solo.",
                prova: "Cook 1971; Ladner 1975; struttura dei gradi di riducibilità polinomiale.",
              },
              {
                titolo: "Riconoscere un \"primo\" a meno di equivalenza logica",
                stato: "morta", di: "altri",
                perche:
                  "Lemma: φ ∧ (a ∨ b), con a e b nuove, è equivalente a una formula Horn se e solo se φ è insoddisfacibile. " +
                  "Quindi riconoscere un primo \"nella sostanza\" è coNP-difficile: si può fare solo alla lettera, e un cambio di scrittura vince sempre. È la dimostrazione del giro 5.",
                prova: "layer_teoria.md, punto 9; chiusura dei modelli Horn per intersezione.",
              },
              {
                titolo: "Il layer nella sua forma più onesta: il backdoor",
                stato: "fatto", di: "noi",
                perche:
                  "Backdoor minimo verso Horn, duale-Horn o 2-SAT, in rapporto alle variabili: cassetti da 0,33 a 0,75 e cresce; parità 0,33; regine fino a 0,83; casuali 0,50. " +
                  "Istanze reali SATLIB: casuali 0,50 identico alle nostre, Dubois e Pret 0,33-0,50, parity 0,16-0,22 (la più bassa: 2^56 a 350 variabili). " +
                  "Il layer \"indovino poche variabili, il resto è primo\" costa 2^(c·n) ovunque. Teorema dietro: il backdoor è almeno log₂ della refutazione ad albero minima.",
                prova: "backdoor.py, backdoor.csv, backdoor.png; Williams-Gomes-Selman 2003; Nishimura-Ragde-Szeider 2004.",
              },
              {
                titolo: "Riscrivere l'istanza in una forma più semplice (compressione)",
                stato: "morta", di: "noi",
                perche:
                  "Il pre-processamento standard comprime a 0,06-0,5 solo le istanze già facili (circuiti, Dubois 100, parity); " +
                  "su cassetti, regine e casuali, nostre e SATLIB, la compressione è 1,00 e i conflitti del solver non cambiano. Non c'è una forma semplice nascosta.",
                prova: "struttura.py, pannello A; limiti inferiori della risoluzione (Haken, Urquhart, Chvátal-Szemerédi) per qualunque insieme finito di regole locali.",
              },
              {
                titolo: "Spezzare in pezzi piccoli legati dai vincoli, risolvere in parallelo (decomposizione ad albero)",
                stato: "morta", di: "noi",
                perche:
                  "Costa 2^(treewidth). Misurata: due terzi delle variabili su cassetti, regine e casuali, costante o crescente in n; 1 solo pezzo indipendente su 55 istanze su 56. " +
                  "La treewidth è bassa solo dove Gauss o il pre-processamento già vincono. Il parallelismo divide per il numero di macchine, non per 2ⁿ (cube-and-conquer: terne pitagoriche, 800 processori, prova di 200 terabyte).",
                prova: "struttura.py, pannelli B e D; Urquhart, Ben-Sasson-Wigderson: refutazione ≥ 2^Ω(tw) per Tseitin su espansori; Heule-Kullmann-Marek 2016.",
                figli: [
                  {
                    titolo: "Ricordare i pezzi già visti (formula caching)",
                    stato: "morta", di: "altri",
                    perche:
                      "Le sotto-formule distinte che un solver incontra sono in numero esponenziale, una memoria polinomiale ne copre una frazione che tende a zero. " +
                      "I sistemi \"DPLL con memoria\" sono sistemi di prova proposizionali: la loro forza su tutte le formule è la domanda NP vs coNP.",
                    prova: "Beame, Impagliazzo, Pitassi, Segerlind 2010 (Formula caching in DPLL); component caching in sharpSAT e Cachet.",
                  },
                  {
                    titolo: "La treewidth come misura di \"distanza dal primo\"",
                    stato: "morta", di: "noi",
                    perche:
                      "Non predice la fatica del solver tra famiglie: regine con treewidth 160 in 212 conflitti, parità con treewidth 27 in 2 milioni. È un limite superiore per la programmazione dinamica, non una misura di difficoltà.",
                    prova: "struttura.py, pannello C.",
                    prossimo: "Chiuso: vedi il nodo figlio.",
                    figli: [
                      {
                        titolo: "Cercata la misura veloce che prevede la difficoltà",
                        stato: "fatto", di: "noi",
                        perche:
                          "94 istanze, 15 famiglie, 14 candidati. Vincono la larghezza delle clausole imparate (+0,76 a parità di n, 3 millesimi di secondo, teorema di Ben-Sasson-Wigderson dietro) e la disomogeneità del grado (-0,56, costo zero: più il grafo è regolare, più è dura). " +
                          "Backdoor +0,35 e treewidth -0,03, cioè rumore: sono buoni limiti superiori al costo di un metodo e cattivi predittori della fatica reale. " +
                          "Verifica onesta: la disomogeneità del grado è già una caratteristica di SATzilla dal 2008. Non è una scoperta; resta il verdetto negativo su backdoor e treewidth.",
                        prova: "predittore.py, predittore.csv, predittore_correlazioni.csv, predittore.png, predittore.md; SATzilla (Xu, Hutter, Hoos, Leyton-Brown).",
                      },
                    ],
                  },
                ],
              },
              {
                titolo: "Che cosa insegna la storia: nessun problema NP-completo è mai passato in P",
                stato: "fatto", di: "noi",
                perche:
                  "24 casi (Edmonds, Khachiyan, AKS, Schaefer, Bulatov-Zhuk, grafi perfetti, Kasteleyn, Valiant, Courcelle, Robertson-Seymour, LLL, Babai, Bellman, Shor...). " +
                  "Ogni volta: un teorema sull'insieme delle soluzioni (combinazione, convessità, cancellazione, simmetria), un certificato per il NO già noto, una classe definita prima e non riconosciuta dall'istanza. " +
                  "Il passato conferma 5 porte su 7 e fa riscrivere la 2 e la 4.",
                prova: "storia_scoperte.md; esclusioni.md (porte riscritte).",
                figli: [
                  {
                    titolo: "Il \"numero finito di primi\" come ostruzioni finite (Robertson-Seymour)",
                    stato: "morta", di: "altri",
                    perche:
                      "Per i grafi chiusi per minori le ostruzioni sono finite e danno un algoritmo. Per SAT le ostruzioni sono le formule minimalmente insoddisfacibili: infinite, e riconoscerle è DP-completo, più difficile di NP.",
                    prova: "Papadimitriou-Wolfe 1988.",
                  },
                  {
                    titolo: "Definizioni nuove: risoluzione estesa e regola di simmetria",
                    stato: "fatto", di: "noi",
                    perche:
                      "Misurato (definizioni.py). La prova di Cook scritta per esteso è polinomiale (n=8: 672 definizioni + 1.422 lemmi) e verificata riga per riga da un controllore indipendente: il certificato per il NO esiste. " +
                      "Ma le definizioni da sole non aiutano il solver (n=10: 1,0 milioni di conflitti nudi, 0,73 con tutte le definizioni, stessa crescita ×4 per passo). " +
                      "Un LLM riconosce i cassetti sotto maschera e propone le definizioni di Cook: su una maschera XOR passa da >3 milioni a 106 mila conflitti, ma il guadagno viene dallo smascheramento, non dalla prova.",
                    prova: "definizioni.py, definizioni.csv, definizioni.png, ipotesi1.md; Cook 1976; Krajíček-Pudlák 1998.",
                    figli: [
                      {
                        titolo: "Un modello scrive la catena di lemmi sulle parità di Tseitin",
                        stato: "fatto", di: "noi",
                        perche:
                          "Sonnet e Opus, con il controllore in mano e senza solver, hanno scritto catene complete e corrette al primo tentativo su 16 nodi (856 e 832 lemmi). " +
                          "Il loro metodo costa 2^(larghezza del taglio): fermo a 40 nodi, dove la nostra catena di riferimento (Gauss in clausole, verificata fino a 120 variabili) resta polinomiale. Opus ha diagnosticato il limite e descritto la correzione. " +
                          "Pipeline \"modello propone, controllore certifica\" utilizzabile su famiglie strutturate; nessun passo verso P = NP.",
                        prova: "catena_parita.py, catena_parita.csv, catena_parita.png, proposte_llm/parita/, ipotesi1.md.",
                        figli: [
                          {
                            titolo: "La correzione: albero bilanciato invece della catena",
                            stato: "fatto", di: "noi",
                            perche:
                              "Fatta implementare a Opus. Albero binario bilanciato sugli archi: cambiare tre foglie tocca tre cammini, ogni nodo si aggiorna con una divisione in casi su una sola variabile. " +
                              "Θ(n log n) e indipendente dalla larghezza del taglio: verificata fino a 120 nodi (3.448 definizioni, 37.886 lemmi) dove la catena si fermava a 40. Formula esatta del conteggio ricavata e confermata su sei istanze. " +
                              "Nel farlo l'agente ha isolato un difetto nel nostro verificatore (non propagava dalle unitarie preesistenti): corretto, tutte le verifiche rifatte.",
                            prova: "proposte_llm/parita/opus_albero.py, catena_parita.py (verificatore corretto), ipotesi1.md.",
                          },
                          {
                            titolo: "Generalizza? Due famiglie mai dette al modello, istanze mai viste",
                            stato: "fatto", di: "noi",
                            perche:
                              "Due agenti Opus ricevono famiglie nascoste (Tseitin 4-regolare; cassetti su grafo sparso), le riconoscono e scrivono generatori di prove: tutte corrette, Θ(n log n) e circa n⁴. " +
                              "Sulle istanze nuove create dopo: il generatore Tseitin funziona anche su gradi 3 e 5 e su cariche multiple; quello dei cassetti su gradi diversi, piccioni in più, versione densa. " +
                              "Ma se si negano metà delle variabili o si maschera con XOR, il generatore dei cassetti rifiuta l'istanza. Generalizza dentro la famiglia, si ferma fuori dalla forma: porta 1 per la sesta volta.",
                            prova: "proposte_llm/famiglie_sconosciute/ (generatori, istanze, istanze mai viste), ipotesi1.md.",
                          },
                          {
                            titolo: "Uno strato di normalizzazione contro il cambio di scrittura",
                            stato: "fatto", di: "noi",
                            perche:
                              "Davanti al generatore dei cassetti: smascheramento dei gruppi di variabili + riorientamento dei segni, con la prova tradotta all'indietro e verificata sulla formula ORIGINALE. " +
                              "Supera 4 riscritture su 7 (negate, XOR, maggioranza, negate+XOR). Resistono le 3 che non nascondono le variabili ma le sostituiscono (codifica binaria, due codifiche di \"al massimo uno\"): per ritrovarle servono definizioni nuove, cioè la barriera di Krajíček-Pudlák. " +
                              "Ogni normalizzatore sposta la porta, non la chiude.",
                            prova: "codice/normalizza.py, 04_storia_e_ipotesi/normalizzazione/, approfondimenti.md sezione 2.",
                          },
                          {
                            titolo: "La libreria di normalizzatori: tutte le riscritture note",
                            stato: "fatto", di: "noi",
                            perche:
                              "Otto normalizzatori certificati (polarità, passaggio e passaggio prudente, fusione, fusione E, lineare, logaritmica, al massimo uno) e un regista che verifica anche la prova del generatore. " +
                              "Banco: 3 famiglie per tutte le riscritture del progetto e le 5 codifiche standard di \"al massimo uno\" = 39 istanze. Il generatore da solo ne copre 6, con la libreria e un generatore di Gauss 39 su 39. " +
                              "Gauss riconosce le equazioni XOR dalla semantica, in qualunque base: sulle parità con XOR sovrapposto la prova cresce circa come n² (62.593 lemmi a 80 nodi) mentre il solver supera i 2 milioni di conflitti già a 60. " +
                              "Il catalogo delle famiglie note ha fatto emergere un principio che mancava, l'accoppiamento: la scacchiera mutilata è un cassetto su grafo, ma ogni tessera tocca DUE vincoli invece di uno. Aggiunto il normalizzatore, da 0 a 10 casi su 12. " +
                              "Ogni normalizzatore sposta la porta 1, non la chiude: una codifica nuova la batterebbe di nuovo.",
                            prova: "codice/normalizzatori.py, codice/gauss_gen.py, codice/banco_normalizzatori.py, 04_storia_e_ipotesi/normalizzatori.md, normalizzazione/.",
                          },
                        ],
                      },
                    ],
                  },
                  {
                    titolo: "Ipotesi 6: migliorare l'esponente invece di eliminarlo",
                    stato: "aperta", di: "altri",
                    perche:
                      "L'unica categoria storica con successi veri su problemi NP-completi: 2ⁿ → 1,334ⁿ (Schöning 1999) → 1,307ⁿ (2019). Ogni decimale è un articolo. " +
                      "Misurato da noi sul caso TIPICO (3-SAT casuale soddisfacibile): base 1,113 per Schöning (sottostimata, censura a n=90) e 1,032 per il CDCL. Il caso peggiore e il caso normale sono due mondi diversi. " +
                      "Resta esponenziale: a 1000 variabili 1,032 vale 10¹³. Non è una strada verso P = NP, è l'unica dove un non specialista può contribuire misurando bene.",
                    prova: "esponente.py, esponente.csv, esponente.png, ipotesi6.md; Schöning 1999; Hertli 2011; Hansen e altri 2019; ETH di Impagliazzo e Paturi.",
                  },
                  {
                    titolo: "Ipotesi 2: simmetria (regola di Krishnamurthy)",
                    stato: "fatto", di: "noi",
                    perche:
                      "Misurata con il rilevatore automatico di CP-SAT, che non sa che formula riceve. Sui cassetti è un crollo verticale: a n=12 dal limite di 60 secondi a ZERO conflitti in 0,04 s. " +
                      "Ma basta rinominare le variabili e negarne metà perché sparisca del tutto: conflitti identici ai tre livelli (507.179 a n=10). Su parità, casuali e regine non serve a niente. " +
                      "È l'unica categoria storica che sui nostri muri produce un crollo invece di un fattore costante, e anche quella cade con un mascheramento banale.",
                    prova: "simmetria.py, simmetria.csv, simmetria.png, ipotesi2.md; Krishnamurthy 1985; Babai 2015.",
                  },
                  {
                    titolo: "Memoria a chiave astratta (programmazione dinamica di Bellman)",
                    stato: "morta", di: "altri",
                    perche:
                      "Funziona sullo zaino perché gli stati sono tanti quanto i numeri. Per SAT il numero di stati distinti è la taglia di un OBDD o di una compilazione DNNF: esponenziale su cassetti, parità ed espansori.",
                    prova: "Bova 2016; Mengel 2016; limiti inferiori OBDD per i cassetti.",
                  },
                  {
                    titolo: "Polimorfismi parziali: il più facile dei SAT NP-difficili",
                    stato: "aperta", di: "altri",
                    perche:
                      "Schaefer dice che 3-SAT non ha regole di combinazione delle soluzioni. Le regole parziali ordinano i problemi NP-difficili per difficoltà e individuano il più facile. È la forma matematica di \"conoscenza che riduce il dominio\". Non promette P = NP: misura quanto 3-SAT è lontano.",
                    prova: "Jonsson, Lagerkvist, Nordh, Zanuttini 2013-2017.",
                  },
                  {
                    titolo: "Cancellazione (Kasteleyn, Valiant) per SAT",
                    stato: "morta", di: "altri",
                    perche:
                      "Contare le soluzioni mod 2 è ⊕P-difficile; farlo in fretta darebbe NP ⊆ BPP (Valiant-Vazirani, Toda). Resta uno strumento per classi planari, che non contengono i nostri muri.",
                    prova: "Valiant 1979, 2006; Valiant-Vazirani 1986; Toda 1991; Cai-Lu.",
                  },
                ],
              },
              {
                titolo: "Tredici forme del layer, due analisi indipendenti, stessi verdetti",
                stato: "fatto", di: "noi",
                perche: "Una forma è un teorema (dicotomie), sette sono morte come garanzia, tre aperte ma senza legame con P = NP, due coincidono con i problemi aperti. Valore reale: misuratore di struttura, non decisore.",
                prova: "layer_riduzione.md (nostra), layer_teoria.md (secondo modello).",
              },
              {
                titolo: "Il layer di riduzione si può dimostrare a pezzi",
                stato: "morta", di: "noi",
                perche:
                  "Scritto con precisione (algoritmo polinomiale che manda ogni formula a uno di k problemi polinomiali), il layer implica P = NP in una riga: è l'algoritmo cercato con un altro nome. " +
                  "Le sotto-ipotesi uccidibili sono state uccise: riduzioni locali (giro 5), costo polinomiale basso (n·c^(k-1)), numero finito di primi (Ladner). Quella che resta, \"sa dire 'non riconducibile' in fretta e con certezza\", è NP = coNP.",
                prova: "campagna.md; piano_ricerca.md.",
              },
            ],
          },
          {
            titolo: "Il metodo che prova tutti i metodi",
            stato: "nota", di: "altri",
            perche:
              "Esiste: esegue in parallelo tutti i programmi possibili e ne verifica le risposte. " +
              "Se P = NP fosse vero, troverebbe già le soluzioni in tempo polinomiale. Non dice se lo sia.",
            prova: "Ricerca universale di Levin, 1973.",
          },
          {
            titolo: "Scegliere il solver in base alla formula",
            stato: "nota", di: "altri",
            perche: "In pratica funziona da anni: i \"portfolio solver\" hanno vinto le gare tra solver SAT.",
            prova: "SATzilla (Xu, Hutter, Hoos, Leyton-Brown), 2007-2009.",
          },
          {
            titolo: "Il nostro prototipo di instradatore",
            stato: "fatto", di: "noi",
            perche:
              "Riconosce da solo parità e gruppi \"al massimo uno\" dentro le clausole, smaschera le variabili " +
              "gemelle e sceglie il metodo. Ogni soluzione trovata viene ricontrollata sulla formula originale: " +
              "non sbaglia risposta, ma non garantisce di essere veloce.",
            prova: "instradatore.py, instradatore.csv (20 prove, tutte concordi con il solver di riferimento).",
            figli: [
              {
                titolo: "Regge a rinomina, rimescolamento, inversione dei segni e maschera \"E\"",
                stato: "fatto", di: "noi",
                perche:
                  "Cassetti mascherati con \"E\": da 20.794 vicoli ciechi a 1. " +
                  "Parità mascherata con XOR: da 2,1 milioni a 30 somme.",
                prova: "Giri 1 e 2 della campagna \"rosso contro blu\".",
              },
              {
                titolo: "Un numero finito di riconoscitori regge a ogni travestimento economico",
                stato: "morta", di: "noi",
                perche:
                  "Morta al giro 5 della campagna. Le maschere locali (E, XOR, O, implica, maggioranza) si smontano tutte " +
                  "con un'idea sola; un cambio di rappresentazione (cassetti in binario) non si riconosce, va dedotto, " +
                  "e dedurre è il lavoro del solver con i suoi muri.",
                prova: "campagna.md, instradatore.csv.",
              },
              {
                titolo: "Il riconoscimento di gruppi di taglia k costa n·c^(k-1)",
                stato: "fatto", di: "noi",
                perche: "Per k = 3 il riconoscimento costa fino a 44,8 milioni di passi per risparmiare 9.690 vicoli ciechi (regine mascherate a maggioranza). È la forma concreta di \"riconoscere la struttura è difficile\".",
                prova: "Colonna riconosc. in instradatore.csv.",
              },
              {
                titolo: "Un solver moderno contiene già il nostro instradatore",
                stato: "nota", di: "altri",
                perche: "CP-SAT da solo fa 1 vicolo cieco su cassetti, regine e casuali in chiaro: il suo pre-processamento riconosce i vincoli \"al massimo uno\". Il nostro contributo reale è solo lo smascheramento delle variabili.",
                prova: "Colonna \"solo CP-SAT\" in instradatore.csv.",
              },
              {
                titolo: "Tutte le maschere locali si battono con un'idea sola",
                stato: "fatto", di: "noi",
                perche: "E, XOR, O, implica, maggioranza e doppie maschere: basta cercare gruppi di variabili usati solo attraverso una loro combinazione. Il limite non è la correttezza ma il costo, che cresce con la taglia del gruppo.",
                prova: "Giri 2-4 in campagna.md.",
              },
              {
                titolo: "Migliorare l'instradatore per tentativi fino a renderlo sempre veloce",
                stato: "morta", di: "noi",
                perche: "Ogni giro prova un numero finito di formule; la dimostrazione riguarda le infinite che non proveremo. E per i tre tipi di ragionamento usati i muri esponenziali sono teoremi.",
                prova: "Controllo 4 del piano: un esperimento può uccidere, non dimostrare.",
              },
              {
                titolo: "Utile su formule reali, non costruite da noi",
                stato: "fatto", di: "noi",
                perche:
                  "153 istanze SATLIB, 10 famiglie: meglio del CDCL su 22, peggio su 4, uguale su 127. I guadagni sono tutti su Dubois e Pret, " +
                  "che sono parità travestite (mediane 157 → 50 e 1.008 → 70). Altrove nessun guadagno e riconoscimento fino a 13 milioni di passi. " +
                  "Nicchia già coperta dai solver con eliminazione di Gauss integrata (CryptoMiniSat).",
                prova: "istanze_reali.csv, istanze_reali.png",
              },
              {
                titolo: "Secondo rosso: sei travestimenti da un modello diverso",
                stato: "fatto", di: "noi",
                perche:
                  "Tre mosse (catena di Tseitin, indebolimento, interruttore) battevano solo l'assenza di pre-processamento: aggiunto, tornano a 1. " +
                  "Due sono cambi di rappresentazione veri e vincono ancora: XOR sovrapposto (parità da 16 a 428.345) e codifica binaria degli \"al massimo uno\".",
                prova: "rosso2.py, campagna_rosso2.py, campagna_rosso2.csv",
              },
              {
                titolo: "Senza pre-processamento standard ogni riconoscitore è cieco",
                stato: "nota", di: "altri",
                perche: "Bastano variabili di passaggio per nascondere qualsiasi pattern. L'eliminazione per risoluzione (Davis-Putnam 1960) e la propagazione delle unità le tolgono di mezzo.",
                prova: "Davis e Putnam 1960; Eén e Biere 2005 (SatELite).",
              },
              {
                titolo: "Instradatore basato su un LLM",
                stato: "percorribile", di: "noi",
                perche: "Un LLM propone quale conoscenza usare; un verificatore controlla. Utile in pratica, non è una dimostrazione. Non iniziato.",
              },
            ],
          },
        ],
      },
      // ------------------------------------------------------------------
      {
        titolo: "D. Attaccare direttamente un problema NP-completo",
        stato: "morta", di: "noi",
        perche:
          "Non è una scorciatoia: i problemi NP-completi sono tutti equivalenti, " +
          "quindi risolverne uno è dimostrare P = NP.",
        prova: "Cook 1971, Karp 1972. Oltre cento presunte dimostrazioni fallite (elenco di Woeginger).",
        figli: [
          {
            titolo: "Migliorare la base dell'esponenziale",
            stato: "nota", di: "altri",
            perche:
              "Per 3-SAT si è scesi da 2ⁿ a circa 1,31ⁿ. È un progresso reale, ma la crescita resta esponenziale.",
            prova: "Algoritmo PPSZ (1998) e raffinamenti successivi.",
          },
          {
            titolo: "Si può scendere sotto l'esponenziale?",
            stato: "aperta", di: "altri",
            perche: "Si congettura di no (ipotesi del tempo esponenziale). Non è dimostrato.",
            prova: "Impagliazzo e Paturi 1999.",
          },
        ],
      },
      // ------------------------------------------------------------------
      {
        titolo: "E. Dimostrare che non si può (P ≠ NP)",
        stato: "aperta", di: "altri",
        perche:
          "È ciò che crede la maggior parte degli esperti. Tre grandi famiglie di tecniche sono " +
          "state dimostrate insufficienti; alcune linee più recenti sono attive.",
        figli: [
          {
            titolo: "Argomenti \"a scatola nera\" (diagonalizzazione)",
            stato: "morta", di: "altri",
            perche:
              "Qualunque argomento che tratti il problema come scatola nera non può decidere P vs NP, " +
              "in nessuna delle due direzioni. Chiude anche il nostro ramo A.",
            prova: "Relativizzazione: Baker, Gill e Solovay 1975.",
          },
          {
            titolo: "Limiti inferiori \"naturali\" sui circuiti",
            stato: "morta", di: "altri",
            perche: "Le tecniche combinatorie usate con successo sui circuiti semplici non possono arrivare a P ≠ NP (se la crittografia è sicura).",
            prova: "Natural proofs: Razborov e Rudich 1994.",
          },
          {
            titolo: "Tecniche algebriche",
            stato: "morta", di: "altri",
            perche: "Anche le tecniche che avevano superato la prima barriera non bastano.",
            prova: "Algebrizzazione: Aaronson e Wigderson 2008.",
          },
          {
            titolo: "Circuiti senza negazioni",
            stato: "morta", di: "altri",
            perche:
              "Per questi circuiti ristretti il limite esponenziale è dimostrato, ma il metodo " +
              "non si estende ai circuiti generali.",
            prova: "Razborov 1985; Tardos 1988.",
          },
          {
            titolo: "Fisica statistica delle formule casuali",
            stato: "morta", di: "altri",
            perche: "Una presunta dimostrazione di P ≠ NP molto discussa: gli errori sono stati trovati in pochi giorni.",
            prova: "Deolalikar 2010 e le analisi della comunità.",
          },
          {
            titolo: "Geometria algebrica (teoria geometrica della complessità)",
            stato: "aperta", di: "altri",
            perche:
              "La versione più semplice del programma è stata dimostrata impossibile. " +
              "Resta in piedi la versione più difficile.",
            prova: "Mulmuley e Sohoni 2001; Bürgisser, Ikenmeyer e Panova 2016-2019.",
          },
          {
            titolo: "Dagli algoritmi ai limiti inferiori",
            stato: "promettente", di: "altri",
            perche:
              "Un algoritmo appena migliore della forza bruta per certi circuiti implica che quei " +
              "circuiti non possono calcolare tutto. Ha aggirato le tre barriere, per ora su classi molto ristrette.",
            prova: "Williams 2011; Murray e Williams 2018.",
          },
          {
            titolo: "Meta-complessità: quanto è difficile misurare la difficoltà?",
            stato: "promettente", di: "altri",
            perche:
              "Collega P vs NP alla crittografia e alla complessità dei circuiti. È tra le aree più attive degli ultimi anni.",
            prova: "Hirahara 2022; Hirahara e Ilango 2025.",
          },
          {
            titolo: "Tempo contro memoria",
            stato: "promettente", di: "altri",
            perche:
              "Risultato a sorpresa del 2025: ogni calcolo si può rifare con una memoria pari a circa la radice " +
              "quadrata del tempo. Riguarda un problema vicino (P vs PSPACE), non direttamente P vs NP.",
            prova: "Williams, \"Simulating Time with Square-Root Space\", 2025.",
          },
          {
            titolo: "Amplificare limiti inferiori piccoli",
            stato: "aperta", di: "altri",
            perche:
              "Limiti molto deboli, se dimostrati, si amplificherebbero in limiti forti. " +
              "È già stato trovato un ostacolo che spiega perché le tecniche attuali non ci arrivano.",
            prova: "Oliveira e Santhanam 2018; barriera di località, Chen e altri 2020.",
          },
        ],
      },
      // ------------------------------------------------------------------
      {
        titolo: "F. L'IA come strumento di ricerca",
        stato: "promettente", di: "altri",
        perche:
          "Un sistema propone, un verificatore controlla. Ha già prodotto risultati nuovi in " +
          "teoria della complessità, ma piccoli e nella direzione \"è difficile\".",
        figli: [
          {
            titolo: "LLM che genera costruzioni, verificate poi in modo esatto",
            stato: "promettente", di: "altri",
            perche:
              "Ha migliorato alcuni limiti noti su quanto bene si possono approssimare certi problemi. " +
              "È la versione riuscita dell'idea \"agenti che propongono, verificatore che certifica\".",
            prova: "Nagda, Raghavan e Thakurta 2025 (con AlphaEvolve).",
          },
          {
            titolo: "Il \"Modello di Ricerca Universale Parallela\" (MRUP)",
            stato: "morta", di: "noi",
            perche:
              "Come contributo nuovo è chiuso: ogni suo pezzo esiste già (CDCL, solver paralleli, prove verificabili). " +
              "I suoi due \"teoremi\" sono veri per definizione.",
            prova: "Analisi della conversazione iniziale.",
          },
          {
            titolo: "LLM che propone famiglie difficili, verificatore che le misura",
            stato: "fatto", di: "noi",
            perche:
              "8 famiglie proposte da un modello diverso: 2 certificate più difficili dei riferimenti (Tseitin di grado 4: 341.385 conflitti a 64 variabili; cassetti sparsi: 514.936 a 148), " +
              "5 previsioni sbagliate anche di quattro ordini di grandezza (Ramsey R(4,4) previsto \"durissimo\": 1.670 conflitti). Entrambe le vincitrici sono variazioni di famiglie note.",
            prova: "proposte5.py, verifica5.py, verifica5.csv, verifica5.png",
            figli: [
              {
                titolo: "Il proponente sa prevedere la difficoltà",
                stato: "morta", di: "noi",
                perche: "5 previsioni su 8 sbagliate. Il valore del meccanismo sta tutto nel verificatore.",
                prova: "verifica5.csv",
              },
            ],
          },
          {
            titolo: "LLM che propone regole a un solver, con verifica di ogni regola",
            stato: "percorribile", di: "noi",
            perche: "Progetto ingegneristico realistico, senza pretese su P vs NP. Non iniziato.",
          },
        ],
      },
      // ------------------------------------------------------------------
      {
        titolo: "H. Che forma dovrebbe avere un metodo di tipo nuovo",
        stato: "aperta", di: "altri",
        perche:
          "Nessuno sa descriverlo in positivo. I teoremi dicono cosa NON può essere, e questo disegna " +
          "in negativo il profilo. Ogni idea nuova deve passare da questi cinque controlli prima di ogni esperimento.",
        figli: [
          {
            titolo: "1. Deve guardare dentro il verificatore, non trattarlo come scatola nera",
            stato: "nota", di: "altri",
            perche: "Ogni argomento a scatola nera non può decidere P vs NP. Tutto il nostro lavoro finora (ricerca parallela, gara tra solver) è a scatola nera.",
            prova: "Baker, Gill e Solovay 1975.",
          },
          {
            titolo: "2. Deve dare spiegazioni brevi anche quando la soluzione non c'è",
            stato: "nota", di: "altri",
            perche: "Un metodo veloce che risponde \"no\" porta con sé un sistema di prova in cui ogni formula impossibile ha una dimostrazione corta. Nessun sistema noto ha questa proprietà dimostrata.",
            prova: "Cook e Reckhow 1979; limiti di Haken, Urquhart, Pudlák, Razborov.",
          },
          {
            titolo: "3. Deve trovare le spiegazioni brevi in fretta, non solo sapere che esistono",
            stato: "nota", di: "altri",
            perche: "Per le regole di tipo CDCL è dimostrato che trovare la prova corta è difficile anche quando c'è.",
            prova: "Atserias e Müller 2019.",
          },
          {
            titolo: "4. Deve essere un solo algoritmo con un limite dimostrato sul caso peggiore",
            stato: "nota", di: "altri",
            perche: "Non una famiglia di trucchi scelti a mano. Ogni riconoscitore in più nell'instradatore è un trucco in più, non un cambio di tipo.",
            prova: "Definizione di P.",
          },
          {
            titolo: "5. Deve reggere sulle formule casuali vicino alla soglia",
            stato: "nota", di: "altri",
            perche: "Lì non c'è struttura da riconoscere e tutti i metodi noti sono esponenziali. È il banco di prova obbligatorio.",
            prova: "Chvátal e Szemerédi 1988; nostro pannello A.",
          },
          {
            titolo: "Indizio dai successi passati: riformulazione algebrica o geometrica globale",
            stato: "aperta", di: "altri",
            perche: "Primalità, programmazione lineare e abbinamenti sono diventati polinomiali grazie a un invariante emerso da una riformulazione, non da una ricerca più furba.",
            prova: "AKS 2002; Khachiyan 1979; Edmonds 1965.",
          },
          {
            titolo: "Non è l'algoritmo che manca: è la dimostrazione che è veloce",
            stato: "nota", di: "altri",
            perche: "Se P = NP, l'algoritmo veloce per SAT lo conosciamo già (prova tutti i programmi in parallelo). Il \"metodo nuovo\" è un argomento matematico, non un programma da scrivere.",
            prova: "Ricerca universale di Levin, 1973.",
          },
        ],
      },
      // ------------------------------------------------------------------
      {
        titolo: "G. Che cosa produciamo noi",
        stato: "percorribile", di: "noi",
        perche: "Capire il problema con dati nostri e raccontarlo bene. Non una dimostrazione.",
        figli: [
          {
            titolo: "Esperimento a quattro pannelli",
            stato: "fatto", di: "noi",
            perche: "Mostra dove la conoscenza aiuta, dove non basta e che ogni conoscenza abbatte solo il suo muro.",
            prova: "esperimento_sat.py, risultati_sat.png",
          },
          {
            titolo: "Usare gli esperimenti come dimostrazione",
            stato: "morta", di: "noi",
            perche: "I casi sono infiniti: un esperimento mostra solo quelli provati.",
            prova: "Serve una garanzia sul caso peggiore, per ogni dimensione.",
          },
          {
            titolo: "Articolo divulgativo con codice e mappa",
            stato: "percorribile", di: "noi",
            perche:
              "Bozza completa e aggiornata al 28 dicembre 2026 (articolo.md, circa 2.850 parole): idea di partenza, quattro esperimenti, layer di riduzione, backdoor e treewidth, storia delle scoperte, definizioni nuove, simmetrie, esponente, conoscenza e meta-complessità, " +
              "libreria di normalizzatori e generatore di Gauss (39 formule su 39 certificate, con il limite: ogni codifica nuova batte di nuovo la libreria). Pubblicarlo è il modo per ottenere la validazione umana.",
            prova: "articolo.md; pubblicazione.md per dove e come pubblicarlo.",
            prossimo: "Rileggerlo, inserire il link al codice, scegliere dove pubblicarlo seguendo pubblicazione.md.",
          },
          {
            titolo: "Tre viste della ricerca: albero, colonne, flusso",
            stato: "fatto", di: "noi",
            perche:
              "mappa_ricerca.html: tutte le strade in dettaglio, ad albero. mappa_traguardi.html: per colonne, dalle nostre strade ai quattro traguardi. " +
              "mappa_flusso.html: la corsa verso i traguardi, con l'asse orizzontale che è il tempo logico. Si vede dove una strada nasce, quanto vive, in che fase muore e cosa genera. " +
              "Dieci strade aperte hanno una scheda del mistero: problema, stato, cosa è già fallito, cosa servirebbe, da dove partire.",
            prova: "mappa_flusso.html + flusso_dati.js; mappa_traguardi.html + traguardi_dati.js; mappa_ricerca.html + mappa_dati.js.",
          },
          {
            titolo: "Canale continuativo invece di una pubblicazione sola",
            stato: "percorribile", di: "noi",
            perche:
              "Un repository come centro, blog e LinkedIn come satelliti, tre livelli di pubblicazione (diario a ogni sessione, nota breve ogni 3-6 settimane, articolo 2-4 volte l'anno). " +
              "Quattro articoli già pronti nei documenti esistenti. Contributi chiesti in forma di sfide verificabili (rompi il layer, dimmi dove è già noto, aggiungi un normalizzatore).",
            prova: "piano_editoriale.md; pubblicazione.md per il primo passo.",
            prossimo: "Creare il repository, pubblicare il primo articolo, aprire il file delle sfide.",
          },
          {
            titolo: "Serve ad altro? Usi fuori da questa ricerca",
            stato: "fatto", di: "noi",
            perche:
              "Valutati sei pezzi. I due che valgono davvero fuori non sono tecnici: il metodo di lavoro (criterio di morte scritto prima, rosso contro blu, validazione umana) e la disciplina del verificatore indipendente quando si lavora con un'IA. " +
              "Il layer e le misure di difficoltà hanno valore tecnico ma poca novità; il verificatore è standard; le mappe sono facili da imitare e rare.",
            prova: "applicazioni.md.",
          },
          {
            titolo: "Metodo per uccidere in fretta le strade sbagliate",
            stato: "fatto", di: "noi",
            perche: "Sei controlli dal meno costoso al più costoso, criterio di morte scritto prima, validazione umana prima di dare credito.",
            prova: "piano_ricerca.md",
          },
          {
            titolo: "Studio mirato",
            stato: "percorribile", di: "noi",
            perche: "Basi, poi i due risultati che rispondono alle nostre ultime domande.",
            prossimo: "Sipser (capitolo 7), teorema di Schaefer, ricerca di Levin.",
          },
        ],
      },
    ],
  },
};
