# Diario

Una riga per sessione di lavoro, dalla più recente. Comprese le cose che non
hanno funzionato: sono la parte più utile.

## 30 dicembre 2026
- Banco del catalogo completo: 156 prove su 26 famiglie, 68 certificate.
  Le non risolte sono di tre tipi: facili ma senza un generatore che le
  riconosca, conteggi in un modulo diverso da 2, davvero difficili (Ramsey,
  casuali grandi).
- Layer a tre livelli: (1) cercatore automatico di invarianti lineari modulo
  2, 3, 5, 7 con verificatore indipendente; (2) normalizzatori e generatori
  strutturati, piu' il nuovo Gauss modulo q; (3) rete di sicurezza con la
  prova del risolutore. Il cercatore ritrova da solo parita', conteggi modulo
  3 e 4 e la scacchiera mutilata (modulo 3); il conteggio modulo 4 passa da
  66.945 lemmi a 9 equazioni. La rete certifica le otto famiglie facili.
- Pipeline per la struttura nascosta: trasformazioni, rilevatori,
  valutazione, iterazione. Ritrova 9 strutture offuscate su 9 (anche sotto le
  catene di Tseitin), nessun falso allarme sulle casuali. Mappe vincoli x
  interruttori prima e dopo il riordino.
- Filone 2, limiti inferiori: laboratori H2 (limiti combinati), livello 1 di
  Sherali e Adams, struttura contro casualita', percettrone binario, Fourier,
  SVD, celle geometriche, k-means, statistica sufficiente, compressed sensing,
  sistema dinamico, apprendimento, pipeline di appiattimento sui circuiti.
  Tutti si fermano allo stesso muro: soglie dense, nessuna struttura, margine
  negativo, zona critica. Il percettrone binario da' il motivo comune: con
  margine <= 0 il punto "tutti a meta'" soddisfa tutte le soglie e ogni metodo
  convesso e' cieco.
- Motore veloce (HiGHS con ripartenza dal padre, stimatore di Knuth, conto
  pessimista e realistico): in corsa, ripartibile. A n = 24 i limiti lineari
  risparmiano 3-5,5 interruttori col costo realistico; il livello 1 resta
  intorno a zero.
- Errori e correzioni: un nuovo laboratorio aveva sovrascritto
  `codice/struttura.py`, il modulo delle misure di struttura: ripristinato
  identico e laboratorio spostato in `dicotomia.py`. Nel motore veloce la
  funzione che esplora l'albero intero lasciava bloccata una variabile: le
  misure lunghe (con le discese di Knuth) non erano toccate. La prima versione
  del sistema dinamico restava ferma in "tutti a meta'". La prima versione
  della cascata usava una forza bruta troppo debole come riferimento e
  sovrastimava il risparmio.

## 29 dicembre 2026, sera
- Laboratori sugli algoritmi che danno limiti inferiori: il trucco di ACC
  rifatto in piccolo (17 s contro 0,003 s), perche' le soglie lo rompono,
  quattro motori alternativi, polinomi approssimati (fisso: grado circa k/4;
  a sorte: verso la radice di k), tanti orologi piccoli (dimostrato: con
  formule simmetriche serve grado almeno t), il caso con una legge (le
  progressioni sostituiscono la sorte quasi gratis), la cascata (vince solo
  con pochi fili).
- Pagine nuove: `scenario_soglie.html` (contare modulo soglia, passo passo)
  e `circuito_esempio.html` (circuito interattivo con 4 soglie).
- Corretto un mio errore: avevo detto che per approssimare una maggioranza
  bastasse grado radice di k; vale solo per i polinomi a sorte.

## 29 dicembre 2026
- Sito navigabile: `indice.html` come porta d'ingresso, e una scheda per
  ognuno dei dieci problemi aperti, con la sua corsa dedicata. Le schede
  dicono che cosa e' gia' fallito e da dove partire.
- Repository ripulito: gli appunti di strategia non sono materiale di
  ricerca e sono usciti dalla parte pubblica. Inserito nell'articolo
  l'indirizzo vero del repository, che era rimasto un segnaposto.
- Immagini dell'articolo rotte dalla riorganizzazione delle cartelle:
  corrette, e aggiunto `codice/collegamenti.py` che controlla tutti i rimandi
  nei documenti. Aggiunti tre grafici all'articolo dove il testo li richiama.
- Primo repository pubblico: https://github.com/atat84/pnp-esplorazione
- Repository preparato per la pubblicazione: README, sfide, diario, elenco
  delle dipendenze. Escluse le prove generate (decine di megabyte, si rifanno
  con gli script) e il materiale privato.
- Mappa a flusso: frecce ridisegnate a gomito, con partenza nel punto giusto
  della barra madre e percorso nei corridoi tra le colonne. Prima sbordavano
  oltre la colonna dei traguardi.

## 28 dicembre 2026
- **Un principio che mancava.** Il layer girava su tutto il catalogo delle
  famiglie note e la scacchiera mutilata non passava. Motivo: è un conteggio,
  ma ogni tessera tocca due vincoli invece di uno. Scritto il normalizzatore
  che la vede come grafo bipartito: da 0 a 10 casi su 12.
- Generatore di eliminazione di Gauss per sistemi lineari in qualunque base:
  chiude l'ultimo caso scoperto il giorno prima. 39 riscritture su 39.
- Tre viste della ricerca: ad albero, per colonne, a flusso. Dieci strade
  aperte hanno una scheda con cosa è già fallito e da dove partire.
- Risposte scritte su: scrittura contro principio, limiti dell'apprendimento,
  canali laterali, numeri casuali, compressione, modellare il generatore.

## 27 dicembre 2026
- Libreria di normalizzatori: da 6 a 38 formule certificate su 39.
- Due agenti ricevono famiglie di formule senza sapere quali sono: le
  riconoscono e scrivono generatori di dimostrazioni che funzionano anche su
  istanze mai viste. Si fermano sui cambi di scrittura.
- Simmetrie: sui piccioni crollo verticale a zero passi di ricerca, annullato
  da una semplice rinomina delle variabili.
- Esponente misurato sul caso tipico: 1,03 contro l'1,31 garantito nel caso
  peggiore.
- Cercata una misura veloce che preveda la difficoltà. Trovata, poi scoperto
  che è già una caratteristica nota dal 2008. Scritto nel documento.
- 24 casi storici in cui un problema difficile è diventato facile: nessuno
  era NP-completo.

## 26 dicembre 2026
- Il "layer di riduzione" a problemi primi: tredici formalizzazioni, due
  analisi indipendenti, stesso verdetto.
- Backdoor misurati in modo esatto: frazione costante delle variabili ovunque.
- Compressione e larghezza di albero misurate: il metodo "spezzo in pezzi" ha
  un costo esponenziale sulle famiglie dure.

## 24-25 dicembre 2026
- Instradatore e campagna "rosso contro blu", cinque giri più un secondo
  rosso indipendente. Ogni volta un cambio di scrittura lo batte.
- Primo esperimento a quattro pannelli: ogni tipo di conoscenza batte solo il
  suo muro.
