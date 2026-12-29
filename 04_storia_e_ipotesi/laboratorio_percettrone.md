# Il percettrone binario: strumenti per i sistemi senza struttura

Codice: [codice/percettrone.py](../codice/percettrone.py). Dati: [percettrone.csv](percettrone.csv).

## Il collegamento

Il problema dei nostri laboratori, "trovare interruttori 0/1 che soddisfano tante soglie casuali dense", ha un nome in fisica statistica: **percettrone binario** (o di Ising). Si cerca z in {−1, +1}^n con m = α·n soglie casuali w·z ≥ κ·√n, dove κ è il "margine" richiesto.

Che cosa dice la letteratura:
- **Capacità.** Per κ = 0 le soluzioni esistono fino a α ≈ 0,833 e poi spariscono, per n grande (Krauth e Mézard, 1989, con il metodo delle repliche; Ding e Sun, 2019, hanno dimostrato rigorosamente il limite inferiore). Per variabili reali sulla sfera la capacità è 2 (Gardner, 1988).
- **Perché gli algoritmi falliscono vicino alla capacità.** Quasi tutte le soluzioni sono isolate, come aghi sparsi ("congelate"). Gli algoritmi efficienti trovano soluzioni solo in rari gruppi densi e ben connessi (Baldassi e altri, 2015; Abbe, Li e Sly, 2021; Perkins e Xu, 2021).
- **Una barriera generale:** la "proprietà del vuoto di sovrapposizione" di Gamarnik. Quando le soluzioni sono separate da vuoti, gli algoritmi che procedono per piccoli passi stabili non possono arrivarci (Gamarnik, Kızıldağ, Perkins e Xu, 2022, per il percettrone binario simmetrico).
- **Per dimostrare l'impossibilità** su sistemi casuali esistono la refutazione spettrale e le somme di quadrati (Feige e Ofek; Allen, O'Donnell e Witmer, 2015). Funzionano quando i vincoli sono molti più del necessario e falliscono vicino alla soglia (ipotesi di Feige).

Le nostre istanze critiche (circa una soluzione attesa, soglie che scattano il 97% delle volte) sono percettroni binari **con margine negativo**, vicini alla loro capacità.

## A. Trovare soluzioni (κ = 0, n = 40)

| α | esistono davvero (CP-SAT) | propagazione di messaggi con decimazione | ricerca locale (WalkSAT per soglie) |
|---:|---:|---:|---:|
| 0,2 – 0,7 | 10 su 10 | 10 | 10 |
| 0,8 | 10 su 10 | 9 | 10 |
| 0,9 | 9 su 10 | 7 | 9 |
| 1,0 | 6 su 10 | 3 | 4 |
| 1,2 | 1 su 10 | 0 | 1 |

A n = 40 la soglia reale cade intorno a 1, più in alto di 0,833 per effetto della taglia finita. I due algoritmi trovano quasi tutto quello che esiste, la ricerca locale anche meglio della propagazione di messaggi. La difficoltà della letteratura, le soluzioni isolate, emerge per n grande: qui il buco tra "esiste" e "lo trovo" è ancora piccolo.

## B. Dimostrare che non ci sono soluzioni (κ > 0, n = 40)

Su 5 istanze per punto: da che α le soluzioni spariscono davvero, e da che α ciascun metodo lo dimostra.

| κ | spariscono davvero | programmazione lineare | somme di quadrati, grado 2 | refutazione spettrale |
|---:|---|---|---|---|
| 0,5 | da 0,8 | da 0,8 (4 su 5), poi tutte | da 0,8 (3 su 5), poi tutte | mai, fino a 6,4 |
| 1,0 | da 0,2 (2 su 5), da 0,4 tutte | da 0,4 | da 0,4 | mai, fino a 6,4 |
| 1,5 | da 0,2 (4 su 5) | da 0,2 (2 su 5) | da 0,2 (2 su 5) | da 3,2 |
| 2,0 | da 0,2 | da 0,2 | da 0,2 | da 0,8 |

Con margine positivo, programmazione lineare e somme di quadrati dimostrano l'impossibilità **quasi esattamente dove la soluzione sparisce**. La refutazione spettrale (il solo autovalore più grande) è molto più debole. A questa taglia le somme di quadrati di grado 2 non aggiungono quasi nulla alla programmazione lineare.

## La chiave: il segno del margine

- **Margine positivo (κ > 0):** il punto "tutti a metà" (z = 0) non soddisfa le soglie. I metodi che ragionano con frazioni e medie hanno qualcosa da escludere, e funzionano.
- **Margine zero o negativo (κ ≤ 0):** z = 0 soddisfa tutte le soglie. Programmazione lineare, somme di quadrati e refutazione spettrale sono **ciechi per costruzione**: c'è sempre un punto frazionario che accontenta tutti.

Le nostre istanze critiche hanno margine negativo. È la spiegazione unica di ciò che abbiamo misurato nel laboratorio H2 ("tutti a metà" soddisfa il 100% delle soglie), nel motore veloce e qui. Il conflitto esiste solo perché ogni interruttore deve essere +1 oppure −1, e nessun metodo convesso lo vede.

## Che cosa abbiamo imparato

1. Gli strumenti pensati per i sistemi senza struttura **funzionano quando il problema ha un margine positivo**, e lì sono quasi perfetti anche a taglia piccola.
2. Il nostro caso difficile ha margine negativo: è proprio la zona dove la letteratura prevede (e noi misuriamo) la cecità dei metodi convessi e, per n grande, il fallimento degli algoritmi a piccoli passi.
3. Per dimostrare impossibilità con margine negativo servono argomenti che usino davvero il fatto che le variabili sono ±1: invarianti (parità, conteggi modulo p) o gerarchie di grado crescente. È il motivo per cui abbiamo costruito il [cercatore di invarianti](normalizzatori.md).
