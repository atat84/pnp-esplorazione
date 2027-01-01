"""Laboratorio: le rappresentazioni con il MARGINE DIVISO, per le disuguaglianze.

Problema: n interruttori, m soglie w_g.x >= t_g (dense, zona critica), tutte devono scattare.
Si nasconde una soluzione x* (le soglie sono tarate perche' x* le soddisfi).

Idea: x = y + z con y, z disgiunti, |y| = |x|/2. Ogni soglia si spezza in due:
    w_g.y >= a_g   e   w_g.z >= t_g - a_g      (se valgono entrambe, vale l'originale).
Si costruiscono due liste: L1 = {y : tutte le soglie "a"}, L2 = {z : tutte le soglie "t - a"}.
Una rappresentazione (y, z) di x* sopravvive se y cade nella finestra giusta per OGNI soglia.

Per ogni modo di dividere (a_g = lam * t_g + spostamento casuale) si misura ESATTAMENTE:
  - rappresentazioni di x*: C(|x*|, |x*|/2);
  - frazione che sopravvive al filtro;
  - lunghezza delle due liste (enumerando tutti i vettori del peso giusto);
  - costo OTTIMISTA = tentativi attesi x (|L1| + |L2|), dove tentativi attesi =
    1 / (rappresentazioni sopravvissute), se meno di una sopravvive.
    Ottimista: non conta il costo di costruire le liste ne' di unirle.
Confronto con la forza bruta (2^n) e con l'incontro a meta' strada (circa 2^(n/2) per
lista, ma con la frontiera che cresce con le soglie).
"""
import csv
import itertools
import math
import os
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
sys.stdout.reconfigure(encoding="utf-8")
FILE = "margine_diviso.csv"


def istanza_nascosta(n, m, peso, rng):
    W = rng.integers(1, peso + 1, size=(m, n)) * rng.choice((-1, 1), size=(m, n))
    x = np.zeros(n, np.int64); x[rng.choice(n, n // 2, replace=False)] = 1
    q = 2.0 ** (-n / m)
    prova = rng.integers(0, 2, size=(20000, n))
    t = np.quantile(prova @ W.T, 1 - q, axis=0, method="higher").astype(np.int64)
    t = np.minimum(t, W @ x)                            # x* deve soddisfare tutte le soglie
    return W, t, x


def vettori_di_peso(n, k):
    idx = np.array(list(itertools.combinations(range(n), k)), dtype=np.int64)
    V = np.zeros((len(idx), n), np.int8)
    V[np.arange(len(idx))[:, None], idx] = 1
    return V


def misura(W, t, x, lam, rng, rumore=0.1):
    n = W.shape[1]
    k = int(x.sum()) // 2
    scala = np.abs(W).sum(axis=1) ** 0.5
    a = np.floor(lam * t + rumore * scala * rng.standard_normal(len(t))).astype(np.int64)
    b = t - a
    # rappresentazioni di x*: y sottoinsieme del supporto con |y| = k
    supp = np.nonzero(x)[0]
    Y = np.zeros((math.comb(len(supp), k), n), np.int64)
    for r, c in enumerate(itertools.combinations(supp, k)):
        Y[r, list(c)] = 1
    Z = x[None, :] - Y
    vivi = np.all(Y @ W.T >= a[None, :], axis=1) & np.all(Z @ W.T >= b[None, :], axis=1)
    rappr, sopravv = len(Y), int(vivi.sum())
    V1 = vettori_di_peso(n, k); V2 = vettori_di_peso(n, int(x.sum()) - k)
    L1 = int(np.all(V1 @ W.T >= a[None, :], axis=1).sum())
    L2 = int(np.all(V2 @ W.T >= b[None, :], axis=1).sum())
    attesi = max(sopravv, 1e-9)
    tentativi = max(1.0, 1.0 / (sopravv / 1.0)) if sopravv >= 1 else 1.0 / max(vivi.mean() * rappr, 1e-12)
    costo = math.log2(max(tentativi, 1.0) * max(L1 + L2, 1))
    return dict(rappresentazioni=rappr, sopravvissute=sopravv, lista1=L1, lista2=L2, costo=costo)


def main():
    rng = np.random.default_rng(31)
    righe = []
    if os.path.exists(FILE) and "--daccapo" not in sys.argv:
        with open(FILE, encoding="utf-8") as fh:
            righe = list(csv.DictReader(fh))
    fatte = {(r["n"], r["soglie"], r["pesi"], r["lam"]) for r in righe}
    print("Margine diviso: per ogni modo di dividere le soglie (lam), media su 4 istanze con soluzione nascosta")
    print("costo OTTIMISTA (non conta costruire e unire le liste), log2; forza bruta = n")
    print("   n  soglie  pesi   lam   rappresentazioni  sopravvissute   |L1|+|L2| (log2)   costo (log2)   forza bruta", flush=True)
    for n in (16, 20, 24):
        for nome_m, m in (("n", n), ("n^1,5", int(n ** 1.5))):
            for peso in (3, 1000):
                for lam in (0.3, 0.5, 0.7):
                    chiave = (str(n), nome_m, str(peso), str(lam))
                    if chiave in fatte:
                        continue
                    ris = [misura(*istanza_nascosta(n, m, peso, rng), lam, rng) for _ in range(4)]
                    rap = np.mean([r["rappresentazioni"] for r in ris])
                    sop = np.mean([r["sopravvissute"] for r in ris])
                    lis = math.log2(max(np.mean([r["lista1"] + r["lista2"] for r in ris]), 1))
                    cos = float(np.mean([r["costo"] for r in ris]))
                    righe.append(dict(n=str(n), soglie=nome_m, pesi=str(peso), lam=str(lam), rappresentazioni=round(rap, 1),
                                      sopravvissute=round(sop, 2), liste_log2=round(lis, 2), costo_log2=round(cos, 2)))
                    with open(FILE + ".tmp", "w", newline="", encoding="utf-8") as fh:
                        wr = csv.DictWriter(fh, fieldnames=list(righe[-1].keys())); wr.writeheader(); wr.writerows(righe)
                    os.replace(FILE + ".tmp", FILE)
                    print(f"  {n:>2}  {nome_m:>6}  {peso:>5}   {lam:>3}      {rap:>8.0f}          {sop:>8.2f}          {lis:>6.1f}            {cos:>6.1f}          {n}", flush=True)
    print("\nscritto " + FILE)


if __name__ == "__main__":
    main()
