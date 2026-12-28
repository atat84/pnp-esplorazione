# Piano editoriale: non una pubblicazione, un canale

Aggiornato il 28 dicembre 2026. Integra `pubblicazione.md`, che resta la
guida pratica su dove e come pubblicare il primo articolo.

## Il punto di partenza

Una pubblicazione una tantum non è un piano, hai ragione. Un articolo solo
ottiene qualche commento nei primi giorni e poi sparisce. La differenza fra
un articolo e un canale è che il secondo accumula: chi ti ha letto una volta
torna, chi arriva dopo trova il percorso intero, e le critiche diventano una
conversazione invece che un episodio.

C'è però un rischio simmetrico: aprire un canale e non alimentarlo è peggio
che non aprirlo. Un repository fermo da sei mesi, con una cartella "prossimi
passi" vuota, racconta una storia diversa da quella che vuoi raccontare.

Il piano qui sotto è dimensionato su quello che possiamo davvero sostenere.

## La struttura: un centro e tre satelliti

**Il centro è il repository su GitHub.** Non il blog, non il profilo social.
Motivi:
- è l'unico posto dove codice, dati, grafici e documenti stanno insieme e
  chiunque può verificarli;
- chi ne sa davvero, nell'informatica teorica, guarda prima il codice;
- i contributi degli altri si ricevono lì, in forma utilizzabile (segnalazioni
  e proposte di modifica), non come commenti sotto un articolo;
- non ha un algoritmo che decide chi ti legge, quindi non ti obbliga a un
  ritmo.

**I tre satelliti portano traffico al centro e non vivono da soli:**
- un blog o Medium, per gli articoli divulgativi lunghi;
- LinkedIn, per gli annunci brevi che rimandano all'articolo (è dove sta la
  tua rete professionale);
- le comunità tecniche (Hacker News, r/compsci, Mastodon) solo quando c'è un
  risultato nuovo da mostrare, mai per annunciare che il repository esiste.

## Il ritmo: tre livelli, tre frequenze

| Livello | Che cos'è | Frequenza realistica | Dove |
|---|---|---|---|
| **Aggiornamento** | una riga nel diario del repository: cosa abbiamo provato, cosa è morto | a ogni sessione di lavoro | GitHub |
| **Nota breve** | 300-600 parole su un singolo risultato, con un grafico | ogni 3-6 settimane, solo se c'è qualcosa | blog, rilancio su LinkedIn |
| **Articolo** | 1.500-3.000 parole, un capitolo intero del percorso | 2-4 all'anno | blog, poi comunità tecniche |

La regola che tiene insieme tutto: **si pubblica quando c'è un risultato, non
quando scade un calendario.** Se in sei settimane non è morta nessuna ipotesi
e non è nato nessun esperimento, l'aggiornamento è "questo mese ho letto, non
ho prodotto". È più credibile del silenzio e più onesto di un pezzo riempitivo.

## La serie di articoli che abbiamo già in mano

Il materiale per i primi quattro c'è già, scritto. Non va inventato niente,
va solo impaginato e pubblicato a distanza.

| # | Titolo di lavoro | Da quali documenti | Quando |
|---|---|---|---|
| 1 | **Tre idee, tre muri** (l'articolo attuale) | `articolo.md` | subito |
| 2 | **Quando un problema difficile è diventato facile: 24 casi e cosa hanno in comune** | `storia_scoperte.md` | 4-6 settimane dopo |
| 3 | **Far scrivere a un'intelligenza artificiale una dimostrazione, e controllarla** | `ipotesi1.md`, `normalizzatori.md` | 4-6 settimane dopo |
| 4 | **Quanto costa sapere: la meta-complessità spiegata a chi non la conosce** | `metacomplessita.md`, `guida_studio.html` | 4-6 settimane dopo |

Il terzo è quello che ha più probabilità di essere ripreso: è concreto,
mostra codice e numeri, e tocca un tema di cui si parla molto (le IA che
dimostrano teoremi) con una misura invece che con un'opinione.

## Chiedere contributi: sì, ma non "contribuite"

"Pull request benvenute" su un repository di ricerca non produce quasi nulla.
Quello che funziona è chiedere cose precise, che una persona competente può
fare in mezz'ora. Nel repository metterei un file `SFIDE.md` con richieste
di questo tipo:

- **Rompi il layer.** Qui ci sono 39 formule che il nostro sistema certifica.
  Scrivi una riscrittura che lo batta: ecco il formato, ecco il verificatore.
  (È la nostra campagna "rosso contro blu", aperta a chiunque.)
- **Dimmi dove questo è già noto.** Elenco di cinque affermazioni che
  crediamo nostre: se una è in letteratura, indicaci l'articolo.
- **Aggiungi un normalizzatore.** Ecco la codifica che non copriamo, ecco
  come si scrive un normalizzatore, ecco il banco di prova.
- **Controlla una prova.** Il verificatore è 200 righe: leggilo e dicci se
  sbaglia.

Richieste così hanno tre vantaggi: sono verificabili in automatico (il banco
di prova dice subito se la riscrittura ha funzionato), danno a chi risponde
un risultato suo, e trasformano la critica in contributo.

## Il diario: la cosa più facile e più sottovalutata

Un file `DIARIO.md` nel repository, una riga per sessione, in ordine
cronologico inverso:

```
28 dic 2026 - Generatore di Gauss: copre le parità in qualunque base. 39/39.
28 dic 2026 - Libreria di normalizzatori: da 6 a 38 formule su 39.
27 dic 2026 - Simmetrie: i cassetti crollano a zero conflitti, ma basta
              rinominare le variabili e il guadagno sparisce.
```

Costa due minuti, e dopo un anno è la prova che il lavoro è continuo. È anche
quello che un ricercatore guarda per capire se vale la pena di scriverti.

## Come misurare se sta funzionando

Non con le visite. Con tre numeri, annotati ogni tre mesi:

1. **Persone competenti che hanno risposto nel merito** (non "bello", ma
   "questo è già noto, vedi X" oppure "questo è sbagliato perché Y"). Se dopo
   un anno è zero, il canale non sta funzionando e va cambiato il posto.
2. **Correzioni ricevute che abbiamo incorporato.** È il controllo 5 del
   piano di ricerca, la validazione umana. Finora è a zero perché non abbiamo
   ancora pubblicato.
3. **Sfide del file `SFIDE.md` raccolte da qualcuno.**

## Che cosa non fare

- **Non mandare l'articolo per email a professori.** Ne ricevono molti di
  questo tipo e quasi tutti sono rivendicazioni di aver risolto P vs NP.
  Finiresti in quella categoria senza essere letto.
- **Non mettere nulla su arXiv** finché non c'è un risultato che un esperto
  ha già detto essere non banale. Lì il materiale resta per sempre.
- **Non annunciare un risultato prima di averlo verificato due volte**, da
  due direzioni diverse. Nel progetto lo abbiamo già fatto: la disomogeneità
  del grado sembrava una scoperta, era una caratteristica di SATzilla del
  2008.
- **Non promettere cadenze** che non puoi mantenere. Meglio "pubblico quando
  c'è qualcosa" dichiarato in chiaro.

## I primi tre passi concreti

1. Creare il repository con l'articolo come pagina iniziale, il codice, i
   dati, le due mappe, `DIARIO.md` e `SFIDE.md`. Escludere `privato/`.
2. Pubblicare l'articolo sul blog e annunciarlo su LinkedIn, con il link al
   repository.
3. Solo dopo, e solo se l'articolo regge, portarlo su una comunità tecnica.
