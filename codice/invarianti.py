"""
Cercatore automatico di INVARIANTI LINEARI modulo p, con certificato verificabile.

Un invariante e' una grandezza che ogni soluzione dovrebbe rispettare e che porta a
una contraddizione: per esempio "la somma degli x, modulo 3, vale sia 0 sia 1".
I generatori di Gauss del layer trovano invarianti di forme note (parita', conteggio
modulo q). Questo strumento li cerca da solo, senza sapere che famiglia ha davanti.

1. Equazioni nascoste, da due fonti:
   - gruppi "esattamente uno": una clausola positiva con tutte le coppie negative
     dentro: x_1 + ... + x_k = 1 (vera sugli interi, quindi in ogni modulo);
   - gruppi piccoli: le clausole il cui insieme di variabili sta dentro quello di una
     clausola con al massimo MASSIMO_GRUPPO variabili. Si enumerano gli assegnamenti
     che le soddisfano e si calcolano TUTTE le equazioni lineari modulo p che valgono
     su ciascuno (lo spazio nullo di [x | 1] modulo p).
2. Eliminazione di Gauss modulo p: si cerca una combinazione delle equazioni in cui
   tutte le variabili si cancellano e resta "0 = numero diverso da 0".
3. Certificato: le equazioni usate, ognuna con le clausole da cui viene, e i
   moltiplicatori. verifica() lo ricontrolla da zero: ogni equazione deve valere su
   ogni assegnamento che soddisfa le sue clausole, e la combinazione deve dare 0 = c != 0.

Uso:  python invarianti.py <istanza.cnf> [<certificato.json>]
"""
import itertools
import json
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from gauss_gen import leggi_cnf  # noqa: E402

MASSIMO_GRUPPO = 14
PRIMI = (2, 3, 5, 7)


def nullo_mod_p(M, p):
    """Base dello spazio nullo (vettori y con M y = 0 mod p)."""
    M = M.copy() % p
    righe, colonne = M.shape
    pivot = []
    r = 0
    for c in range(colonne):
        sel = next((i for i in range(r, righe) if M[i, c]), None)
        if sel is None:
            continue
        M[[r, sel]] = M[[sel, r]]
        M[r] = (M[r] * pow(int(M[r, c]), -1, p)) % p
        for i in range(righe):
            if i != r and M[i, c]:
                M[i] = (M[i] - M[i, c] * M[r]) % p
        pivot.append(c)
        r += 1
        if r == righe:
            break
    liberi = [c for c in range(colonne) if c not in pivot]
    base = []
    for f in liberi:
        y = np.zeros(colonne, dtype=np.int64)
        y[f] = 1
        for i, c in enumerate(pivot):
            y[c] = (-M[i, f]) % p
        base.append(y)
    return base


def equazioni(clausole, p):
    """Lista di (coefficienti {variabile: a}, costante b, fonte) con sum a x = b mod p."""
    eqs = []
    negative = {frozenset((-c[0], -c[1])) for c in clausole if len(c) == 2 and c[0] < 0 and c[1] < 0}
    for k, c in enumerate(clausole):
        if len(c) >= 2 and all(l > 0 for l in c):
            g = sorted(set(c))
            coppie = [(a, b) for i, a in enumerate(g) for b in g[i + 1:]]
            if all(frozenset(cp) in negative for cp in coppie):
                eqs.append(({x: 1 for x in g}, 1, {"tipo": "esattamente_uno", "clausola": k}))
    # gruppi piccoli: insiemi di variabili massimali (al piu' MASSIMO_GRUPPO)
    insiemi = {}
    for k, c in enumerate(clausole):
        S = frozenset(abs(l) for l in c)
        if len(S) <= MASSIMO_GRUPPO:
            insiemi.setdefault(S, []).append(k)
    massimali = [S for S in insiemi if not any(S < T for T in insiemi)]
    per_var = defaultdict(list)
    for S, ks in insiemi.items():
        for v in S:
            per_var[v].append(S)
    for S in massimali:
        dentro = sorted({k for T in {T for v in S for T in per_var[v]} if T <= S for k in insiemi[T]})
        vs = sorted(S)
        pos = {v: i for i, v in enumerate(vs)}
        sol = []
        for bits in itertools.product((0, 1), repeat=len(vs)):
            if all(any((bits[pos[abs(l)]] == 1) == (l > 0) for l in clausole[k]) for k in dentro):
                sol.append(bits)
        if not sol or len(sol) == 2 ** len(vs):
            continue
        M = np.array([list(s) + [1] for s in sol], dtype=np.int64)          # y = (a, -b): a.x - b = 0 su ogni soluzione
        for y in nullo_mod_p(M, p):
            coef = {vs[i]: int(y[i]) for i in range(len(vs)) if y[i] % p}
            if coef:
                eqs.append((coef, int((-y[-1]) % p), {"tipo": "gruppo", "clausole": dentro}))
    return eqs


def combina(eqs, nvar, p):
    """Gauss modulo p con traccia dei moltiplicatori: cerca 0 = c != 0."""
    k = len(eqs)
    if k == 0:
        return None
    A = np.zeros((k, nvar + 1), dtype=np.int64)
    for i, (coef, b, _) in enumerate(eqs):
        for v, a in coef.items():
            A[i, v - 1] = a % p
        A[i, nvar] = b % p
    T = np.eye(k, dtype=np.int64)
    r = 0
    for c in range(nvar):
        sel = next((i for i in range(r, k) if A[i, c]), None)
        if sel is None:
            continue
        A[[r, sel]] = A[[sel, r]]; T[[r, sel]] = T[[sel, r]]
        inv = pow(int(A[r, c]), -1, p)
        A[r] = (A[r] * inv) % p; T[r] = (T[r] * inv) % p
        sotto = np.nonzero(A[:, c])[0]
        for i in sotto:
            if i != r:
                f = A[i, c]
                A[i] = (A[i] - f * A[r]) % p
                T[i] = (T[i] - f * T[r]) % p
        r += 1
    for i in range(r, k):
        if not A[i, :nvar].any() and A[i, nvar] % p:
            return T[i]
    return None


def cerca(variabili, clausole, primi=PRIMI, ordine="dato", seme=0):
    """ordine = dato | piccole | grandi | caso: cambia quali equazioni Gauss preferisce,
    e quindi la combinazione trovata (manopola per lo scopritore)."""
    import random
    for p in primi:
        eqs = equazioni(clausole, p)
        if ordine == "piccole":
            eqs.sort(key=lambda e: len(e[0]))
        elif ordine == "grandi":
            eqs.sort(key=lambda e: -len(e[0]))
        elif ordine == "caso":
            random.Random(seme).shuffle(eqs)
        molt = combina(eqs, variabili, p)
        if molt is not None:
            usate = [dict(coefficienti={str(v): a for v, a in eqs[i][0].items()}, costante=eqs[i][1],
                          fonte=eqs[i][2], moltiplicatore=int(molt[i])) for i in np.nonzero(molt)[0]]
            return {"tipo": "invariante lineare", "modulo": p, "equazioni": usate,
                    "commento": f"invariante modulo {p}: {len(usate)} equazioni su {len(eqs)} trovate danno 0 = c != 0"}
    return None


def verifica(clausole, cert):
    """Ricontrolla il certificato da zero. True solo se dimostra che la formula e' impossibile."""
    p = cert["modulo"]
    tot = defaultdict(int)
    costante = 0
    insiemi_clausole = {tuple(sorted(c)) for c in clausole}
    for e in cert["equazioni"]:
        coef = {int(v): a for v, a in e["coefficienti"].items()}
        b, f, mlt = e["costante"], e["fonte"], e["moltiplicatore"]
        if f["tipo"] == "esattamente_uno":
            c = clausole[f["clausola"]]
            g = sorted(set(c))
            if not all(l > 0 for l in c) or set(coef) != set(g) or any(a % p != 1 for a in coef.values()) or b % p != 1:
                return False
            if not all(tuple(sorted((-a, -bb))) in insiemi_clausole for i, a in enumerate(g) for bb in g[i + 1:]):
                return False
        elif f["tipo"] == "gruppo":
            cl = [clausole[k] for k in f["clausole"]]
            vs = sorted({abs(l) for c in cl for l in c} | set(coef))
            if len(vs) > 20:
                return False
            pos = {v: i for i, v in enumerate(vs)}
            for bits in itertools.product((0, 1), repeat=len(vs)):
                if all(any((bits[pos[abs(l)]] == 1) == (l > 0) for l in c) for c in cl):
                    if sum(a * bits[pos[v]] for v, a in coef.items()) % p != b % p:
                        return False
        else:
            return False
        for v, a in coef.items():
            tot[v] = (tot[v] + mlt * a) % p
        costante = (costante + mlt * b) % p
    return all(a % p == 0 for a in tot.values()) and costante % p != 0


if __name__ == "__main__":
    v, c = leggi_cnf(sys.argv[1])
    cert = cerca(v, c)
    if cert is None:
        raise SystemExit("nessun invariante lineare modulo 2, 3, 5, 7")
    assert verifica(c, cert), "il certificato non regge"
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w") as f:
            json.dump(cert, f)
    print(cert["commento"], "| verificato")
