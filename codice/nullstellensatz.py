"""Caso B dell'auto-scienziato: certificati algebrici di grado d (Nullstellensatz) modulo p.

Ogni clausola C diventa un polinomio f_C che vale 1 esattamente quando C e' falsa:
    f_C = prodotto sui letterali di (1 - x) per un letterale positivo, x per uno negativo.
Una formula e' impossibile se esistono polinomi g_C con
    somma_C g_C * f_C = 1      (modulo p, con x^2 = x: polinomi multilineari)
Il grado del certificato e' il massimo di deg(g_C) + deg(f_C). Grado 1 ~ il nostro cercatore di
invarianti lineari; grado 2 permette prodotti di due variabili, e cosi' via.

Per ogni d si cercano i g_C risolvendo un sistema lineare modulo p (un'incognita per ogni
monomio di ogni g_C, un'equazione per ogni monomio di grado <= d). Si restituisce il grado minimo.
Verifica indipendente: si ricalcola la somma e si controlla che faccia 1.
"""
import itertools
import sys
from collections import defaultdict

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")


def polinomio_clausola(c):
    """f_C come dizionario {monomio (tupla ordinata): coefficiente intero}."""
    P = {(): 1}
    for l in c:
        v = abs(l)
        nuovo = defaultdict(int)
        for m, a in P.items():
            if l > 0:                              # fattore (1 - x)
                nuovo[m] += a
                nuovo[tuple(sorted(set(m) | {v}))] -= a
            else:                                  # fattore x
                nuovo[tuple(sorted(set(m) | {v}))] += a
        P = {m: a for m, a in nuovo.items() if a}
    return P


def monomi_fino_a(variabili, d):
    for k in range(d + 1):
        for c in itertools.combinations(variabili, k):
            yield c


def cerca_grado(variabili, clausole, d, p, tetto=6000):
    vs = sorted({abs(l) for c in clausole for l in c})
    colonne = []                                   # (indice clausola, monomio moltiplicatore)
    polis = [polinomio_clausola(c) for c in clausole]
    for i, c in enumerate(clausole):
        if len(c) <= d:
            for m in monomi_fino_a(vs, d - len(c)):
                colonne.append((i, m))
    if not colonne:
        return None
    righe = {}
    voci = []
    for j, (i, m) in enumerate(colonne):
        acc = defaultdict(int)
        for t, a in polis[i].items():
            acc[tuple(sorted(set(t) | set(m)))] += a
        for mon, a in acc.items():
            if a % p:
                r = righe.setdefault(mon, len(righe))
                voci.append((r, j, a % p))
    if len(righe) > tetto or len(colonne) > tetto:
        return "troppo grande"
    A = np.zeros((len(righe), len(colonne) + 1), dtype=np.int64)
    for r, j, a in voci:
        A[r, j] = (A[r, j] + a) % p
    if () not in righe:
        return None
    A[righe[()], -1] = 1                            # vogliamo somma = 1
    # eliminazione di Gauss modulo p sul sistema A y = e
    R, Cn = A.shape
    piv_r = 0
    pivot = []
    for c in range(Cn - 1):
        sel = next((i for i in range(piv_r, R) if A[i, c] % p), None)
        if sel is None:
            continue
        A[[piv_r, sel]] = A[[sel, piv_r]]
        A[piv_r] = (A[piv_r] * pow(int(A[piv_r, c]), -1, p)) % p
        col = A[:, c].copy(); col[piv_r] = 0
        nz = np.nonzero(col)[0]
        if len(nz):
            A[nz] = (A[nz] - np.outer(col[nz], A[piv_r])) % p
        pivot.append(c)
        piv_r += 1
        if piv_r == R:
            break
    # incompatibile se una riga e' 0 ... 0 | non zero
    for i in range(piv_r, R):
        if A[i, -1] % p and not A[i, :-1].any():
            return None
    y = np.zeros(Cn - 1, dtype=np.int64)
    for i, c in enumerate(pivot):
        y[c] = A[i, -1] % p
    cert = [(colonne[j], int(y[j])) for j in np.nonzero(y)[0]]
    return cert if verifica(clausole, cert, p) else "certificato non verificato"


def verifica(clausole, cert, p):
    tot = defaultdict(int)
    for (i, m), coeff in cert:
        for t, a in polinomio_clausola(clausole[i]).items():
            mon = tuple(sorted(set(t) | set(m)))
            tot[mon] = (tot[mon] + coeff * a) % p
    return all((a % p == 0) or mon == () for mon, a in tot.items()) and tot.get((), 0) % p == 1


def grado_minimo(variabili, clausole, p, dmax=5):
    for d in range(1, dmax + 1):
        r = cerca_grado(variabili, clausole, d, p)
        if r == "troppo grande":
            return f"> {d - 1} (oltre il tetto di calcolo al grado {d})", None
        if isinstance(r, list):
            return d, len(r)
    return f"> {dmax}", None


def main():
    sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
    import catalogo as K
    from catalogo import conteggio_mod, ordinamento, sassolini
    cassetti = K.cassetti
    casi = [("Cassetti 3 (4 piccioni)", cassetti(3)), ("Cassetti 4 (5 piccioni)", cassetti(4)),
            ("Conteggio modulo 3, n=4", conteggio_mod(4, 3)), ("Sassolini piramide 3", sassolini(3)),
            ("Sassolini piramide 4", sassolini(4)), ("Ordinamento 4", ordinamento(4)), ("Ordinamento 5", ordinamento(5))]
    print("Grado minimo di un certificato del Nullstellensatz (modulo 2 e modulo 3) su istanze piccole")
    print("   famiglia                     variabili  clausole    modulo 2           modulo 3", flush=True)
    for nome, (v, c) in casi:
        r2 = grado_minimo(v, c, 2)
        r3 = grado_minimo(v, c, 3)
        f = lambda r: f"grado {r[0]} ({r[1]} termini)" if r[1] else f"grado {r[0]}"
        print(f"   {nome:<28} {v:>6}   {len(c):>7}     {f(r2):<18} {f(r3)}", flush=True)


if __name__ == "__main__":
    main()
