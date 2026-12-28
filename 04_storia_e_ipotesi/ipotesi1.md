# Ipotesi 1: definizioni nuove (risoluzione estesa) sui cassetti

Aggiornato il 27 dicembre 2026. Codice in `definizioni.py`, dati in
`definizioni.csv`, grafico in `definizioni.png`.

## In parole semplici: oggetto nuovo, invariante, certificato

### Il problema dei cassetti

Otto piccioni, sette cassetti, al massimo un piccione per cassetto. Impossibile:
chiunque lo vede in un secondo. Ma la formula logica che lo descrive dice solo
"ogni piccione sta in almeno un cassetto" e "due piccioni non stanno nello stesso
cassetto", una clausola alla volta, e un solver che ragiona per clausole ha bisogno
di un numero esponenziale di passi per accorgersene (Haken 1985). Il motivo:
il solver non ha a disposizione la parola "contare". Può solo dire "questo
piccione qui, questo lì" e provare le combinazioni.

### L'oggetto nuovo: una variabile che non c'era

La risoluzione estesa permette una mossa in più: **definire una variabile nuova**
come combinazione delle vecchie. È lecito perché una definizione non afferma nulla
sul mondo: dice solo "chiamiamo q questa cosa". Non può rendere soddisfacibile una
formula insoddisfacibile, né viceversa.

La definizione di Cook (1976) per i cassetti è questa. Abbiamo n+1 piccioni e n
cassetti. Per ogni piccione p tra i primi n e ogni cassetto h tra i primi n−1:

> q(p, h) = "p sta in h" **oppure** ("p sta nell'ultimo cassetto" **e** "l'ultimo piccione sta in h")

Esempio con 4 piccioni (A, B, C, D) e 3 cassetti (1, 2, 3):

> q(A, 1) = A sta in 1, oppure (A sta in 3 e D sta in 1)

Che cosa descrive q? Immagina di **togliere il cassetto 3 e il piccione D**. Se A
stava in 3, lo spostiamo nel cassetto dove stava D. Le q descrivono la nuova
sistemazione: 3 piccioni (A, B, C) in 2 cassetti (1, 2). E si dimostra, con poche
clausole, che se la sistemazione vecchia rispettava le regole, anche quella nuova
le rispetta. Abbiamo trasformato "4 in 3" in "3 in 2". Ripetendo: "2 in 1", che è
una contraddizione in una riga.

L'oggetto nuovo è quindi **il problema più piccolo di uno**, reso visibile al
solver attraverso variabili che prima non esistevano. Senza le q, il solver non ha
modo di parlare di "3 piccioni in 2 cassetti": può solo parlare delle variabili
che ha.

### L'invariante: il numero di cassetti scende di uno a ogni livello

L'invariante è ciò che garantisce che il procedimento finisce in tempo
polinomiale: a ogni livello il numero di cassetti cala esattamente di uno, e ogni
livello costa un numero di clausole proporzionale a n². Quindi n livelli costano
circa n³ clausole (Cook: O(n⁴) in totale). Il contrasto con la forza bruta: lì
l'invariante non c'è, si prova una combinazione alla volta e le combinazioni sono
n! circa.

Esempio: cassetti 7 → 6 → 5 → 4 → 3 → 2 → 1. Sette livelli, ognuno con al più
56 definizioni. Senza definizioni il solver fa migliaia di conflitti; con tutte le
definizioni e la catena di riduzioni scritta, qualche decina.

### Il certificato per il NO: la prova, che chiunque controlla in fretta

Quando il solver risponde "insoddisfacibile", come ci fidiamo? Il solver scrive
una **prova**: una lista di clausole, ognuna delle quali segue dalle precedenti con
un controllo meccanico (si nega la clausola, si propaga, si arriva a una
contraddizione). L'ultima clausola è vuota: contraddizione. Questo è il
certificato per il NO. Il formato si chiama DRUP/DRAT ed è lo standard delle
competizioni SAT dal 2013.

Chi controlla la prova non deve fidarsi del solver: `definizioni.py` contiene un
verificatore scritto a parte che rilegge la prova riga per riga. Esempio minimo:

```
formula:  (x ∨ y) (¬x ∨ y) (x ∨ ¬y) (¬x ∨ ¬y)
prova:    y          ← negando y, le prime due clausole danno x e ¬x: contraddizione
          (vuota)    ← negando niente, y vale e le ultime due danno x e ¬x
```

La differenza tra prova per risoluzione e prova estesa: la seconda può contenere le
clausole delle definizioni. Per i cassetti la prova per risoluzione ha lunghezza
esponenziale (è un teorema), quella estesa polinomiale. **Il certificato per il NO
esiste ed è corto, ma solo se qualcuno ha scelto le definizioni giuste.**

### Dove sta il problema vero

Tutto quello sopra è noto dal 1976. La domanda dell'ipotesi 1 è un'altra: **chi
sceglie le definizioni?** Cook le ha scritte a mano sapendo che il problema era
dei cassetti. Un solver che riceve una formula qualsiasi non sa che cosa descrive.
Si sa (Krajíček e Pudlák 1998) che un metodo che trovi le definizioni giuste per
tutte le formule romperebbe RSA; quindi non esiste, salvo crollo della
crittografia. L'esperimento misura una cosa più modesta: un modello linguistico,
messo davanti a una formula mascherata, **riconosce** la struttura e propone
definizioni utili? E se le propone, il solver le usa?

## Il verdetto spiegato passo per passo, e che cosa c'entra RSA

**"Certificato: c'è, polinomiale, verificato."** Per i cassetti esiste una prova
di insoddisfacibilità corta (cresce come n⁴, non come 2ⁿ) e l'abbiamo controllata
riga per riga con un programma scritto a parte. Quindi la risposta NO ha una
pezza d'appoggio breve. Questo era noto dal 1976; noi l'abbiamo solo toccato con
mano.

**"Oggetto nuovo: c'è, sano."** La prova usa variabili che nella formula non
esistevano (le q, "il problema con un cassetto in meno"). Introdurle è lecito
perché una definizione non può cambiare la risposta: se la formula era
insoddisfacibile resta insoddisfacibile, e viceversa.

**"Invariante: esiste, ma il solver non lo trova e il modello lo propone solo
perché sa la letteratura."** L'invariante è la catena "7 cassetti → 6 → 5 → ... →
1". Il solver, anche quando ha le q davanti, non scopre che vanno usate in quell'
ordine: i suoi conflitti crescono allo stesso ritmo di prima. Il modello
linguistico scrive la catena giusta, ma lo fa perché riconosce "questi sono i
cassetti" e ricorda la prova di Cook. Non ha inventato niente: ha ricordato. Su
una famiglia che non è nei libri non sappiamo che cosa farebbe (è la prova
successiva, sulle parità).

**"Porte 1 e 7 restano chiuse."** Porta 1: "riconoscere di che problema si tratta
guardando la formula". Il modello lo fa bene sui cassetti mascherati, ma
sappiamo per teorema (il lemma della porta 1) che riconoscere la struttura nella
sostanza è difficile quanto il problema stesso: funziona sui casi da manuale,
non in generale. Porta 7: "un modello impara a farlo". Il modello ha mostrato di
saper usare quello che ha letto, non di produrre un metodo che valga per tutte le
formule.

**"La barriera di Krajíček e Pudlák: trovare le definizioni per tutte le formule
romperebbe RSA."** Qui serve un passaggio in più.

RSA è il sistema con cui sono protetti i pagamenti, le firme digitali e buona
parte di internet. Si regge su un fatto semplice: moltiplicare due numeri primi
grandi è facile, ritrovarli a partire dal prodotto (fattorizzare) è, per quanto
si sa, lentissimo. Nessuno ha dimostrato che sia lento: è una scommessa su cui
il mondo ha puntato tutto, ed è tenuta da cinquant'anni.

Il teorema di Krajíček e Pudlák (1998) dice: supponiamo che esista un programma
che, data **qualsiasi** formula insoddisfacibile, trova una prova estesa corta
quando esiste, in tempo ragionevole rispetto alla lunghezza della prova. Allora
con quel programma si può fattorizzare in fretta, cioè rompere RSA. Il
meccanismo, a grandi linee: si scrive una formula che dice "questo numero N ha
due fattori con queste proprietà"; se si potessero trovare in fretta le prove
corte su formule del genere, se ne potrebbero estrarre informazioni sui fattori.

Che cosa vuol dire per noi, in pratica:

1. **Non è una dimostrazione di impossibilità assoluta.** Dice: "o il metodo
   non esiste, o RSA è rotto". Siccome tutti scommettono che RSA tenga, tutti
   scommettono che il metodo non esista. Ma è una scommessa, non un teorema di
   impossibilità come quello di Haken sulla risoluzione.

2. **Non siamo sulla strada per romperlo, e si vede dai numeri.** Il nostro
   esperimento non ha prodotto nessun metodo che trovi definizioni: ha prodotto
   un modello che riconosce un caso da manuale e copia la prova nota. Per
   "rompere RSA" servirebbe un metodo che trovi la prova corta per formule che
   nessuno ha mai visto, e che la trovi in tempo proporzionale alla prova.
   Quello che abbiamo è l'opposto: un solver che, con le definizioni in mano, ci
   mette lo stesso tempo di prima.

3. **Come si farebbe a provarlo, se qualcuno ci riuscisse.** Non con un
   esperimento, ma così: un programma che riceve una formula, produce la prova
   estesa, e la cui lunghezza del lavoro è dimostrata polinomiale nella
   lunghezza della prova più corta. La dimostrazione andrebbe scritta per
   **ogni** formula, non testata su famiglie. E il primo effetto sarebbe
   fattorizzare i numeri RSA di prova (RSA-2048 è una sfida pubblica dal 1991):
   quello sarebbe il certificato che il mondo accetterebbe subito, prima ancora
   di leggere la dimostrazione.

4. **La barriera dice anche dove si può lavorare.** Il teorema riguarda "tutte
   le formule". Non vieta che per **una famiglia** (cassetti, parità, un tipo
   di circuiti) esista un metodo che trova le definizioni. Quello è ciò che i
   solver industriali fanno a pezzi (BVA, simmetrie, Gauss sugli XOR), e dove
   un modello linguistico può forse aggiungere qualcosa: riconoscere la famiglia
   e proporre la catena. È ricerca pratica, non P vs NP, e non tocca RSA.

In una riga: siamo nella situazione di chi ha la mappa di un passo di montagna
(la prova di Cook) e scopre che per attraversarlo serve sapere già di essere su
quella montagna. Il teorema di Krajíček e Pudlák dice che una bussola che
funzioni su **tutte** le montagne aprirebbe anche le casseforti del mondo, e per
questo nessuno crede che esista.

## Risultati (27 dicembre 2026)

### 1. Il certificato esiste, è polinomiale e si controlla in fretta

La prova di Cook scritta per esteso (definizioni + lemmi intermedi, nell'ordine
in cui ogni riga segue dalle precedenti per sola propagazione) è stata
**verificata riga per riga** dal verificatore indipendente di `definizioni.py`:

| n (cassetti) | Clausole di definizione | Lemmi | Verifica | Tempo |
|---|---|---|---|---|
| 3 | 32 | 27 | riuscita | 0,00 s |
| 5 | 160 | 210 | riuscita | 0,02 s |
| 7 | 448 | 826 | riuscita | 0,23 s |
| 8 | 672 | 1.422 | riuscita | 0,64 s |

Crescita circa n⁴ (Cook), contro i 48.009 conflitti del solver a n = 8 e i
258.231 a n = 9. Il certificato per il NO, per i cassetti, è corto davvero.

### 2. Le definizioni da sole non aiutano il solver

| n | a. nuda | b. definizioni, 1 livello | c. definizioni, tutti i livelli | d. definizioni + catena scritta |
|---|---|---|---|---|
| 6 | 888 | 912 | 1.624 | 0 |
| 7 | 7.406 | 8.612 | 8.150 | 0 |
| 8 | 48.009 | 66.747 | 33.475 | 0 |
| 9 | 258.231 | 319.012 | 164.763 | 0 |
| 10 | 1.025.658 | 769.047 | 730.734 | 0 |

(conflitti del CDCL Glucose; dati in `definizioni.csv`, grafico in `definizioni.png`)

Dare al solver le variabili nuove **senza** la catena di lemmi non cambia la
crescita: da n = 9 a n = 10 i conflitti si moltiplicano per 4 in tutti e tre i
casi a, b, c. Il guadagno massimo è un fattore 1,5. Il solver, pur avendo le q
davanti, non "capisce" che servono a ridurre il problema di uno: per usarle
dovrebbe trovare la catena di lemmi, e trovarla è il problema di ricerca che il
CDCL non sa fare. Con la catena scritta (caso d) la contraddizione è immediata, ma
lì la prova gliel'abbiamo data noi.

È il risultato atteso dalla teoria: la risoluzione estesa ha prove corte, ma
**trovarle** è un problema diverso dall'averle. L'oggetto nuovo da solo non basta;
serve anche l'invariante, cioè la sequenza di riduzioni, e quella il solver non la
scopre.

### 3. Il modello che propone: riconosce il mascheramento, non la prova

Due istanze mascherate, date a un secondo modello (Sonnet) senza dirgli che cosa
fossero, con la consegna "proponi definizioni che rendano la refutazione più
corta":

| Istanza | Che cos'era | Il modello ha capito? | Conflitti senza | Conflitti con le sue 112 definizioni |
|---|---|---|---|---|
| m1 | cassetti 7, variabili rinominate e metà negate | sì: "PHP 8 piccioni 7 buche, in disguise" | 6.695 | 8.404 |
| m2 | cassetti 6, ogni variabile sostituita da uno XOR di due nuove, poi rinominate | sì: 7 blocchi, 64 clausole larghe = "OR di XOR", ricostruito PHP 7→6 | **> 3.000.000 (limite)** | **106.253** |

Lettura:
- In entrambi i casi il modello ha **riconosciuto** i cassetti sotto la maschera,
  analizzando lunghezze delle clausole e gruppi di variabili, e ha scritto le
  definizioni di Cook. È una conferma della strada 5: il modello sa la letteratura.
- Su m1 le definizioni di Cook non servono a niente (8.404 contro 6.695), come
  nel caso c sopra.
- Su m2 il guadagno è enorme, da oltre 3 milioni a 106 mila, ma viene dalle
  **42 definizioni di smascheramento** (d = x XOR y) che rendono visibili le
  variabili originali, non dalle 70 di Cook. È lo stesso effetto di `smaschera`
  nell'instradatore, ottenuto qui da un modello che legge invece che da regole
  fisse. Il solver, una volta smascherato, resta a 106 mila conflitti, cioè
  esponenziale come sui cassetti nudi.

### Verdetto

- **Oggetto nuovo**: c'è, è la variabile definita, ed è sano (non cambia la
  risposta).
- **Invariante**: c'è nella prova (un cassetto in meno per livello), ma il solver
  non lo trova da solo; lo trova solo chi sa già che il problema è dei cassetti.
- **Certificato per il NO**: c'è, è polinomiale, verificato indipendentemente.
- **Il modello linguistico** sostituisce bene il riconoscitore a regole (ha
  smascherato uno XOR che il nostro `smaschera` gestisce solo per gruppi di 2 o 3),
  ma non aggiunge nulla al solver oltre il riconoscimento: porta 1 e porta 7
  restano chiuse, e la barriera di Krajíček–Pudlák resta davanti.
- **Che cosa resterebbe da fare, se si volesse continuare**: non proporre le
  definizioni, ma proporre **la catena di lemmi**; e misurare se un modello sa
  scriverla su una famiglia che non è nei libri (per esempio le parità di Tseitin,
  che hanno prove estese polinomiali ma meno famose). Fatto: sezione seguente.

## Seconda prova: la catena di lemmi sulle parità di Tseitin (27 dicembre 2026)

Codice in `catena_parita.py`, dati in `catena_parita.csv`, grafico in
`catena_parita.png`, proposte dei modelli in `proposte_llm/parita/`.

### La catena di riferimento (nostra)

Per le parità la prova estesa polinomiale è l'eliminazione di Gauss scritta in
clausole. L'oggetto nuovo è una variabile che vale "la somma degli archi del
taglio" (gli archi tra i nodi già elaborati e quelli ancora da elaborare),
costruita come catena di XOR a due ingressi. L'invariante è "fine della catena
= somma dei lati destri dei nodi elaborati". Elaborare un nodo vuol dire
inserire o togliere i suoi tre archi dal taglio, ricostruendo la catena dal punto
che cambia; ogni passo si prova con lemmi che dividono i casi su **una sola**
variabile, quindi il costo è polinomiale qualunque sia la larghezza del taglio.
Alla fine il taglio è vuoto, la somma è 0, il lato destro è 1: clausola vuota.

| n (nodi) | Variabili | Righe della catena (definizioni + lemmi) | Verifica | Conflitti CDCL nudo | Con sole definizioni |
|---|---|---|---|---|---|
| 10 | 15 | 879 | riuscita, 0,01 s | 44 | 63 |
| 20 | 30 | 3.225 | riuscita, 0,07 s | 138 | 149 |
| 40 | 60 | 11.581 | riuscita, 0,4 s | 2.946 | 3.489 |
| 60 | 90 | 21.617 | riuscita, 2 s | 5.341 | 5.150 |
| 80 | 120 | 41.909 | riuscita, 6 s | **758.115** | 637.885 |

Stesso quadro dei cassetti: il certificato è polinomiale (circa n²) e verificato
riga per riga; le definizioni da sole non cambiano la fatica del solver; con la
catena scritta, zero conflitti.

### I modelli che propongono la catena

Due modelli (Sonnet e Opus) hanno ricevuto la formula con 16 nodi, il formato
e il comando del controllore, con il divieto di usare un solver per produrre la
prova. Entrambi hanno **riconosciuto** Tseitin (16 blocchi di 4 clausole = 16
equazioni XOR, ogni variabile in due blocchi, somma dei lati destri dispari) e
hanno scritto una catena **completa e corretta al primo controllo**:

| Modello | Definizioni | Lemmi | Controlli usati | Metodo |
|---|---|---|---|---|
| Sonnet | 45 | 856 | 1 | ordine dei nodi a taglio minimo (ricerca casuale), somma del taglio come catena XOR, divisione in casi finché la propagazione chiude |
| Opus | 49 | 832 | 1 | ordine dei nodi a taglio minimo (programmazione dinamica sui 2¹⁶ sottoinsiemi), stesso oggetto, divisione in casi su 5 archi per passo più albero di fusione |

Differenza dai cassetti: qui la catena non è una prova da manuale (quella di
Cook si trova in ogni corso; quella di Tseitin in clausole RUP no). I modelli
hanno costruito l'invariante giusto, lo stesso della nostra catena di
riferimento, e lo hanno fatto verificare.

Il limite, che Opus ha **diagnosticato da solo** nel suo rapporto: il costo
per passo del loro metodo è 2^(larghezza del taglio), quindi esponenziale sui
grafi espansori (dove il taglio è lineare in n). Misurato facendo girare il
generatore di Sonnet su grafi più grandi:

| n (nodi) | Larghezza del taglio trovata | Lemmi di Sonnet | Verifica | Righe della nostra catena |
|---|---|---|---|---|
| 16 | 5 | 856 | riuscita | 2.021 |
| 24 | 6 | 17.392 | riuscita, 38 s | ~4.700 |
| 32 | 8 | 5.064 | riuscita | ~8.000 |
| 40 | 9 | non ha finito in 5 minuti | | 11.581 in 0,4 s |

Opus ha anche descritto la correzione che rende il metodo polinomiale (un
albero bilanciato di XOR al posto della catena, così che cambiare tre foglie
tocchi solo tre cammini), senza implementarla perché non richiesto. È la
stessa idea della nostra catena ricostruita dal punto che cambia, in versione
più efficiente (n log n invece di n²).

### La correzione: l'albero bilanciato

Opus aveva descritto la correzione senza implementarla. Gliel'ho fatta
implementare. L'idea: invece di una catena di somme parziali ricostruita a
ogni passo, un **albero binario bilanciato** su un ordine fisso degli archi,
con le foglie che valgono l'arco se è nel taglio e zero altrimenti. Cambiare
l'appartenenza di tre foglie tocca solo tre cammini dalla foglia alla radice,
cioè un numero di nodi proporzionale al logaritmo, e ogni nodo del cammino si
aggiorna con una divisione in casi su **una sola** variabile.

Risultato, generato senza solver e verificato dal mio controllore:

| n (nodi) | Archi | Definizioni | Lemmi | Verifica |
|---|---|---|---|---|
| 16 | 24 | 320 | 3.366 | riuscita, 0,6 s |
| 32 | 48 | 736 | 7.894 | riuscita, 4,6 s |
| 40 | 60 | 952 | 10.254 | riuscita, 10,6 s |
| 60 | 90 | 1.544 | 16.778 | riuscita, 28 s |
| 80 | 120 | 2.144 | 23.398 | riuscita, 66 s |
| 120 | 180 | 3.448 | 37.886 | riuscita, 185 s |

La formula esatta, che Opus ha ricavato e che torna su tutte e sei le
istanze: definizioni = 6m + 2m·d − 2·2^d, lemmi = 24m + 24·Σ + 7n − 10, dove
m sono gli archi, d il logaritmo e Σ la somma delle profondità delle foglie.
Crescita Θ(n log n), e soprattutto **indipendente dalla larghezza del
taglio**: era quello il punto. Dove la versione a catena si fermava a 40
nodi, questa arriva a 120 con 37.886 righe, mentre il solver nudo a 80 nodi
fa già 758.115 conflitti.

### Un difetto nel mio verificatore, trovato dall'agente

Nel farlo, Opus ha isolato un comportamento sbagliato del mio controllore:
non faceva partire la propagazione dalle clausole unitarie già presenti nel
database, ma le usava solo per falsificare. Questo lo rendeva **più severo**
della regola RUP standard: rifiutava passaggi che un verificatore DRAT
accetta. L'ho corretto e ho rifatto tutte le verifiche: la mia catena di
riferimento, le due catene dei modelli e le sei catene ad albero passano
tutte. Nessun risultato precedente era sbagliato (tutto ciò che passava un
controllo più severo passa anche quello giusto), ma il difetto aveva
costretto l'agente a inventare giri più contorti del necessario.

Vale la pena di notarlo per quello che è: un agente che non poteva leggere il
mio codice ha dedotto la regola sbagliata da due esperimenti mirati, e l'ha
descritta correttamente.

### Terza prova: due famiglie che il modello non conosceva (27 dicembre 2026)

Domanda rimasta aperta: il modello generalizza o riconosce solo i casi da
manuale? Ho dato a due agenti Opus, separati, due famiglie di formule
**senza dire che cosa fossero**, con variabili rinominate e clausole
mescolate, chiedendo un **generatore** che producesse la prova per qualsiasi
istanza della famiglia. Divieto di usare solver.

| Famiglia (nascosta) | Riconosciuta? | Controlli usati | Righe della prova sulla più grande | Solver nudo sulla stessa |
|---|---|---|---|---|
| A: Tseitin su grafi 4-regolari | sì, "parità su grafo 4-regolare con carica dispari" | 5 su 12 | 6.795 lemmi (32 nodi), Θ(n log n) | 222.187 conflitti |
| B: cassetti su grafo sparso, 4 cassetti ammessi per piccione | sì, "piccioni + cricche di conflitto" | 7 su 12 | 4.308 lemmi (36 cassetti), circa n⁴ nel caso peggiore | 391.803 conflitti |

Poi ho fatto girare i loro generatori su istanze **che non avevano mai
visto**, create da me dopo, con parametri diversi:

| Istanza nuova | Generatore | Esito |
|---|---|---|
| Tseitin grado 4, 40 nodi | A | corretta, 8.987 lemmi |
| Tseitin grado 4, 60 nodi, **tre** nodi con carica dispari | A | corretta, 14.611 lemmi |
| Tseitin **grado 3**, 40 nodi | A | corretta, 6.011 lemmi |
| Tseitin **grado 5**, 20 nodi | A | corretta, 5.451 lemmi |
| Cassetti sparsi, grado 4, 40 e 50 cassetti | B | corrette |
| Cassetti sparsi, **grado 5** e **grado 3** | B | corrette |
| Cassetti sparsi con **tre piccioni in più** | B | corretta |
| Cassetti **densi**, 12 cassetti | B | corretta, 4.940 lemmi |
| Cassetti densi con metà variabili **negate** | B | **rifiutata**: "forma delle clausole inattesa" |
| Cassetti densi **mascherati XOR** | B | **rifiutata**: "le clausole dei piccioni devono essere positive" |

Lettura:
- **Dentro la famiglia, la generalizzazione è piena.** Il generatore A, scritto
  vedendo solo grafi 4-regolari, funziona su gradi 3 e 5 e su cariche
  multiple: Opus aveva capito il principio (somma delle equazioni, archi che
  si cancellano), non la forma delle istanze. Il B regge su gradi diversi, su
  piccioni in più e sulla versione densa.
- **Fuori dalla forma, si ferma.** Basta negare metà delle variabili, cioè
  scrivere la stessa formula in un altro modo, e il generatore B rifiuta
  l'istanza: le sue verifiche cercano clausole positive per i piccioni. È lo
  stesso comportamento del rilevatore di simmetrie di CP-SAT e del nostro
  instradatore. La porta 1, per la sesta volta.
- **Onestà dei modelli.** Entrambi hanno dichiarato che cosa avevano
  ricordato (la riduzione di Cook; il fatto che Tseitin abbia prove estese
  polinomiali) e che cosa avevano progettato (l'adattamento ai grafi sparsi,
  l'albero bilanciato con fusione ordinata). Le due dichiarazioni sono
  coerenti con quello che si vede nel codice.

Il verdetto pratico: **la coppia "modello che propone un generatore,
controllore che certifica" produce prove polinomiali verificate per
famiglie strutturate che il modello riconosce, e i generatori valgono per
tutta la famiglia, anche per istanze mai viste.** È uno strumento serio per
produrre certificati dove i solver falliscono. Non è un metodo per formule
che nessuno riconosce, e quindi non tocca la barriera di Krajíček e Pudlák.

### Che cosa cambia nel verdetto

- La domanda "un modello sa scrivere la catena di lemmi su una famiglia non da
  manuale?" ha risposta **sì**, su istanze piccole, con un verificatore in
  mano e al primo tentativo. È più di quanto mi aspettassi.
- La domanda "il metodo del modello scala?" ha risposta **no** nella forma
  proposta (esponenziale nella larghezza di taglio, fermo a 40 nodi), e il
  modello stesso lo sa e sa come correggerlo. Con la correzione, scala: ma a
  quel punto è la stessa prova che sappiamo scrivere noi, cioè Gauss.
- Resta vero tutto il verdetto precedente. Il modello ha riconosciuto una
  famiglia nota (porta 1, alla lettera) e ha applicato una tecnica nota con
  una variante propria. Non ha prodotto un metodo per formule che non
  riconosce, e la barriera di Krajíček–Pudlák resta dove era.
- Valore pratico reale: la coppia "modello che propone la catena, controllore
  che la verifica" ha funzionato due volte su due senza iterazioni. Su famiglie
  strutturate questa è una pipeline utilizzabile per produrre certificati DRAT
  dove i solver falliscono. Non è P = NP; è uno strumento.
