"""Laboratorio: il polinomio "a sorte" puo' seguire una legge?

La costruzione del laboratorio A, per la soglia [s >= t] su k interruttori
(t = (k+1)/2, la maggioranza): si guarda un CAMPIONE di r interruttori e si
stima s. Stima lontana dalla soglia: si risponde subito. Stima vicina: si usa
una formula esatta nella finestra |s - t| <= w. Grado r + 2w.

Invece di estrarre il campione a caso, si usa una FAMIGLIA fissa di campioni,
scelta con una legge, e si prende il voto di maggioranza su tutta la famiglia.
Se per OGNI ingresso meno di 1/3 dei campioni sbaglia, la maggioranza e'
sempre giusta: l'algoritmo diventa deterministico e costa (taglia della
famiglia) volte di piu'. E' quello che il metodo di Williams richiede.

Famiglie:
  - a sorte: tutti i sottoinsiemi di r interruttori (riferimento, calcolo esatto);
  - progressioni: {a*i + b mod k : i < r} per ogni a != 0 e b (k primo).
    Due posizioni qualsiasi del campione sono indipendenti: una legge con
    garanzia (disuguaglianza di Chebyshev). Taglia k(k-1);
  - passo fisso: {b + i*passo : i < r}, la legge piu' semplice. Taglia k/r.

L'errore di una famiglia su un ingresso dipende da DOVE sono gli interruttori
accesi, non solo da quanti: si cerca l'ingresso peggiore con un banco di
ingressi (a caso, a blocchi, periodici, allineati alle progressioni) e poi con
una ricerca locale (un avversario che sposta gli interruttori accesi).
"""
import csv
import sys

import numpy as np
from scipy.stats import hypergeom

sys.stdout.reconfigure(encoding="utf-8")
RNG = np.random.default_rng(5)


def decisione_errata(X, s, k, r, w):
    """Frazione dei campioni (righe di X) che fanno sbagliare la costruzione,
    per un ingresso con s accesi. X: conteggi nel campione."""
    t = (k + 1) / 2
    stima = X * k / r
    vicino = np.abs(stima - t) <= w / 2
    dice1 = stima > t + w / 2
    dice0 = stima < t - w / 2
    vero = s >= t
    fuori = abs(s - t) > w
    errata = (vicino & fuori) | (dice1 & (not vero)) | (dice0 & vero)
    return float(errata.mean())


def errore_a_sorte(k, r, w):
    t = (k + 1) / 2
    s = np.arange(k + 1)[:, None]
    X = np.arange(r + 1)[None, :]
    pmf = hypergeom.pmf(X, k, s, r)
    stima = X * k / r
    vicino = np.abs(stima - t) <= w / 2
    dice1 = stima > t + w / 2
    dice0 = stima < t - w / 2
    vero = s >= t
    fuori = np.abs(s - t) > w
    err = (pmf * ((vicino & fuori) | (dice1 & ~vero) | (dice0 & vero))).sum(1)
    return float(err.max())


def famiglia(nome, k, r):
    if nome == "progressioni":
        a = np.arange(1, k)[:, None, None]
        b = np.arange(k)[None, :, None]
        i = np.arange(r)[None, None, :]
        return ((a * i + b) % k).reshape(-1, r).astype(np.int32)
    if nome == "passo fisso":
        passo = k // r
        return (np.arange(passo)[:, None] + passo * np.arange(r)[None, :]).astype(np.int32)
    raise ValueError(nome)


def banco(k, t, larghezza):
    """Ingressi di prova vicino alla soglia: a caso, a blocchi, periodici, allineati."""
    ingressi = []
    for s in range(max(0, t - larghezza), min(k, t + larghezza) + 1, 2):
        for _ in range(2):
            x = np.zeros(k, np.int8); x[RNG.choice(k, s, replace=False)] = 1; ingressi.append(x)
        x = np.zeros(k, np.int8); x[:s] = 1; ingressi.append(x)                              # blocco
        x = np.zeros(k, np.int8); x[(np.arange(s) * k) // max(s, 1)] = 1; ingressi.append(x)  # sparso regolare
        a = int(RNG.integers(1, k))
        x = np.zeros(k, np.int8); x[(a * np.arange(s)) % k] = 1; ingressi.append(x)           # allineato a una progressione
        for d in (2, 3, 4, 7):                                                                # periodico: i primi s/k di ogni periodo
            quota = s / k
            x = ((np.arange(k) % d) < quota * d).astype(np.int8)
            # aggiusta al numero esatto di accesi
            diff = s - int(x.sum())
            pos = np.nonzero(x == (0 if diff > 0 else 1))[0]
            if len(pos) >= abs(diff):
                x[pos[:abs(diff)]] = 1 if diff > 0 else 0
                ingressi.append(x)
    return ingressi


def peggiore(P, ingressi, k, r, w):
    peg, xp = 0.0, None
    for x in ingressi:
        e = decisione_errata(x[P].sum(axis=1), int(x.sum()), k, r, w)
        if e > peg:
            peg, xp = e, x
    return peg, xp


def avversario(P, x0, k, r, w, passi=300):
    """Ricerca locale: sposta un interruttore acceso in un posto spento se
    l'errore non scende. Restituisce l'errore peggiore trovato."""
    x = x0.copy()
    e = decisione_errata(x[P].sum(axis=1), int(x.sum()), k, r, w)
    for _ in range(passi):
        uno = RNG.choice(np.nonzero(x)[0]); zero = RNG.choice(np.nonzero(x == 0)[0])
        x[uno], x[zero] = 0, 1
        e2 = decisione_errata(x[P].sum(axis=1), int(x.sum()), k, r, w)
        if e2 >= e:
            e = e2
        else:
            x[uno], x[zero] = 1, 0
    return e


def grado_minimo(nome, k, eps):
    """Il grado r + 2w piu' piccolo con errore peggiore <= eps. Per le famiglie
    con una legge, l'errore peggiore e' quello trovato da banco + avversario."""
    t = (k + 1) // 2
    migliore = (k, None, None, None)
    for r in sorted({int(x) for x in np.geomspace(5, k // 2, 14)}):
        if r >= migliore[0]:
            break
        if nome == "a sorte":
            errore = lambda w: errore_a_sorte(k, r, w)
        else:
            P = famiglia(nome, k, r)
            ingressi = banco(k, t, 60)
            errore = lambda w: peggiore(P, ingressi, k, r, w)[0]
        alto = (migliore[0] - r) // 2
        if alto <= 0 or errore(alto) > eps:
            continue
        a, b = 0, alto
        while a < b:
            c = (a + b) // 2
            if errore(c) <= eps:
                b = c
            else:
                a = c + 1
        w = b
        if nome != "a sorte":
            # l'avversario prova a far sbagliare di piu'; se ci riesce si allarga la finestra
            while w <= alto:
                _, xp = peggiore(P, ingressi, k, r, w)
                if xp is None or avversario(P, xp, k, r, w) <= eps:
                    break
                w += max(1, w // 10)
            if w > alto:
                continue
        if r + 2 * w < migliore[0]:
            taglia = {"a sorte": None, "progressioni": k * (k - 1), "passo fisso": k // r}[nome]
            migliore = (r + 2 * w, r, w, taglia)
    return migliore


def main():
    righe = []
    print("Il grado piu' piccolo perche', su OGNI ingresso, sbagli al massimo una frazione eps dei campioni")
    print("(per le leggi: ingresso peggiore cercato con un banco e con un avversario)\n")
    for eps, nome_eps in ((1 / 3, "1/3"), (1 / 30, "1/30")):
        print(f"errore ammesso {nome_eps}", flush=True)
        print("      k   a sorte    progressioni (famiglia)      passo fisso (famiglia)", flush=True)
        for k in (101, 211, 401):
            ris = {nome: grado_minimo(nome, k, eps) for nome in ("a sorte", "progressioni", "passo fisso")}
            for nome, (d, r, w, taglia) in ris.items():
                righe.append(dict(errore=nome_eps, k=k, famiglia=nome, grado=d, campione=r, finestra=w, taglia=taglia))

            def cella(nome):
                d, r, w, taglia = ris[nome]
                if r is None:
                    return f"{d:>4} (nessun guadagno)"
                return f"{d:>4} ({taglia:,} campioni)".replace(",", ".") if taglia else f"{d:>4}"
            print(f"  {k:>5}   {cella('a sorte'):>7}    {cella('progressioni'):>26}   {cella('passo fisso'):>24}", flush=True)
        print(flush=True)

    # l'avversario contro il passo fisso, mostrato da vicino
    k, r = 401, 40
    P = famiglia("passo fisso", k, r)
    passo = k // r
    x = ((np.arange(k) % passo) < passo / 2).astype(np.int8)       # accesi: la prima meta' di ogni periodo
    s = int(x.sum())
    e = decisione_errata(x[P].sum(axis=1), s, k, r, 20)
    print(f"Esempio: passo fisso con k={k}, campione di {r}. Ingresso periodico con {s} accesi (soglia {(k + 1) // 2}):")
    print(f"  ogni campione vede o tutti accesi o tutti spenti; sbaglia il {100 * e:.0f}% dei campioni")

    with open("legge.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(righe[0].keys())); w.writeheader(); w.writerows(righe)
    print("\nscritto legge.csv")


if __name__ == "__main__":
    main()
