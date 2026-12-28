# Una misura veloce che prevede la difficoltà

Aggiornato il 27 dicembre 2026. Codice in `predittore.py`, dati in
`predittore.csv` e `predittore_correlazioni.csv`, grafico in `predittore.png`.

## Perché questo esperimento

Era l'unico punto rimasto aperto in `esclusioni.md`. Le sette porte chiuse
escludono i metodi per **risolvere** SAT. Nessuna esclude una misura che
**descriva** quanto un'istanza è dura. Una misura del genere non dimostra
niente su P vs NP, ma serve davvero (scegliere il solver, scegliere la
codifica, stimare il tempo) e, se fosse buona, direbbe dove vive la
difficoltà.

Le due misure che avevamo trovato nei giorni scorsi, backdoor e treewidth,
sono lente e, come si vedrà, prevedono male.

## Protocollo, deciso prima di guardare i risultati

- 94 istanze da 15 famiglie: le nostre (cassetti, regine, parità, casuali),
  i mascheramenti, le 8 famiglie proposte dalla strada 5, e le SATLIB
  (uf, uuf, flat, dubois, pret, parity, ssa, bf).
- Bersaglio: log₂ dei conflitti del CDCL, con limite a 2 milioni.
- 14 candidati calcolabili in fretta, più le tre misure note per confronto.
- Si riporta la correlazione di rango (Spearman) e soprattutto quella **a
  parità di numero di variabili**: una misura che prevede solo perché cresce
  con n non dice niente di nuovo.
- Controllo di robustezza: si rifà tutto togliendo una famiglia alla volta.

## Risultati

| Misura | A parità di n | Lascia-fuori-una-famiglia (min, max) | Secondi | Usa il solver? |
|---|---|---|---|---|
| Sondaggio CDCL, 2000 conflitti | **+0,98** | | 0,001 | sì (circolare) |
| **Larghezza delle clausole imparate** | **+0,76** | +0,71, +0,85 | 0,003 | sì, budget fisso |
| Salto di larghezza | +0,70 | | 0,003 | sì, budget fisso |
| **Disomogeneità del grado** | **−0,56** | −0,64, −0,52 | 0,000 | **no** |
| Resistenza al pre-processamento | +0,39 | +0,31, +0,48 | 0,001 | no |
| Propagazione | −0,35 | −0,44, −0,28 | 0,000 | no |
| Backdoor / n | +0,35 | +0,28, +0,46 | 5 s di budget | no |
| Lunghezza media delle clausole | +0,27 | | 0,000 | no |
| Frazione Horn | −0,27 | | 0,000 | no |
| Densità (clausole / variabili) | −0,07 | | 0,000 | no |
| **Treewidth / n** | **−0,03** | −0,13, +0,02 | lenta | no |
| Numero di variabili | 0,00 per costruzione | | | |

### Che cosa vuol dire

**Il sondaggio CDCL va escluso**: misurare i conflitti in un budget fisso e
poi prevedere i conflitti totali è quasi circolare. Lo riporto per onestà, non
come risultato.

**La larghezza delle clausole imparate (+0,76) è il risultato con una ragione
teorica dietro.** Si fanno girare 2000 conflitti e si guarda quanto sono lunghe
in media le clausole che il solver impara. Il teorema di Ben-Sasson e
Wigderson (2001) lega la **larghezza** di una refutazione alla sua
**lunghezza**: se servono clausole larghe, la prova è lunga. Qui si vede
succedere in pratica, su famiglie che il teorema non copre tutte, in tre
millesimi di secondo.

**La disomogeneità del grado (−0,56) è la migliore misura che non usa il
solver e costa zero.** Si costruisce il grafo delle variabili (due variabili
sono vicine se stanno nella stessa clausola) e si guarda quanto variano i
gradi: deviazione standard divisa per media. Il segno è negativo: **più il
grafo è regolare, più l'istanza è dura**. Cassetti, parità e casuali alla
soglia sono quasi perfettamente regolari; le istanze industriali (circuiti ssa
e bf) hanno gradi molto diversi tra loro e sono facili. È coerente con la
teoria degli espansori, dove la durezza viene dall'uniformità.

**Non è una scoperta, e l'ho verificato subito.** Questa misura è già una
delle caratteristiche di SATzilla, il sistema che dal 2008 sceglie quale
solver lanciare in base all'istanza: si chiama "variation coefficient of
variable graph node degrees" ed è nella lista dalla prima versione. Il mio
contributo qui non è la misura, è il **confronto isolato**: mettere quella
caratteristica a tu per tu con backdoor e treewidth sulle nostre famiglie e
vedere che le batte entrambe. SATzilla usa decine di caratteristiche insieme
con una regressione, e non dice quale pesa di più; il confronto a una a una
non l'ho trovato fatto in questa forma, ma è un'osservazione, non un
risultato.

**Il confronto che conta**: la disomogeneità del grado, gratis, prevede
meglio del backdoor (che costa secondi di ottimizzazione) e molto meglio
della treewidth (che è praticamente scorrelata, −0,03). Le due misure che
avevamo usato nei giorni scorsi per dire "il layer costa esponenziale" sono
buone come **limiti superiori al costo di un metodo**, ma cattive come
**previsioni della fatica reale**. Sono due cose diverse e ora lo sappiamo
con i numeri.

**Robustezza**: togliendo una famiglia alla volta (15 prove), l'ordine resta
lo stesso e nessuna misura cambia segno. Non è un effetto di una famiglia
sola.

## Che cosa si potrebbe farne

Non tocca P vs NP, e va detto in chiaro. E dopo la verifica sulla
letteratura, va ridimensionato anche come risultato pratico: le due misure
migliori (larghezza imparata, disomogeneità del grado) sono entrambe già
note e già in uso nei sistemi di scelta del solver.

Quello che resta, ed è onesto rivendicare solo questo:

1. **Il verdetto negativo su backdoor e treewidth come predittori.** Erano le
   due misure che avevamo usato per dire "il layer costa esponenziale". Sono
   valide per quello (sono limiti superiori al costo di un metodo) e cattive
   per prevedere la fatica reale. Treewidth a −0,03 è praticamente rumore.
   Questa distinzione non l'avevo in testa prima di misurarla.
2. **La conferma che la regolarità del grafo è il segnale più forte
   disponibile a costo zero**, sulle nostre famiglie e sulle SATLIB insieme.

Se qualcuno volesse portarlo fuori, servirebbe rifarlo sulle istanze delle
competizioni SAT (migliaia, non 94) e confrontarlo con i modelli di SATzilla
nella loro interezza, non una caratteristica alla volta. Senza quel lavoro,
questo resta materiale interno al progetto. Non va nell'articolo come
scoperta.
