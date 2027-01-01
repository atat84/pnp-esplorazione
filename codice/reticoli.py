"""Motore a reticoli (Aardal, Hurkens e Lenstra) e la squadra "potatura lineare + reticoli".

Sistema: A x = b, con lo <= x <= hi interi (x in {0,1}; eventuali variabili di scarto in [0, 2s]).
1. Con l'algoritmo LLL si trova una soluzione intera particolare x0 e una base ridotta Q del
   nucleo intero di A: tutte le soluzioni intere sono x = x0 + Q lambda, lambda intero.
2. Si esplora lambda con un albero: per la prossima coordinata, la programmazione lineare
   (sulle lambda ancora libere, continue) dice il minimo e il massimo compatibili con i limiti;
   si provano gli interi in mezzo. Con una base ben ridotta gli intervalli sono cortissimi.
Lavoro contato come nel motore veloce: (passi del simplesso + 1) x (righe + colonne) per ogni
programma lineare, piu' il costo dell'LLL (circa d^4).

Squadra: lavoro = minimo tra potatura lineare (motore veloce) e reticoli, moltiplicato per 2
(si fanno correre entrambi).

Famiglie: casuali critiche (disuguaglianze), market split (uguaglianze), market split con
margine s (A x tra b - s e b + s).
"""
import csv
import math
import os
import sys

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
sys.stdout.reconfigure(encoding="utf-8")
FILE = "reticoli.csv"


def lll(B, delta=0.99):
    """Riduzione LLL (righe = vettori di base), con Gram-Schmidt in virgola mobile e base intera."""
    B = [list(map(int, r)) for r in B]
    n = len(B)

    def gs(B):
        Bs, mu = [], np.zeros((n, n))
        for i in range(n):
            v = np.array(B[i], dtype=float)
            for j in range(i):
                mu[i, j] = np.dot(B[i], Bs[j]) / max(np.dot(Bs[j], Bs[j]), 1e-300)
                v = v - mu[i, j] * Bs[j]
            Bs.append(v)
        return Bs, mu

    Bs, mu = gs(B)
    k, passi = 1, 0
    while k < n:
        for j in range(k - 1, -1, -1):
            q = round(mu[k, j])
            if q:
                B[k] = [a - q * b for a, b in zip(B[k], B[j])]
                Bs, mu = gs(B)
        if np.dot(Bs[k], Bs[k]) >= (delta - mu[k, k - 1] ** 2) * np.dot(Bs[k - 1], Bs[k - 1]):
            k += 1
        else:
            B[k], B[k - 1] = B[k - 1], B[k]
            Bs, mu = gs(B)
            k = max(k - 1, 1)
        passi += 1
        if passi > 200000:
            break
    return B


def riformula(A, b):
    """x0 e Q con A x0 = b e A Q = 0 (Q base ridotta del nucleo intero), oppure None."""
    m, n = A.shape
    N1, N2 = 10 ** 3, 10 ** 6
    righe = [[1 if j == i else 0 for j in range(n)] + [0] + [N2 * int(A[g, i]) for g in range(m)] for i in range(n)]
    righe.append([0] * n + [N1] + [-N2 * int(b[g]) for g in range(m)])
    R = lll(righe)
    x0, Q = None, []
    for r in R:
        if any(r[n + 1:]):
            continue
        if abs(r[n]) == N1 and x0 is None:
            s = 1 if r[n] == N1 else -1
            x0 = np.array([s * v for v in r[:n]], dtype=np.int64)
        elif r[n] == 0 and any(r[:n]):
            Q.append(r[:n])
    if x0 is None:
        return None
    return x0, np.array(Q, dtype=np.int64).T            # Q: n x k


def motore_reticoli(A, b, lo, hi, tetto_nodi=200000):
    """Conta le soluzioni con l'albero su lambda. Restituisce (soluzioni, lavoro) o (None, lavoro)."""
    m, n = A.shape
    lavoro = float((n + 1) ** 4)                         # LLL
    rf = riformula(A, b)
    if rf is None:
        return 0, lavoro                                 # nessuna soluzione intera: finito
    x0, Q = rf
    k = Q.shape[1]
    ordine = list(range(k - 1, -1, -1))                  # prima i vettori piu' lunghi (pochi valori)
    soluzioni, nodi = 0, 0

    def intervallo(fissati, j):
        nonlocal lavoro
        liberi = [i for i in range(k) if i not in fissati]
        base = x0 + (Q[:, list(fissati)] @ np.array(list(fissati.values()), dtype=np.int64) if fissati else 0)
        Ql = Q[:, liberi].astype(float)
        A_ub = np.vstack([Ql, -Ql]); b_ub = np.concatenate([hi - base, base - lo]).astype(float)
        c = np.zeros(len(liberi)); c[liberi.index(j)] = 1
        out = []
        for segno in (1, -1):
            r = linprog(segno * c, A_ub=A_ub, b_ub=b_ub, bounds=[(None, None)] * len(liberi), method="highs")
            lavoro += (getattr(r, "nit", 0) + 1) * (A_ub.shape[0] + A_ub.shape[1])
            if r.status != 0:
                return None
            out.append(segno * r.fun)
        return math.ceil(out[0] - 1e-9), math.floor(out[1] + 1e-9)

    def esplora(fissati, pos):
        nonlocal soluzioni, nodi
        nodi += 1
        if nodi > tetto_nodi:
            raise RuntimeError
        if pos == k:
            x = x0 + (Q @ np.array([fissati[i] for i in range(k)], dtype=np.int64) if k else 0)
            if np.all(x >= lo) and np.all(x <= hi):
                soluzioni += 1
            return
        j = ordine[pos]
        iv = intervallo(fissati, j)
        if iv is None:
            return
        for v in range(iv[0], iv[1] + 1):
            fissati[j] = v
            esplora(fissati, pos + 1)
            del fissati[j]

    try:
        esplora({}, 0)
    except RuntimeError:
        return None, lavoro
    return soluzioni, lavoro


def equazioni_critiche(n, margine):
    """Numero di uguaglianze perche' con margine s le soluzioni attese siano circa una:
    2^n * p^m = 1, con p = probabilita' che |a.x - b| <= s per una riga a caso."""
    sigma = 100 * math.sqrt(n / 12)
    p = min(0.5, (2 * margine + 1) / (sigma * math.sqrt(2 * math.pi)))
    return max(1, math.ceil(n / math.log2(1 / p)))


def market_split(n, rng, margine=0, m=None):
    m = m or n // 10 + 1
    A = rng.integers(0, 100, size=(m, n))
    b = A.sum(axis=1) // 2
    return A, b, m


def main():
    from motore_veloce import Albero, forza_bruta, per_ingresso
    from cascata import frequenza_scatto, istanza
    import cascata as C
    righe = []
    if os.path.exists(FILE) and "--daccapo" not in sys.argv:
        with open(FILE, encoding="utf-8") as fh:
            righe = list(csv.DictReader(fh))
    fatte = {(r["famiglia"], r["n"], r["istanza"]) for r in righe}
    print("Risparmio (interruttori, log2 forza bruta / lavoro): potatura lineare, reticoli, squadra")
    print("   famiglia                   n   istanza   lineare   reticoli   squadra   soluzioni", flush=True)
    for fam in ("casuale critica", "market split", "market split, margine 2", "market split, margine 10",
                "margine 2 critico", "margine 10 critico"):
        for n in (20, 24, 28):
            for ist in range(3):
                if (fam, str(n), str(ist)) in fatte:
                    continue
                rng = np.random.default_rng(1234 + 100 * n + ist + 7 * len(fam))
                if fam == "casuale critica":
                    C.RNG = rng
                    W, t = istanza(n, int(n ** 1.5), n, 3, critica=True)
                    A_eq = None
                else:
                    if fam.endswith("critico"):
                        s = int(fam.split()[1])
                        A, b, m = market_split(n, rng, s, m=equazioni_critiche(n, s))
                    else:
                        A, b, m = market_split(n, rng)
                        s = 0 if fam == "market split" else int(fam.split()[-1])
                    W = np.vstack([A, -A]).astype(np.int64); t = np.concatenate([b - s, -(b + s)]).astype(np.int64)
                    # uguaglianze con scarti: A x - u = b - s, u in [0, 2s]
                    A_eq = np.hstack([A, -np.eye(m, dtype=np.int64)]) if s else A
                    b_eq = b - s
                    lo = np.zeros(A_eq.shape[1], dtype=np.int64)
                    hi = np.concatenate([np.ones(n, dtype=np.int64), np.full(A_eq.shape[1] - n, 2 * s, dtype=np.int64)])
                q = frequenza_scatto(n, W, t)
                base = forza_bruta(n, W, t, q)
                lav_lp, _ = Albero(n, W, t, "lineare").esatto() if n <= 20 else (None, None)
                if lav_lp is None:
                    from motore_veloce import stima
                    media, _, _ = stima(n, W, t, "lineare", 80)
                    lav_lp = media[1]
                else:
                    lav_lp = lav_lp[1]
                if A_eq is not None:
                    sol, lav_ret = motore_reticoli(A_eq, b_eq, lo, hi)
                    if sol is None:
                        lav_ret = float("inf")
                else:
                    sol, lav_ret = "-", float("inf")       # disuguaglianze dense: i reticoli non si applicano
                r_lp = math.log2(base / max(lav_lp, 1))
                r_ret = math.log2(base / lav_ret) if lav_ret < float("inf") else float("nan")
                r_sq = math.log2(base / (2 * min(lav_lp, lav_ret)))
                righe.append(dict(famiglia=fam, n=str(n), istanza=str(ist), lineare=round(r_lp, 2),
                                  reticoli=round(r_ret, 2) if r_ret == r_ret else "", squadra=round(r_sq, 2), soluzioni=str(sol)))
                with open(FILE + ".tmp", "w", newline="", encoding="utf-8") as fh:
                    w = csv.DictWriter(fh, fieldnames=list(righe[0].keys())); w.writeheader(); w.writerows(righe)
                os.replace(FILE + ".tmp", FILE)
                rr = f"{r_ret:8.2f}" if r_ret == r_ret else "       -"
                print(f"   {fam:<25} {n:>3}   {ist:>5}    {r_lp:7.2f}   {rr}   {r_sq:7.2f}    {sol}", flush=True)
    print("\nscritto " + FILE)


if __name__ == "__main__":
    main()
