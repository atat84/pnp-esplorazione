# Riassunto delle strade: dove siamo e che cosa conviene approfondire

Aggiornato il 28 dicembre 2026. Accompagna `mappa_traguardi.html` (il grafo
da sinistra a destra) e `mappa_ricerca.html` (tutte le 99 strade in
dettaglio). Qui c'è solo quello che serve per decidere dove spendere il
tempo.

## In una tabella

| Strada | Stato | Che cosa resta da fare | Costo | Vale la pena? |
|---|---|---|---|---|
| **Pubblicare e aprire il canale** | pronto, mai fatto | creare il repository, pubblicare, chiedere contributi mirati | basso | **sì, prima di tutto** |
| **Layer: normalizzatori e generatori** | 39 su 39 sulle riscritture note | spingerlo su tutto il catalogo, elencare le non risolte, capire cosa hanno in comune | medio | **sì, in corso** |
| **Pipeline propone/verifica** | funziona, due famiglie nascoste risolte | provarla su famiglie non da manuale, misurare quando smette | medio | sì, in coda |
| **Meta-complessità** | documentata, laboratorio avviato | studio, non esperimenti; eventualmente un secondo articolo | basso (tempo di lettura) | sì, lentamente |
| **Casuali insoddisfacibili** | tutte le trasformazioni standard morte | niente di nuovo da provare con i nostri mezzi | — | no |
| **Instradatore come strada verso P = NP** | chiusa (5 giri + 2 rossi) | niente | — | no |
| **Layer come dimostrazione** | chiusa (13 forme, due analisi) | niente | — | no |
| **Euristica imparata** | mai fatta | esito previsto dal teorema | medio | no, se non per curiosità |
| **Limiti inferiori sui circuiti** | provato in miniatura | serve matematica vera, non esperimenti | alto | no per noi |

## Le tre che consiglio, in ordine

### 1. Pubblicare e aprire il canale

È l'unica strada che sblocca qualcosa che non possiamo darci da soli: il
giudizio di chi ne sa di più. Nel nostro metodo è il controllo numero 5,
l'unico ancora a zero. Tutto il resto che facciamo senza quel controllo resta
autoreferenziale: siamo noi che valutiamo il nostro lavoro.

Il piano è in `piano_editoriale.md`. Il primo passo è di un pomeriggio.

### 2. Il layer spinto al limite, e soprattutto la lista delle non risolte

È in corso adesso: il layer gira su tutto il catalogo delle famiglie note
(cassetti in sei varianti, parità e Urquhart, scacchiera mutilata, ordinamento,
sassolini, conteggio modulo k, Ramsey, somma di sottoinsiemi,
fattorizzazione, casuali), ognuna in sei scritture diverse.

**La parte interessante non è quante ne risolve, è quali non risolve.** Per
ognuna misuriamo backdoor, treewidth, regolarità del grafo, larghezza delle
clausole imparate, resistenza al pre-processamento. Se le non risolte hanno
qualcosa in comune, quel qualcosa è una proprietà misurabile della
difficoltà, ed è il tipo di risultato che si può raccontare.

Previsione mia, scritta prima di vedere i numeri: le non risolte saranno le
casuali, le aritmetiche (somma di sottoinsiemi, fattorizzazione), Ramsey, e
le scritture che cambiano la rappresentazione invece di mascherarla. Il tratto
comune che mi aspetto è **l'assenza di un principio di conteggio o di
parità**: tutto quello che il layer risolve, lo risolve perché sotto c'è "più
piccioni che cassetti" oppure "la somma non torna".

Se la previsione è giusta, il risultato è: *il nostro layer copre esattamente
due principi, e tutte le famiglie note che non ricadono in quei due restano
fuori*. Se è sbagliata, c'è da capire perché, e sarebbe ancora più
interessante.

### 3. La meta-complessità, come studio

Non produce risultati nostri, ma è l'unico posto dove la tua intuizione di
partenza continua a vivere in forma matematica. Il materiale è pronto
(`metacomplessita.md`, `guida_studio.html`). Costa solo tempo di lettura, e
può diventare il quarto articolo della serie.

## Le strade che chiudo, e perché non ci torno

- **Migliorare l'instradatore per arrivare a P = NP**: chiusa tre volte, da tre
  direzioni diverse (Levin, il lemma sul riconoscimento, i backdoor).
- **Il layer come dimostrazione**: tredici formalizzazioni, due analisi
  indipendenti, stesso verdetto.
- **Le casuali insoddisfacibili**: ho provato tutte le trasformazioni standard
  che abbiamo. Per andare oltre servono i metodi spettrali, che funzionano
  solo con molte più clausole, e la teoria dice perché.
- **I limiti inferiori sui circuiti**: ci abbiamo provato in miniatura, su
  funzioni di quattro bit, e si è visto il muro. Il meglio pubblicato al mondo,
  per circuiti generali, è circa 3,1·n porte: non è una questione di strumenti,
  è una questione di matematica che non esiste ancora.

## Sulla positività, e sui "quarant'anni"

Hai ragione a non accettare "è aperto da quarant'anni" come argomento. Non è
un argomento, è un dato. E ci sono due cose vere che lo rendono meno
scoraggiante:

**Primo: gli strumenti sono cambiati davvero.** I risultati più forti di questo
campo sono recentissimi: la caratterizzazione delle funzioni a senso unico è
del 2020, i risultati sulla NP-difficoltà di versioni di MCSP sono del 2022 e
2023, il risultato su tempo e spazio che ha mosso confini fermi da
quarant'anni è del 2025. Non è un campo immobile: è un campo dove si muovono
i ponti teorici, non il problema centrale.

**Secondo: il problema centrale resiste proprio perché gli strumenti sono
cambiati.** Ogni volta che qualcuno ha trovato un metodo nuovo, si è scoperto
che quel metodo ha una barriera dimostrata davanti: relativizzazione (1975),
prove naturali (1994), algebrizzazione (2008). Non sono scuse: sono teoremi
che dicono *quali metodi non possono funzionare*. Un metodo nuovo deve
schivarli tutti e tre, e oggi se ne conosce uno solo che ci riesce (la via di
Williams).

Quindi: positivi sì, sui traguardi intermedi, che sono quattro nella mappa e
non due. Sapere in quale dei cinque mondi viviamo è un traguardo vero e più
vicino. Solver verificati più forti è un traguardo alla nostra portata, e in
piccolo ci siamo già arrivati.
