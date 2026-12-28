# Campagna "rosso contro blu": registro

**Ipotesi sotto esame.** Esiste un insieme finito di riconoscitori che rende l'instradatore veloce su ogni travestimento economico di una formula strutturata.

**Criterio di morte (fissato prima del giro 3).** Dopo cinque giri, la squadra rossa trova ancora un travestimento che costa poche righe di codice e riporta l'instradatore al costo del solver da solo.

**Regole.** Il rosso propone travestimenti che conservano le soluzioni; il blu aggiunge riconoscitori; ogni riconoscitore deve essere polinomiale e il suo lavoro viene contato. Ogni risposta dell'instradatore è confrontata con un solver indipendente.

| Giro | Mossa del rosso | Costo per il rosso | Risposta del blu | Esito sulle formule strutturate |
|---|---|---|---|---|
| 1 | Rinomina, rimescolamento, inversione dei segni | 3 righe | Riconoscimento indipendente dai nomi e dai segni | Blu |
| 2 | Maschera "E": ogni variabile diventa (a E b) | 4 righe | Fusione delle variabili gemelle | Blu |
| 3 | Maschera XOR: ogni variabile diventa (a ≠ b) | 1 riga cambiata | Fusione di qualunque gruppo di 2 variabili usato come una sola | Blu |
| 4 | Maschera a maggioranza: ogni variabile diventa "almeno 2 tra a, b, c" | 4 righe | Stesso meccanismo esteso ai gruppi di 3 | Blu, ma il riconoscimento costa fino a 100 volte il solver |
| 5 | Cambio di scrittura: i cassetti in binario, senza variabili sostituite | 15 righe | Nessuna: non c'è nessun gruppo da fondere e nessun "al massimo uno" da trovare | **Rosso** |

Dettagli e numeri in `instradatore.csv`. I numeri finali del giro 5 (vicoli ciechi o somme; "solo CP-SAT" è il solver a conteggio senza il nostro riconoscimento):

| Formula | Versione | Solo CDCL | Solo CP-SAT | Instradatore | Riconoscimento |
|---|---|---|---|---|---|
| Cassetti (5) | in chiaro | 158 | 1 | 1 | 18.976 |
| Cassetti (5) | mascherata E | 20.794 | 1 | 28 | 47.067 |
| Cassetti (5) | mascherata XOR | 638.782 | 183.531 | 1 | 27.386 |
| Cassetti (5) | mascherata MAG | oltre 2 M | 78.446 | 1 | 602.541 |
| Parità (30) | in chiaro | 968 | 325 | 30 | 7.884 |
| Parità (30) | mascherata XOR | 2.102.935 | 366.011 | 30 | 24.108 |
| Parità (30) | mascherata MAG | oltre 2 M | 383.093 | 30 | 358.324 |
| Regine (8) | in chiaro | 16 | 1 | 30 | 1.826.226 |
| Regine (8) | mascherata MAG | 9.720 | 1 | 30 | 44.787.943 |
| Casuale (80) | in chiaro | 226 | 1 | 226 | 99.537 |
| Casuale (80) | mascherata E | 6.967 | 177 | 24 | 117.800 |
| **Cassetti binari (8)** | altra scrittura | 6.912 | 6.447 | **6.912** | 118.008 |

Due fatti che non avevo previsto:

- **Un solver moderno contiene già il nostro instradatore.** La colonna "solo CP-SAT" vale 1 su cassetti, regine e casuali in chiaro: il suo pre-processamento riconosce da solo i vincoli "al massimo uno". Il nostro riconoscimento aggiunge valore solo rispetto al CDCL puro, e sulle maschere (dove CP-SAT da solo sale a centinaia di migliaia).
- **Il riconoscimento costa più del problema.** Sulle regine mascherate a maggioranza: 44,8 milioni di passi di riconoscimento per risparmiare 9.690 vicoli ciechi.

## Verdetto

L'ipotesi è morta al giro 5, come previsto dalla teoria. Il blu ha vinto i quattro giri in cui il travestimento era una *sostituzione* di variabili: ogni sostituzione locale si smonta con un metodo generale (cercare gruppi di variabili usate solo attraverso una loro combinazione). Ha perso appena il rosso ha cambiato *rappresentazione* del problema anziché mascherarne i pezzi: nei cassetti in binario il vincolo "al massimo un piccione per cassetto" non è scritto da nessuna parte, è una conseguenza di tutte le clausole insieme.

Tre cose imparate:

1. **I travestimenti locali si battono tutti con un'idea sola.** Non serve un riconoscitore per maschera: serve un riconoscitore di "gruppi usati come una variabile sola".
2. **Il costo del riconoscimento cresce in fretta.** Con i gruppi di 3 il lavoro di riconoscimento supera di 10-100 volte quello del solver. Con gruppi di 4 o 5 diventerebbe esso stesso il collo di bottiglia. Questa è la forma concreta del fatto noto che riconoscere la struttura è a sua volta un problema difficile.
3. **Il cambio di rappresentazione è la mossa che vince sempre.** Il blu dovrebbe *dedurre* il vincolo nascosto, non riconoscerlo; e dedurre vincoli è esattamente il lavoro del solver, con i suoi muri esponenziali.

## Ipotesi nuove nate dalla campagna

- **H6.** "Un riconoscitore di gruppi di taglia k trova ogni maschera di taglia k." Verificata per k = 2 e 3 sulle nostre formule. Il costo cresce come n·(numero di candidati)^(k-1): già per k = 3 è il termine dominante. Non la si spinge oltre: il limite è il costo, non la correttezza.
- **H7.** "Le formule reali contengono struttura che l'instradatore sa sfruttare." Verificata su 153 istanze SATLIB di 10 famiglie (`istanze_reali.csv`, `istanze_reali.png`). Esito: **viva solo su una nicchia**. Meglio del CDCL su 22 istanze, peggio su 4, uguale su 127. Le 22 sono quasi tutte le famiglie Dubois (mediana 157 → 50) e Pret (1.008 → 70), che sono equazioni di parità travestite: lì Gauss le risolve. Su casuali, colorazione, parità "reale" (codificata diversamente) e circuiti: nessun guadagno, e il riconoscimento costa fino a 13 milioni di passi (famiglia ssa) per 13 vicoli ciechi. I solver che fanno già eliminazione di Gauss (per esempio CryptoMiniSat) coprono la stessa nicchia.
- **H8.** "Un LLM è un rosso più creativo di noi." Non ancora provata: le cinque mosse qui sopra le ho generate io come modello, quindi la campagna è già stata, di fatto, LLM contro codice. Resta da provare un LLM *diverso* come rosso, con il controllo 3 del piano.


---

# Secondo rosso (27 dicembre 2026)

Un modello diverso (Opus) ha fatto da squadra rossa senza conoscere i miei ragionamenti: sei mosse nuove in `rosso2.py`, verificate da lui per conservazione della soddisfacibilità e da me contro il CDCL. Risultati in `campagna_rosso2.csv` (script `campagna_rosso2.py`).

**Primo passaggio: 5 mosse su 6 battono l'instradatore.** Ma tre lo battono per un motivo banale: l'instradatore non faceva il pre-processamento che ogni solver fa (propagazione delle unità, eliminazione delle variabili con poche occorrenze). Bastava aggiungere variabili "di passaggio" per accecare il riconoscimento.

**Risposta del blu: pre-elaborazione standard** (passo -1 in `instradatore.py`), con ricostruzione della soluzione. Secondo passaggio:

| Mossa del rosso | Righe | Cassetti (5): CDCL → instradatore | Parità (30) | Esito |
|---|---|---|---|---|
| Catena di Tseitin (ogni clausola spezzata in anelli) | 8 | 159 → 1 | 731 → 18 | Blu |
| Indebolimento per risoluzione (C → C∨z, C∨¬z) | 6 | 457 → 1 | 966 → 16 | Blu |
| Interruttore globale (C → C∨f, con f forzata falsa) | 3 | 147 → 1 | 558 → 16 | Blu |
| **XOR sovrapposto** (x = yᵢ ⊕ yᵢ₊₁ lungo una catena) | 10 | 3.252 → 3.252 | **427.343 → 428.345** | **Rosso** |
| "Al massimo uno" sequenziale (Sinz) | 15 | 110 → 95 | invariata | pari |
| **"Al massimo uno" binario** | 15 | **125 → 124** | invariata | **Rosso** sui cassetti |

**Lezione.** Le mosse che aggiungono variabili ausiliarie *locali* si annullano con il pre-processamento classico (eliminazione per risoluzione: un'idea del 1960, Davis-Putnam). Le due mosse che restano vincenti cambiano la *rappresentazione* globale: l'XOR sovrapposto rende ogni variabile originale una combinazione di due vicine lungo una catena, e la codifica binaria toglie di mezzo il grafo dei conflitti. Sono la stessa famiglia di mossa dei cassetti in binario del giro 5, e il lemma in `layer_teoria.md` spiega perché non esiste risposta generale.

Dato onesto: il secondo rosso ha trovato in un colpo due mosse vincenti vere, dove io ne avevo trovata una in cinque giri. Un rosso indipendente vale.

---

# Strada 5: "un LLM propone, un verificatore certifica" (27 dicembre 2026)

**Disegno.** Un modello diverso (Sonnet) propone 8 famiglie di formule che prevede difficili (`proposte5.py`); il verificatore (`verifica5.py`) misura i conflitti di CDCL e CP-SAT e confronta con tre riferimenti noti a parità di variabili. Criterio fissato prima: una famiglia vince se, tra 60 e 150 variabili, costa al CDCL più del riferimento più difficile.

**Esito** (`verifica5.csv`, `verifica5.png`):

| Famiglia proposta | Previsione | Misura | Esito |
|---|---|---|---|
| Tseitin su grafo 4-regolare | difficile | 341.385 conflitti a 64 var. (cassetti a 72: 48.010) | **vince** |
| Cassetti sparsi (grado 4) | difficile per CDCL | 514.936 a 148 var. | **vince** |
| 4-SAT casuale a 9,9 | molto più duro del 3-SAT | 19.087 a 70 var., sotto i cassetti | pari |
| Counting mod 3 | duro per entrambi | 185 conflitti; CP-SAT 1 | banale |
| Fattorizzazione di un primo | esponenziale | 43 conflitti | banale |
| Subset sum | esponenziale | 671 conflitti | banale |
| Ramsey R(4,4) | "durissimo" a 16-17 | 1.670 conflitti | banale |
| XOR + 3-SAT | esponenziale | 17 conflitti | banale |

**Lettura.** Il proponente sbaglia 5 previsioni su 8, a volte di quattro ordini di grandezza. La coppia proponente + verificatore produce però 2 famiglie difficili certificate, entrambe variazioni di famiglie già note (Tseitin su espansori; cassetti su grafi bipartiti sparsi), quindi nulla di nuovo per il campo. Il meccanismo funziona esattamente come previsto: l'LLM è un generatore di candidati, il verificatore è l'unica fonte di verità.
