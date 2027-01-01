# Riassunto delle strade: dove siamo e che cosa conviene approfondire

Aggiornato il 30 dicembre 2026. Accompagna `mappa_traguardi.html` (il grafo
da sinistra a destra) e `mappa_ricerca.html` (tutte le 99 strade in
dettaglio). Qui c'è solo quello che serve per decidere dove spendere il
tempo.

## In una tabella

| Strada | Stato | Che cosa resta da fare | Costo | Vale la pena? |
|---|---|---|---|---|
| **Layer a tre livelli** (invarianti, generatori, rete di sicurezza) | 156 prove sul catalogo; invarianti e rete chiudono quasi tutte le non risolte | rilanciare il banco del catalogo con i tre livelli e la pipeline davanti | basso (ore di calcolo) | **sì, primo passo di domani** |
| **Pipeline della struttura nascosta** | 9 strutture offuscate su 9, nessun falso allarme | metterla davanti al layer nel banco; correggere la ricerca golosa (polarita' prima della rinormalizzazione) | basso | sì |
| **Motore veloce: limiti non lineari** | in corsa, misure salvate fino a n = 24 | lasciarlo arrivare a n = 28-40 e leggere se il risparmio cresce o si piega | solo tempo macchina | sì, e' l'unica misura aperta del filone 2 |
| **Articolo "una mappa del muro"** | materiale pronto (laboratori di 29 e 30 dicembre) | scriverlo quando il motore veloce ha dato il verdetto | medio | **sì** |
| **Articolo "io e Claude contro chi studia da anni"** | scaletta pronta; il confronto con Chen, Tal e Wang è scritto nella mappa del muro | scriverlo insieme o subito dopo la mappa del muro | medio | **sì** |
| **Invarianti di grado piu' alto** | il cercatore fa solo il grado 1 | calcolo polinomiale di grado 2-3 nel layer | medio | si', per il layer |
| **Pubblicare e aprire il canale** | repository pubblico attivo | piano editoriale in `interno/` | basso | sì |
| **Meta-complessità** | documentata | studio, non esperimenti | basso | sì, lentamente |
| **Filone 2: altre idee di appiattimento** | una ventina provate, tutte allo stesso muro | niente di nuovo senza un'idea che usi davvero il fatto che le variabili sono 0/1 con margine negativo | — | solo con un'idea nuova |
| **Senza simmetria** (orologi composti, "la maggioranza sta in ACC?") | aperta, solo teoria | matematica vera | alto | no per noi, per ora |
| **Casuali insoddisfacibili**, **instradatore**, **layer come dimostrazione** | chiuse | niente | — | no |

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
