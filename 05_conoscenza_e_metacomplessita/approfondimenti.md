# Approfondimenti: le tue domande del 27 dicembre, una per una

Scritto per te, per capire bene ogni passaggio e vedere dove si può
intervenire. Ogni sezione risponde a una domanda e finisce con "dove si può
intervenire". Esperimento collegato: `normalizza.py` in `codice/`, istanze e
prove in `04_storia_e_ipotesi/normalizzazione/`.

---

## 1. "Generalizza sul principio, non sulla scrittura": che cosa vuol dire

Una formula SAT ha due livelli:

- **il principio**: la ragione matematica per cui è insoddisfacibile. Per le
  parità: "sommando tutte le equazioni ogni arco compare due volte e si
  cancella, ma i lati destri sommano a 1". Per i cassetti: "ci sono più
  piccioni che cassetti";
- **la scrittura**: come quel principio è messo in clausole. Quali variabili,
  con che segno, in che codifica.

Lo stesso principio si può scrivere in infiniti modi. Un esempio con i
cassetti, 3 piccioni e 2 cassetti. La variabile x₁₂ vuol dire "il piccione 1
sta nel cassetto 2".

| Scrittura | Come appare "il piccione 1 sta in almeno un cassetto" |
|---|---|
| naturale | (x₁₁ ∨ x₁₂) |
| con la variabile negata | (¬y₁₁ ∨ x₁₂), dove y₁₁ vuol dire "il piccione 1 NON sta nel cassetto 1" |
| con la maschera XOR | ogni x diventa "a diverso da b": (a ∨ b ∨ c ∨ d), (a ∨ b ∨ ¬c ∨ ¬d), (¬a ∨ ¬b ∨ c ∨ d), (¬a ∨ ¬b ∨ ¬c ∨ ¬d) |
| codifica binaria | non esiste più nessuna variabile "piccione in cassetto": ogni piccione scrive in binario il numero del suo cassetto |

Il principio è identico, la scrittura no.

**Un'analogia.** Chi ha capito come si risolve "x + 3 = 5" sa risolvere anche
"y + 7 = 12": ha generalizzato sul principio. Se però gli scrivi la stessa
equazione come "cinque è uguale a tre più una certa quantità", in una lingua
che non legge, si blocca. Non ha dimenticato l'algebra: non riconosce più che
è la stessa equazione.

**Che cosa abbiamo misurato.** I generatori di prove scritti da Opus:

- **hanno generalizzato sul principio.** Quello delle parità era stato
  scritto vedendo solo grafi in cui ogni nodo ha 4 archi, eppure funziona con
  3 e con 5 archi e con più nodi dispari. Opus aveva capito la cancellazione
  degli archi, non la forma delle istanze;
- **non hanno generalizzato sulla scrittura.** Il generatore dei cassetti
  cerca "clausole lunghe tutte positive". Appena metà delle variabili è
  negata non le trova più e rifiuta l'istanza, anche se è la stessa formula.

**Dove si può intervenire:** sulla scrittura. È la sezione 2.

---

## 2. Possiamo aggiungere qualcosa per superare il cambio di scrittura?

Sì, in parte, e l'ho provato. Davanti al generatore ho messo uno **strato di
normalizzazione** (`normalizza.py`) che fa due cose:

1. **smaschera**: riconosce i gruppi di 2 o 3 variabili usati sempre insieme,
   come se fossero una sola, e li fonde;
2. **orienta**: nega di nuovo le variabili che compaiono negate dove ci si
   aspetta segni positivi.

Poi traduce la prova all'indietro, così che il certificato valga sulla formula
**originale**, mascherata. Ogni fusione diventa una "definizione nuova" come
quelle di Cook, ed è verificata dal controllore come tutto il resto.

| Riscrittura | Senza normalizzazione | Con normalizzazione | Certificato sulla formula originale |
|---|---|---|---|
| Metà variabili negate | rifiutata | accettata | corretto, 2.365 lemmi |
| Maschera XOR | rifiutata | accettata | corretto, 3.972 lemmi |
| Maschera "maggioranza di tre" | rifiutata | accettata | corretto, 61.544 lemmi |
| Grafo sparso, negate **e** XOR insieme | rifiutata | accettata | corretto, 2.922 lemmi |
| Codifica binaria dei cassetti | rifiutata | **rifiutata** | — |
| "Al massimo uno" in codifica binaria | rifiutata | **rifiutata** | — |
| "Al massimo uno" con contatore sequenziale | rifiutata | **rifiutata** | — |

Quattro riscritture su sette superate in questa prima prova. **Aggiornamento del 28 dicembre:** la libreria completa (`04_storia_e_ipotesi/normalizzatori.md`) copre 38 istanze su 39, comprese le tre qui sotto che inizialmente resistevano. Le tre che resistono hanno una cosa in
comune: **non nascondono le variabili, le sostituiscono.** Nella codifica
binaria non esiste nessuna variabile che voglia dire "il piccione 3 sta nel
cassetto 5". Esiste solo una combinazione di bit che lo implica. Per
ritrovarla bisogna **definire** quella variabile come funzione dei bit, cioè
trovare le definizioni giuste della risoluzione estesa. È il problema che
abbiamo incontrato con Cook, e su cui c'è la barriera di Krajíček e Pudlák.

**Perché non si può chiudere del tutto, anche aggiungendo strati.** Ogni
strato annulla una famiglia di riscritture. Le riscritture possibili però
sono infinite: qualunque trasformazione che conservi la risposta va bene. Il
lemma della porta 1 dice che riconoscere "questa formula è equivalente a una
di forma semplice" è difficile quanto il problema stesso. Quindi la gara tra
chi riscrive e chi normalizza non ha un vincitore definitivo: è la nostra
campagna "rosso contro blu", che abbiamo già visto finire così cinque volte.

**Dove si può intervenire:** costruire una **libreria di normalizzatori**,
ognuno per una famiglia di riscritture nota. Le tre che resistono oggi hanno
normalizzatori possibili. Per esempio, riconoscere "questi 3 bit codificano
in binario un numero da 0 a 7" è fattibile, e i solver industriali hanno
qualcosa di simile per alcune codifiche. È ingegneria utile, e ogni strato
rende i generatori più robusti. Non chiude la porta: la sposta.

---

## 3. "Ogni famiglia risolta era già nella letteratura": spiegazione

Vuol dire che tutte le prove scritte dai modelli seguono un'idea già
pubblicata:

| Famiglia | Idea della prova | Da dove viene |
|---|---|---|
| Cassetti, densi e sparsi | ridurre "n+1 in n" a "n in n−1" con definizioni nuove | Cook, 1976 |
| Parità di Tseitin | sommare le equazioni, gli archi si cancellano | Tseitin, 1968; Urquhart, 1987 |
| Parità con albero bilanciato | stessa idea, organizzata come un albero | variante nostra (di Opus) di un'idea nota |

I modelli lo hanno dichiarato da soli. La parte nuova era l'adattamento:
grafi sparsi, albero bilanciato, formato RUP del nostro controllore.

### Si può portare tutto il resto in letteratura? Arriverà a coprire il 100%?

No, e gli esempi mostrano perché.

**Esempio 1: formule casuali insoddisfacibili.** Si scelgono a caso 426
clausole su 100 variabili. Quasi sempre non c'è soluzione, ma non perché ci
siano "più piccioni che cassetti" o "archi che si cancellano". Non c'è nessun
principio: sono insoddisfacibili per caso. È dimostrato che, per la
risoluzione, le loro prove sono quasi sempre esponenziali (Chvátal e
Szemerédi, 1988). Non c'è una "idea" da scrivere in letteratura, perché non
c'è struttura.

**Esempio 2: formule che nascondono un cifrario.** "Trova la chiave che
trasforma questo messaggio in questo testo cifrato" si scrive come formula
SAT. Se la letteratura avesse una tecnica che risolve in fretta tutte queste
formule, quella tecnica romperebbe il cifrario. L'esistenza stessa della
crittografia dice che questa parte della letteratura non arriverà mai, oppure
che quando arriva la crittografia è finita.

**Esempio 3: combinazioni nuove.** Parità e cassetti mescolati nella stessa
formula, o la stessa formula scritta con una codifica nuova (sezione 2). Ogni
volta che qualcuno inventa una codifica, nasce una famiglia che la
letteratura non copre ancora. Le famiglie sono infinite, la letteratura è
finita.

**Il teorema dietro.** Fissato un qualunque insieme di tecniche note (in gergo,
un sistema di prova), esistono formule insoddisfacibili senza prove corte in
quel sistema, a meno che NP = coNP (Cook e Reckhow, 1979). Quindi "quando
tutto sarà letteratura coprirà il 100%" equivale a dire NP = coNP. Non è
escluso da un teorema, ma è il problema aperto, non una previsione.

**Dove si può intervenire:** la letteratura cresce davvero, e i modelli la
usano bene (lo abbiamo visto). Il contributo realistico è **far crescere la
libreria più in fretta**: un modello che riconosce le famiglie note, un
normalizzatore che toglie le maschere note, un controllore che certifica.
Copre sempre più casi pratici, ma non tutti.

---

## 4. "Imparare classi semplici di funzioni romperebbe la crittografia"

**Che cosa vuol dire "imparare".** C'è una regola sconosciuta che a ogni
ingresso associa un SÌ o un NO. Ti vengono dati esempi: questo ingresso dà SÌ,
quest'altro NO. Devi produrre una regola che indovini la risposta anche su
ingressi nuovi. È quello che fa ogni sistema di apprendimento automatico,
compresi gli LLM.

**Che cos'è una "classe".** È l'insieme delle regole possibili. Per esempio:
"tutte le formule booleane con al più 1.000 simboli". Sono regole piccole,
semplici da scrivere.

**Il teorema di Kearns e Valiant (1994).** Non esiste un metodo efficiente che
impari tutte le formule booleane piccole dagli esempi, a meno di rompere la
crittografia a chiave pubblica. Il motivo, in parole semplici: dentro una
formula piccola si può nascondere un'operazione di decifrazione. Gli esempi
sono coppie "messaggio cifrato → un bit del messaggio in chiaro". Se tu
imparassi a indovinare quel bit su messaggi nuovi, avresti imparato a
decifrare senza chiave.

**Esempio.** Una serratura combinatoria: ti mostro molte combinazioni e ti
dico "apre" o "non apre". La regola è semplice ("apre solo con 4-8-1-5"), ma
dagli esempi non la ricavi se non provandole quasi tutte. La crittografia
costruisce apposta regole così: semplici da scrivere, impossibili da indovinare
dagli esempi.

**Dove si può intervenire:** qui non si interviene, si capisce un limite.
L'apprendimento funziona sui dati del mondo reale perché hanno regolarità
nascoste ma trovabili. Le istanze difficili di NP sono, o possono essere,
regolarità nascoste e introvabili.

---

## 5. Un sistema statistico che risolva SAT in tempo polinomiale: è una strada?

Si può provare come esperimento, e va detto subito che cosa può e non può
dare.

**Che cosa non può dare: una dimostrazione.** Un sistema addestrato, LLM o
qualunque combinazione di tecniche statistiche, è un programma. Anche se
risolvesse in fretta tutte le istanze provate, questo non dimostrerebbe che le
risolve tutte: le istanze sono infinite. Per dimostrare P = NP servirebbe una
prova matematica che quel programma è corretto e polinomiale su **ogni**
istanza. Un programma fatto di miliardi di pesi è il più difficile da
analizzare che esista.

**Che cosa sappiamo già prima di provare.** Per le sezioni 3 e 4, un sistema
del genere generalizzerà sulle famiglie strutturate e fallirà su quelle
casuali e crittografiche. La letteratura lo conferma: le reti per SAT
(NeuroSAT, 2019) risolvono istanze più grandi di quelle viste in
addestramento, ma restano molto meno efficaci dei solver classici. Gli usi
riusciti dell'apprendimento nei solver scelgono meglio la prossima variabile e
guadagnano un fattore costante, non un cambio di crescita.

**Che cosa si potrebbe fare davvero, se si volesse.** Un esperimento "per
uccidere": addestrare un'euristica di scelta (anche semplice, statistica)
sulle nostre famiglie, inserirla nel solver, e misurare come cresce la fatica
sulle casuali insoddisfacibili. Criterio di morte: se la crescita resta
esponenziale con la stessa base, la strada è chiusa per quella tecnica. Costo
medio, risultato prevedibile. Lo metterei dopo la pubblicazione, non prima.

---

## 6. L'intuizione umana dei cassetti è una regola sul dominio delle soluzioni

Esatto, ed è un punto importante. L'umano non prova le combinazioni: conta.
"Ogni piccione occupa un cassetto, ogni cassetto al più un piccione, quindi
piccioni ≤ cassetti; ma 8 > 7." È una regola sul dominio, e in matematica ha
un nome preciso: è una prova nel sistema dei **piani di taglio** (cutting
planes), che ragiona con disuguaglianze e somme. In quel sistema i cassetti
hanno una prova di circa n² passi (Cook, Coullard e Turán, 1987). Il nostro
pannello B, il "metodo che sa contare", è esattamente questo.

Quindi l'intuizione umana è **scegliere il sistema di prova giusto**: la
somma per i cassetti, la parità per Tseitin, la simmetria per le regine.

**Il limite.** Anche i piani di taglio hanno il loro muro: esistono formule
per cui ogni prova a disuguaglianze è esponenziale (Pudlák, 1997). È lo stesso
quadro del primo esperimento: ogni tipo di conoscenza batte il suo muro e
cade su quello di un altro.

**Dove si può intervenire:** un insieme di regole di dominio (contare,
sommare modulo 2, sfruttare le simmetrie) più un instradatore che sceglie
quale applicare. È il nostro instradatore, e sappiamo già dove si ferma:
sulle formule che non ricadono in nessuna regola nota.

---

## 7. La "percentuale" rivista: una formula qualsiasi che leghi conoscenza e riduzione

Giusta correzione: non serve una percentuale fissa, va bene qualunque
funzione, con e, π, la sezione aurea, un logaritmo. Ecco il conto rifatto in
generale.

Con n variabili e k(n) bit di conoscenza sulla soluzione, restano 2^(n − k(n))
possibilità. Il resto è polinomiale **se e solo se** n − k(n) è al più un
multiplo del logaritmo di n.

| Conoscenza k(n) | Bit sconosciuti | Possibilità rimaste | Polinomiale? |
|---|---|---|---|
| n / φ ≈ 0,618·n (sezione aurea) | 0,382·n | 2^(0,382·n) | no, esponenziale |
| n·(1 − 1/e) ≈ 0,632·n | 0,368·n | 2^(0,368·n) | no, esponenziale |
| n − √n | √n | 2^√n | no (sub-esponenziale, ma cresce più di ogni polinomio) |
| n − (log₂ n)² | (log₂ n)² | n^(log₂ n) | no (quasi-polinomiale) |
| n − π·log₂ n | π·log₂ n | n^π ≈ n^3,14 | **sì** |
| n − log₂ n | log₂ n | n | **sì** |

Quindi la formula che cerchi esiste ed è unica nella forma: **la conoscenza
deve crescere come n meno un logaritmo.** Qualunque legge in cui la parte
sconosciuta cresce più del logaritmo (anche √n) lascia un costo più che
polinomiale.

Ma c'è un secondo modo di misurare la conoscenza, ed è quello della sezione 6.
Una **regola** (contare) non è fatta di bit sulla soluzione: è un modo di
ragionare che vale per tutte le istanze. Con le regole la misura giusta non è
"quanti bit so" ma "quanto è lunga la prova più corta nel sistema che
conosco". Questa misura esiste e si chiama **complessità delle prove**. È lì
che la tua formula prende la sua forma matematica vera.

---

## 8. Una stringa di milioni di bit non avrà pattern da sostituire con simboli?

Per i dati reali sì, ed è quello che fanno zip e gli LLM. Per i dati casuali
no, e si può dimostrare. Questa dimostrazione è il principio dei cassetti.

**Il conto.** Le stringhe di n bit sono 2ⁿ. Le descrizioni più corte di n bit
sono 1 + 2 + 4 + ... + 2^(n−1) = 2ⁿ − 1, una in meno. Quindi almeno una
stringa non si comprime affatto. Più in generale, al massimo una stringa su
2^k si può accorciare di k bit:

| Accorciare di almeno | Frazione massima di stringhe che ci riescono |
|---|---|
| 10 bit | 1 su 1.024 |
| 20 bit | 1 su 1.048.576 |
| 100 bit | 1 su 10³⁰ |

**I simboli non aiutano.** Associare un simbolo a una sequenza ripetuta fa
risparmiare solo se quella sequenza compare **più spesso del caso**. In una
stringa casuale ogni sequenza compare esattamente quanto ci si aspetta per
caso, e il costo del dizionario annulla il guadagno.

**L'esperimento** (un milione di bit, tre compressori; sotto 1 vuol dire che
il file si accorcia):

| Dati | zlib | lzma | bz2 |
|---|---|---|---|
| Casuali veri | 1,000 | 1,001 | 1,008 |
| Pseudo-casuali (programma + seme di 4 byte) | 1,000 | 1,001 | 1,007 |
| Testo del nostro articolo | 0,058 | 0,049 | 0,080 |
| Una coppia di byte ripetuta | 0,001 | 0,001 | 0,000 |

I dati casuali **crescono** quando li si comprime. Il testo scende al 5%.

**Il punto più interessante è la seconda riga.** I dati pseudo-casuali hanno
una descrizione brevissima: "il generatore di Python con seme 42". Quella
descrizione esiste. Ma nessun compressore la trova, e trovarla vorrebbe dire
risalire al seme, che è quello che fa un attaccante contro un cifrario. Ci
sono quindi due tipi di "incomprimibile":

- **casuale vero**: la descrizione breve non esiste. Lo dice il conto qui
  sopra;
- **pseudo-casuale**: la descrizione breve esiste, ma è difficile da trovare.
  È qui che vivono la crittografia e la meta-complessità.

**"Lo si impara una volta e poi diventa conoscenza generalizzata?"** Un
compressore imparato, per quanto bravo, è un programma fisso e obbedisce allo
stesso conto: comprime al più una frazione minuscola delle stringhe. Può
specializzarsi sulle stringhe che hanno una struttura trovabile (il testo, le
immagini), e lì è utilissimo. Non può farlo su tutte.

---

## 9. La crittografia: "difficile non vuol dire impossibile, con più potenza crolla"

Qui c'è un punto che cambia tutta la lettura, ed è lo stesso di tutto il
nostro lavoro: **la differenza tra polinomiale ed esponenziale.**

**Più potenza non basta, per un motivo di scala.** Per una chiave di 128 bit
un attacco a forza bruta deve provare 2¹²⁸ ≈ 3,4 × 10³⁸ chiavi. Con un
miliardo di supercomputer da 10¹⁸ operazioni al secondo servirebbero circa
undicimila anni. Ma la differenza vera è un'altra: se i computer diventano
mille volte più veloci, a chi difende basta allungare la chiave di 10 bit, e
il suo lavoro cresce di pochissimo. Quello dell'attaccante cresce invece di
mille volte. La gara è truccata a favore di chi difende, **purché il problema
sia davvero esponenziale per chi attacca**.

**I computer quantistici.** Rompono alcuni sistemi specifici, RSA e le curve
ellittiche, perché quei sistemi hanno una struttura (un periodo nascosto) che
l'algoritmo di Shor sfrutta. Per questo nel 2024 sono stati pubblicati i nuovi
standard "post-quantistici" (FIPS 203, 204 e 205), basati su problemi per cui
non si conosce un attacco quantistico. Sui cifrari simmetrici il quantistico
guadagna solo una radice quadrata (Grover): una chiave di 256 bit resta forte
quanto una di 128 contro un computer classico. Quindi il quantistico cambia
**quali** sistemi usare, non se la crittografia è possibile.

**Le password.** Sono cadute per un motivo diverso: le persone scelgono
password comprimibili ("mario1980" ha una descrizione breve: nome più anno).
È esattamente Kolmogorov. Una password casuale di 20 caratteri non si indovina
con nessuna potenza prevedibile.

**Perché il risultato di Liu e Pass conta, senza sensazionalismo.** Non dice
"la crittografia si romperà quando avremo computer più potenti". Dice una cosa
più forte e più precisa: **esiste almeno un sistema crittografico sicuro, per
chiavi abbastanza lunghe, se e solo se trovare la descrizione breve è
difficile in media.** Prima del 2020 si sapeva solo una delle due direzioni.
Se un giorno si scoprisse un algoritmo polinomiale per comprimere al massimo
(che è una scoperta di conoscenza, non di potenza), allora **nessuna** lunghezza
di chiave basterebbe più, per nessun sistema. È questa la differenza con il
problema delle password.

**Sulla tua frase "esiste una descrizione breve".** È vero, ed è proprio la
definizione: per i dati pseudo-casuali una descrizione breve esiste sempre (il
seme). La domanda non è se esiste, ma **quanto costa trovarla**. È la stessa
situazione di SAT: la soluzione esiste ed è corta, il problema è trovarla. Più
potenza di calcolo sposta le costanti. Solo una conoscenza nuova, cioè un
algoritmo nuovo, cambierebbe la crescita, e sarebbe la risposta a P vs NP.

---

## 10. MCSP: cambiare sistema di riferimento, scomporre in blocchi "primi"

La riflessione ha tre parti, e ognuna ha una risposta precisa.

**"I blocchi primi a cui ridurre tutto": esistono già.** La porta NAND da sola
basta a costruire qualunque circuito: è un "primo" universale, nel senso che
ogni funzione si scompone in NAND. Anche l'idea di semplificare i rami di un
circuito esiste ed è un'industria: le mappe di Karnaugh, l'algoritmo di
Quine e McCluskey, i programmi di sintesi logica (Espresso, ABC) che
progettano i chip. Quindi il problema non è se una funzione si scompone in
blocchi, perché si scompone sempre. Il problema è **quanti blocchi servono**.

**"Non credo si possa ottenere una sequenza di porte non riducibile": qui il
conto dice il contrario, ed è di nuovo il principio dei cassetti.** Contiamo,
con 20 ingressi:

| | Quante sono |
|---|---|
| Funzioni booleane di 20 ingressi | 2^(2²⁰), un numero con 315.653 cifre |
| Circuiti con al più 1.000 porte | al più un numero con 7.221 cifre |

I circuiti piccoli sono infinitamente meno delle funzioni. Quindi quasi tutte
le funzioni di 20 ingressi richiedono molto più di 1.000 porte, per quanto le
si semplifichi. Il teorema generale è di Shannon (1949): quasi tutte le
funzioni di n ingressi richiedono circa 2ⁿ/n porte, e Lupanov ha mostrato che
quel numero basta sempre. Un circuito minimo è, per definizione, non
riducibile. Nel nostro esperimento lo si vede già con 4 ingressi: alcune
funzioni richiedono 7 porte o più, e nessuna semplificazione le accorcia.

Perché allora l'intuizione dice che "si semplifica sempre"? Per lo stesso
motivo per cui zip comprime sempre i testi: **le funzioni che scriviamo noi
hanno struttura**. Somme, confronti, controlli. Quelle si semplificano. Le
funzioni prese a caso no, e sono la stragrande maggioranza.

**Il vero muro: sappiamo che le funzioni difficili esistono, ma non sappiamo
indicarne una.** Il conto dice che quasi tutte sono difficili, ma non dice
quale. Dimostrare che una funzione **precisa**, scelta tra quelle in NP,
richiede molte porte è il problema dei limiti inferiori. Il miglior risultato
pubblicato oggi, per circuiti generali, è circa 3,1·n porte (Li e Yang, 2022).
Non 2ⁿ, non n²: tre volte n. Il metodo usato si chiama **eliminazione delle
porte** ed è proprio la tua idea della scomposizione all'indietro: si fissa un
ingresso, si guarda quali porte diventano inutili, si toglie, e si ripete.
Funziona, ma ogni passo elimina poche porte, ed è per questo che arriva solo
a pochi n.

**"Cambiare sistema di riferimento" e le analogie con la natura.** Anche
questa strada è stata percorsa:

- **algebra al posto della logica**: vedere le porte come polinomi su numeri
  modulo 2 o modulo 3. Ha dato i limiti inferiori più forti per alcune classi
  ristrette di circuiti (Razborov e Smolensky, anni '80);
- **sistemi fisici**: qualunque sistema naturale che calcola, se segue la
  fisica classica, è simulabile da un circuito con un costo al più
  polinomiale. Cambiare il sistema fisico non cambia la difficoltà di fondo.
  Il caso quantistico è diverso solo per alcuni problemi strutturati.

**La barriera che riguarda proprio questo tipo di idee: le prove naturali.**
Razborov e Rudich (1994, premio Gödel 2007) hanno dimostrato una cosa
spiazzante. Se un metodo per dimostrare che una funzione è difficile si basa
su una proprietà facile da controllare e vera per una buona parte delle
funzioni, quel metodo non può dimostrare limiti forti, a meno che la
crittografia non esista. Il motivo: un metodo del genere saprebbe distinguere
le funzioni pseudo-casuali da quelle casuali vere, e quindi romperebbe i
generatori pseudo-casuali. "Cercare blocchi ricorrenti", "riconoscere
sottostrutture", "misurare quanto si semplifica" sono quasi sempre proprietà
naturali in questo senso. Quindi la tua idea non è sbagliata: è nella
categoria di idee che hanno una barriera dimostrata davanti.

**Dove si può intervenire:**
- sul piano pratico, la sintesi logica è un campo vivo e utile: trovare
  circuiti più piccoli per funzioni reali, con SAT e con l'apprendimento.
  Il nostro `mcsp.py` è un piccolo banco di prova per questo;
- sul piano della teoria, la strada che aggira le prove naturali è quella
  di Williams (2011): usare **algoritmi** un po' più veloci della forza
  bruta per dimostrare limiti inferiori. È nella mappa tra le linee
  promettenti, ed è l'esempio più chiaro di "cambiare sistema di
  riferimento" che ha funzionato davvero.

---

## 11. Uscire dagli schemi con la serratura: suoni, sensori, chi l'ha costruita

L'idea: alla serratura combinatoria si aggiungono dimensioni di conoscenza.
Chi l'ha costruita aveva dei vincoli; il meccanismo fa rumori; si può bussare,
ascoltare, guardare dentro con sensori. Non è giocare sporco: è allargare il
dominio della conoscenza.

**Hai ragione, e funziona davvero: è così che la crittografia viene rotta
nella pratica.** Ha anche un nome, **attacchi a canale laterale**, ed è un
settore intero della sicurezza. Alcuni esempi reali:

| Che cosa si "ascolta" | Esempio reale |
|---|---|
| Il tempo che il calcolo impiega | Kocher, 1996: chiavi RSA ricavate misurando quanto ci mette la decifrazione |
| Il consumo di corrente | Kocher, Jaffe e Jun, 1999: analisi differenziale della potenza sulle smart card |
| Il **suono** del computer | Genkin, Shamir e Tromer, 2013: chiavi RSA da 4096 bit estratte in meno di un'ora con un microfono, anche un telefono appoggiato vicino al portatile |
| Le onde radio | Gli stessi autori, 2015: chiavi estratte con un ricevitore radio economico |
| **Come è stata costruita la chiave** | ROCA, 2017: le chiavi RSA generate da certi chip Infineon avevano una struttura nei numeri primi che le rendeva fattorizzabili |
| **I vincoli di chi l'ha costruita** | Debian, 2008: per un errore la generazione delle chiavi usava pochissima casualità, e le chiavi possibili erano poche decine di migliaia |
| Le abitudini umane | le password scelte dalle persone, come in sezione 9 |

Ognuno di questi è esattamente la tua serratura: invece di provare le
combinazioni, si raccoglie conoscenza da un'altra dimensione, fisica o umana,
e il dominio crolla.

**Perché questo non tocca P vs NP, e conviene capirlo bene.** Un attacco a
canale laterale non risolve il problema matematico più in fretta: **cambia
problema**. Non chiede più "data l'uscita della funzione, trova la chiave", ma
"dato questo apparecchio fisico che calcola la funzione, o questo processo che
ha generato la chiave, ricava la chiave". Il secondo problema ha più
informazione a disposizione: il suono, il tempo, la struttura della
generazione.

P vs NP riguarda il primo problema, nella sua forma più pura. Una formula SAT
scritta su un foglio non fa rumore, non consuma corrente, non è stata
costruita da qualcuno con delle abitudini. Ci sono solo i simboli. Una chiave
scelta davvero a caso non ha vincoli di costruzione da sfruttare.

**La risposta dei crittografi conferma il punto.** Dopo ogni attacco di questo
tipo, la difesa non è stata cambiare la matematica ma chiudere il canale:
programmi che impiegano sempre lo stesso tempo, calcoli "mascherati" che non
fanno trapelare i bit nel consumo, generatori di casualità migliori. Gli
autori dell'attacco acustico hanno rilasciato le contromisure insieme
all'articolo. Una volta chiuso il canale, si torna al problema matematico, e
quello resiste.

**Dove si può intervenire.** Su due piani, entrambi reali:

- **in sicurezza**, è uno dei campi più vivi e utili: cercare canali
  laterali in apparecchi reali (dispositivi IoT, carte, serrature
  elettroniche) è lavoro concreto, e la tua intuizione "ampliare i sensori
  per ampliare la conoscenza" è esattamente il metodo. Si fa con
  autorizzazione, su apparecchi propri o in programmi di ricerca sulla
  sicurezza;
- **nella risoluzione pratica di problemi**, l'equivalente è: non guardare
  solo la formula, ma **chi l'ha generata e come**. Le istanze industriali
  vengono da progettisti con abitudini (codifiche ricorrenti, strutture
  modulari), e la libreria di normalizzatori della sezione 2 sfrutta
  proprio questo: conoscenza su come la formula è stata scritta.

In una riga: **allargare il dominio della conoscenza funziona sempre sulle
istanze che vengono dal mondo reale, perché il mondo reale lascia tracce.
P vs NP chiede che cosa succede quando le tracce non ci sono.**

---

## 12. "I numeri casuali non esistono, esistono solo sequenze che non sappiamo decifrare"

Il dubbio ha tre livelli, e la risposta cambia a seconda del livello.

**Primo livello: i numeri "casuali" dei programmi. Hai ragione.** Sono
pseudo-casuali: un algoritmo deterministico che parte da un seme. Chi conosce
l'algoritmo e lo stato li prevede tutti. Lo abbiamo verificato: il generatore
di Python (Mersenne Twister) ha uno stato interno di 624 numeri. Osservando 624
numeri prodotti, ho ricostruito lo stato e **previsto correttamente i 1.000
numeri successivi su 1.000**, senza conoscere il seme. Per questo Python
avverte di non usare quel generatore per password o chiavi.

**Secondo livello: la casualità "vera" dei computer viene dalla fisica.** Il
sistema operativo, quando servono numeri per la crittografia, raccoglie
rumore fisico: i tempi esatti degli eventi hardware, e nei processori moderni
un generatore basato sul rumore termico dei circuiti. Il rumore classico è
deterministico in linea di principio: dipende da condizioni iniziali che non
conosciamo. Anche qui il tuo argomento regge: è "casuale" perché dipende da
moltissima informazione nascosta.

**Terzo livello: la fisica quantistica.** Qui c'è un fatto sperimentale che va
contro l'idea che dietro ci sia sempre qualcosa di nascosto e prevedibile. Gli
esperimenti sulle disuguaglianze di Bell (premio Nobel 2022 ad Aspect, Clauser
e Zeilinger) mostrano che nessuna teoria con "variabili nascoste locali" può
spiegare i risultati delle misure su particelle entangled. Restano possibili
teorie non locali o il "superdeterminismo", ma sono posizioni di minoranza e
difficili da mettere alla prova. Su questa base esistono generatori di numeri
la cui casualità è certificata dalla violazione delle disuguaglianze di Bell.
Quindi "il caso non esiste" è una posizione filosofica che la logica non
esclude, ma la versione più naturale (c'è un meccanismo nascosto locale che,
conosciuto, li prevede) è esclusa dagli esperimenti.

**Il punto che conta per noi: la matematica non dipende da come la pensi.**
Il conto della sezione 8 non parla di fisica. Dice: tra tutte le stringhe di n
bit, quasi tutte non hanno una descrizione breve. È una proprietà delle
stringhe come oggetti matematici, comunque siano state prodotte. E anche in un
universo deterministico una stringa prodotta da un processo che dipende da
moltissima informazione nascosta ha una descrizione lunga, perché quella
informazione va scritta tutta. **Deterministico non vuol dire comprimibile.**

**E qui la tua intuizione coincide con l'informatica moderna.** Da Blum, Micali
e Yao, all'inizio degli anni '80, la casualità in informatica si definisce
proprio come dici tu: **relativa all'osservatore**. Una sequenza è
pseudo-casuale se nessun algoritmo efficiente la distingue da una casuale vera.
Non conta se dietro c'è un seme, perché c'è sempre. Conta se chi osserva ha la
conoscenza e il tempo per trovarlo. "Sequenze che non sappiamo ancora
decifrare" è la definizione esatta di pseudo-casuale, e la domanda se
esistano generatori che nessun algoritmo efficiente saprà mai decifrare è
ancora una volta la domanda sulle funzioni a senso unico, cioè la
meta-complessità.

---

## 13. Modellare il generatore invece di provare le combinazioni

L'idea: non fare miliardi di tentativi per trovare una chiave, ma capire
come la chiave viene **generata**, fino al comportamento fisico dei
transistor, e ricavare una formula che preveda il risultato.

**È la strada giusta, ed è quella che funziona davvero.** Tutti i casi reali
in cui la crittografia è stata rotta su larga scala sono di questo tipo, non
di forza bruta. L'abbiamo visto nella sezione 11: Debian 2008 (il generatore
usava pochissima casualità, quindi le chiavi possibili erano poche decine di
migliaia) e ROCA 2017 (i numeri primi generati da certi chip avevano una
struttura matematica riconoscibile). Nessuno dei due attacchi ha provato
combinazioni: entrambi hanno capito il processo di generazione. La difesa,
infatti, non è stata allungare le chiavi ma correggere il generatore.

**Dove si ferma, e perché.** Bisogna distinguere due strati.

**Il primo strato, i generatori dei programmi, cade.** Sono algoritmi
deterministici e lo abbiamo misurato: osservando 624 numeri del generatore di
Python ne abbiamo previsti correttamente i 1.000 successivi. Qui la tua idea
funziona al 100%, e infatti nessun sistema serio usa quei generatori per le
chiavi.

**Il secondo strato è diverso, per una ragione di quantità.** I sistemi
operativi costruiscono le chiavi da rumore fisico: i tempi esatti degli
eventi hardware, il rumore termico dei circuiti. Ho misurato quanta
informazione imprevedibile c'è in una sorgente di quel tipo: il byte basso
del contatore ad alta risoluzione porta circa **6 bit di incertezza su 8**.
Per una chiave da 256 bit bastano quindi una quarantina di campioni
indipendenti.

Il punto è che quei campioni non sono una formula: sono quaranta misure
diverse di stati fisici diversi, presi in momenti diversi. Per prevederli
dovresti conoscere lo stato fisico completo della macchina in quaranta
istanti, al nanosecondo. Non è una conoscenza che si ricava da un modello
generale del funzionamento dei transistor: è informazione specifica di quella
macchina in quel momento. **Un modello del comportamento fisico ti dice come
funziona la sorgente, non quale valore ha prodotto.** È la differenza tra
sapere come funziona un dado e sapere che numero è uscito.

E c'è un'asimmetria che chiude la partita in pratica: il generatore del
sistema rimescola continuamente lo stato e non espone mai i numeri grezzi.
Mentre il Mersenne Twister ti mostra la sua uscita e ha uno stato fisso di
19.937 bit, qui non c'è una sequenza osservabile da cui risalire.

**Che cosa resta vero della tua idea, e vale.** Due cose:

1. **I generatori si rompono per difetti, non per forza bruta.** Cercare
   difetti nel processo di generazione è il modo realistico, e il settore che
   se ne occupa è vivo. Si lavora su apparecchi propri o in programmi di
   ricerca autorizzati.
2. **La conoscenza del processo vale più della potenza di calcolo.** È lo
   stesso principio che attraversa tutto il progetto: nessun aumento di
   potenza batte un cambio di conoscenza. Solo che, in questo caso, la
   conoscenza necessaria è specifica di ogni esecuzione e non si generalizza
   in una formula.

**Il collegamento con P vs NP.** Se esistesse un modo generale di prevedere
qualunque generatore pseudo-casuale, non esisterebbero le funzioni a senso
unico, e per il risultato di Liu e Pass questo equivarrebbe a dire che
trovare la descrizione più breve è facile in media. Quindi la tua idea, nella
sua forma più ambiziosa, è di nuovo la stessa domanda: non un modo per
aggirare P vs NP, ma un altro modo di formularlo.

---

## Riepilogo: dove si può intervenire

| Domanda | Si può intervenire? | Come |
|---|---|---|
| Cambio di scrittura | sì, in parte | libreria di normalizzatori: 4 riscritture su 7 già superate, con certificato |
| Portare tutto in letteratura | no al 100%, sì per crescere | modello che riconosce + normalizzatore + controllore |
| Imparare classi semplici | no | è un limite: collegato alla crittografia |
| Sistema statistico per SAT | come esperimento, non come prova | euristica imparata, criterio di morte sulle casuali |
| Regole di dominio come l'umano | sì, già fatto | instradatore con regole (contare, parità, simmetria) |
| Formula conoscenza-riduzione | sì, ed è già scritta | n meno un logaritmo; con le regole, complessità delle prove |
| Comprimere stringhe casuali | no | lo vieta il principio dei cassetti |
| "Il caso non esiste" | in parte | vero per i generatori dei programmi (previsti 1.000 numeri su 1.000); la matematica dell'incomprimibilità non dipende dalla fisica |
| Crittografia e potenza di calcolo | non serve | la potenza sposta le costanti, solo un algoritmo nuovo cambierebbe le cose |
| Canali laterali (suono, tempo, costruzione) | sì, nel mondo reale | sicurezza con autorizzazione; per le formule, sfruttare come sono state scritte |
| Modellare il generatore invece di provare | sì sui generatori dei programmi, no sul rumore fisico | i difetti di generazione sono il modo realistico; il rumore fisico richiede informazione specifica di ogni esecuzione, non una formula |
| Blocchi primi e semplificazione dei circuiti | sì in pratica, con una barriera in teoria | sintesi logica; per i limiti inferiori, la via di Williams che aggira le prove naturali |
