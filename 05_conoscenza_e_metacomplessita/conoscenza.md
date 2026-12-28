# Conoscenza e dimensione del dominio: dalla tua frase alla meta-complessità

Aggiornato il 27 dicembre 2026. Scritto per chi ha avuto l'intuizione e vuole
sapere dove porta. Esperimento collegato: `conoscenza.py`, dati in
`conoscenza.csv`, grafico in `conoscenza.png`.

## La frase di partenza

> Una conoscenza del 100% significa sapere la soluzione; una conoscenza
> minore è una percentuale che corrisponde a una riduzione del problema.
> Gli esseri umani usano la memoria (conoscono già la soluzione) e
> l'esperienza (riconoscono schemi e strumenti). Si potrebbe dimostrare che
> la conoscenza è inversamente proporzionale alla dimensione del dominio
> delle soluzioni.

La frase contiene quattro affermazioni diverse. Una è un teorema, una è
smentita da un calcolo, una coincide con un problema aperto famoso, e la
quarta porta dritta alla linea di ricerca più viva della complessità di
oggi.

## 1. "La conoscenza riduce il dominio": vero, ed è Shannon

Una formula con n variabili ha 2ⁿ assegnazioni possibili. Ogni bit di
informazione sulla soluzione dimezza il numero di candidati: sapere k bit
lascia 2^(n−k) possibilità. È la definizione stessa di informazione nella
teoria di Shannon (1948).

Una correzione alla forma: la relazione non è "inversamente
proporzionale". Il dominio cala in modo **esponenziale** con la
conoscenza: il logaritmo del dominio cala in modo lineare. Raddoppiare la
conoscenza non dimezza il dominio, lo riduce di un fattore enorme.

## 2. "Una percentuale di conoscenza dà una riduzione polinomiale": smentita

Qui il conto è impietoso. Sapere una frazione fissa dei bit lascia sempre
una frazione fissa sconosciuta, e quella resta esponenziale:

| Variabili | Conoscenza | Possibilità rimaste |
|---|---|---|
| 100 | 90% | 2¹⁰ ≈ mille |
| 1.000 | 90% | 2¹⁰⁰, più degli atomi della Terra |
| 1.000 | 99% | 2¹⁰ ≈ mille |
| 1.000.000 | 99% | 2¹⁰⁰⁰⁰ |

Perché il resto diventi polinomiale bisogna conoscere **tutto tranne un
numero logaritmico di bit**: con un milione di variabili, tutti tranne una
ventina. La percentuale necessaria tende al 100% al crescere della taglia.

**L'abbiamo già misurato.** Il backdoor (`backdoor.py`) è esattamente
"quanti bit devo conoscere perché il resto diventi facile". Sulle nostre
famiglie e sulle SATLIB vale tra il 16% e l'83% delle variabili, ed è
costante al crescere di n. È la tua "percentuale di conoscenza necessaria",
calcolata in modo esatto, e non scende mai verso zero.

## 3. Memoria ed esperienza: tre nomi tecnici

**Memoria** (conosco già la soluzione): una tabella che associa a ogni
istanza la sua risposta. Per coprire tutte le formule con n variabili
servirebbero tante righe quante le formule possibili: esponenziale.

**Esperienza** (riconosco lo schema e prendo lo strumento giusto): è
esattamente quello che fanno il nostro instradatore, i portfolio solver come
SATzilla, e i modelli linguistici che oggi hanno riconosciuto cassetti e
parità sotto maschera. Funziona sui casi noti e cade sui mascheramenti: lo
abbiamo visto cinque volte, l'ultima con il rilevatore di simmetrie di
CP-SAT. Sono le porte 1 e 7 di `esclusioni.md`.

**Una conoscenza che valga per tutte le istanze di una certa taglia** si
chiama, in gergo, **consiglio** (advice). La domanda "basta un consiglio di
lunghezza polinomiale per risolvere SAT su tutte le istanze di taglia n?" è
aperta. Si sa però che, se la risposta fosse sì, crollerebbe un'intera
gerarchia di classi di complessità (teorema di Karp e Lipton, 1980). Per
questo quasi tutti pensano che la risposta sia no.

## 4. Il punto vero: non quanta conoscenza, ma quanto costa trovarla

La domanda che la tua frase apre davvero non è "la conoscenza riduce il
dominio?" (sì, banalmente), ma: **quanto costa ottenere la conoscenza
giusta?** Una formula soddisfacibile contiene già, in un senso preciso,
tutta la conoscenza necessaria: la soluzione esiste ed è corta. Il problema
è estrarla.

Questo progetto lo ha toccato con mano più volte:

- Per i cassetti la prova di insoddisfacibilità esiste ed è corta (Cook,
  circa n⁴ righe, verificata da noi). La conoscenza c'è.
- Per le parità la prova ad albero di Opus è lunga 37.886 righe a 120 nodi,
  contro un solver che a 80 nodi fa già 758.000 conflitti. La conoscenza c'è
  ed è compatta.
- Ma in entrambi i casi l'ha scritta qualcuno che **sapeva già** di che
  famiglia si trattava.

### La complessità di Kolmogorov: la conoscenza resa misurabile

La complessità di Kolmogorov di un oggetto è la lunghezza del programma più
corto che lo descrive. È la misura matematica di "quanta conoscenza contiene
davvero". Una stringa di un milione di zeri ha complessità minima ("scrivi
zero un milione di volte"); una stringa casuale ha complessità pari alla sua
lunghezza.

Non si può calcolare in generale. La versione con **tempo limitato**
("il programma più corto che produce l'oggetto entro un certo tempo") si
può calcolare, ma calcolarla in fretta è un problema difficile: il problema
di "trovare la descrizione più breve" è esso stesso un problema di ricerca.

### La meta-complessità: la difficoltà di trovare la conoscenza

Qui arriva la linea di ricerca che corrisponde alla tua intuizione. Si
chiama **meta-complessità**: studia quanto è difficile capire quanto è
difficile un oggetto. Tre risultati recenti, in parole semplici:

- **Liu e Pass, 2020.** La crittografia di base (le funzioni a senso unico,
  su cui si regge ogni cifratura) esiste **se e solo se** calcolare la
  complessità di Kolmogorov con tempo limitato è difficile in media. Cioè:
  la sicurezza di internet equivale esattamente al fatto che "trovare la
  descrizione più breve" sia difficile.
- **Hirahara, 2022.** Una versione del problema "trova il circuito più
  piccolo che descrive questa tabella" (con alcune caselle non
  specificate) è NP-difficile.
- **Hirahara, 2023.** L'esistenza delle funzioni a senso unico equivale al
  fatto che un certo problema di complessità di Kolmogorov sia NP-difficile
  (più l'ipotesi che NP sia difficile nel caso peggiore).

Messi insieme, dicono una cosa che la tua frase sfiorava: **la difficoltà
di trovare la conoscenza breve è lo stesso oggetto che regge la
crittografia e che si collega a P vs NP.** Non è una metafora: sono
equivalenze dimostrate.

## L'esperimento: la conoscenza dentro l'istanza non dice niente

Ho provato la versione più semplice e misurabile dell'idea: se un'istanza
"contiene poca informazione" (si comprime molto), è più facile? Ho
compresso con LZMA la forma canonica delle stesse 94 istanze del
predittore (15 famiglie).

| Confronto | Correlazione con la fatica del solver |
|---|---|
| Comprimibilità, grezza | −0,05 |
| Comprimibilità, a parità di numero di variabili | +0,02 |

Nessuna relazione. Ed è giusto così, per un motivo che chiarisce tutto: i
cassetti si descrivono in una riga ("n+1 piccioni in n cassetti"), quindi
la loro complessità di Kolmogorov è minima, eppure sono esponenzialmente
difficili per il solver. **La conoscenza che conta non è quella necessaria
a descrivere il problema, è quella necessaria a descrivere la soluzione o
la prova.** E la prova breve dei cassetti esiste, ma trovarla è un altro
problema.

## Verdetto, nella forma della mappa

| Parte della frase | Stato |
|---|---|
| La conoscenza riduce il dominio | Teorema (Shannon). Vero, ma in forma esponenziale, non inversa. |
| Una percentuale di conoscenza dà una riduzione polinomiale | Morta: serve tutto tranne log n bit. Misurata col backdoor: 16-83%. |
| Memoria ed esperienza come conoscenze | Note: tabella esponenziale; riconoscimento = porte 1 e 7; consiglio polinomiale = problema aperto (Karp-Lipton). |
| Quanto costa trovare la conoscenza breve | **Aperta e viva**: è la meta-complessità (Liu-Pass, Hirahara). |
| La conoscenza contenuta nell'istanza prevede la difficoltà | Morta, misurata da noi: correlazione +0,02. |

## 5. E se la conoscenza fosse già tutta appresa e generalizzata, come in un LLM?

L'obiezione è giusta nella premessa: un modello linguistico non tiene in
memoria tutto quello che ha letto e non prova tutte le strade. Ha distillato
regolarità in miliardi di parametri e generalizza a domande che non ha mai
visto. Perché questo non dovrebbe chiudere il divario?

Ci sono tre motivi, e uno l'abbiamo visto con i nostri occhi.

**Primo: un modello addestrato è un programma di taglia fissa.** Una volta
finito l'addestramento, i parametri sono un numero finito di numeri, e
calcolare una risposta è un numero finito di operazioni. Se un modello di
taglia polinomiale risolvesse SAT su tutte le istanze di una certa taglia,
sarebbe esattamente un "consiglio polinomiale" (punto 3): SAT starebbe in
P/poly, e per il teorema di Karp e Lipton crollerebbe la gerarchia polinomiale.
Non è impossibile per teorema, ma è la stessa domanda aperta, non una
scorciatoia. Il modo in cui la conoscenza è arrivata dentro il programma
(scritta a mano, imparata, distillata) non cambia che cosa il programma può
fare.

**Secondo: la generalizzazione funziona perché il mondo reale ha
regolarità, e le istanze difficili si possono costruire senza.** Un modello
generalizza bene sulla lingua, sulle immagini, sul codice perché quei dati
hanno struttura: sono comprimibili. Ma esistono oggetti senza struttura
sfruttabile, e si sa costruirli:
- quasi tutte le funzioni booleane richiedono circuiti enormi (Shannon,
  1949): non c'è niente da distillare;
- imparare anche classi semplici di funzioni (formule booleane, automi)
  romperebbe la crittografia a chiave pubblica (Kearns e Valiant, 1994);
- la crittografia stessa esiste solo se "trovare la regolarità nascosta" è
  difficile (Liu e Pass, 2020). Un modello che generalizzasse su tutto
  generalizzerebbe anche sui cifrari, e la crittografia non esisterebbe.

**Terzo: l'abbiamo misurato.** In questo progetto i modelli linguistici
hanno riconosciuto cassetti e parità mascherati, hanno scritto prove
corrette, e i loro generatori hanno funzionato su istanze mai viste della
stessa famiglia. Ma si sono fermati appena la scrittura cambiava (variabili
negate, maschera XOR), e ogni famiglia che hanno risolto era già nella
letteratura. Anche le reti addestrate apposta per SAT (NeuroSAT, 2019)
generalizzano a istanze più grandi di quelle viste, ma restano molto meno
efficaci dei solver classici.

Riassunto: **generalizzare è comprimere, e la difficoltà di NP vive
esattamente dove non c'è niente da comprimere.** Un LLM è la dimostrazione
più spettacolare che la conoscenza distillata funziona sul mondo reale; non
dice niente sulle istanze costruite apposta per non avere scorciatoie, che
sono quelle di cui parla P vs NP.

## 6. Gli LLM sono ancora macchine di Turing, o qualcosa di diverso?

Il dubbio mescola due cose che vanno separate: **capire** come funziona un
sistema e **che cosa** quel sistema può calcolare.

**Che cosa può calcolare: è una macchina di Turing, e questo non è
un'opinione.** Un LLM gira su processori digitali che eseguono operazioni
aritmetiche su numeri a precisione finita. Ogni passo è un calcolo finito che
una macchina di Turing può simulare, quindi tutto quello che l'LLM fa, una
macchina di Turing lo può fare. Le "n dimensioni" sono elenchi di numeri: non
le visualizziamo, ma il calcolatore le tratta come qualunque altro dato. Le
capacità emergenti dicono quali funzioni il modello ha imparato a
calcolare, non che abbia cambiato modello di calcolo.

Si sa anche qualcosa di più preciso: un singolo passaggio di un transformer,
con precisione realistica, sta in una classe di circuiti molto debole (TC⁰
uniforme, Merrill e Sabharwal 2023). Con una catena di ragionamento di
lunghezza polinomiale arriva al più a P. Quindi un LLM che risolvesse SAT in
un numero polinomiale di passi non sarebbe "oltre Turing": sarebbe una
dimostrazione di P = NP, scritta sotto forma di pesi.

**Capire come funziona: qui il dubbio è giustificato.** È vero che non sappiamo
interpretare pienamente che cosa fanno i modelli dentro i loro parametri: è un
campo di ricerca aperto (si chiama interpretabilità). Ma non capire un
calcolo non lo rende un calcolo di tipo diverso. Succede già con le
simulazioni del clima o con i programmi molto grandi: nessuno li segue passo
per passo, eppure sono calcoli ordinari.

**Che cosa potrebbe essere davvero diverso.** Solo una fisica diversa dal
calcolo classico. Il calcolo quantistico è più veloce su alcuni problemi
(fattorizzare), ma resta simulabile da una macchina di Turing e non si sa
che risolva problemi NP-completi in tempo polinomiale. Il calcolo analogico
con precisione infinita andrebbe oltre Turing sulla carta, ma non è
realizzabile fisicamente per quanto ne sappiamo. Un LLM non è né l'uno né
l'altro.

In una riga: **gli LLM sono macchine di Turing che non sappiamo ancora
leggere del tutto.** Questo li rende strumenti straordinari e oggetti di
studio importanti, ma non li mette fuori dalla domanda P vs NP: ci stanno
dentro, come ogni altro programma.

## Se vuoi seguire questa strada

Non serve inventare una teoria nuova della conoscenza: esiste, e i
risultati più importanti hanno meno di sei anni. Il modo serio di
avvicinarsi è leggere, in quest'ordine:

1. una presentazione divulgativa della complessità di Kolmogorov (c'è in
   ogni manuale di teoria dell'informazione);
2. i "cinque mondi" di Impagliazzo (1995), che spiegano che cosa
   cambierebbe nel mondo a seconda di quale ipotesi è vera;
3. le rassegne di Hirahara e di Liu e Pass, che sono scritte per chi ha
   una base, non per specialisti stretti.

Quello che un non specialista può dare qui non è un teorema ma una buona
spiegazione: la tua frase, corretta nei punti 1 e 2, è un'ottima porta
d'ingresso per raccontare la meta-complessità a chi non l'ha mai sentita
nominare.
