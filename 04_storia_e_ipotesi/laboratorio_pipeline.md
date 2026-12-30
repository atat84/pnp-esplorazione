# La pipeline per la struttura nascosta

Codice: [codice/pipeline_struttura.py](../codice/pipeline_struttura.py). Dati: [pipeline_struttura.csv](pipeline_struttura.csv).

![La mappa vincoli × interruttori prima e dopo](pipeline_mappe.png)

## L'idea

Come il layer di riduzione, ma per **trovare** la struttura invece di usarla. Ogni stadio porta il suo contributo:

1. **Trasformazioni esplorative**: polarità (segni nella forma naturale), eliminazione dei veri collegamenti (variabili che compaiono una volta positive e una negative, come nelle catene di Tseitin), eliminazione generale, sottoassunzione, tre riordini (Cuthill-McKee, spettrale, canonico per simmetria).
2. **Rilevatori di regolarità**: invarianti lineari modulo p, larghezza ad albero, simmetria (raffinamento dei colori di Weisfeiler-Leman), comprimibilità (una misura pratica della complessità di Kolmogorov), banda.
3. **Valutazione**: il costo del miglior motore che la struttura trovata rende possibile (certificato a invarianti, oppure programmazione dinamica sulla larghezza ad albero), in "interruttori risparmiati".
4. **Iterazione**: a ogni giro si prova ogni trasformazione e si tiene la migliore (al massimo 3 giri). Il percorso scelto si registra.

La **mappa vincoli × interruttori** è la tabella "accesi/spenti": una riga per vincolo, una colonna per interruttore. I riordini permutano righe e colonne finché compare un disegno.

## Risultati

Ogni famiglia è stata **offuscata apposta**: niente, rinomina e segni casuali, oppure anche catene di Tseitin che spezzano ogni clausola in anelli con variabili nuove.

| famiglia | nessuno | rinomina + segni | + catene di Tseitin |
|---|---|---|---|
| Parità su grafo | invariante modulo 2 | ritrovato | ritrovato (eliminazione dei collegamenti → riordino) |
| Urquhart 4×4 | modulo 2 | ritrovato | ritrovato (da larghezza 416 a 11) |
| Conteggio modulo 3 | modulo 3 | ritrovato (polarità → riordino) | ritrovato (eliminazione dei collegamenti → polarità) |
| Scacchiera mutilata 6 | modulo 3 | ritrovato (riordino → polarità) | ritrovato |
| Cassetti, sassolini, ordinamento | nessun invariante lineare (corretto) | idem | idem |
| **Casuali 3-SAT e 4-SAT (controllo)** | **nessun invariante** | **nessuno** | **nessuno** |

**9 strutture nascoste su 9 ritrovate, nessun falso allarme sul controllo.** La pipeline sceglie da sola le trasformazioni giuste e nell'ordine giusto: per esempio, contro le catene di Tseitin prima elimina i collegamenti e poi rimette i segni.

Una prima versione mancava la scacchiera con le catene: l'eliminazione era troppo aggressiva e toglieva anche variabili del problema, distruggendo la forma "esattamente uno". Separare "elimina solo i collegamenti" da "eliminazione generale" ha risolto.

Sulle famiglie senza invarianti lineari la pipeline usa la programmazione dinamica sulla larghezza ad albero. A queste taglie il risolutore generico (CDCL) spesso fa meglio: la pipeline vince dove trova invarianti, il risolutore altrove. Il layer usa entrambi.

## Che cosa abbiamo imparato

1. La struttura nascosta **da trasformazioni semplici** (nomi, segni, spezzature) si ritrova in modo affidabile e automatico.
2. Le casuali restano rumore anche dopo ogni trasformazione: la pipeline non inventa struttura, ed è la prova che il controllo funziona.
3. Il limite è lo stesso di tutta la ricerca: la pipeline vede la struttura **che c'è**. Il caso difficile dei limiti inferiori (soglie dense, margine negativo) è difficile proprio perché non ne ha.
4. Prossimo passo naturale: mettere la pipeline davanti al layer, così ogni formula del banco passa prima di qui.
