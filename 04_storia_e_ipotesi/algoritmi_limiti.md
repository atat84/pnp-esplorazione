# Algoritmi che danno limiti inferiori: preparazione completa

Aggiornato il 29 dicembre 2026. Scritto per metterti in condizione di
formulare ipotesi su questa strada. Nessuna formula, molte analogie. Alla
fine ci sono sei ipotesi già abbozzate, ognuna con il suo criterio di morte,
da cui partire per inventarne altre.

---

## 1. Il problema, in una frase

Per dimostrare P ≠ NP bisogna far vedere che un problema di NP **non si può**
calcolare con un circuito piccolo. Dimostrare che qualcosa non si può fare è
molto più difficile che farla, e infatti il miglior risultato pubblicato per
i circuiti generali è fermo a circa 3,1 porte per variabile. Serve
superpolinomiale, cioè qualcosa di incommensurabilmente più grande.

Questa strada dice: **smetti di cercare di dimostrare l'impossibilità. Scrivi
invece un algoritmo.**

---

## 2. L'idea capovolta, con un'analogia

Sembra assurdo: come fa un algoritmo *veloce* a dimostrare che qualcosa è
*lento*? L'analogia dei libri lo spiega bene.

**Tre pezzi.**

**Primo pezzo, la certezza di base.** Esiste una legge dimostrata, e sta in
piedi da sessant'anni: *con più tempo si riesce a fare strettamente di più*.
Chiamiamola la legge del tempo. Nella nostra analogia: **certi libri
richiedono un giorno intero per essere letti, e non c'è modo di leggerli in
un minuto.**

**Secondo pezzo, l'ipotesi da smontare.** Supponiamo, per assurdo, che i
circuiti piccoli siano potentissimi: che ogni problema difficile si possa
calcolare con un circuito piccolo. Nella analogia: **supponiamo che ogni
libro, per quanto lungo, si possa comprimere in un file minuscolo.**

C'è un teorema vero che fa proprio questo passaggio, e si chiama "lemma dei
testimoni facili": se i circuiti piccoli fossero così potenti, allora anche
le *soluzioni* dei problemi si lascerebbero comprimere in circuiti piccoli.
Non solo i problemi: anche le risposte.

**Terzo pezzo, l'algoritmo.** Adesso arriva il tuo contributo: scrivi un
programma che **legge i file compressi più in fretta di quanto ci metterebbe
a leggere il libro intero**. Non serve che sia molto più veloce. Basta
pochissimo, anche solo un soffio.

**La contraddizione.** Metti insieme i tre pezzi. Ogni libro si comprime
(secondo pezzo). Tu leggi i file compressi in fretta (terzo pezzo). Quindi
leggi qualunque libro in fretta. Ma la legge del tempo dice che certi libri
richiedono un giorno (primo pezzo). Assurdo.

Quindi il secondo pezzo è falso: **non è vero che ogni libro si comprime.**
Cioè: esistono problemi che i circuiti piccoli non sanno calcolare. Hai
dimostrato un limite inferiore, scrivendo un algoritmo.

> **La frase da ricordare:** un algoritmo veloce per controllare una famiglia
> di circuiti dimostra che quella famiglia non è onnipotente. Perché se lo
> fosse, il tuo algoritmo andrebbe troppo veloce, e troppo veloce è vietato
> per legge.

---

## 3. Che cosa deve fare l'algoritmo, in concreto

Il problema che l'algoritmo deve risolvere si chiama **soddisfacibilità di
circuito**: ti do un circuito, dimmi se esiste un modo di accendere gli
interruttori d'ingresso che fa uscire "sì".

Con n interruttori, la forza bruta prova tutte le 2ⁿ combinazioni. Il tuo
algoritmo deve fare **appena meglio**: non 2ⁿ, ma qualcosa come 2ⁿ diviso per
un fattore che cresce. Non serve un miracolo. Serve un soffio.

È questo il punto che rende la strada attraente per chi ragiona da
programmatore: **l'obiettivo è scrivere codice più furbo, non dimostrare
un'impossibilità.**

---

## 4. Dove ha funzionato davvero: i circuiti ACC

Nel 2011 Ryan Williams ha fatto esattamente questo, per una famiglia precisa
di circuiti chiamata **ACC**.

**Che cosa sono i circuiti ACC, con l'analogia del comitato.** Immagina una
decisione presa da un comitato organizzato su pochi livelli fissi (due, tre,
quattro: un numero che non cresce). Ogni membro può:

- dire sì se **tutti** quelli sotto di lui dicono sì (porta E);
- dire sì se **almeno uno** dice sì (porta O);
- dire il contrario di quello che gli arriva (porta NON);
- e in più, la caratteristica che dà il nome alla famiglia: **contare i sì e
  dire se il totale è divisibile per 6** (o per 7, o per un altro numero
  fissato). È la porta "modulo".

Pochi livelli, molti membri per livello, e la capacità di contare a modulo.
Sembra poco, ma per decenni nessuno è riuscito a dimostrare che un comitato
così non potesse calcolare qualcosa.

**Perché per ACC l'algoritmo si riesce a scrivere.** Due trucchi, uno dietro
l'altro.

*Primo trucco: tutti i moduli si possono appiattire.* C'è un teorema di Yao,
Beigel e Tarui: qualunque comitato ACC si può riscrivere come un comitato di
**due soli livelli**. Sotto, una somma pesata; sopra, un unico contabile che
guarda il totale e decide. Il comitato diventa più grande, ma molto più
semplice di forma. Nell'analogia: invece di una gerarchia a più livelli, un
unico modulo da compilare e un unico contabile che conta i moduli.

*Secondo trucco: contare i moduli tutti insieme.* Una volta che la forma è
quella, non devi più valutare il circuito una combinazione alla volta. Puoi
valutarlo **su tutte le 2ⁿ combinazioni in un colpo solo**, con un costo che
è circa 2ⁿ più la dimensione del circuito, invece di 2ⁿ moltiplicato per la
dimensione. La differenza tra più e per è tutto. Il motore di questo passaggio
è la moltiplicazione veloce di matrici rettangolari, cioè la stessa
tecnologia che si usa per far andare veloce l'algebra lineare.

Nell'analogia: non chiedi a un milione di persone una domanda alla volta.
Distribuisci un modulo a tutti e conti i moduli una volta sola.

**Il risultato.** Quel guadagno piccolo basta a far scattare la
contraddizione del capitolo 2. Williams ha dimostrato che esiste un problema
(in una classe chiamata NEXP, i problemi con tempo esponenziale e verifica)
che **nessun comitato ACC di taglia polinomiale può calcolare**. Era il primo
limite inferiore nuovo per quella classe dopo decenni.

---

## 5. Che cosa è successo dopo: la strada si è mossa

Non è un risultato isolato del 2011. La tecnica ha continuato a produrre, e
questo è importante da sapere, perché significa che la leva funziona.

| Anno | Chi | Che cosa ha aggiunto |
|---|---|---|
| 2011 | Williams | Il primo risultato: esiste un problema in NEXP che i comitati ACC non calcolano. |
| 2018 | Murray e Williams | Lo stesso, ma per una classe **molto più vicina a NP** (chiamata NQP, tempo quasi-polinomiale non deterministico). Questo è il salto più importante: si è avvicinato il bersaglio. |
| 2019 | Chen | Non solo "esiste un problema che non sanno calcolare", ma "non lo sanno nemmeno **indovinare meglio che tirando a caso**". |
| 2020 | Chen, Lyu e Williams | Da "il limite vale per infinite taglie" a "vale **per quasi tutte** le taglie". Sembra un dettaglio, non lo è: un limite che vale solo ogni tanto è molto più debole. |
| 2022 | Chen | Limite spinto a circuiti di taglia molto più grande. |

**Che cosa leggere in questa tabella.** In undici anni il risultato è stato
rafforzato in tre direzioni diverse: bersaglio più vicino a NP, difficoltà
anche in media, validità quasi ovunque. **Nessuna di queste richiedeva un'idea
completamente nuova: tutte hanno migliorato pezzi del meccanismo.** È un campo
che si muove.

---

## 6. Dove si è fermata, e perché: il muro delle soglie

Il passo successivo naturale è salire di una famiglia: dai comitati ACC ai
comitati con **porte a soglia**.

**Che cos'è una porta a soglia, con l'analogia.** Il membro del comitato dice
sì se **almeno 40 dei suoi 100 sottoposti** dicono sì. Non "tutti", non
"almeno uno", non "divisibile per 6": **almeno quaranta**. In più può dare
peso diverso a persone diverse: il voto di uno conta tre, quello di un altro
conta uno.

Questa famiglia si chiama TC, e il motivo per cui è il bersaglio giusto è
semplice: **è esattamente il modo in cui funziona una rete neurale.** Un
neurone artificiale somma gli ingressi con dei pesi e si accende se supera
una soglia. Dimostrare un limite inferiore per questi circuiti vorrebbe dire
dimostrare che certe cose non si possono calcolare con una rete neurale poco
profonda, per quanto larga.

**Perché l'algoritmo non si riesce a scrivere.** Il primo trucco del capitolo
4 non funziona. Per i comitati ACC esiste il teorema che li appiattisce in due
livelli. **Per i comitati a soglia un teorema analogo non è noto.** Senza la
forma appiattita, non c'è modo di contare i moduli tutti insieme, e senza quel
conteggio non c'è il guadagno, e senza il guadagno non c'è la contraddizione.

È un muro preciso, e questa è una buona notizia: sappiamo esattamente quale
pezzo manca. Williams stesso lo ha scritto in chiaro: *basterebbe un
miglioramento molto piccolo degli algoritmi per la soddisfacibilità dei
circuiti a soglia per ottenere i limiti inferiori per TC*.

---

## 7. Che cosa è già stato provato sulle soglie, e come è andata

Non è che nessuno ci abbia provato. Ecco i risultati veri, con il loro limite.

| Tentativo | Che cosa si ottiene | Perché non basta |
|---|---|---|
| **Comitati a due livelli con pochi collegamenti** (Impagliazzo, Paturi, Schneider, 2013) | Un algoritmo che batte la forza bruta, se il numero totale di collegamenti è **lineare** nel numero di interruttori. | Serve per circuiti di taglia polinomiale, dove i collegamenti sono molti di più. Il metodo vive sulla scarsità: pochi fili, quindi poche cose da controllare. |
| **Più livelli, collegamenti un po' più che lineari** (Chen, Santhanam, Srinivasan, 2018) | Estende il risultato a profondità qualsiasi, con collegamenti fino a n elevato a 1 virgola qualcosa. | Stesso problema: appena i collegamenti crescono, il guadagno sparisce. |
| **Spingere oltre il caso a due livelli** | | Si sa che **non si può**, sotto un'ipotesi molto creduta (chiamata SETH): per i comitati a due livelli con più collegamenti che lineari, un algoritmo con guadagno costante non esiste. |

**Che cosa ci dice questa tabella.** Il lavoro fatto sfrutta sempre la stessa
leva: **la scarsità dei collegamenti**. Funziona finché i fili sono pochi.
Quando i fili sono tanti, la leva non c'è più, e per il caso più semplice si
sa che non ci sarà mai in quella forma.

Quindi **non serve spingere più forte sulla stessa leva. Serve una leva
diversa.** Questo è il punto da cui partire per formulare ipotesi.

---

## 8. Le barriere: perché questa strada è speciale

Per dimostrare P ≠ NP esistono tre barriere dimostrate, cioè tre teoremi che
dicono "i metodi di questo tipo non possono funzionare, smettete di provarci".

| Barriera | Anno | Che cosa vieta, in parole semplici |
|---|---|---|
| Relativizzazione | 1975 | I metodi che continuano a funzionare anche se dai a tutti un aiutante magico uguale. Un metodo del genere non può distinguere i due casi. |
| Prove naturali | 1994 | I metodi basati su una proprietà facile da controllare e vera per molte funzioni. Se esistesse un metodo così, cadrebbe la crittografia. |
| Algebrizzazione | 2008 | Una versione più forte della prima, che chiude anche i metodi algebrici usati negli anni '90. |

**La cosa importante: questa strada schiva tutte e tre.** È l'unica famiglia
di tecniche note che ci riesce. È il motivo per cui è la più promettente.

**Ha però una sua fragilità**, ed è utile conoscerla: tutti gli algoritmi
veloci noti per la soddisfacibilità **smettono di funzionare se aggiungi un
aiutante magico al circuito**. Questo da un lato è ciò che permette di
schivare la prima barriera, dall'altro dice che la tecnica è delicata: poggia
su proprietà concrete e specifiche dei circuiti, non su principi generali.
Se qualcuno trovasse un modo di rendere gli algoritmi "robusti", probabilmente
li renderebbe anche inutilizzabili per questo scopo.

---

## 9. Che cosa serve esattamente per il prossimo passo

Riassunto operativo, perché è su questo che si costruiscono le ipotesi:

> **Serve un algoritmo che, dato un circuito a soglie di profondità costante e
> taglia polinomiale, decida se esiste un ingresso che lo accende, in tempo
> 2ⁿ diviso per un fattore che cresce con n. Anche un fattore piccolo basta.**

Due sotto-obiettivi più modesti, che sarebbero comunque risultati veri:

- lo stesso, ma solo per **due livelli di soglie** (soglia sopra soglia), con
  collegamenti in numero qualsiasi. Si sa che darebbe limiti inferiori
  superpolinomiali per quella classe;
- oppure, un teorema di **appiattimento** per le soglie, analogo a quello che
  esiste per i moduli. Anche solo parziale, anche solo per due livelli.

Il secondo è il vero collo di bottiglia. Se cade quello, l'algoritmo viene
dietro.

---

## 10. Sei ipotesi da cui partire

Queste non sono mie proposte da seguire alla cieca: sono **punti di appoggio
per inventarne altre**. Ognuna ha il criterio di morte scritto prima, come
nel nostro metodo.

### Ipotesi A. Cercare l'appiattimento con i polinomi approssimati

**L'idea.** Il trucco che appiattisce i comitati ACC trasforma il circuito in
un polinomio. Per le soglie esiste un filone che rappresenta una porta a
soglia con un **polinomio approssimato di grado basso**: non esatto, ma giusto
quasi sempre. Se l'approssimazione fosse abbastanza buona, forse basterebbe:
l'algoritmo non deve essere perfetto, deve solo guadagnare un soffio.

**Perché potrebbe funzionare.** Il meccanismo del capitolo 2 tollera
l'errore meglio di quanto sembri: esiste già una versione del risultato che
vale "in media". Un algoritmo che sbaglia raramente potrebbe bastare.

**Criterio di morte.** Se il grado del polinomio approssimato cresce troppo
con la profondità del circuito, la dimensione esplode e il conteggio di massa
non guadagna più niente. È il punto esatto da verificare per primo.

### Ipotesi B. Attaccare una famiglia intermedia

**L'idea.** Tra i comitati ACC (dove funziona) e quelli a soglia (dove non
funziona) ci sono famiglie intermedie: per esempio un contabile generico
sopra, soglie sotto. Trovare la **famiglia più piccola in cui il metodo si
rompe** e studiare esattamente perché.

**Perché potrebbe funzionare.** È il modo in cui si è mossa tutta la
complessità delle dimostrazioni: non si scala il muro, si trova il gradino
più basso del muro.

**Criterio di morte.** Se per ogni famiglia intermedia il motivo del
fallimento è sempre lo stesso (manca l'appiattimento), allora non c'è un
gradino basso e il problema è uno solo. Lo si scopre in poche settimane di
lettura, non di calcolo.

### Ipotesi C. Cambiare il motore del conteggio di massa

**L'idea.** Il secondo trucco usa la moltiplicazione veloce di matrici.
Esistono altri modi di fare conti su tutte le combinazioni insieme:
trasformate, convoluzioni, tecniche di algebra lineare diverse. Se uno di
questi funzionasse sulle soglie, l'appiattimento potrebbe non servire.

**Perché potrebbe funzionare.** È il pezzo del meccanismo meno esplorato,
perché per ACC uno strumento che funziona c'era già e nessuno ha cercato
alternative.

**Criterio di morte.** Se tutti gli strumenti alternativi richiedono comunque
che il circuito sia in forma a due livelli, siamo tornati all'appiattimento.

### Ipotesi D. Rendere più potente il lemma dei testimoni facili

**L'idea.** Nel capitolo 2 il secondo pezzo era "se i circuiti sono potenti,
anche le soluzioni si comprimono". Quel lemma ha una forma precisa e dei
parametri. Migliorarlo renderebbe la contraddizione più facile da innescare,
e quindi **abbasserebbe il guadagno richiesto all'algoritmo**.

**Perché potrebbe funzionare.** È la direzione in cui si sono mossi i
risultati del 2018 e del 2020, che infatti hanno avvicinato il bersaglio a NP.

**Criterio di morte.** Se il guadagno richiesto all'algoritmo non scende sotto
una certa soglia nemmeno con il lemma migliorato, la strada non aiuta.

### Ipotesi E. Il caso con pochi fili, spinto al limite

**L'idea.** I risultati esistenti funzionano con pochi collegamenti. Si sa che
per due livelli non si può andare oltre il lineare. Ma per **tre o più
livelli**, quel divieto non è dimostrato. Forse c'è spazio.

**Perché potrebbe funzionare.** È il percorso più incrementale: migliorare un
risultato esistente invece di inventare una tecnica.

**Criterio di morte.** Se anche a tre livelli compare lo stesso divieto, lo
spazio non c'è. Da verificare in letteratura prima di qualunque calcolo.

### Ipotesi F. Quella alla nostra portata: il laboratorio

**L'idea.** Non dimostrare niente: **misurare**. Costruire in piccolo i due
trucchi del capitolo 4 e guardare dove si rompono davvero. Quanto cresce il
circuito quando lo si appiattisce? A che profondità la crescita diventa
insostenibile? Qual è il guadagno vero del conteggio di massa su istanze
concrete? E le stesse misure, tentate sulle soglie, dove si fermano?

**Perché vale la pena.** È esattamente quello che abbiamo fatto con
`mcsp.py` per la meta-complessità: portare in laboratorio un oggetto teorico
e toccarlo. Non produce un teorema, produce **intuizione misurata**, e nel
nostro caso ha già funzionato due volte (i backdoor, e la scacchiera
mutilata che ha fatto emergere un principio mancante).

**Criterio di morte.** Nessuno: è una misura, non un'ipotesi. Il rischio è
solo di scoprire numeri già noti, e in quel caso lo scriviamo.

---

## 11. Come usare questo materiale per inventare le tue ipotesi

Tre domande da farsi davanti a qualunque idea nuova su questa strada:

1. **Dove si inserisce nel meccanismo?** I pezzi sono quattro: la legge del
   tempo (intoccabile), il lemma dei testimoni facili, l'appiattimento,
   il conteggio di massa. Un'idea che non tocca nessuno dei tre pezzi
   modificabili non sta attaccando questa strada.
2. **Serve davvero un guadagno piccolo?** Se la tua idea richiede un algoritmo
   molto più veloce della forza bruta, stai chiedendo troppo: il bello di
   questa strada è che basta un soffio. Se ne chiedi tanto, probabilmente
   stai chiedendo P = NP.
3. **Schiva le tre barriere?** Un metodo che funziona anche con l'aiutante
   magico, o che è facile da controllare e vale per molte funzioni, è già
   escluso da un teorema.

**Il tratto comune di tutte le idee che hanno funzionato qui**: non cercano di
dimostrare che qualcosa è impossibile. Cercano di **calcolare qualcosa un po'
più in fretta**, e lasciano che sia la legge del tempo a fare il lavoro
sporco.

---

## 12. Che cosa ti serve sapere prima, e dove leggerlo

In ordine, dal più semplice:

1. **Che cos'è un circuito e perché contare le porte misura la difficoltà.**
   È nella sezione 10 di `05_conoscenza_e_metacomplessita/approfondimenti.md`,
   che abbiamo scritto apposta, con il conto che mostra perché quasi tutte le
   funzioni richiedono circuiti enormi.
2. **Le tre barriere.** Sezione 8 di questo documento, più i riferimenti.
3. **Il risultato del 2011 in originale.** L'articolo di Williams, *Non-Uniform
   ACC Circuit Lower Bounds*. Leggere l'introduzione, non le dimostrazioni.
4. **La rassegna** *Algorithms versus Circuit Lower Bounds*, che raccoglie
   tutta la famiglia di tecniche e, soprattutto, **elenca i problemi aperti**:
   è la miniera da cui pescare ipotesi.

Nota pratica: per gli articoli 3 e 4, leggi solo l'introduzione e gli
enunciati. Le dimostrazioni richiedono anni di preparazione e non servono per
capire dove sta il muro.

## Risultati del laboratorio

Le ipotesi C e F sono state provate: vedi [laboratorio_motori.md](laboratorio_motori.md).
In breve, l'ipotesi C è morta per la causa prevista: ogni motore veloce vuole la forma appiattita.
Ipotesi A: [laboratorio_approssimati.md](laboratorio_approssimati.md). Tanti orologi piccoli: [laboratorio_orologi.md](laboratorio_orologi.md). Lo scenario illustrato: [scenario_soglie.html](../scenario_soglie.html).
