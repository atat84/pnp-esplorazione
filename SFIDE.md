# Sfide: contributi che servono davvero

Non "pull request benvenute". Richieste precise, che una persona competente
può affrontare in mezz'ora o in un pomeriggio, e il cui esito si verifica da
solo.

Se raccogli una sfida, apri una segnalazione (issue) con il risultato. Se
preferisci scrivere in privato, va bene lo stesso.

---

## 1. Rompi il layer

**La sfida.** Il nostro sistema certifica 39 riscritture di tre famiglie di
formule (i dettagli in
[04_storia_e_ipotesi/normalizzatori.md](04_storia_e_ipotesi/normalizzatori.md)).
Scrivi una riscrittura che lo batta: una trasformazione che conserva la
risposta e che il sistema non riesce più a certificare.

**Come si fa.** Una funzione Python che prende `(variabili, clausole)` e
restituisce `(variabili, clausole)`. Gli esempi già fatti sono in
[codice/rosso2.py](codice/rosso2.py): catena di Tseitin, indebolimento,
interruttore, cambio di base lineare, cinque codifiche di "al massimo uno".

**Come si verifica.** Il banco di prova lo dice da solo:

```
cd 04_storia_e_ipotesi
..\.venv\Scripts\python ..\codice\banco_normalizzatori.py
```

**Perché serve.** È la nostra campagna "rosso contro blu", aperta a chiunque.
Ogni riscrittura che vince indica un buco; ogni buco colmato è un
normalizzatore in più. Non si chiude mai del tutto, ed è proprio il punto.

**Già battute (non valgono):** variabili negate, maschere con XOR, E e
maggioranza, catena di Tseitin, indebolimento per risoluzione, interruttore
globale, cambio di base lineare, codifica binaria dei valori, e le cinque
codifiche standard di "al massimo uno".

**Ancora imbattuta:** cambio di base lineare applicato a formule di parità.
Quella ci ha costretti a scrivere un generatore nuovo.

---

## 2. Dimmi dove questo è già noto

**La sfida.** Queste affermazioni sono il risultato di nostre misure. Se una
è già in letteratura, indicaci l'articolo.

1. Il backdoor minimo verso Horn, duale-Horn o 2-SAT è una frazione costante
   delle variabili su tutte le famiglie provate (dal 16% all'83%), e non
   scende al crescere della taglia.
   [03_layer_di_riduzione/layer_riduzione.md](03_layer_di_riduzione/layer_riduzione.md)
2. La larghezza di albero (treewidth) è praticamente scorrelata dalla fatica
   reale di un solver, mentre la regolarità del grafo delle variabili la
   predice bene. Le due misure servono a cose diverse.
   [03_layer_di_riduzione/predittore.md](03_layer_di_riduzione/predittore.md)
3. Il lemma: decidere se una formula è equivalente a una formula di Horn è
   coNP-difficile, con la costruzione φ ∧ (a ∨ b).
   [03_layer_di_riduzione/esclusioni.md](03_layer_di_riduzione/esclusioni.md)
4. La compressibilità di un'istanza (con un compressore standard) non predice
   quanto sarà dura.
   [05_conoscenza_e_metacomplessita/conoscenza.md](05_conoscenza_e_metacomplessita/conoscenza.md)

Una di queste, la regolarità del grafo, si è già rivelata nota: è una
caratteristica usata dai sistemi di scelta del solver dal 2008. L'abbiamo
scritto nel documento invece di toglierla. Se altre fanno la stessa fine,
vogliamo saperlo.

---

## 3. Aggiungi un normalizzatore

**La sfida.** Prendi una codifica che il layer non copre e scrivi la
trasformazione che la riporta alla forma naturale.

**Come si fa.** Una funzione in
[codice/normalizzatori.py](codice/normalizzatori.py). Può solo: introdurre
definizioni, aggiungere clausole che seguono da quelle presenti (il
controllore verifica ogni passo), togliere clausole. Con queste regole il
certificato finale vale sempre sulla formula originale.

L'ultimo aggiunto è un buon esempio: la scacchiera mutilata è un problema di
conteggio, ma ogni tessera tocca due vincoli invece di uno, e bastava vederla
come un grafo bipartito.

---

## 4. Controlla il verificatore

**La sfida.** Tutta la nostra fiducia nei risultati poggia su un programma di
duecento righe: [codice/catena_parita.py](codice/catena_parita.py), la classe
`Controllore`. Leggilo e dicci se sbaglia.

**Perché serve.** Aveva già un difetto, trovato da un agente che non poteva
leggere il codice e lo ha dedotto da due esperimenti mirati: non propagava
dalle clausole unitarie già presenti. Era più severo del dovuto, non più
permissivo, quindi nessun risultato era sbagliato. Ma ci è costato lavoro
inutile. Potrebbero essercene altri.

---

## 5. Famiglie di formule che non abbiamo

**La sfida.** Il catalogo in [codice/catalogo.py](codice/catalogo.py) raccoglie
le famiglie classiche: cassetti in sei varianti, parità, Urquhart, scacchiera
mutilata, principio dell'ordinamento, formule dei sassolini, conteggio modulo
k, Ramsey, somma di sottoinsiemi, fattorizzazione, casuali.

Se conosci una famiglia che manca, e che secondo te metterebbe in crisi il
layer, aggiungila. Serve solo una funzione che restituisca
`(variabili, clausole)`.

---

## Che cosa non serve

- Dimostrazioni che P = NP o P ≠ NP. Non siamo in grado di valutarle e non è
  questo il posto.
- Ottimizzazioni del codice. Gli script sono scritti per essere leggibili, non
  veloci.
- Traduzioni. Prima vediamo se il contenuto interessa a qualcuno.
