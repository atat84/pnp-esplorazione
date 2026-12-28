"""
Ipotesi 6 di storia_scoperte.md: CAMBIARE LA DOMANDA, migliorare l'esponente.

Non si chiede piu' "polinomiale o no", ma "quanto vale la base b nel costo
b^n". Per 3-SAT il caso peggiore dimostrato e' sceso da 2^n a:
  Schöning 1999     1,334^n   (passeggiata casuale con ripartenze)
  PPSZ / Hertli     1,308^n
  Hansen e altri    1,307^n   (2019)
Qui si misura la base EMPIRICA su 3-SAT casuale soddisfacibile vicino alla
soglia (4,26 clausole per variabile), per due metodi:
  - Schöning: parte da un'assegnazione a caso, per 3n passi prende una
    clausola falsa e inverte una sua variabile a caso; se non trova,
    riparte. Si contano i passi totali.
  - CDCL (Glucose): si contano i conflitti.
La base si stima dalla pendenza di log2(lavoro mediano) contro n:
base = 2^pendenza. Una base misurata vicina a 1 su queste istanze non
contraddice i teoremi (che parlano del caso peggiore): dice quanto il caso
tipico e' lontano dal caso peggiore.

Uso (dalla cartella del tema):  ..\\.venv\\Scripts\\python ..\\codice\\esponente.py
Produce: esponente.csv e esponente.png
"""

import csv
import math
import random
import statistics

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pysat.solvers import Glucose4

from esperimento_sat import sat_casuale

LIMITE_PASSI = 3_000_000
ISTANZE_PER_N = 9


def schoening(n, clausole, rng, limite=LIMITE_PASSI):
    """Restituisce il numero di passi fino alla soluzione (o None oltre il limite)."""
    dove = [[] for _ in range(n + 1)]
    for i, c in enumerate(clausole):
        for l in c:
            dove[abs(l)].append(i)
    passi = 0
    while passi < limite:
        valore = [False] + [rng.random() < 0.5 for _ in range(n)]
        veri = [sum(1 for l in c if valore[abs(l)] == (l > 0)) for c in clausole]
        false = {i for i, k in enumerate(veri) if k == 0}
        for _ in range(3 * n):
            if not false:
                return passi
            i = rng.choice(tuple(false)) if len(false) < 64 else _scegli(false, rng)
            v = abs(rng.choice(clausole[i]))
            passi += 1
            valore[v] = not valore[v]
            for j in dove[v]:
                lit = next(l for l in clausole[j] if abs(l) == v)
                if valore[v] == (lit > 0):
                    veri[j] += 1
                    if veri[j] == 1:
                        false.discard(j)
                else:
                    veri[j] -= 1
                    if veri[j] == 0:
                        false.add(j)
        if not false:
            return passi
    return None


def _scegli(insieme, rng):
    k = rng.randrange(len(insieme))
    for i, x in enumerate(insieme):
        if i == k:
            return x


def soddisfacibile(clausole):
    s = Glucose4(bootstrap_with=clausole)
    esito = s.solve()
    conflitti = s.accum_stats()["conflicts"]
    s.delete()
    return esito, conflitti


def main():
    random.seed(2026)
    rng = random.Random(7)
    righe = []
    for n in (20, 30, 40, 50, 60, 70, 80, 90):
        trovate = 0
        while trovate < ISTANZE_PER_N:
            _, c = sat_casuale(n)
            esito, conflitti = soddisfacibile(c)
            if not esito:
                continue
            trovate += 1
            passi = schoening(n, c, rng)
            righe.append(dict(n=n, istanza=trovate, conflitti_cdcl=conflitti,
                              passi_schoening=passi if passi is not None else -1))
        rs = [r for r in righe if r["n"] == n]
        ps = [r["passi_schoening"] for r in rs]
        mediana_s = statistics.median(p if p >= 0 else LIMITE_PASSI for p in ps)
        mediana_c = statistics.median(r["conflitti_cdcl"] for r in rs)
        print(f"n={n:<4} Schöning mediana passi={mediana_s:<10} (oltre limite: {sum(p < 0 for p in ps)}) "
              f"CDCL mediana conflitti={mediana_c}", flush=True)
    with open("esponente.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(righe[0].keys()))
        w.writeheader()
        w.writerows(righe)
    disegna(righe)


def stima_base(xs, ys):
    """Pendenza ai minimi quadrati di log2(y) contro x; restituisce 2^pendenza."""
    lx = list(xs)
    ly = [math.log2(max(1, y)) for y in ys]
    mx, my = statistics.mean(lx), statistics.mean(ly)
    pendenza = sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx)
    return 2 ** pendenza


def disegna(righe):
    ns = sorted({r["n"] for r in righe})
    med_s = [statistics.median(r["passi_schoening"] if r["passi_schoening"] >= 0 else LIMITE_PASSI
                               for r in righe if r["n"] == n) for n in ns]
    med_c = [statistics.median(r["conflitti_cdcl"] for r in righe if r["n"] == n) for n in ns]
    meta = len(ns) // 2
    base_s = stima_base(ns[meta:], med_s[meta:])
    base_c = stima_base(ns[meta:], [max(1, c) for c in med_c[meta:]])
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.plot(ns, med_s, "o-", label=f"Schöning, passi (base stimata {base_s:.3f})")
    ax.plot(ns, [max(1, c) for c in med_c], "s-", label=f"CDCL, conflitti (base stimata {base_c:.3f})")
    ax.plot(ns, [1.334 ** n for n in ns], "k--", label="garanzia di Schöning nel caso peggiore: 1,334ⁿ")
    ax.plot(ns, [1.307 ** n for n in ns], "k:", label="miglior garanzia nota (2019): 1,307ⁿ")
    ax.set_yscale("log")
    ax.set_xlabel("variabili")
    ax.set_ylabel("lavoro mediano")
    ax.set_title("3-SAT casuale soddisfacibile a 4,26: esponente misurato contro garantito")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig("esponente.png", dpi=130)
    print(f"base stimata (metà superiore degli n): Schöning {base_s:.3f}, CDCL {base_c:.3f}")
    print("scritti esponente.csv e esponente.png")


if __name__ == "__main__":
    main()
