# Laboratorio H: la cascata di metodi

Codice: [codice/cascata.py](../codice/cascata.py). Dati: [cascata.csv](cascata.csv).

![Interruttori risparmiati dalla cascata](cascata.png)

## Che cosa fa la cascata

Problema di prova: n interruttori, m soglie, la lampadina si accende se scattano **tutte**. Si contano tutte le soluzioni.

1. **Fissa** gli interruttori uno alla volta, prima quelli che pesano di più.
2. A ogni passo, per ogni soglia ancora viva:
   - se neanche accendendo il meglio rimasto ce la fa, **butta** il ramo;
   - se ce la fa anche col peggio rimasto, **spegne** la soglia (è sicura).
3. Quello che resta passa alla **forza bruta**: pochi interruttori, poche soglie vive.

È il "KO anticipato" applicato in modo sistematico. Il riferimento è una forza bruta **furba**, che si ferma alla prima soglia che non scatta. Senza questo accorgimento la cascata sembrava molto più brava di quanto è: una prima versione del laboratorio sovrastimava il risparmio.

Controllo: su sei istanze con 16 interruttori la cascata conta esattamente le stesse soluzioni della forza bruta.

## Il risultato: conta quanti fili ha ogni soglia

Interruttori risparmiati con n soglie (zona critica: circa una soluzione attesa).

| fili per soglia | pesi | n=16 | n=20 | n=24 | n=28 |
|---|---|---:|---:|---:|---:|
| 3 | fino a 1000 | 58% | 56% | 66% | 72% |
| 6 | fino a 1000 | 39% | 51% | 58% | 65% |
| metà degli interruttori | fino a 1000 | 30% | 35% | 32% | 33% |
| tutti | fino a 1000 | 16% | 16% | 17% | 17% |
| tutti | fino a 1 | 1% | 4% | 5% | 7% |

E oltre il lineare (soglie che leggono tutti gli interruttori, molte più degli interruttori):

| soglie | pesi | n=16 | n=20 | n=24 | n=28 |
|---|---|---:|---:|---:|---:|
| n | fino a 1000 | 14% | 16% | 17% | 17% |
| n^1,5 | fino a 1000 | 4% | 5% | 7% | 0% |
| n² | fino a 1000 | 5% | 6% | 0% | 0% |
| n^1,5 e n² | fino a 1 | 0% | 0–2% | 0–1% | 0% |

Limite della misura: con n² soglie e n = 28 un tetto di memoria limita quanto in profondità può scendere la cascata, quindi quei punti sono un po' pessimisti. Il trend da 16 a 24 dice comunque la stessa cosa.

## Che cosa abbiamo imparato

1. **Pochi fili: la cascata vince, e vince sempre di più.** Il risparmio è una frazione crescente degli interruttori. È il regime dei risultati noti (2013, 2016, 2018).
2. **Tante soglie quanti gli interruttori, che leggono tutto: risparmio fisso.** Circa il 17% con pesi grandi, il 7% con pesi piccoli. Anche questo è noto: Impagliazzo, Lovett, Paturi e Schneider (2014) hanno dimostrato che la programmazione 0-1 con un numero lineare di vincoli si risolve in 2^((1−s)n). Il nostro laboratorio lo ritrova dai dati.
3. **Oltre il lineare: il risparmio sparisce.** È il muro, adesso misurato anche dalla cascata. I pesi piccoli (soglie simili a maggioranze) sono i peggiori: i limiti "meglio e peggio rimasto" sono larghi e potano poco.
4. Le istanze sono casuali, non le peggiori possibili. Il metodo di Williams chiede un guadagno su **ogni** circuito, quindi queste cifre sono un limite dall'alto di ciò che la cascata può garantire.

## H2: la cascata con limiti combinati

Codice: [codice/cascata_lp.py](../codice/cascata_lp.py). Dati: [cascata_lp.csv](cascata_lp.csv).

![Controlli singoli contro limiti combinati](cascata_lp.png)

**L'idea.** Il controllo della cascata guarda una soglia alla volta. Il limite combinato chiede invece: esiste un modo di mettere gli interruttori liberi a valori *frazionari* tra 0 e 1 che faccia scattare **tutte** le soglie vive insieme? Se non esiste nemmeno con le frazioni, non esiste con 0 e 1, e il ramo si butta. È programmazione lineare, e vede ogni somma pesata delle soglie, quindi anche i conflitti tra soglie.

Controllo: su tre istanze con 16 interruttori si contano le stesse soluzioni della forza bruta.

| soglie | pesi | n=16 singoli / combinati | n=20 | n=24 |
|---|---|---|---|---|
| n | fino a 1 | 0% / 0% | 4% / 11% | 5% / **15%** |
| n | fino a 1000 | 14% / 4% | 16% / 14% | 17% / **23%** |
| n^1,5 | fino a 1000 | 3% / −1% | 6% / 0% | 7% / 0% |
| n² | fino a 1000 | 4% / 0% | 6% / 0% | 0% / 0% |

(Il costo di ogni programma lineare è contato: per questo, con pochi interruttori, i limiti combinati possono anche peggiorare il conto.)

**Perché oltre il lineare non tagliano niente.** Con tutti gli interruttori messi "a metà" (0,5), scatta il **100%** delle soglie quando sono n^1,5 o n². Con le frazioni ammesse c'è sempre un modo di accontentarle tutte, quindi la programmazione lineare non butta mai un ramo. Il conflitto tra tante soglie è un conflitto "tutto o niente": esiste solo perché ogni interruttore è 0 oppure 1, e ogni metodo che ragiona per medie o frazioni lo perde.

**Che cosa abbiamo imparato in più.**
1. Nel regime lineare guardare le soglie **insieme** aiuta davvero: con pesi piccoli il risparmio triplica, e il vantaggio cresce con n.
2. Oltre il lineare, la programmazione lineare è cieca. Le cure note sono i **tagli** (vincoli validi per 0/1 che escludono le frazioni) e le **somme di quadrati** (gerarchia di Lasserre), ma per entrambe la teoria conosce istanze che richiedono uno sforzo esponenziale (Pudlák, 1997, per i piani di taglio; Grigoriev e Schoenebeck per le somme di quadrati). Sono i sistemi di dimostrazione che abbiamo già incontrato con il layer di riduzione.
