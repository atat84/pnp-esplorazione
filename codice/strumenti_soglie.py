"""Tre strumenti dal mondo dei sistemi senza struttura, provati sui circuiti a soglia (filone 2).

1. COMPRESSED SENSING. Una soluzione nascosta x* con k interruttori accesi; il circuito
   ha soglie costruite perche' x* le soddisfi a filo (ogni misura w.x = w.x* scritta come
   due soglie, >= e <=). Programmazione lineare: minimizzare la somma degli x con
   0 <= x <= 1. La teoria del compressed sensing dice che, se x* e' SPARSO e le misure
   bastano, la soluzione del programma lineare e' esattamente x*. Se x* e' denso, no.

2. SISTEMA DINAMICO (risolutore analogico alla Ercsey-Ravasz e Toroczkai, 2011).
   Interruttori continui s in [-1, 1], un peso a_g per ogni soglia. Si scende lungo
   l'energia V = sum_g a_g * (violazione_g)^2, e i pesi delle soglie violate crescono in
   modo esponenziale, cosi' il sistema non resta incastrato. Confronto con la ricerca locale
   sul percettrone binario, al crescere di n: quanti passi servono.

3. APPRENDIMENTO. Imparare il circuito (AND di m soglie, tarato per accendersi meta'
   delle volte) da esempi, con una piccola rete neurale. Imparare in fretta i circuiti a
   soglia darebbe limiti inferiori (Fortnow e Klivans, 2009), ma si crede che sia
   impossibile nel caso peggiore (i circuiti a soglia sanno fare crittografia).
"""
import math
import sys
import time

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from percettrone import istanza as perc_istanza, ricerca_locale  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")


# ---------------------------------------------------------------------------
# 1. Compressed sensing
# ---------------------------------------------------------------------------

def compressed_sensing(n, misure, k, rng):
    x = np.zeros(n); x[rng.choice(n, k, replace=False)] = 1
    W = rng.choice(np.array([-1.0, 1.0]), size=(misure, n))
    b = W @ x
    # le due soglie w.x >= b e -w.x >= -b = l'uguaglianza w.x = b
    r = linprog(np.ones(n), A_eq=W, b_eq=b, bounds=[(0, 1)] * n, method="highs")
    if r.status != 0:
        return False
    return bool(np.allclose(r.x, x, atol=1e-6))


def parte_1(rng):
    n = 100
    print(f"1. COMPRESSED SENSING (n = {n}): quante volte la programmazione lineare ritrova ESATTAMENTE la soluzione nascosta (su 10)")
    print("   accesi k \\ misure   " + "".join(f"{m:>6}" for m in (10, 20, 40, 60, 80, 100)), flush=True)
    for k in (2, 5, 10, 20, 35, 50):
        celle = [sum(compressed_sensing(n, m, k, rng) for _ in range(10)) for m in (10, 20, 40, 60, 80, 100)]
        print(f"   {k:>8}              " + "".join(f"{c:>6}" for c in celle), flush=True)


# ---------------------------------------------------------------------------
# 2. Sistema dinamico
# ---------------------------------------------------------------------------

def dinamico(W, c, rng, passi_max=20000, dt=0.05, margine=0.5, spinta=0.05):
    """Prima versione (senza margine e senza spinta): restava ferma nel punto 'tutti a meta''
    s = 0, che con kappa = 0 soddisfa gia' tutte le soglie in modo frazionario (forza nulla).
    Correzione: durante la dinamica si chiede un margine (s = 0 non basta piu') e una piccola
    spinta verso -1/+1 (gli interruttori devono scegliere)."""
    m, n = W.shape
    W = W.astype(float)
    norma = math.sqrt(n)
    s = rng.uniform(-0.1, 0.1, size=n)
    a = np.ones(m)
    for passo in range(1, passi_max + 1):
        campo = W @ s
        viol = np.maximum(0.0, c + margine * norma - campo) / norma
        z = np.where(s >= 0, 1, -1)
        if np.all(W @ z >= c):
            return passo
        grad = -2 * (W.T @ (a * viol)) / norma - spinta * s       # dV/ds, piu' la spinta verso gli angoli
        s = np.clip(s - dt * grad, -1, 1)
        a = a * np.exp(dt * viol)                      # le soglie violate pesano sempre di piu'
        a = a / a.mean()                               # solo i rapporti contano: si evita l'esplosione numerica
    return None


def parte_2(rng):
    print("\n2. SISTEMA DINAMICO contro RICERCA LOCALE, percettrone binario kappa = 0")
    print("   (passi mediani per trovare una soluzione; tra parentesi le istanze risolte su 10)")
    for alpha in (0.5, 0.7):
        print(f"   alpha = {alpha}:   n    sistema dinamico      ricerca locale (giri di interruttore)", flush=True)
        for n in (40, 60, 80, 120, 160):
            pd, pl = [], []
            for seme in range(10):
                W, c = perc_istanza(n, alpha, 0.0, 50_000 + 100 * n + seme)
                r = dinamico(W, c, rng)
                if r is not None:
                    pd.append(r)
                # ricerca locale: si contano i giri tentando con budget crescenti
                trovato = None
                for budget in (2 * n, 8 * n, 32 * n, 128 * n, 512 * n):
                    if ricerca_locale(W, c, rng, passi=budget):
                        trovato = budget
                        break
                if trovato:
                    pl.append(trovato)
            md = f"{int(np.median(pd)):>8} ({len(pd):>2})" if pd else "       - ( 0)"
            ml = f"{int(np.median(pl)):>8} ({len(pl):>2})" if pl else "       - ( 0)"
            print(f"                  {n:>4}    {md}         {ml}", flush=True)


# ---------------------------------------------------------------------------
# 3. Apprendimento
# ---------------------------------------------------------------------------

def parte_3(rng):
    from sklearn.neural_network import MLPClassifier
    n = 30
    print(f"\n3. APPRENDIMENTO di 'tutte le m soglie scattano' (n = {n}, acceso meta' delle volte): precisione su esempi nuovi")
    print("   soglie m    100 esempi   1.000 esempi   10.000 esempi   (indovinare a caso: 50%)", flush=True)
    for m in (1, 2, 4, 8, 16):
        W = rng.integers(1, 4, size=(m, n)) * rng.choice((-1, 1), size=(m, n))
        q = 0.5 ** (1 / m)                              # ogni soglia scatta con probabilita' q: tutte insieme 1/2
        prova = rng.integers(0, 2, size=(20000, n))
        t = np.quantile(prova @ W.T, 1 - q, axis=0, method="higher")
        f = lambda X: np.all(X @ W.T >= t, axis=1).astype(int)
        Xt = rng.integers(0, 2, size=(5000, n)); yt = f(Xt)
        celle = []
        for N in (100, 1000, 10000):
            X = rng.integers(0, 2, size=(N, n)); y = f(X)
            if len(set(y)) < 2:
                celle.append(float("nan")); continue
            mod = MLPClassifier(hidden_layer_sizes=(max(4, 2 * m),), max_iter=2000, random_state=0)
            mod.fit(X, y)
            celle.append(100 * np.mean(mod.predict(Xt) == yt))
        print(f"   {m:>8}       {celle[0]:>5.1f}%        {celle[1]:>5.1f}%          {celle[2]:>5.1f}%", flush=True)


if __name__ == "__main__":
    rng = np.random.default_rng(42)
    t0 = time.time()
    parte_1(rng)
    parte_2(rng)
    parte_3(rng)
    print(f"\n(tempo totale {time.time() - t0:.0f} s)")
