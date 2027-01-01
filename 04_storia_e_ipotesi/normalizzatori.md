# La libreria di normalizzatori

Aggiornato il 28 dicembre 2026. Codice in `codice/normalizzatori.py`, banco di
prova in `codice/banco_normalizzatori.py`, istanze e certificati in
`normalizzazione/banco/`, risultati in `normalizzazione/banco_normalizzatori.csv`.

## Che cosa fa

I generatori di prove scritti dai modelli riconoscono una famiglia solo nella
sua scrittura naturale. La libreria riporta una formula riscritta alla forma
naturale e poi traduce la prova all'indietro, così che il **certificato finale
valga sulla formula originale**, quella riscritta.

**La regola che rende sicura ogni combinazione.** Un normalizzatore può fare
solo tre cose:
- introdurre definizioni nuove (q := funzione di variabili esistenti), che non
  cambiano la risposta;
- aggiungere clausole che seguono da quelle presenti, ognuna verificata subito
  dal controllore, al più con una piccola divisione in casi;
- togliere clausole, che è sempre lecito quando si dimostra che non c'è
  soluzione.

Il regista prova le combinazioni dalla più leggera alla più aggressiva e,
prima di accettare, **verifica anche la prova del generatore**. Questo controllo
è servito davvero: nella prima versione il generatore dei cassetti aveva
accettato una formula a comandanti leggendola male, e la sua prova è stata
respinta.

## I normalizzatori

| Normalizzatore | Riscritture che annulla | Come |
|---|---|---|
| Polarità | variabili negate | rinomina x ↔ non x, la prova si traduce cambiando segno |
| Passaggio (e versione prudente) | catene di Tseitin, indebolimento, interruttore | elimina per risoluzione le variabili che compaiono al più due volte per segno; i risolventi seguono per propagazione. La versione prudente non elimina se creerebbe segni misti da parti coerenti, per non cancellare le variabili vere |
| Fusione (a coppie, o con terne) | maschere di variabili con XOR, E, maggioranza | fonde i gruppi usati come una variabile sola |
| Fusione E | maschera E, quando lo smascheratore generale resta ambiguo | riconosce la firma esatta: ogni clausola con a ha una gemella con b, e dove sono negate compaiono insieme |
| Lineare | XOR sovrapposto (cambio di base su catene), maschera XOR | ritrova le coppie y_a XOR y_b dalla firma "invertire entrambi i segni dà un'altra clausola"; traduce ogni clausola dall'assegnamento che la rende falsa; chiude per risoluzione |
| Logaritmica | codifica binaria dei valori | riconosce i blocchi di bit dalla stessa incidenza nelle clausole e definisce "il blocco vale c" |
| Al massimo uno | codifiche sequenziale, binaria, a comandanti, prodotto, a scala | sceglie le clausole "almeno uno" (le più lunghe, disgiunte, con segni uguali) e ricava per propagazione tutte le coppie che non possono essere vere insieme; toglie le ausiliarie |
| Accoppiamento | coperture dove ogni variabile tocca due vincoli (scacchiera mutilata) | vede le caselle come nodi e le tessere come archi, controlla che il grafo sia bipartito, e se un lato ha più nodi dell'altro tiene solo le clausole che formano il cassetto su grafo. Non servono lemmi: buttare clausole è sempre lecito quando si dimostra che non c'è soluzione |

L'ultimo normalizzatore copre cinque codifiche diverse con un'idea sola: in
tutte, se una variabile è vera, la propagazione rende false le altre del
gruppo. Le codifiche cambiano la scrittura, ma non questa proprietà, perché è
quella che le rende utili ai solver.

## Il banco di prova

Tre famiglie (cassetti densi, cassetti su grafo sparso, parità di Tseitin su
grafo con 4 archi per nodo) per tutte le riscritture note del progetto e le
codifiche standard della letteratura: 39 istanze.

| | Istanze coperte con certificato |
|---|---|
| Generatore da solo | 6 su 39 |
| Libreria di normalizzatori + generatori (Opus + Gauss) | **39 su 39** |

Riepilogo per riscrittura (✓ = certificato corretto sulla formula originale):

| Riscrittura | Cassetti densi | Cassetti sparsi | Parità |
|---|---|---|---|
| nessuna | ✓ | ✓ | ✓ |
| variabili negate | ✓ | ✓ | ✓ |
| maschera XOR | ✓ | ✓ | ✓ |
| maschera E | ✓ | ✓ | ✓ |
| negate + XOR | ✓ | ✓ | ✓ |
| catena di Tseitin | ✓ | ✓ | ✓ |
| indebolimento | ✓ | ✓ | ✓ |
| interruttore | ✓ | ✓ | ✓ |
| XOR sovrapposto | ✓ | ✓ | ✓ (con Gauss) |
| al massimo uno sequenziale | ✓ | ✓ | (non si applica) |
| al massimo uno binario | ✓ | ✓ | (non si applica) |
| al massimo uno a comandanti | ✓ | ✓ | (non si applica) |
| al massimo uno prodotto | ✓ | ✓ | (non si applica) |
| al massimo uno a scala | ✓ | ✓ | (non si applica) |
| maschera maggioranza (cassetti, n=5) | ✓ | | |
| codifica binaria dei valori (8 cassetti) | ✓ | | |

## L'ultimo caso: il generatore di Gauss (28 dicembre 2026)

**Perché serviva.** Le parità sono già un sistema lineare. Un cambio di base
lineare (XOR sovrapposto) le trasforma in un altro sistema lineare, in cui ogni
variabile compare in molte equazioni invece che in due. Il generatore di Opus,
scritto per grafi, non lo riconosce, e il normalizzatore lineare non può
ritrovare la base originale: dentro un'equazione XOR invertire due segni
qualsiasi dà sempre un'altra clausola della stessa equazione, quindi la sua
firma scatta su tutte le coppie.

**La soluzione: un generatore, non un normalizzatore.** Gauss non dipende dalla
base. `codice/gauss_gen.py` funziona su qualunque sistema di equazioni XOR:
1. riconosce le equazioni dalla **semantica**: raggruppa le clausole per
   insieme di variabili, enumera gli assegnamenti del gruppo e controlla che
   le soluzioni siano esattamente quelle di un'equazione XOR. Le variabili che
   si cancellano nel cambio di base risultano libere e vengono scartate da sole;
2. Gauss trova quali equazioni, sommate, danno 0 = 1;
3. scrive la prova estesa: una catena di XOR per ogni equazione, con il suo
   valore derivato, e poi la fusione delle catene una alla volta, con
   l'invariante "nuova ⊕ vecchia ⊕ equazione = 0" che avanza di una variabile
   per passo (lo schema di fusione ordinata di Opus).

Il regista della libreria ora prova più generatori per ogni combinazione:
quello di Opus per primo, Gauss se il primo rifiuta.

**Crescita, su parità riscritte con lo XOR sovrapposto:**

| Nodi | Variabili | Conflitti del solver | Lemmi della prova di Gauss | Verifica |
|---|---|---|---|---|
| 20 | 61 | 10.224 | 6.105 | corretta |
| 40 | 121 | 3.551.301 | 17.077 | corretta |
| 60 | 181 | oltre il limite di 2 milioni | 37.637 | corretta |
| 80 | 241 | oltre il limite | 62.593 | corretta |

La prova cresce circa come il quadrato della taglia; il solver in modo
esponenziale. Istanze e prove in `normalizzazione/gauss/`.

## Un principio che mancava: l'accoppiamento (28 dicembre 2026)

Facendo girare il layer su tutto il catalogo delle famiglie note è saltata
fuori la prima che non copriva: la **scacchiera mutilata**. Si toglie da una
scacchiera due angoli dello stesso colore e si chiede di coprirla con tessere
da due caselle. È impossibile, e il motivo è di nuovo un conteggio: ogni
tessera copre una casella chiara e una scura, ma le scure sono due in più.

Il generatore dei cassetti non la riconosceva per una ragione precisa: nei
cassetti ogni variabile sta in **una** clausola di copertura (un piccione in
un cassetto), qui ogni tessera sta in **due** (copre due caselle). La forma è
diversa, il principio è lo stesso.

Il normalizzatore nuovo vede la formula come un grafo: le caselle sono nodi,
le tessere archi. Se il grafo è bipartito e un lato ha più nodi dell'altro, è
un cassetto su grafo. Tiene le clausole che servono e butta le altre, cosa
sempre lecita quando si dimostra che non c'è soluzione.

| Istanza | Prima | Dopo |
|---|---|---|
| Scacchiera 6×6, in chiaro | non risolta | certificato, 237 lemmi |
| Scacchiera 8×8, in chiaro | non risolta | certificato, 1.064 lemmi (32 caselle contro 30) |
| Le stesse, con variabili negate, maschera XOR, catena di Tseitin, codifica binaria | non risolte | certificate, 8 casi su 8 |
| Le stesse con XOR sovrapposto | non risolte | ancora non risolte |

Da 0 a 10 su 12. È il primo caso in cui il catalogo ci ha fatto scoprire un
principio che mancava, e aggiungerlo è costato un pomeriggio.

## Tre livelli e un cercatore di invarianti (30 dicembre 2026)

Il layer ora prova, nell'ordine:

1. **Il cercatore di invarianti lineari** ([codice/invarianti.py](../codice/invarianti.py)). Cerca da solo equazioni nascoste nella formula: dai gruppi "esattamente uno" (x1 + ... + xk = 1) e dai gruppi piccoli di clausole (tutte le equazioni lineari modulo p che valgono sulle loro soluzioni). Poi cerca, con l'eliminazione di Gauss modulo 2, 3, 5 e 7, una combinazione che dia "0 = numero diverso da 0". Il certificato (equazioni, clausole di provenienza, moltiplicatori) viene ricontrollato da zero da un verificatore indipendente.
2. **I normalizzatori con i generatori strutturati** (Gauss modulo 2, [Gauss modulo q](../codice/gauss_mod_gen.py), cassetti, accoppiamento), con prove a lemmi verificate passo per passo.
3. **La rete di sicurezza** ([codice/rete_sicurezza.py](../codice/rete_sicurezza.py)): la dimostrazione del risolutore Glucose, usata solo se tutto il resto fallisce.

Sul catalogo il cercatore trova da solo, senza sapere che famiglia ha davanti:

| famiglia | invariante | equazioni nel certificato |
|---|---|---:|
| Scacchiera mutilata 6 e 8 | modulo 3 (bianche meno nere = ±2) | 34 e 62 |
| Conteggio modulo 3 | modulo 3 | 7 |
| Conteggio modulo 4 | modulo 2 (9 oggetti, 4·blocchi = 9) | 9 |
| Parità su grafo, Urquhart | modulo 2 | da 16 a 25 |

Per il conteggio modulo 4 il generatore Gauss modulo q produceva 66.945 lemmi e 10 minuti di verifica: il cercatore lo chiude con 9 equazioni in 3 secondi. Per i cassetti non trova niente, come deve essere: richiedono invarianti di grado alto (teorema noto), e lì restano il generatore strutturato (560 lemmi) e la rete.

La rete di sicurezza certifica le otto famiglie facili senza struttura (sassolini, ordinamento, fattorizzazione, somma di sottoinsiemi, XOR + 3-SAT, cassetti funzionali, le due casuali) con prove da 27 a 5.435 lemmi.

## Certificati di Farkas su cricche (1 gennaio 2027)

Secondo cercatore algebrico del livello 1 ([codice/farkas_cricche.py](../codice/farkas_cricche.py)), accanto agli invarianti modulo p. Dalle clausole si leggono vincoli lineari: "almeno uno" (clausola positiva) e "al massimo uno" (cricca di variabili a due a due in conflitto). Se il rilassamento lineare non ha soluzione, il lemma di Farkas dà moltiplicatori che sommati producono "0 ≥ c > 0". Il certificato si ricontrolla con frazioni esatte. Per i cassetti: n + 1 ≤ n.

| famiglia | prima | con Farkas |
|---|---:|---:|
| Cassetti densi 7 | 672 lemmi | 112 termini |
| Cassetti funzionali 7 | 5.435 lemmi (rete di sicurezza) | 112 termini |
| Cassetti su grafo grado 5 | 1.780 lemmi | 164 termini |
| Scacchiera mutilata 8 | 216 termini (invariante modulo 3) | 216 termini |

Farkas chiude i conteggi "uno a uno", gli invarianti i conteggi modulo p. Sulle casuali e su Ramsey nessuno dei due trova niente, come deve essere. L'idea è nata leggendo perché lo scopritore si fermava sui cassetti; messa tra i semi, lo scopritore l'ha adottata da solo alla prima generazione.

## Caso A dell'auto-scienziato: generatori strutturati per sassolini e ordinamento (1 gennaio 2027)

[codice/strutturati_gen.py](../codice/strutturati_gen.py). **Sassolini**: induzione dal basso, 7 lemmi per nodo interno. **Ordinamento**: variabili nuove "i è minimale tra i primi k" e induzione su k, circa n³ lemmi.

| famiglia | strutturato | rete di sicurezza |
|---|---:|---:|
| Ordinamento 9 | 581 | 1.422 |
| Ordinamento 12 | 1.314 | 28.614 |
| Sassolini 7 | 150 | 127 |
| Sassolini 14 | 640 | 813 |

Per XOR + 3-SAT, somma di sottoinsiemi e fattorizzazione non si conosce una struttura che dia certificati corti (il loro nucleo è proprio un problema NP-difficile senza scorciatoie note): resta la rete di sicurezza, ed è una scelta, non una dimenticanza.

## Che cosa dimostra e che cosa no

- **Dimostra** che la parte "scrittura" del problema si affronta bene con una
  libreria di trasformazioni note e certificate più due generatori: da 6 a 39
  istanze su 39.
- **Non dimostra** che si possa coprire ogni scrittura. Ogni normalizzatore
  annulla una famiglia di riscritture; le riscritture possibili sono infinite,
  e riconoscere "questa formula equivale a una forma semplice" è difficile
  quanto il problema stesso (porta 1). Il prossimo rosso, scrivendo una
  codifica nuova, batterebbe di nuovo la libreria, finché qualcuno non
  aggiunge il normalizzatore corrispondente.
- È esattamente quello che fanno, in grande, i solver industriali: il loro
  pre-processamento è una libreria di trasformazioni note che cresce ogni anno.
  La nostra ha in più il certificato su ogni passo.
