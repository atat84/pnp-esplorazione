"""Due idee per il conflitto "tutto o niente" tra tante soglie.

1. Matematica non lineare. Il vincolo che le frazioni dimenticano e' x(1-x) = 0.
   Lo si puo' reintrodurre in parte moltiplicando i vincoli tra loro e per x_j,
   1 - x_j (livello 1 di Sherali e Adams: compaiono i prodotti x_i x_j, trattati
   come nuove variabili). E' il primo gradino della scala che porta alle somme
   di quadrati. Misura: quanti rami taglia rispetto alla programmazione lineare.

2. Duplicare gli interruttori condivisi. Ogni soglia riceve le sue copie: le
   soglie diventano indipendenti e si contano moltiplicando. Ma le copie dello
   stesso interruttore devono essere uguali, e quel vincolo e' il problema di
   partenza. Senza vincolo e' un rilassamento. Il rilassamento piu' forte di
   questo tipo usa, per ogni soglia, l'involucro dei suoi ingressi buoni:
   se il punto "tutti a meta'" sta nell'involucro di ogni soglia, nessuna
   decomposizione per soglie puo' tagliare alla radice.
"""
import itertools
import sys

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from cascata import RNG, istanza  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")


def fattibile_lp(A, b):
    k = A.shape[1]
    r = linprog(np.zeros(k), A_ub=-A, b_ub=-b, bounds=[(0, 1)] * k, method="highs")
    return r.status != 2


def fattibile_sa1(A, b):
    """Livello 1 di Sherali e Adams per {A x >= b, x in {0,1}^k}."""
    m, k = A.shape
    coppie = {}
    for i in range(k):
        for j in range(i + 1, k):
            coppie[(i, j)] = k + len(coppie)
    nv = k + len(coppie)

    def y(i, j):
        if i == j:
            return i                       # x_i^2 = x_i
        return coppie[(min(i, j), max(i, j))]

    righe = []
    for g in range(m):
        for j in range(k):
            # (A_g x - b_g) * x_j >= 0
            r = {}
            for i in range(k):
                if A[g, i]:
                    r[y(i, j)] = r.get(y(i, j), 0) + A[g, i]
            r[j] = r.get(j, 0) - b[g]
            righe.append((r, 0.0))
            # (A_g x - b_g) * (1 - x_j) >= 0
            r = {}
            for i in range(k):
                if A[g, i]:
                    r[i] = r.get(i, 0) + A[g, i]
                    r[y(i, j)] = r.get(y(i, j), 0) - A[g, i]
            r[j] = r.get(j, 0) + b[g]
            righe.append((r, float(b[g])))
    for (i, j), c in coppie.items():
        righe.append(({i: 1, c: -1}, 0.0))                 # y_ij <= x_i
        righe.append(({j: 1, c: -1}, 0.0))                 # y_ij <= x_j
        righe.append(({c: 1, i: -1, j: -1}, -1.0))         # y_ij >= x_i + x_j - 1
    M = lil_matrix((len(righe), nv))
    rhs = np.zeros(len(righe))
    for idx, (r, v) in enumerate(righe):
        for c, a in r.items():
            M[idx, c] = a
        rhs[idx] = v
    res = linprog(np.zeros(nv), A_ub=-M.tocsr(), b_ub=-rhs, bounds=[(0, 1)] * nv, method="highs")
    return res.status != 2


def nodi_a_caso(n, W, t, d, quanti):
    """Assegnamenti parziali dei primi d interruttori (ordine per peso) che
    superano i controlli singoli, scelti a caso."""
    ordine = np.argsort(-np.abs(W).sum(axis=0))
    Wo = W[:, ordine]
    pos = np.clip(Wo[:, d:], 0, None).sum(axis=1)
    neg = np.clip(Wo[:, d:], None, 0).sum(axis=1)
    trovati, prove = [], 0
    while len(trovati) < quanti and prove < 200 * quanti:
        prove += 1
        p = RNG.integers(0, 2, size=d)
        S = Wo[:, :d] @ p
        if np.any(S + pos < t):
            continue
        vive = ~(S + neg >= t)
        trovati.append((Wo[vive][:, d:].astype(float), (t[vive] - S[vive]).astype(float)))
    return trovati, prove


def parte_1():
    print("PARTE 1. Programmazione lineare contro il suo primo gradino non lineare (Sherali e Adams, livello 1)")
    print("  rami vivi ai controlli singoli, presi a caso a meta' profondita': quanti ne taglia ciascun metodo")
    print("    n   soglie   pesi   profondita'   rami provati   taglia la PL   taglia il livello 1", flush=True)
    risultati = []
    for n, nome_m, m in ((16, "n^1,5", 64), (16, "n^2", 256), (20, "n^1,5", 89), (20, "n", 20)):
        for peso in (1, 1000):
            W, t = istanza(n, m, n, peso, critica=True)
            for d in (n // 2, 3 * n // 4):
                nodi, _ = nodi_a_caso(n, W, t, d, 60)
                lp = sum(not fattibile_lp(A, b) for A, b in nodi if A.shape[0])
                sa = sum(not fattibile_sa1(A, b) for A, b in nodi if A.shape[0])
                risultati.append((n, nome_m, peso, d, len(nodi), lp, sa))
                print(f"   {n:>2}   {nome_m:>6}  {peso:>5}   {d:>6}        {len(nodi):>6}         {lp:>4}            {sa:>4}", flush=True)
    return risultati


def nel_involucro(punti, z):
    """z sta nell'involucro convesso dei punti? (programmazione lineare)"""
    k = len(punti)
    A_eq = np.vstack([punti.T, np.ones((1, k))])
    b_eq = np.concatenate([z, [1.0]])
    r = linprog(np.zeros(k), A_eq=A_eq, b_eq=b_eq, bounds=[(0, None)] * k, method="highs")
    return r.status == 0


def parte_2():
    print("\nPARTE 2. Duplicare gli interruttori condivisi")
    print("  esempio della pagina circuito_esempio.html: 6 interruttori, 4 soglie")
    soglie = [([1, 1, 1, 0, 0, 0], 2), ([0, 0, 1, 1, 1, 0], 2), ([1, 0, 0, 1, 0, 1], 2), ([-1, 0, -1, 0, -1, -1], -2)]
    vere = sum(all(sum(w * v for w, v in zip(W, x)) >= tt for W, tt in soglie) for x in itertools.product((0, 1), repeat=6))
    rilassato, copie = 1, 0
    for W, tt in soglie:
        idx = [i for i, w in enumerate(W) if w]
        copie += len(idx)
        buone = sum(sum(W[i] * v for i, v in zip(idx, x)) >= tt for x in itertools.product((0, 1), repeat=len(idx)))
        rilassato *= buone
        print(f"    soglia con {len(idx)} copie: {buone} combinazioni buone su {2 ** len(idx)}")
    print(f"  con le copie indipendenti: {rilassato:,} combinazioni 'buone' su 2^{copie} = {2 ** copie:,}".replace(",", "."))
    print(f"  imponendo che le copie dello stesso interruttore siano uguali: {vere} (il problema di partenza)")

    print("\n  il punto 'tutti a meta'' sta nell'involucro degli ingressi buoni di ogni soglia?")
    print("  (se si', nessuna decomposizione per soglie puo' tagliare alla radice)")
    n = 14
    X = ((np.arange(1 << n)[:, None] >> np.arange(n)) & 1).astype(float)
    for nome_m, m in (("n", n), ("n^1,5", int(n ** 1.5)), ("n^2", n * n)):
        for peso in (1, 1000):
            W, t = istanza(n, m, n, peso, critica=True)
            dentro = 0
            for g in range(m):
                buoni = X[(X @ W[g]) >= t[g]]
                dentro += nel_involucro(buoni, np.full(n, 0.5))
            print(f"    n={n}, {nome_m:>6} soglie, pesi {peso:>4}: dentro per {dentro} soglie su {m}", flush=True)


if __name__ == "__main__":
    parte_2()
    print()
    parte_1()
