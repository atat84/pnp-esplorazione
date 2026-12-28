# Serve ad altro? Dove quello che abbiamo costruito ha valore fuori da questa ricerca

Aggiornato il 28 dicembre 2026.

In questi giorni abbiamo costruito alcune cose che funzionano. La domanda è
se valgono solo dentro la nostra caccia a P vs NP o anche altrove. Qui le
valuto una per una, con onestà su che cosa è nostro e che cosa esiste già,
perché il valore di un'idea dipende da chi l'ha avuta prima.

---

## 1. La pipeline "modello propone, verificatore certifica"

**Che cos'è.** Un modello linguistico propone una costruzione (una
dimostrazione, una regola, una strategia). Un programma piccolo e
indipendente la verifica riga per riga. Si tiene solo quello che passa il
controllo. Il modello può sbagliare quanto vuole: non sporca il risultato.

**Perché funziona qui.** Abbiamo chiesto a due modelli dimostrazioni su
famiglie che non avevamo detto loro quali fossero. Le hanno riconosciute, hanno
scritto generatori di prove, e i generatori funzionano anche su istanze mai
viste. In un caso il modello ha prodotto una prova sbagliata leggendo male la
formula: il verificatore l'ha respinta e non ce ne siamo accorti dopo, ma
subito.

**Dove vale altrove.** È lo schema giusto ogni volta che vale questa
disuguaglianza: **verificare è molto più facile che costruire.** Esempi:

| Ambito | Costruire | Verificare |
|---|---|---|
| Codice | scrivere una funzione | eseguire i test, controllare i tipi |
| Pianificazione | costruire un turno di lavoro | controllare che rispetti i vincoli |
| Configurazioni | generare una configurazione di sistema | validarla contro uno schema e provarla in un ambiente isolato |
| Dati | scrivere una trasformazione | controllare invarianti e conti di controllo |
| Contratti e regole | redigere una clausola | verificarne la coerenza con le altre |

**Che cosa è nostro e che cosa no.** L'idea generale non è nostra: si chiama
generare e verificare, ed è vecchia quanto l'informatica. Quello che abbiamo
visto noi, e che non è ovvio, è **quanto conti la qualità del verificatore**.
Il nostro aveva un difetto (non propagava da alcune clausole), e questo ha
costretto un modello a inventare giri contorti per aggirarlo. Un verificatore
troppo severo non produce errori, produce **lavoro inutile e soluzioni
peggiori**. È una lezione trasferibile a chiunque costruisca sistemi di
questo tipo: il collo di bottiglia non è il generatore, è il controllo.

**Valore realistico**: alto come metodo di lavoro, medio come prodotto. Non
è un'idea da vendere, è un modo di organizzare il lavoro che vale la pena di
raccontare.

---

## 2. Il layer di normalizzazione con certificato

**Che cos'è.** Una libreria che riconosce come un problema è stato *scritto*,
lo riporta a una forma canonica, e produce una dimostrazione che il risultato
vale sulla formula originale, non su quella ripulita.

**La parte che esiste già.** Tutti i solver industriali hanno un
pre-processamento che fa trasformazioni simili, e da anni producono
certificati in un formato standard. Non abbiamo inventato né le
trasformazioni né l'idea del certificato.

**La parte che è meno comune.** Mettere insieme tre cose: trasformazioni che
riconoscono *codifiche* (non solo semplificazioni locali), un regista che
prova combinazioni finché una funziona, e una prova tradotta all'indietro a
ogni passo. In particolare il nostro normalizzatore di "al massimo uno" copre
cinque codifiche diverse con un'idea sola, perché lavora sul comportamento
(che cosa propaga) invece che sulla forma.

**Dove vale altrove.**
- **Nei solver**: come strato sperimentale di pre-processamento per istanze
  industriali, dove le codifiche ricorrono perché i modellatori usano
  sempre gli stessi strumenti.
- **Fuori dai solver**, l'idea generale è: *riconoscere la codifica invece
  della forma*. Vale per chi normalizza dati che arrivano da fonti diverse
  (lo stesso fatto scritto in dieci modi), per chi confronta configurazioni,
  per chi deve dire se due documenti dicono la stessa cosa. In quei casi si
  normalizza quasi sempre con regole sulla forma. Normalizzare sul
  comportamento è più robusto e meno usato.

**Valore realistico**: medio-alto in ambito tecnico, nullo come prodotto
generico. Il pezzo più interessante da mostrare a qualcuno è il banco di
prova: 39 formule, una riga per riscrittura, un numero che dice se la
libreria regge.

---

## 3. Il verificatore di dimostrazioni

**Che cos'è.** Duecento righe che rileggono una catena di passaggi e dicono
se ogni passo segue da quelli prima. Non si fida di chi ha scritto la prova.

**Dove vale altrove.** È il cuore di ogni sistema in cui qualcuno deve
fidarsi del risultato di qualcun altro senza rifare il lavoro. Oggi è il modo
standard di validare i risultati dei solver nelle competizioni e nelle
applicazioni critiche, e la stessa idea sta sotto alle prove verificabili in
molti altri contesti, dalla verifica del software alla certificazione dei
calcoli delegati a terzi.

**Valore realistico**: il concetto è standard, la nostra implementazione è
didattica. Il valore è educativo: è il modo più breve che conosco per far
capire a qualcuno che cosa vuol dire "dimostrazione verificabile a macchina".

---

## 4. La misura della difficoltà prima di risolvere

**Che cos'è.** Un pugno di misure veloci (regolarità del grafo, larghezza
delle clausole imparate in un piccolo budget) che prevedono quanto sarà dura
un'istanza prima di lanciarla.

**La parte che esiste già.** Quasi tutto: i sistemi che scelgono quale solver
usare in base alle caratteristiche dell'istanza esistono dal 2008 e usano
decine di misure, comprese le nostre due migliori.

**Quello che resta nostro.** Il confronto a una a una, che mostra una cosa
utile: **backdoor e treewidth sono buone per dire quanto costa un metodo, e
quasi inutili per prevedere la fatica reale** (la treewidth è praticamente
scorrelata). È una distinzione che non avevo in testa prima di misurarla e
che vale la pena di scrivere.

**Dove vale altrove.** Ogni volta che bisogna decidere se un calcolo lungo
vale la pena di essere lanciato: stime di tempo prima di una compilazione,
prima di un'ottimizzazione, prima di una simulazione. L'idea trasferibile è
**spendere un budget fisso e piccolo per misurare, invece di indovinare**.

**Valore realistico**: basso come novità, medio come pratica.

---

## 5. Il metodo di ricerca: uccidere le ipotesi in fretta

**Che cos'è.** Sei controlli in ordine di costo crescente, un criterio di
morte scritto *prima* dell'esperimento, e la regola che un'IA può dirti che
un'idea è morta ma non che è viva. Più la campagna "rosso contro blu": una
parte costruisce, l'altra cerca di rompere.

**Dove vale altrove.** Questo è il pezzo più trasferibile di tutto il
progetto, e non è tecnico. Vale per qualunque lavoro esplorativo: ricerca,
sviluppo di prodotto, analisi di mercato, diagnosi. I due punti che fanno la
differenza:
- **scrivere prima che cosa ucciderebbe l'idea.** Senza, ogni risultato
  diventa una conferma;
- **separare chi propone da chi verifica**, anche quando sono la stessa
  persona in due momenti diversi, o due modelli diversi.

**Valore realistico**: alto, e immediato. È anche il contenuto che un
pubblico non tecnico capisce meglio.

---

## 6. Le due mappe

**Che cosa sono.** La mappa ad albero di tutte le strade con il loro stato, e
la mappa dei traguardi da sinistra a destra.

**Dove vale altrove.** Tenere traccia delle strade **morte** è raro e prezioso.
In quasi tutti i progetti si documenta quello che ha funzionato, e la
conoscenza di quello che è stato provato e scartato resta nella testa di chi
c'era. Una mappa come questa è utile in qualunque ricerca lunga, in un gruppo
di lavoro, o anche solo per non ripetere due volte lo stesso vicolo cieco.

**Valore realistico**: medio-alto come pratica, e facile da imitare: sono due
file di dati e due pagine che si aprono con un doppio clic.

---

## Riepilogo onesto

| Cosa | Novità | Utilità fuori di qui | Da mostrare a chi |
|---|---|---|---|
| Pipeline propone/verifica | bassa (idea nota), media sulla lezione del verificatore | **alta** | chi costruisce sistemi con IA |
| Layer di normalizzazione | media | media-alta in ambito tecnico | chi lavora con solver o con dati eterogenei |
| Verificatore di prove | nulla | alta ma standard | a scopo didattico |
| Misure di difficoltà | bassa | media | chi deve decidere se lanciare un calcolo |
| Metodo per uccidere le ipotesi | bassa | **alta e immediata** | chiunque faccia lavoro esplorativo |
| Le mappe | media | media-alta | gruppi di ricerca, progetti lunghi |

**La riga di fondo.** Niente di quello che abbiamo costruito è un prodotto. Due
cose però valgono davvero fuori da qui, e non sono quelle tecniche: il metodo
di lavoro (criterio di morte scritto prima, rosso contro blu, validazione
umana) e la disciplina del verificatore indipendente quando si lavora con
un'IA. Sono anche le due che si raccontano meglio.
