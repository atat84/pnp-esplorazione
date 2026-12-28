# Il punto debole: le formule casuali insoddisfacibili

Aggiornato il 28 dicembre 2026. Codice in `codice/casuali.py`, dati in
`casuali.csv` e `casuali_densita.csv`, grafico in `casuali.png`.

## Perché qui

Su tutte le famiglie strutturate (cassetti, parità, regine) abbiamo trovato,
o i modelli hanno trovato, una conoscenza che le rende facili: contare,
sommare modulo 2, sfruttare le simmetrie. Le formule casuali insoddisfacibili
sono l'eccezione: non c'è un principio che spieghi perché non hanno
soluzione. Lo sono per caso. È il posto giusto per provare, una dopo l'altra,
tutte le trasformazioni standard che abbiamo.

## Le trasformazioni provate, ognuna con il suo criterio di morte

3-SAT casuale a 4,26 clausole per variabile, 150 variabili, 5 istanze
insoddisfacibili (e 5 soddisfacibili per confronto).

| Trasformazione | Che cosa fa | Criterio di morte | Esito |
|---|---|---|---|
| T1 pre-processamento | elimina variabili di passaggio e unità | la formula resta quasi intera | **morta**: resta il 99-100% |
| T2 Gauss | cerca vincoli di parità da eliminare | non ne trova | **morta**: zero equazioni |
| T3 rilassamento lineare | le clausole come disuguaglianze sui numeri reali tra 0 e 1 | il rilassamento ha soluzione anche quando la formula non ce l'ha | **morta**: ammissibile su tutte e 5 (con x = ½ ogni clausola vale 1,5) |
| T4 gradiente | la formula come funzione continua da minimizzare | non sa dire "non c'è soluzione" | **morta**: si ferma in minimi con 4-6 clausole violate e non può distinguere "non c'è" da "non l'ho trovata"; sulle soddisfacibili non trova nemmeno la soluzione che il CDCL trova in pochi conflitti |
| Metodi spettrali (letteratura) | autovalori di matrici costruite dalle clausole | non funzionano alla densità che ci interessa | **morti a densità costante**: dimostrano l'insoddisfacibilità in tempo polinomiale solo da circa n^1,5 clausole in su (Feige e Ofek); sotto, si congettura che nessun metodo veloce ci riesca (ipotesi di Feige, 2002) |

Il rilassamento lineare merita una riga in più, perché è il più istruttivo.
Passando dai valori 0/1 ai numeri reali, ogni formula a tre letterali diventa
"soddisfacibile" mettendo tutte le variabili a metà: ogni clausola somma 1,5,
più di 1. Il rilassamento cancella esattamente l'informazione che serve.
Per recuperarla bisogna salire a gerarchie di rilassamenti sempre più
potenti, e per le casuali ne servono un numero di livelli proporzionale a n
(Schoenebeck, 2008): esponenziale di nuovo.

## La misura che risponde alla tua formula: quanta conoscenza in più serve

Una clausola in più è un vincolo in più, cioè conoscenza in più sulla
soluzione. Ho misurato come cambia la base dell'esponente del CDCL al crescere
della densità, solo sulle istanze insoddisfacibili:

| Clausole per variabile | Base misurata | Conflitti a 180 variabili |
|---|---|---|
| 4,26 | 1,043 | 13.195 |
| 6 | 1,029 | 1.377 |
| 10 | 1,020 | 133 |
| 20 | 1,010 | 36 |
| 40 | 1,007 | 15 |

**Che cosa si vede.** Più conoscenza (più clausole) fa scendere la base, in
modo regolare. Ma a ogni densità **fissa** la base resta sopra 1: la crescita
resta esponenziale, solo più lenta. È quello che prevede la teoria: per la
risoluzione la fatica è circa 2 elevato a n diviso una potenza della densità
(Beame, Karp, Pitassi e Saks, 1998).

**Dove diventa polinomiale.** Quando la densità cresce con n, come la radice
di n, cioè con circa n^1,5 clausole. A quel punto i metodi spettrali danno un
certificato in tempo polinomiale, e anche la risoluzione smette di avere
limiti inferiori esponenziali. Con 180 variabili la radice di n è circa 13:
nel grafico, dalle curve a densità 20 e 40 la crescita è già quasi piatta.

Questa è la tua "formula che lega conoscenza e riduzione", misurata sulle
casuali:

> **la conoscenza necessaria per renderle facili cresce come n^1,5 vincoli.**
> Con meno, anche molto di più del minimo, il costo resta esponenziale.

Ed è coerente con la sezione 7 di `approfondimenti.md`: anche qui non basta
una frazione fissa di conoscenza in più, serve una quantità che cresce con n.

## L'euristica imparata: perché non l'ho rifatta qui

La proposta iniziale era addestrare un'euristica di scelta e misurarla sulle
casuali. I risultati qui sopra rendono il suo esito prevedibile: un'euristica
cambia l'ordine in cui il solver esplora, quindi resta dentro la risoluzione,
e per la risoluzione la crescita sulle casuali è esponenziale per teorema
(Chvátal e Szemerédi, 1988). Un'euristica migliore può abbassare la base di
poco, come fa la densità, ma non portarla a 1. L'esperimento resta in coda
nel piano: costa e conferma quello che il teorema già dice.

## Verdetto

- Nessuna trasformazione standard (pre-processamento, Gauss, rilassamenti
  lineari e continui) cattura le casuali insoddisfacibili alla densità di
  soglia. Ognuna muore per il suo criterio, e la letteratura spiega perché.
- La conoscenza in più (vincoli) riduce la fatica in modo misurabile e
  regolare, ma diventa polinomiale solo quando cresce come n^1,5.
- Le casuali insoddisfacibili sono il caso puro di "nessuna traccia da
  sfruttare": nessuna struttura, nessun canale laterale, nessun costruttore
  con abitudini. È per questo che sono il muro più alto.
