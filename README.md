# P vs NP: il diario di un'esplorazione

Un non specialista e un assistente IA passano alcuni giorni a esplorare il
problema P vs NP. Questo repository contiene tutto: le idee, gli esperimenti,
il codice, i dati, e soprattutto l'elenco delle strade che si sono chiuse.

> **Nessun esperimento qui dentro dimostra niente su P vs NP.** Un esperimento
> può uccidere un'ipotesi, non confermarla. Dove un risultato sembrava nuovo e
> poi si è rivelato già noto in letteratura, l'ho scritto nel documento invece
> di toglierlo. È il punto in cui un lettore esperto giudica se il lavoro è
> serio.

## Da dove cominciare

| | |
|---|---|
| **[indice.html](indice.html)** | **Il punto di partenza.** I traguardi, i dieci problemi aperti con la loro scheda, le mappe e i documenti. Si apre con un doppio clic. |
| **[articolo.md](articolo.md)** | Il racconto, in prima persona e senza formule. Se leggi una cosa sola, leggi questa. |
| **[mappa_flusso.html](mappa_flusso.html)** | La corsa verso i traguardi: dove ogni strada è nata, quanto è vissuta, dove si è chiusa, cosa ha generato. Dieci strade aperte hanno una **scheda del mistero** con cosa è già fallito e da dove partire. |
| **[mappa_traguardi.html](mappa_traguardi.html)** | La stessa storia per colonne, dalle nostre strade ai quattro traguardi. |
| **[mappa_ricerca.html](mappa_ricerca.html)** | Tutte le strade in dettaglio, ad albero, con lo stato di ciascuna. |
| **[strade_in_corso.md](strade_in_corso.md)** | Che cosa conviene approfondire adesso e che cosa è chiuso. |

Tutte le pagine si aprono con un doppio clic: sono pagine singole, senza
niente da installare.

**Le schede dei problemi.** Ogni problema ancora aperto ha una pagina sua, con
che cos'e', a che punto siamo, che cosa e' gia' stato provato e perche' e'
fallito, che cosa servirebbe, da dove partire con ipotesi gia' abbozzate, e
una **corsa dedicata** che mostra come quel problema si e' sviluppato e dove
porta. Si arriva da [indice.html](indice.html).

## Che cosa c'è dentro

| Cartella | Contenuto | Documento da leggere |
|---|---|---|
| `01_esperimento_iniziale/` | Il primo esperimento: quattro famiglie di problemi, quattro metodi, quattro muri. | descritto in `articolo.md` |
| `02_instradatore_e_campagna/` | Un programma che riconosce il tipo di problema e sceglie il metodo. Cinque giri di campagna "rosso contro blu" per romperlo, più un secondo avversario indipendente. | `campagna.md` |
| `03_layer_di_riduzione/` | L'idea di ridurre ogni problema a pochi "problemi primi": tredici formalizzazioni, i backdoor misurati, compressione e larghezza di albero, le sette porte chiuse. | `layer_riduzione.md`, `esclusioni.md`, `predittore.md` |
| `04_storia_e_ipotesi/` | I 24 casi storici in cui un problema difficile è diventato facile. Le ipotesi che ne sono nate: definizioni nuove, simmetrie, esponente. La libreria di normalizzatori e le formule casuali. Le dimostrazioni scritte dai modelli sono in `proposte_llm/`. | `storia_scoperte.md`, `normalizzatori.md`, `ipotesi1.md` |
| `05_conoscenza_e_metacomplessita/` | "La conoscenza riduce il dominio": dove è vera, dove è falsa, e dove diventa ricerca aperta. Più una guida di studio che porta dalle basi allo stato dell'arte. | `conoscenza.md`, `metacomplessita.md`, `guida_studio.html` |
| `codice/` | Tutti gli script Python, insieme perché si usano a vicenda. | — |

## Qualche risultato concreto

- **Un modello linguistico scrive dimostrazioni, un programma le verifica.**
  Due famiglie di formule date a un modello senza dirgli quali fossero: le ha
  riconosciute e ha scritto generatori di dimostrazioni corretti anche su
  istanze mai viste. Si ferma quando cambia la scrittura.
- **Una libreria che riconosce come un problema è stato scritto.** Otto
  trasformazioni più due generatori: su 39 riscritture di tre famiglie,
  39 certificati verificati. Il generatore da solo ne copriva 6.
- **Le simmetrie uccidono il problema dei piccioni** (da oltre un minuto a
  zero passi di ricerca), e basta rinominare le variabili perché il guadagno
  sparisca del tutto.
- **La "percentuale di conoscenza" non esiste**: per rendere un problema
  facile serve conoscere tutto tranne una quantità logaritmica. Misurato in
  modo esatto su ogni famiglia.

## Rifare gli esperimenti

Serve Python 3.12. Dalla cartella del progetto:

```
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

Poi si entra nella cartella di un tema e si lancia uno script da `codice/`:

```
cd 03_layer_di_riduzione
..\.venv\Scripts\python ..\codice\backdoor.py
```

Ogni script spiega in cima che cosa fa e che cosa produce. Le prove generate
non sono nel repository perché pesano decine di megabyte: si rifanno con gli
script. I risultati (tabelle `.csv` e grafici `.png`) ci sono tutti.

Le formule pubbliche di riferimento (SATLIB) non sono incluse: si scaricano
dal sito della SATLIB e si passa la cartella come argomento agli script che
la accettano.

Dopo una riorganizzazione delle cartelle conviene lanciare il controllo dei
collegamenti, che verifica che ogni immagine e ogni rimando puntino a
qualcosa che esiste:

```
.venv\Scripts\python codice\collegamenti.py
```

## Contribuire

Non "pull request benvenute", ma richieste precise: vedi **[SFIDE.md](SFIDE.md)**.
La più divertente è la prima: *rompi il layer*. Ci sono 39 formule che il
sistema certifica, il formato è documentato, e il verificatore dice subito se
la tua riscrittura ha funzionato.

Correzioni e segnalazioni del tipo "questo è già noto, vedi X" sono le più
utili di tutte.

## Licenza

Il codice (`.py`, `.js`, `.html`) e' distribuito con licenza MIT. I testi, i
dati e i grafici con licenza Creative Commons Attribuzione 4.0. In entrambi i
casi: riusa pure, cita la fonte. Dettagli in [LICENSE](LICENSE).

## Il diario

[DIARIO.md](DIARIO.md) elenca che cosa è stato fatto, giorno per giorno,
comprese le cose che non hanno funzionato.
