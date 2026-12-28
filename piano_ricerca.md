# Piano di ricerca: come decidere in fretta quali strade uccidere

Questo piano accompagna la mappa (`mappa_ricerca.html`). La mappa dice dove siamo; il piano dice come muoversi.

Una premessa onesta: il metodo serve a scartare prima le strade sbagliate e a non affezionarsi a quelle belle. Non aumenta la probabilità che una dimostrazione di P = NP esista o che la troviamo noi.

## Il ciclo

Ogni strada della mappa passa per gli stessi controlli, dal meno costoso al più costoso. Si ferma al primo che la uccide.

| # | Controllo | Chi lo fa | Costo | Cosa può uccidere |
|---|---|---|---|---|
| 0 | **Enunciato e criterio di morte.** L'ipotesi in una frase che si può smentire, e che cosa la smentirebbe, scritto *prima* di provare. | Noi | minuti | Le idee troppo vaghe per essere messe alla prova |
| 1 | **Letteratura.** È già nota? È già stata dimostrata impossibile? | LLM con ricerca web | minuti | Le riscoperte e le strade già chiuse da un teorema |
| 2 | **Barriere.** L'argomento tratta il problema come una scatola nera? Allora non può decidere P vs NP. | LLM, poi noi | minuti | Tutte le idee "generiche" su ricerca e parallelismo |
| 3 | **Avversario.** Un secondo modello, che non conosce le conclusioni del primo, cerca di demolire l'idea. | LLM diverso | minuti | Gli errori logici e l'entusiasmo dell'assistente compiacente |
| 4 | **Esperimento.** La prova più economica che può smentirla, sulle famiglie difficili: cassetti, parità, casuali, mascherate. | Codice | ore | Le idee che funzionano solo sugli esempi comodi |
| 5 | **Validazione umana.** Una persona competente la legge. | Persona esterna | giorni | Ciò che è sfuggito a tutti i controlli automatici |
| 6 | **Aggiornamento della mappa.** Nuovo stato, motivo, prossimo passo. | Noi | minuti | — |

Tre regole:

- **Un LLM può proporre "morta", mai "viva".** Una strada riceve credito solo dopo un esperimento riproducibile o una validazione umana. Gli LLM tendono ad assecondare: è così che è nato il MRUP.
- **Il criterio di morte si scrive prima.** Se lo si decide dopo aver visto i risultati, si finisce per salvare l'idea.
- **Un esperimento può uccidere, non può dimostrare.** Un controesempio basta per chiudere una strada; mille casi favorevoli non bastano per aprirla.

## Come distribuire lo sforzo

È la parte che somiglia all'apprendimento per rinforzo: ogni strada ha un credito, e lo sforzo va dove il credito è più alto rispetto al costo.

- **Credito** di una strada = quanto vale se sopravvive × quanto è probabile che sopravviva al prossimo controllo ÷ quanto costa quel controllo.
- **Ripartizione**: circa il 70% dello sforzo sulla strada con più credito, il 20% sulla seconda, il 10% su idee nuove. Senza quel 10% si smette di esplorare.
- **Dopo ogni controllo** il credito si aggiorna: sale se la strada sopravvive a un controllo che poteva ucciderla, va a zero se muore.
- **Si preferisce il controllo che uccide più in fretta**, non quello che ha più probabilità di dare ragione.

## Le strade, in ordine di priorità

### 1. Articolo divulgativo — subito

- **Che cos'è**: `articolo.md`, con grafici, codice e mappa.
- **Stato al 28 dicembre 2026**: bozza completa, circa 2.850 parole. Copre tutte le strade fino alla 20, compresi la libreria di normalizzatori e il generatore di Gauss (39 formule su 39 certificate). Manca solo il link al codice; dove e come pubblicare è in `pubblicazione.md`.
- **Dove porta**: è il controllo 5 applicato a tutto il lavoro fatto finora. Chi ne sa di più dirà cosa è sbagliato o già noto.
- **Criterio di morte**: nessuno. È un racconto onesto, non un'ipotesi.
- **Cosa dà credito al resto**: commenti di persone competenti che indicano un punto non banale.

### 2. Instradatore: campagna "rosso contro blu" — chiusa il 27 dicembre 2026

- **Ipotesi**: "esiste un insieme finito di riconoscitori che regge a ogni travestimento economico".
- **Esito: morta al giro 5**, come previsto dalla teoria. Registro completo in `campagna.md`.
- **Cosa ha prodotto**: un metodo unico che smonta tutte le maschere locali (E, XOR, O, implica, maggioranza, doppie); la misura del costo del riconoscimento (n·c^(k-1), già dominante a k = 3); la scoperta che un solver moderno (CP-SAT) contiene già il riconoscimento degli "al massimo uno".
- **Dove porta**: una sezione dell'articolo e, volendo, un secondo pezzo su "riconoscere la struttura è difficile", con dati.

### 3. Instradatore: utilità pratica — chiusa il 27 dicembre 2026

- **Ipotesi**: "su formule reali, non costruite da noi, l'instradatore batte il solver da solo".
- **Controllo**: istanze pubbliche SATLIB (`istanze_reali.py`): casuali 50 e 100 variabili, colorazione di grafi, parità, Dubois, Pret, circuiti (bf, ssa).
- **Criterio di morte**: nessun guadagno misurabile su almeno 100 istanze reali.
- **Esito**: su 153 istanze, meglio del solver su 22 (quasi tutte Dubois e Pret, parità travestite), peggio su 4, uguale su 127. L'ipotesi sopravvive solo su quella nicchia, che i solver con Gauss integrato coprono già. Riconoscimento fino a 13 milioni di passi per istanza. Dati in `istanze_reali.csv`.

### 4. Studio di Schaefer e Levin — in parallelo, a basso costo

- **Dove porta**: chiude con un teorema la domanda "basta un numero finito di conoscenze?" per i problemi a vincoli vero/falso, e mostra la forma estrema dell'idea "provo tutti i metodi".
- **Esito atteso**: due nodi della mappa passano da "da studiare" a "capito", e forniscono materiale per l'articolo.

### 5. LLM che propone, verificatore che certifica — fatto il 27 dicembre 2026

- **Che cos'è**: la versione in piccolo di ciò che ha fatto AlphaEvolve nel 2025: un LLM genera costruzioni, un programma le verifica in modo esatto.
- **Esito**: 8 famiglie proposte da un modello diverso, 2 certificate più difficili dei riferimenti (Tseitin grado 4, cassetti sparsi), 5 previsioni sbagliate anche di quattro ordini di grandezza. Entrambe le vincitrici sono variazioni di famiglie note. Dettagli in `campagna.md`, dati in `verifica5.csv`.
- **Lezione**: il meccanismo funziona; il valore sta nel verificatore, non nel proponente.

### 6. Secondo rosso — fatto il 27 dicembre 2026

- Un modello diverso ha inventato 6 travestimenti: 3 battevano solo l'assenza di pre-processamento (ora aggiunto), 2 sono cambi di rappresentazione veri che vincono ancora (XOR sovrapposto, codifica binaria). Dettagli in `campagna.md`, dati in `campagna_rosso2.csv`.

### 7. Il layer di riduzione — analizzato il 27 dicembre 2026

- Tredici forme, due analisi indipendenti (`layer_riduzione.md`, `layer_teoria.md`), stessi verdetti. Misura diretta dei backdoor (`backdoor.py`): frazione costante o crescente delle variabili su tutte le nostre famiglie.

### Il layer di riduzione a "problemi primi": ipotesi e loro stato

Scritto con precisione, il layer implica P = NP in una riga. Le sue sotto-ipotesi:

| Ipotesi | Come si uccide | Stato |
|---|---|---|
| H-L1: le riduzioni necessarie sono locali (sostituzioni di variabili) | un cambio di rappresentazione non smontabile | morta (giro 5) |
| H-L2: il costo del layer resta polinomiale di grado basso | misurare la crescita con la taglia dei gruppi | morta (n·c^(k-1)) |
| H-L3: bastano k primi fissati | Ladner: se P ≠ NP sono infiniti, se P = NP è uno | morta (teorema) |
| H-L4: il layer riconosce i primi nelle formule reali | istanze SATLIB | viva solo su una nicchia (parità travestite), morta altrove |
| H-L5: il layer sa dire "non riconducibile" in fretta e con certezza | equivale a NP = coNP | non testabile: è il problema aperto |

### 8. Misure di struttura: compressione e treewidth — fatto il 27 dicembre 2026
- `struttura.py`: compressione del pre-processamento 1,00 sulle famiglie dure (grande solo dove la formula era già facile); treewidth pari a due terzi delle variabili su cassetti, regine e casuali, 1 solo pezzo indipendente su 55 istanze su 56; la treewidth non predice i conflitti del solver tra famiglie.
- Chiude le forme "spezzare in pezzi con vincoli" e "ricordare i pezzi già visti" del layer. Lista completa delle porte chiuse e delle condizioni per un'idea nuova in `esclusioni.md`.
- Unico spiraglio: una misura calcolabile in fretta che predica la fatica del solver meglio di backdoor, treewidth e taglia della prova (pannello C di `struttura.png` è il banco di confronto).

### 9. Confronto storico — fatto il 27 dicembre 2026
- `storia_scoperte.md`: 24 casi in cui un problema è passato da difficile a polinomiale. Nessuno era NP-completo su tutte le istanze. Tratti comuni: teorema sull'insieme delle soluzioni, certificato per il NO già noto, classe definita prima e non riconosciuta dall'istanza, cambio di oggetto.
- Porte 2 e 4 di `esclusioni.md` riscritte (definizioni nuove non escluse; memorie a chiave astratta escluse per i teoremi di compilazione). Ostruzioni finite morte (Papadimitriou–Wolfe).
- Prossima strada percorribile, se si vuole continuare a sperimentare: ipotesi 1 (definizioni nuove proposte da un LLM, misurate sui cassetti e sui cassetti mascherati). Non può dare P = NP; può dare un risultato pratico.

### 10. Ipotesi 1, definizioni nuove — fatto il 27 dicembre 2026
- `definizioni.py`, `ipotesi1.md`: la prova estesa di Cook sui cassetti è polinomiale e verificata riga per riga (certificato per il NO). Le definizioni da sole non cambiano la crescita dei conflitti del CDCL. Un LLM riconosce i cassetti mascherati e propone le definizioni; il guadagno misurato (da >3 milioni a 106 mila conflitti su maschera XOR) viene dallo smascheramento, non dalla prova.
- Chiusa come strada verso P = NP (barriera Krajíček–Pudlák confermata dai numeri).
- Seguito fatto lo stesso giorno sulle parità di Tseitin (`catena_parita.py`): catena di riferimento (Gauss in clausole) verificata fino a 120 variabili, polinomiale; due modelli hanno scritto catene complete e corrette al primo tentativo su 16 nodi, con metodo esponenziale nella larghezza di taglio (fermo a 40 nodi). Pipeline "modello propone, controllore certifica" utilizzabile su famiglie strutturate.
- Correzione implementata da Opus su richiesta: albero binario bilanciato al posto della catena, Θ(n log n) e indipendente dalla larghezza del taglio, verificata fino a 120 nodi (37.886 lemmi). Nel farlo ha isolato un difetto nel nostro verificatore RUP (non propagava dalle unitarie preesistenti), corretto, con tutte le verifiche rifatte.

### 11. Ipotesi 2, simmetria — fatto il 27 dicembre 2026
- `simmetria.py`, `ipotesi2.md`: con il rilevatore automatico di CP-SAT i cassetti crollano da oltre il limite a zero conflitti (n=12, 0,04 s). Rinominando e negando metà delle variabili il guadagno sparisce del tutto (conflitti identici ai tre livelli). Su parità, casuali e regine non cambia niente.
- Verdetto: unica categoria storica che produce un crollo verticale sui nostri muri, annullata da un mascheramento banale. Porta 1 confermata su uno strumento industriale maturo.

### 12. L'ultimo punto aperto: una misura veloce che prevede la difficoltà — fatto il 27 dicembre 2026
- `predittore.py`, `predittore.md`: 94 istanze, 15 famiglie, 14 candidati, con controllo lascia-fuori-una-famiglia. Larghezza delle clausole imparate +0,76 (3 ms), disomogeneità del grado -0,56 (gratis), backdoor +0,35, treewidth -0,03.
- Risultato onesto: la misura migliore senza solver è già una caratteristica di SATzilla dal 2008, quindi non è una scoperta. Quello che resta è il verdetto negativo su backdoor e treewidth come predittori: buoni limiti superiori al costo di un metodo, cattive previsioni della fatica reale.
- `esclusioni.md` non ha più punti aperti.

### 13. Ipotesi 6, l'esponente — fatto il 27 dicembre 2026
- `esponente.py`, `ipotesi6.md`: sul caso tipico (3-SAT casuale soddisfacibile, 20-90 variabili) la base misurata è 1,113 per Schöning (sottostimata per censura) e 1,032 per il CDCL, contro garanzie del caso peggiore di 1,334 e 1,307. Il CDCL, che nel caso peggiore non ha garanzie, nel caso tipico stravince su Schöning.
- Resta esponenziale e vale solo sulle soddisfacibili. Unica categoria dove un contributo da non specialista è possibile: misurare bene, non dimostrare.

### 14. Conoscenza e dominio (idea dell'utente) — analizzata il 27 dicembre 2026
- `conoscenza.md`, `conoscenza.py`: vera nella forma di Shannon (calo esponenziale, non inverso); morta come percentuale (serve tutto tranne log n bit; backdoor 16-83%); memoria, esperienza e consiglio corrispondono a tabella esponenziale, porte 1 e 7, problema aperto di Karp-Lipton. Comprimibilità dell'istanza scorrelata dalla fatica (+0,02).
- Strada viva collegata: meta-complessità (Liu-Pass 2020, Hirahara 2022-2024). Solo studio.

### 15. Generalizzazione della pipeline modello + controllore — fatto il 27 dicembre 2026
- Due famiglie nascoste (Tseitin 4-regolare, cassetti sparsi): riconosciute, generatori di prove corretti; funzionano su istanze mai viste con parametri diversi (gradi 3-5, cariche multiple, piccioni in più, versione densa); rifiutano le istanze con variabili negate o mascherate. Dettagli in `ipotesi1.md`.

### 16. Meta-complessità — documento e laboratorio, 27 dicembre 2026
- `metacomplessita.md`: spiegazione semplice, stato dell'arte (Kabanets-Cai 2000, Hirahara 2018-2024, Liu-Pass 2020, amplificazione, Chen-Hirahara-Ren e Li 2024), cosa manca, cosa possiamo fare noi.
- `mcsp.py`: il circuito minimo come formula SAT su 90 funzioni; dimostrare il limite inferiore costa 7 volte più che trovare il circuito a 6 porte, impossibile a 7.
- Prossimi passi possibili: secondo articolo divulgativo; far scrivere a un modello la prova di un limite inferiore su circuiti piccoli; studio guidato.

### 17. Normalizzazione contro il cambio di scrittura — fatto il 27 dicembre 2026
- `codice/normalizza.py`: smascheramento + riorientamento dei segni davanti al generatore dei cassetti, con prova tradotta sulla formula originale. 4 riscritture su 7 superate; resistono le 3 che sostituiscono le variabili invece di nasconderle.
- Domande e risposte del giorno (scrittura e principio, letteratura, apprendimento, LLM, regole di dominio, formula della conoscenza, compressione, crittografia) in `05_conoscenza_e_metacomplessita/approfondimenti.md`; guida di studio in `guida_studio.html`.
- Possibile seguito, dopo la pubblicazione: euristica di scelta imparata, con criterio di morte sulle casuali insoddisfacibili.

### 18. Limite inferiore sui circuiti scritto da un modello — fatto il 28 dicembre 2026
- Opus prova che "tutti uguali" (4 ingressi) non ha circuiti da 4 porte e che una funzione casuale non ne ha da 5; prove verificate da noi. Argomento del collo di bottiglia (principio dei cassetti sui fili). Prove solo 2-3 volte più corte dei conflitti del solver: spiegabili, non brevi.

### 19. Libreria di normalizzatori — fatto il 28 dicembre 2026
- `codice/normalizzatori.py`, `04_storia_e_ipotesi/normalizzatori.md`: otto normalizzatori certificati e un regista che verifica anche la prova del generatore. 39 istanze (3 famiglie per tutte le riscritture note): il generatore da solo 6, con la libreria 38, con il generatore di Gauss (`codice/gauss_gen.py`, equazioni riconosciute dalla semantica, qualunque base) 39 su 39. Prove di Gauss circa quadratiche, solver esponenziale.

### 20. Le casuali insoddisfacibili contro tutte le trasformazioni standard — fatto il 28 dicembre 2026
- `codice/casuali.py`, `04_storia_e_ipotesi/casuali.md`: pre-processamento, Gauss, rilassamento lineare, gradiente tutti morti per il loro criterio. La densità (più vincoli) abbassa la base del CDCL da 1,043 a 1,007 ma non a 1; polinomiale solo con circa n^1,5 vincoli.
- Euristica imparata: lasciata in coda, esito previsto dal teorema di Chvátal-Szemerédi.

### 21. Piano editoriale e applicazioni — fatto il 28 dicembre 2026
- `piano_editoriale.md`: canale continuativo con repository al centro, tre livelli di pubblicazione, quattro articoli già pronti, sfide verificabili al posto del generico "contributi benvenuti".
- `applicazioni.md`: valutazione onesta di che cosa serve fuori da qui. I due pezzi con valore reale sono il metodo di lavoro e la disciplina del verificatore indipendente.
- `strade_in_corso.md`: riassunto delle strade e priorità.
- Tre viste: `mappa_ricerca.html` (albero, tutte le strade), `mappa_traguardi.html` (colonne, dai nostri lavori ai traguardi), `mappa_flusso.html` (la corsa: tempo logico, nascita e morte delle strade, schede dei misteri da risolvere su dieci strade aperte).

### Da non percorrere

- **Tentare direttamente una dimostrazione di P = NP o di P ≠ NP.** Controlli 1 e 2 già falliti per ogni variante provata; nessun controllo economico disponibile per le varianti rimaste aperte.
- **Riformulare il problema con nuovi nomi.** È quello che ha fatto il MRUP: dà l'impressione di avanzare senza spostare nulla.

## Che cosa farebbe cambiare idea

Il piano va rivisto se succede una di queste cose:

- una persona competente indica nel nostro lavoro un risultato che non conosce;
- ~~l'instradatore regge a cinque giri di travestimenti senza nuovi riconoscitori~~ (verificato: non regge);
- un controllo 1 fatto bene non trova traccia in letteratura di qualcosa che abbiamo misurato.

Nessuna delle tre è probabile. Tutte e tre si possono controllare.
