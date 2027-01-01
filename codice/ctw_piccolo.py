"""Caso C dell'auto-scienziato: i pezzi di Chen, Tal e Wang misurati in piccolo.

Si lasciano vivi k interruttori scelti a caso (insieme I) e si fissano gli altri (z).
Per ogni soglia w.x >= t e ogni z: la soglia e' COSTANTE se, qualunque siano i k vivi, il
risultato non cambia; altrimenti e' VIVA.

Misure:
  1. frazione media di soglie vive, confrontata con la previsione k / radice(n) del lemma di
     restrizione (Kane e Williams; lemma 4.1 di Chen, Tal e Wang);
  2. il "tipo" del circuito ristretto: quali soglie sono vive e quante delle costanti valgono 1.
     Si conta quanti tipi diversi compaiono su molti z: e' la compressione che permette a Chen,
     Tal e Wang di usare una tabella invece di un polinomio per ogni z.
Due famiglie di soglie: REGOLARI (pesi +-1, come le maggioranze: il caso peggiore per il lemma)
e IRREGOLARI (pesi a coda pesante, pochi dominanti: il lemma dovrebbe essere largo).
"""
import math
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")


def soglie(n, m, tipo, rng):
    if tipo == "regolari":
        W = rng.choice(np.array([-1, 1]), size=(m, n))
    else:
        W = (rng.choice(np.array([-1, 1]), size=(m, n)) * (2.0 ** rng.uniform(0, 10, size=(m, n)))).astype(np.int64)
    prova = rng.integers(0, 2, size=(4000, n))
    t = np.quantile(prova @ W.T, 0.5, axis=0, method="higher").astype(np.int64)
    return W, t


def misura(n, m, k, tipo, rng, campioni=20000):
    W, t = soglie(n, m, tipo, rng)
    I = rng.choice(n, k, replace=False)
    fuori = np.setdiff1d(np.arange(n), I)
    pos = np.clip(W[:, I], 0, None).sum(axis=1)
    neg = np.clip(W[:, I], None, 0).sum(axis=1)
    Z = rng.integers(0, 2, size=(campioni, n - k))
    S = Z @ W[:, fuori].T                                   # somme parziali dei fissati
    viva = (S + neg < t) & (S + pos >= t)
    vale1 = S + neg >= t                                    # costante 1
    frazione = float(viva.mean())
    # tipo "grossolano" come nel suggerimento a(X, r) del lemma 5.1 di Chen, Tal e Wang: i conteggi
    # delle costanti a 1 dentro sottoinsiemi casuali annidati delle soglie (meta', un quarto, ...),
    # circa log2(m) numeri. (Una prima versione contava l'insieme esatto delle vive: ogni z diverso.)
    livelli, K = [], np.arange(m)
    while len(K) > 1:
        K = rng.choice(K, len(K) // 2, replace=False)
        livelli.append(K)
    firma = np.stack([vale1[:, K].sum(axis=1) for K in livelli] + [viva.sum(axis=1)], axis=1)
    tipi = {r.tobytes() for r in firma}
    return frazione, len(tipi)


def crescita(rng):
    print("\nAl crescere di n (k = 4, m = n^1,5): frazione di vive x radice(n) / k. Costante = lemma stretto.")
    print("     n     regolari   irregolari", flush=True)
    for n in (32, 64, 128, 256, 512):
        a = misura(n, int(n ** 1.5), 4, "regolari", rng, 5000)[0] * math.sqrt(n) / 4
        b = misura(n, int(n ** 1.5), 4, "irregolari", rng, 5000)[0] * math.sqrt(n) / 4
        print(f"   {n:>4}      {a:6.3f}      {b:6.3f}", flush=True)


def main():
    rng = np.random.default_rng(2027)
    n = 64
    print(f"n = {n} interruttori; 20.000 modi di fissare gli altri scelti a caso per ogni riga")
    print("   soglie      m     k   vive (frazione)   previsione k/radice(n)   rapporto   tipi diversi su 20.000", flush=True)
    for tipo in ("regolari", "irregolari"):
        for m in (n, int(n ** 1.5), n * n):
            for k in (2, 4, 8):
                fr, tipi = misura(n, m, k, tipo, rng)
                prev = k / math.sqrt(n)
                print(f"   {tipo:<10} {m:>5}  {k:>3}      {fr:8.4f}            {prev:8.4f}            {fr / prev:6.2f}        {tipi:>7}", flush=True)
    crescita(rng)


if __name__ == "__main__":
    main()
