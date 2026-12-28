# Dove e come pubblicare l'articolo

Appunto per organizzarsi. L'articolo è `articolo.md`; immagini: `risultati_sat.png`, `instradatore.png`.

## Ordine di pubblicazione

| # | Dove | Cosa | Perché prima/dopo |
|---|---|---|---|
| 1 | **GitHub** (repository pubblico) | Codice, dati, grafici, mappa, piano, campagna. L'articolo come README. | È il link che manca in fondo al pezzo. Senza, nessuno può rifare gli esperimenti e l'articolo perde metà del valore. |
| 2 | **Medium** o blog personale | Il testo dell'articolo con le due immagini e il link al repository | Pubblico generalista, nessun filtro, commenti aperti. |
| 3 | **LinkedIn** | Post di 10 righe che rimanda all'articolo | Rete già esistente. Taglio: "ho provato, mi sono schiantato, ecco cosa ho imparato sugli assistenti IA". |
| 4 | **Hacker News** (Show HN) o **r/compsci** | Link all'articolo | Solo dopo i primi tre. Arrivano i commenti competenti, anche duri: è la validazione umana del piano. |

Da evitare in prima battuta: arXiv (non è un articolo scientifico), riviste, email a professori. Mai le parole "dimostrazione" o "soluzione" nel titolo.

## Prima di pubblicare

- [ ] Rileggere `articolo.md` e decidere se tenere la parte sull'assistente IA che assecondava (non è nominato).
- [ ] Sostituire `[inserire il link]` in fondo con l'indirizzo del repository.
- [ ] Aggiornare l'articolo con l'esito del giro 5 (maschere locali battute, cambio di rappresentazione no) e del test sulle istanze reali.
- [ ] Creare il repository: `git init`, un `README.md` (= articolo), un `requirements.txt` (matplotlib, python-sat, ortools), escludere `.venv/`, `__pycache__/` e `Conversazione.txt`.
- [ ] Verificare che `esperimento_sat.py` e `instradatore.py` girino da zero con le istruzioni del README.
- [ ] Controllare le due immagini a dimensione reale.

## Dopo la pubblicazione

- Raccogliere ogni commento competente in `campagna.md` o nella mappa (controllo 5 del piano: validazione umana).
- Non rispondere subito alle critiche: verificarle prima con il metodo del piano.


## Aggiornamento del 27 dicembre 2026: che cosa c'è da pubblicare adesso

Il materiale è cresciuto. Ordine di importanza per un lettore esterno:

1. **`articolo.md`** — il pezzo divulgativo. È il README del repository.
2. **`mappa_ricerca.html` + `mappa_dati.js`** — 86 strade con il loro stato. È
   la cosa più originale del progetto: nessuno tiene una mappa così, e
   distingue quello che abbiamo fatto noi da quello che è letteratura.
3. **`storia_scoperte.md`** — i 24 casi storici e i loro tratti comuni, con lo
   schema per formulare ipotesi. È il documento più utile per chi arriva con
   un'idea sua.
4. **`esclusioni.md`** — le sette porte chiuse, con le condizioni per uscirne.
5. Gli esperimenti, ognuno con il suo documento: `ipotesi1.md` (definizioni
   nuove), `ipotesi2.md` (simmetria), `ipotesi6.md` (l'esponente),
   `layer_riduzione.md`, `predittore.md`, `campagna.md`.

**Da non pubblicare**: la cartella `privato/` (contiene `Conversazione.txt`,
la conversazione privata di partenza), `.venv`, `__pycache__`,
`.playwright-mcp`. Il file `.gitignore` nella cartella li esclude già tutti
se si usa git.

**Struttura della cartella** (riordinata il 27 dicembre 2026): vedi
`LEGGIMI.md`, che fa da indice e può diventare il README del repository
insieme all'articolo.

**Avvertenza da mettere in evidenza nel README**, perché è il punto in cui un
lettore esperto giudicherà la serietà del lavoro: nessuno di questi
esperimenti dimostra niente su P vs NP, e due dei risultati che sembravano
nuovi (la disomogeneità del grado come predittore, la prova estesa dei
cassetti) erano già in letteratura; l'ho verificato e scritto nei documenti.
Dirlo prima che lo dica qualcun altro è l'unico modo di essere presi sul
serio.