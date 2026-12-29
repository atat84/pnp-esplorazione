"""Laboratorio dell'ipotesi A: appiattire le soglie con polinomi APPROSSIMATI.

L'idea. Il trucco di ACC scrive ogni porta come un polinomio di grado basso e
poi conta tutte le combinazioni in blocco. Una soglia scritta ESATTAMENTE ha
grado alto (laboratorio dei motori, parte B). Ma l'algoritmo non deve essere
perfetto: basta un polinomio che sbagli di poco (per esempio meno di 1/3) su
ogni ingresso, perche' poi si arrotonda.

Tre domande, misurate e non dimostrate:
  1. Quanto grado serve per approssimare una soglia con k ingressi?
  2. Che cosa succede se si impilano due livelli (soglie di soglie)?
  3. Il conto finale: fino a quante soglie il trucco batte la forza bruta?

Strumento: per una funzione che dipende solo da QUANTI ingressi sono accesi
(maggioranza, O), il miglior polinomio approssimante si riduce a un polinomio
in una variabile sola, la somma s = 0..k (simmetrizzazione di Minsky e Papert).
Il miglior polinomio di grado d si trova con la programmazione lineare.
"""
import csv
import math
import sys

import numpy as np
from numpy.polynomial import chebyshev as C
from scipy.optimize import linprog

sys.stdout.reconfigure(encoding="utf-8")
RNG = np.random.default_rng(7)


# ---------------------------------------------------------------------------
# Strumento: il miglior polinomio di grado d su un insieme di punti
# ---------------------------------------------------------------------------

def migliore(punti, valori, d, lo, hi):
    """Minimizza l'errore massimo |p(x) - f(x)| sui punti, con p di grado d.
    Base di Chebyshev su [lo, hi] per stabilita' numerica.
    Restituisce (errore, coefficienti)."""
    z = (2 * (np.asarray(punti, float) - lo) / (hi - lo)) - 1
    distinti = len(np.unique(np.round(z, 12)))
    if d >= distinti - 1:
        # con tanti coefficienti quanti punti si interpola esattamente
        d = distinti - 1
    A = C.chebvander(z, d)
    n = d + 1
    f = np.asarray(valori, float)
    #  A c - t <= f   e   -A c - t <= -f
    A_ub = np.vstack([np.hstack([A, -np.ones((len(z), 1))]),
                      np.hstack([-A, -np.ones((len(z), 1))])])
    b_ub = np.concatenate([f, -f])
    obiettivo = np.zeros(n + 1); obiettivo[-1] = 1
    limiti = [(None, None)] * n + [(0, None)]
    r = linprog(obiettivo, A_ub=A_ub, b_ub=b_ub, bounds=limiti, method="highs")
    if r.x is None:
        r = linprog(obiettivo, A_ub=A_ub, b_ub=b_ub, bounds=limiti, method="highs-ipm")
    if r.x is None:
        return float("inf"), np.zeros(n)
    return r.x[-1], r.x[:-1]


def valuta(coeff, x, lo, hi):
    return C.chebval((2 * (np.asarray(x, float) - lo) / (hi - lo)) - 1, coeff)


def grado_minimo(punti, valori, eps, lo, hi, dmax=400):
    """Il grado piu' piccolo con errore <= eps (ricerca binaria)."""
    a, b = 0, 1
    while migliore(punti, valori, b, lo, hi)[0] > eps:
        a, b = b, min(2 * b, dmax)
        if b == dmax:
            break
    while a < b:
        c = (a + b) // 2
        if migliore(punti, valori, c, lo, hi)[0] <= eps:
            b = c
        else:
            a = c + 1
    return b


def maggioranza(k):
    s = np.arange(k + 1)
    return s, (s > k / 2).astype(float)


def porta_o(k):
    s = np.arange(k + 1)
    return s, (s > 0).astype(float)


# ---------------------------------------------------------------------------
# 1. Quanto grado serve
# ---------------------------------------------------------------------------

def parte_1():
    """Polinomio FISSO che deve sbagliare meno di 1/3 su ogni ingresso."""
    righe = []
    print("PARTE 1. Polinomio fisso: quanto grado serve, errore < 1/3", flush=True)
    print("   k    esatto   maggioranza   porta O   radice di k", flush=True)
    for k in (4, 9, 16, 25, 49, 81, 121, 169, 225, 289):
        s, f = maggioranza(k)
        g = grado_minimo(s, f, 1 / 3, 0, k)
        so, fo = porta_o(k)
        go = grado_minimo(so, fo, 1 / 3, 0, k)
        righe.append(dict(parte="1", k=k, esatto=k, g_terzo=g, g_or=go))
        print(f"  {k:>3}    {k:>4}      {g:>4}          {go:>4}       {math.sqrt(k):>5.1f}", flush=True)
    print("  -> per la porta O basta circa la radice di k; per la maggioranza il grado cresce come k (circa k/4)", flush=True)
    return righe


# ---------------------------------------------------------------------------
# 1 bis. Polinomi probabilistici
# ---------------------------------------------------------------------------

def errore_campione(k, r, w):
    """Un livello della costruzione per la soglia [s >= k/2] su k ingressi:
      - si estrae a caso un campione di r ingressi e si stima la somma;
      - stima lontana dalla soglia (oltre w/2): si risponde con la stima;
      - stima vicina: si usa un polinomio della somma vera, esatto in una
        finestra larga w attorno alla soglia (grado 2w).
    Restituisce la probabilita' di sbagliare per colpa del campione, nel caso
    peggiore (calcolata esattamente con la legge ipergeometrica sugli
    ingressi piu' sfavorevoli, quelli vicino alla soglia e ai bordi della finestra)."""
    from scipy.stats import hypergeom
    t = k / 2
    cand = np.unique(np.clip(np.round(t + np.linspace(-3 * w - 3, 3 * w + 3, 121)), 0, k)).astype(int)
    s = cand[:, None]
    X = np.arange(r + 1)[None, :]
    pmf = hypergeom.pmf(X, k, s, r)
    stima = X * k / r
    vicino = np.abs(stima - t) <= w / 2
    dice1 = stima > t + w / 2
    dice0 = stima < t - w / 2
    vero = s >= t
    in_finestra = np.abs(s - t) <= w
    err = (pmf * (vicino & ~in_finestra)).sum(1) + (pmf * (dice1 & ~vero)).sum(1) + (pmf * (dice0 & vero)).sum(1)
    return float(err.max())


_memo = {}
GRIGLIA = sorted({int(round(8 * 1.25 ** i)) for i in range(60)})


def grado_probabilistico(k, eps, ricorsivo=True):
    """Grado di un polinomio probabilistico per una soglia su k ingressi che
    sbaglia con probabilita' <= eps su ogni ingresso.
    Le due decisioni sul campione ("stima sopra", "stima sotto") sono soglie su
    r ingressi: nella versione ricorsiva sono approssimate allo stesso modo con
    errore eps/4 ciascuna; nella versione a un livello sono esatte (grado r).
    Errore totale <= eps/2 (campione) + eps/4 + eps/4 (unione dei limiti).
    Quando il polinomio e' giusto, la risposta e' esattamente 0 o 1."""
    chiave = (k, round(math.log(eps), 3), ricorsivo)
    if chiave in _memo:
        return _memo[chiave]
    migliore_d = k
    if k > 16:
        # taglie del campione da una griglia fissa (fattore 1,25), al massimo meta' degli ingressi
        for r in GRIGLIA:
            if r > k // 2 or r >= migliore_d:
                break
            dr = grado_probabilistico(r, eps / 4) if ricorsivo else r
            if dr >= migliore_d:
                continue
            alto = (migliore_d - dr) // 2
            if alto <= 0 or errore_campione(k, r, alto) > eps / 2:
                continue
            a, b = 0, alto
            while a < b:
                c = (a + b) // 2
                if errore_campione(k, r, c) <= eps / 2:
                    b = c
                else:
                    a = c + 1
            migliore_d = min(migliore_d, dr + 2 * b)
    _memo[chiave] = migliore_d
    return migliore_d


def parte_1bis():
    righe = []
    print("\nPARTE 1 bis. Polinomio probabilistico: su ogni ingresso sbaglia con probabilita' <= errore", flush=True)
    print("        k   fisso (k/4 circa)   a sorte 1 livello   a sorte ricorsivo   ricorsivo e<1/100   radice di k", flush=True)
    for k in (100, 400, 1600, 6400):
        g1 = grado_probabilistico(k, 1 / 3, ricorsivo=False)
        g3 = grado_probabilistico(k, 1 / 3)
        g100 = grado_probabilistico(k, 1e-2)
        righe.append(dict(parte="1bis", k=k, esatto=k, p_livello=g1, p_terzo=g3, p_cento=g100))
        print(f"  {k:>7,}        {k // 4:>6,}             {g1:>6,}              {g3:>6,}              {g100:>6,}"
              f"          {math.sqrt(k):>5.0f}".replace(",", "."), flush=True)
    L, Y = [], []
    for r in righe:
        for eps, c in ((1 / 3, "p_terzo"), (1e-2, "p_cento")):
            L.append([1.0, math.log(r["k"]), 0.5 * math.log(math.log(1 / eps))]); Y.append(math.log(r[c]))
    coef, *_ = np.linalg.lstsq(np.array(L), np.array(Y), rcond=None)
    a, b = math.exp(coef[0]), float(coef[1])
    pend1 = math.log(righe[-1]["p_livello"] / righe[0]["p_livello"]) / math.log(righe[-1]["k"] / righe[0]["k"])
    print(f"  un livello: il grado cresce come k^{pend1:.2f}   (teoria: k^0,67)", flush=True)
    print(f"  ricorsivo:  grado circa {a:.2f} x k^{b:.2f} x radice(ln(1/errore))   (letteratura: k^0,5)", flush=True)
    # legge ideale: esponente 0,5, costante tarata sul punto piu' grande
    ultimo = righe[-1]
    a_ideale = ultimo["p_terzo"] / (ultimo["k"] ** 0.5 * math.sqrt(math.log(3)))
    return righe, ((a, b), (a_ideale, 0.5))


# ---------------------------------------------------------------------------
# 2. Due livelli: soglie di soglie
# ---------------------------------------------------------------------------

def parte_2(n=20, m=9, larghezza=13, delta=0.2):
    """Circuito: m maggioranze, ognuna su 'larghezza' variabili a caso, e sopra
    una maggioranza delle m uscite. Lo si sostituisce con polinomi e si
    controlla su TUTTI i 2^n ingressi."""
    print(f"\nPARTE 2. Due livelli: {m} maggioranze da {larghezza} ingressi, sopra una maggioranza (n={n})", flush=True)
    insiemi = [RNG.choice(n, size=larghezza, replace=False) for _ in range(m)]
    X = ((np.arange(1 << n)[:, None] >> np.arange(n)) & 1).astype(np.int8)
    somme = np.stack([X[:, S].sum(axis=1) for S in insiemi], axis=1)          # 2^n x m
    uscite = (somme > larghezza / 2).astype(int)
    vero = (uscite.sum(axis=1) > m / 2).astype(int)
    righe = []

    def prova(nome, eps_basso, top_robusto):
        s, f = maggioranza(larghezza)
        d_b = grado_minimo(s, f, eps_basso, 0, larghezza)
        _, cb = migliore(s, f, d_b, 0, larghezza)
        y = valuta(cb, somme, 0, larghezza).sum(axis=1)                       # somma delle uscite approssimate
        st, ft = maggioranza(m)
        if top_robusto:
            # il polinomio di sopra deve funzionare anche vicino agli interi, non solo sugli interi
            pt = np.concatenate([i + delta * np.linspace(-1, 1, 9) for i in st])
            vt = np.repeat(ft, 9)
            lo, hi = -delta, m + delta
        else:
            pt, vt, lo, hi = st, ft, 0, m
        d_t = grado_minimo(pt, vt, 1 / 3, lo, hi)
        _, ct = migliore(pt, vt, d_t, lo, hi)
        P = valuta(ct, y, lo, hi)
        sbagliati = int(np.sum((P > 0.5).astype(int) != vero))
        peggiore = float(np.max(np.abs(P - vero)))
        righe.append(dict(parte="2", prova=nome, grado_basso=d_b, grado_alto=d_t, grado_totale=d_b * d_t,
                          sbagliati=sbagliati, su=1 << n, errore_max=round(peggiore, 3)))
        print(f"  {nome:<38} gradi {d_b:>2} x {d_t:>2} = {d_b * d_t:>3}   ingressi sbagliati {sbagliati:>7,} su {1 << n:,}"
              f"   errore peggiore {peggiore:,.2f}".replace(",", "."), flush=True)

    prova("ingenuo (errore 1/3 sotto e sopra)", 1 / 3, False)
    prova("sotto piu' precisi, sopra non robusto", delta / m, False)
    prova("sotto piu' precisi, sopra robusto", delta / m, True)
    print(f"  grado esatto dello stesso circuito: fino a {n} (tutte le variabili)", flush=True)
    return righe


# ---------------------------------------------------------------------------
# 3. Il conto finale
# ---------------------------------------------------------------------------

def log2_monomi(n, D):
    """log2 del numero di monomi di grado <= D in n variabili 0/1."""
    D = min(D, n)
    termini = [math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) for i in range(int(D) + 1)]
    mx = max(termini)
    return (mx + math.log(sum(math.exp(t - mx) for t in termini))) / math.log(2)


def parte_3(leggi, delta=0.2):
    """Il trucco paga se il polinomio ha al massimo circa 2^(0,31 n) monomi:
    e' la taglia sotto cui la moltiplicazione rettangolare veloce di matrici
    valuta il polinomio su tutti i 2^n ingressi in tempo quasi 2^n.
    Gradi presi da due leggi: quella misurata con la nostra costruzione
    (parte 1 bis) e quella ideale della letteratura (radice di k)."""
    print("\nPARTE 3. Il conto con i polinomi probabilistici: fino a quante soglie conviene (porte di sotto con n ingressi)", flush=True)
    print("  le porte di sotto devono sbagliare meno di 1/(3m), cosi' tutte insieme sbagliano meno di 1/3;", flush=True)
    print("  quando sono giuste danno esattamente 0 o 1, quindi la porta di sopra non deve essere robusta", flush=True)
    r = 1.0
    righe = []
    for nome_legge, a in (("legge misurata", leggi[0]), ("legge ideale (radice di k)", leggi[1])):
        print(f"  con la {nome_legge}: grado circa {a[0]:.2f} x k^{a[1]:.2f} x radice(ln(1/errore))", flush=True)
        def grado(k, eps):
            aa, bb = a
            return min(k, aa * k ** bb * math.sqrt(math.log(1 / eps)))

        for n in (1000, 10_000, 100_000, 1_000_000):
            budget = 0.31 * n
            risultati = {}
            for livelli in (1, 2, 3):
                def costa(m):
                    if livelli == 1:
                        D = grado(n, 1 / 3)
                    elif livelli == 2:
                        D = grado(n, 1 / (3 * m)) * grado(m, 1 / 3)
                    else:
                        D = grado(n, 1 / (3 * m)) * grado(m, 1 / (3 * m)) * grado(m, 1 / 3)
                    return log2_monomi(n, math.ceil(D))
                if livelli == 1:
                    risultati[livelli] = "si'" if costa(1) <= budget else "no"
                    continue
                lo, hi = 1, 1
                while hi < 10 * n and costa(hi * 2) <= budget:
                    hi *= 2
                if costa(1) > budget:
                    risultati[livelli] = 0
                    continue
                lo, hi = hi, hi * 2
                while lo + 1 < hi:
                    mid = (lo + hi) // 2
                    if costa(mid) <= budget:
                        lo = mid
                    else:
                        hi = mid
                risultati[livelli] = lo
            righe.append(dict(parte="3", legge=nome_legge, n=n, una_soglia=risultati[1], due_livelli=risultati[2], tre_livelli=risultati[3],
                              rapporto=round(risultati[2] / n, 4)))
            print(f"  n={n:>9,}   una soglia: {risultati[1]:<3}   due livelli: al massimo {risultati[2]:>7,} soglie "
                  f"({100 * risultati[2] / n:.2f}% di n)   tre livelli: al massimo {risultati[3]:>5,}".replace(",", "."), flush=True)

    return righe, r


def disegna(r1, r1b, r2, r3):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, assi = plt.subplots(1, 3, figsize=(17, 5.2))
    ax = assi[0]
    k = [r["k"] for r in r1]
    ax.plot(k, k, "k:", label="grado esatto (= k)")
    ax.plot(k, [r["g_terzo"] for r in r1], "o-", label="maggioranza, polinomio fisso")
    ax.plot(k, [r["g_or"] for r in r1], "^--", label="porta O, polinomio fisso")
    kb = [r["k"] for r in r1b]
    ax.plot(kb, kb, "k:")
    ax.plot(kb, [r["p_livello"] for r in r1b], "s--", label="maggioranza, a sorte, un livello")
    ax.plot(kb, [r["p_terzo"] for r in r1b], "s-", label="maggioranza, a sorte, ricorsivo")
    ax.plot(kb, [math.sqrt(x) for x in kb], color="grey", lw=0.8, label="radice di k")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("ingressi della soglia (k)"); ax.set_ylabel("grado del polinomio")
    ax.set_title("1. Fisso: grado come k. A sorte: come radice di k"); ax.legend(fontsize=8)

    ax = assi[1]
    nomi = [r["prova"].replace(" (", "\n(").replace(", ", ",\n") for r in r2]
    ax.bar(range(len(r2)), [max(r["sbagliati"], 0.5) for r in r2], color=["#c0392b", "#e67e22", "#27ae60"])
    ax.set_yscale("log"); ax.set_xticks(range(len(r2))); ax.set_xticklabels(nomi, fontsize=8)
    for i, r in enumerate(r2):
        ax.text(i, max(r["sbagliati"], 0.5) * 1.3, f"grado {r['grado_totale']}", ha="center", fontsize=9)
    ax.set_ylabel(f"ingressi sbagliati (su {r2[0]['su']:,})".replace(",", "."))
    ax.set_title("2. Impilare due livelli: serve robustezza")

    ax = assi[2]
    for legge, stile in (("legge misurata", "-"), ("legge ideale (radice di k)", "--")):
        rr = [r for r in r3 if r["legge"] == legge]
        n = [r["n"] for r in rr]
        ax.plot(n, [max(r["due_livelli"], 0.8) for r in rr], "o" + stile, label=f"due livelli, {legge}")
        ax.plot(n, [max(r["tre_livelli"], 0.8) for r in rr], "s" + stile, label=f"tre livelli, {legge}")
    ax.plot(n, n, "k:", label="tante soglie quante variabili (n)")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("variabili (n)"); ax.set_ylabel("soglie che il trucco regge")
    ax.set_title("3. Il conto: si vince solo con poche soglie"); ax.legend(fontsize=8)
    fig.suptitle("Ipotesi A: appiattire le soglie con polinomi approssimati")
    fig.tight_layout()
    fig.savefig("approssimati.png", dpi=110)


def main():
    r1 = parte_1()
    r1b, a = parte_1bis()
    r2 = parte_2()
    r3, rob = parte_3(a)
    righe = r1 + r1b + r2 + r3
    chiavi = []
    for r in righe:
        for c in r:
            if c not in chiavi:
                chiavi.append(c)
    with open("approssimati.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=chiavi); w.writeheader(); w.writerows(righe)
    disegna(r1, r1b, r2, r3)
    print("\nscritti approssimati.csv e approssimati.png")


if __name__ == "__main__":
    main()
