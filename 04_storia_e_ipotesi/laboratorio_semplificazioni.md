# Le strade della semplificazione: che cosa abbiamo provato e che cosa resta

Codice: [codice/fourier.py](../codice/fourier.py), [codice/sufficiente.py](../codice/sufficiente.py). I conti su SVD e geometria sono riportati qui sotto.

Ogni strada qui cerca di **appiattire o comprimere** il circuito prima di contarlo. Per ognuna: che cosa vorrebbe dire, che cosa abbiamo misurato, il verdetto.

## Misurate

### Trasformata di Fourier (Walsh-Hadamard)

| funzione (16 interruttori) | peso fino al livello 3 | frequenze per il 99% del peso |
|---|---:|---:|
| una soglia con pesi | 85% | 4.196 su 65.536 |
| una maggioranza | 77% | 56.771 su 65.536 |
| "tutte scattano", 8 soglie, zona critica | 1,1% | 64.880 su 65.536 |
| "tutte scattano", 64 soglie, zona critica | 1,0% | 32.440 su 65.536 |
| una sola combinazione buona | tutte le frequenze uguali | tutte |

Una soglia da sola si comprime bene **in media**, ed è per questo che le reti neurali si imparano. Il circuito intero no. E l'ago nel pagliaio è il caso peggiore per Fourier: l'approssimazione "sempre spenta" sbaglia su un ingresso su 65.536, ma è proprio quello che il metodo deve trovare. **Morta per il nostro scopo.**

### PCA / SVD

Per le soglie dense casuali servono 16 direzioni su 20 per il 90% della varianza (89 soglie), e 39 su 40 per il 99% (252 soglie). Niente da ridurre: **funziona solo se la matrice dei pesi ha rango basso**, cioè se c'è struttura.

### Geometria: le celle degli iperpiani

Con 20 interruttori (1.048.576 ingressi), quante "celle" diverse formano le soglie: 256 con 8 soglie, circa 4.000 con 12, 180.000–220.000 con 20 (17–21%), circa un milione con 40 (95–98%). Oltre il lineare quasi ogni ingresso sta in una cella sua. **Stesso muro**, visto con la geometria.

### Statistica sufficiente e bisimulazione

Fissando gli interruttori uno alla volta, due rami con lo stesso futuro si possono fondere. La statistica **minima** conta i futuri diversi (larghezza del diagramma di decisione binario ridotto).

| circuito (n = 20) | stati del motore "somme" | statistica minima | rapporto |
|---|---:|---:|---:|
| critico denso, pesi 1 | 25.144 | 2 | 12.572 |
| critico denso, pesi 1000 | 9.138 | 3 | 3.046 |
| molte soluzioni, pesi 1 | 1.173 | 300 | 3,9 |
| molte soluzioni, pesi 1000 (5 soglie) | 35.378 | 2.135 | 16,6 |
| banda | 28 | 1 | 28 |

Nel caso critico la compressione perfetta sarebbe enorme. Ma per sapere quali rami sono equivalenti bisogna conoscerne il futuro, cioè aver già risolto il problema. **La distanza tra 25.144 e 2 è la difficoltà del problema, misurata come memoria.** E con molte soluzioni e pesi grandi bastano 5 soglie per avere più di 2^(n/2) stati minimi.

## Valutate (senza nuovi esperimenti)

| idea | collegamento | verdetto |
|---|---|---|
| Teoria dei grafi e clustering | laboratorio [struttura contro casualità](laboratorio_struttura.md) | vince sulla struttura, non sul caso denso |
| Programmazione dinamica e decomposizione | motori "stati" e "struttura" | costo esponenziale nella larghezza dei pezzi |
| Rinormalizzazione | metodo della cavità, *survey propagation* (Mézard, Parisi e Zecchina, 2002) | fortissima in media, nessuna garanzia nel caso peggiore |
| Emergenza e auto-organizzazione | ricerca locale (WalkSAT), propagazione di messaggi | trova soluzioni, non dimostra che non ce ne sono |
| Minima descrizione (MDL) | è il lemma dei testimoni facili di Williams | è già il cuore del metodo |
| Abstract interpretation | intervalli = controlli singoli; poliedri = programmazione lineare; Sherali-Adams = dominio più fine | misurato nei laboratori H, H2 e nel motore veloce |
| Omomorfismo | dicotomia dei CSP (Bulatov e Zhuk, 2017) | i vincoli a soglia su 0/1 stanno dal lato difficile, per teorema |
| **Ricerca di invarianti** | i nostri generatori di Gauss (modulo 2 e modulo q); in generale il calcolo polinomiale di grado d | **la più promettente**: dimostra che non ci sono soluzioni, ed è già ciò che dà le prove corte nel layer |

## Lo schema

Quasi tutte queste idee sono **rilevatori di struttura** o **approssimazioni in media**. Vincono quando la struttura c'è, o quando basta il comportamento tipico. Il caso difficile, tante soglie dense e casuali in cui si cerca l'unica combinazione buona o si dimostra che non c'è, non ha struttura e non si accontenta della media. Le eccezioni sono la ricerca di invarianti, che dimostra impossibilità, e i limiti non lineari, misurati nel [motore veloce](laboratorio_struttura.md).
