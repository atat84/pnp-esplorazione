# P vs NP: un'esplorazione a quattro mani — indice della cartella

Aggiornato il 27 dicembre 2026.

Questa cartella raccoglie un'esplorazione di P vs NP fatta da un non
specialista insieme a un assistente IA: un'idea di partenza, cinque giorni di
esperimenti, e il verdetto su ogni strada provata. **Nessun esperimento
dimostra niente su P vs NP**: gli esperimenti possono uccidere un'ipotesi,
non dimostrarla.

## Da dove cominciare

1. **`articolo.md`** — il racconto divulgativo di tutto il percorso.
2. **`mappa_flusso.html`** — la corsa verso i traguardi. Da sinistra a destra
   il tempo logico della ricerca: dove ogni strada è nata, quanto è vissuta,
   in che fase è morta e che cosa ha generato dopo. Le strade con il segno
   **?** hanno una **scheda del mistero**: il problema, a che punto siamo,
   che cosa è già fallito, che cosa servirebbe e da dove partire. Dati in
   `flusso_dati.js`.
3. **`mappa_traguardi.html`** — la stessa storia per colonne: le strade, i
   ponti teorici e i quattro traguardi. Si clicca una scheda per vedere solo
   le strade collegate. Dati in `traguardi_dati.js`.
4. **`mappa_ricerca.html`** — tutte le 102 strade in dettaglio, nostre e della
   letteratura, con il loro stato. Dati in `mappa_dati.js`.
5. **`strade_in_corso.md`** — che cosa conviene approfondire adesso e che
   cosa è chiuso. È il documento da leggere per decidere.
6. **`piano_ricerca.md`** — il metodo (sei controlli per uccidere o
   promuovere un'ipotesi) e lo stato di tutte le 20 strade percorse.

## Le cartelle, nell'ordine in cui le abbiamo affrontate

| Cartella | Che cosa c'è | Documento da leggere |
|---|---|---|
| `01_esperimento_iniziale/` | Il primo esperimento SAT a quattro pannelli: casuali, cassetti, regine, parità. Ogni tipo di conoscenza batte solo il suo muro. | (descritto in `articolo.md`) |
| `02_instradatore_e_campagna/` | L'instradatore (un riconoscitore che sceglie il metodo giusto), la campagna "rosso contro blu" in cinque giri, il secondo rosso, la strada 5 con un modello che propone famiglie difficili. | `campagna.md` |
| `03_layer_di_riduzione/` | Il "layer" che riduce ogni problema a pochi problemi "primi": tredici formalizzazioni, misura dei backdoor, compressione e treewidth, le sette esclusioni, la ricerca di una misura che preveda la difficoltà. | `layer_riduzione.md`, `esclusioni.md`, `predittore.md` |
| `04_storia_e_ipotesi/` | I 24 casi storici in cui un problema è diventato facile e i loro tratti comuni; le ipotesi provate: definizioni nuove con prove verificate (cassetti, parità, famiglie nascoste), simmetria, esponente; la libreria di normalizzatori contro il cambio di scrittura; le casuali insoddisfacibili contro tutte le trasformazioni standard. Le prove scritte dai modelli sono in `proposte_llm/`. | `storia_scoperte.md`, `ipotesi1.md`, `ipotesi2.md`, `ipotesi6.md`, `normalizzatori.md`, `casuali.md` |
| `05_conoscenza_e_metacomplessita/` | L'idea "la conoscenza riduce il dominio", corretta e collegata alla meta-complessità; il circuito minimo come formula SAT; le risposte alle domande su scrittura, letteratura, apprendimento, compressione e crittografia; una guida di studio; prove di limiti inferiori sui circuiti scritte da un modello (`limiti_inferiori/`). | `conoscenza.md`, `metacomplessita.md`, `approfondimenti.md`, `guida_studio.html` |
| `codice/` | Tutti gli script Python, insieme perché si usano a vicenda. | — |
| `privato/` | La conversazione di partenza. **Da non pubblicare.** | — |

Ogni cartella tematica contiene i documenti e i risultati (tabelle `.csv` e
grafici `.png`) di quel tema. Nei documenti i file sono citati per nome; se
un nome non è nella stessa cartella, è nella cartella `codice/` (gli script)
oppure in quella del tema indicato nella tabella sopra.

## Come rifare un esperimento

Gli script scrivono i risultati nella cartella da cui li si lancia. Per
rifare un esperimento si entra nella cartella del tema e si lancia lo script
da `codice/`, per esempio:

```
cd 03_layer_di_riduzione
..\.venv\Scripts\python ..\codice\backdoor.py <cartella con le istanze SATLIB>
```

Ogni script spiega in cima che cosa fa, come si usa e che cosa produce.
Servono Python 3.12 con `python-sat`, `ortools` e `matplotlib` (installati
nell'ambiente `.venv`). Le istanze SATLIB pubbliche non sono incluse; si
scaricano dal sito della SATLIB.

Per controllare una prova scritta da un modello:

```
cd 04_storia_e_ipotesi
..\.venv\Scripts\python ..\codice\catena_parita.py controlla proposte_llm\famiglie_sconosciute\A12.cnf proposte_llm\famiglie_sconosciute\A_A12.json
```

(I file `FORMATO.txt` dentro `proposte_llm/` riportano il comando con i
percorsi di quando le prove sono state scritte; vale quello qui sopra.)

## Altri documenti in cima alla cartella

- **`pubblicazione.md`** — dove e come pubblicare il primo articolo, con la
  lista di che cosa includere e che cosa no.
- **`piano_editoriale.md`** — il piano per un canale continuativo invece di
  una pubblicazione sola: struttura, ritmo, la serie di articoli già pronti,
  come chiedere contributi utili.
- **`applicazioni.md`** — se quello che abbiamo costruito serve fuori da
  questa ricerca, valutato pezzo per pezzo.
