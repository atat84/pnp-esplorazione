"""
Il punto debole: formule casuali INSODDISFACIBILI. Una batteria di
trasformazioni standard, provate una dopo l'altra, ognuna con il suo criterio
di morte.

  T1 pre-processamento      eliminazione di variabili e unita': quanto resta?
  T2 Gauss                  ci sono vincoli di parita' da eliminare?
  T3 rilassamento lineare   le clausole come disuguaglianze sui reali: il
                            rilassamento dimostra che non c'e' soluzione?
  T4 gradiente              la formula come funzione continua da minimizzare
                            (prodotti di (1 - letterale)): trova soluzioni?
                            sa dire che non ce ne sono?
  T5 densita'               piu' clausole = piu' vincoli = piu' "conoscenza":
                            come cambia la base dell'esponente del CDCL al
                            crescere della densita'?
I metodi spettrali (autovalori di matrici costruite dalle clausole) sono
riportati dalla letteratura, non rifatti qui: dimostrano l'insoddisfacibilita'
in tempo polinomiale solo da circa n^1,5 clausole in su (Feige e Ofek).

Uso (dalla cartella 04_storia_e_ipotesi):
  ..\\.venv\\Scripts\\python ..\\codice\\casuali.py
Produce: casuali.csv, casuali_densita.csv e casuali.png
"""

import csv
import math
import random
import statistics
import sys
import time
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from ortools.linear_solver import pywraplp
from pysat.solvers import Glucose4

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from instradatore import pre_elabora, trova_parita   # noqa: E402

LIMITE = 3_000_000


def casuale(n, densita, rng):
    clausole = []
    for _ in range(round(densita * n)):
        vs = rng.sample(range(1, n + 1), 3)
        clausole.append([v if rng.random() < 0.5 else -v for v in vs])
    return clausole


def cdcl(clausole):
    s = Glucose4(bootstrap_with=clausole)
    s.conf_budget(LIMITE)
    esito = s.solve_limited()
    k = s.accum_stats()["conflicts"]
    s.delete()
    return esito, k


def insoddisfacibili(n, densita, quante, rng):
    fuori = []
    while len(fuori) < quante:
        c = casuale(n, densita, rng)
        esito, k = cdcl(c)
        if esito is False:
            fuori.append((c, k))
    return fuori


# --------------------------------------------------------------------------
# T3 rilassamento lineare
# --------------------------------------------------------------------------

def rilassamento_lineare(n, clausole):
    """Esiste x in [0,1]^n con somma dei letterali >= 1 in ogni clausola?
    Se si', il rilassamento non dimostra niente."""
    s = pywraplp.Solver.CreateSolver("GLOP")
    x = [None] + [s.NumVar(0, 1, f"x{i}") for i in range(1, n + 1)]
    for c in clausole:
        s.Add(sum(x[l] if l > 0 else 1 - x[-l] for l in c) >= 1)
    s.Minimize(0)
    stato = s.Solve()
    return stato == pywraplp.Solver.OPTIMAL


# --------------------------------------------------------------------------
# T4 gradiente su una versione continua della formula
# --------------------------------------------------------------------------

def gradiente(n, clausole, rng, ripartenze=20, passi=400, lr=0.3):
    """Minimizza f(x) = somma sulle clausole del prodotto di (1 - valore del
    letterale), con x in [0,1]. f = 0 su un assegnamento intero vuol dire
    soluzione. Restituisce (soluzione trovata?, minimo continuo, clausole
    violate dal miglior arrotondamento)."""
    idx = np.array([[abs(l) - 1 for l in c] for c in clausole])
    neg = np.array([[l < 0 for l in c] for c in clausole])
    migliore_violate, minimo = len(clausole), float("inf")
    gen = np.random.default_rng(rng.randrange(1 << 30))
    for _ in range(ripartenze):
        x = gen.random(n)
        for _ in range(passi):
            v = x[idx]
            val = np.where(neg, 1 - v, v)             # valore del letterale
            fatt = 1 - val                              # contributo alla violazione
            prod = fatt.prod(axis=1)
            g = np.zeros(n)
            for j in range(3):
                altri = np.prod(np.delete(fatt, j, axis=1), axis=1)
                segno = np.where(neg[:, j], 1.0, -1.0)  # d(1-val)/dx
                np.add.at(g, idx[:, j], segno * altri)
            x = np.clip(x - lr * g, 0, 1)
        f = (1 - np.where(neg, 1 - x[idx], x[idx])).prod(axis=1).sum()
        minimo = min(minimo, f)
        b = x > 0.5
        violate = int((~np.where(neg, ~b[idx], b[idx]).any(axis=1)).sum())
        migliore_violate = min(migliore_violate, violate)
        if violate == 0:
            return True, minimo, 0
    return False, minimo, migliore_violate


# --------------------------------------------------------------------------
# Esperimento
# --------------------------------------------------------------------------

def main():
    rng = random.Random(2028)
    righe = []

    print("T1-T4 su 3-SAT casuale a densita' 4,26, n = 150", flush=True)
    for c, k in insoddisfacibili(150, 4.26, 5, rng):
        ridotte, _, _ = pre_elabora(c)
        resto = sum(len(x) for x in ridotte) / sum(len(x) for x in c)
        equazioni = len(trova_parita(c)[0])
        lp = rilassamento_lineare(150, c)
        trovata, minimo, violate = gradiente(150, c, rng)
        righe.append(dict(tipo="insoddisfacibile", n=150, conflitti_cdcl=k, resto_preprocessamento=round(resto, 3),
                          equazioni_parita=equazioni, rilassamento_lineare_ammissibile=lp,
                          gradiente_soluzione=trovata, gradiente_minimo=round(minimo, 3), gradiente_violate=violate))
        print(f"  UNSAT: CDCL {k} conflitti | resta {resto:.2f} | parita' {equazioni} | "
              f"lineare ammissibile {lp} | gradiente: min {minimo:.2f}, violate {violate}", flush=True)
    # il gradiente sulle soddisfacibili: almeno li' trova qualcosa?
    trovate = 0
    prove = 0
    while prove < 5:
        c = casuale(150, 4.26, rng)
        esito, k = cdcl(c)
        if esito is not True:
            continue
        prove += 1
        trovata, minimo, violate = gradiente(150, c, rng)
        trovate += trovata
        righe.append(dict(tipo="soddisfacibile", n=150, conflitti_cdcl=k, resto_preprocessamento="",
                          equazioni_parita="", rilassamento_lineare_ammissibile=rilassamento_lineare(150, c),
                          gradiente_soluzione=trovata, gradiente_minimo=round(minimo, 3), gradiente_violate=violate))
        print(f"  SAT:   CDCL {k} conflitti | gradiente trova la soluzione: {trovata} (violate {violate})", flush=True)
    with open("casuali.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(righe[0].keys()))
        w.writeheader()
        w.writerows(righe)

    print("\nT5: base dell'esponente del CDCL al crescere della densita' (solo insoddisfacibili)", flush=True)
    densita_righe = []
    for d in (4.26, 6, 10, 20, 40):
        for n in (60, 90, 120, 150, 180):
            ks = [k for _, k in insoddisfacibili(n, d, 5, rng)]
            densita_righe.append(dict(densita=d, n=n, mediana_conflitti=statistics.median(ks)))
            print(f"  densita' {d:<5} n={n:<4} mediana conflitti {statistics.median(ks)}", flush=True)
    with open("casuali_densita.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(densita_righe[0].keys()))
        w.writeheader()
        w.writerows(densita_righe)
    disegna(densita_righe)


def base(ns, ks):
    lx = list(ns)
    ly = [math.log2(max(1, k)) for k in ks]
    mx, my = statistics.mean(lx), statistics.mean(ly)
    return 2 ** (sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx))


def disegna(righe):
    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 5.5))
    basi = []
    for d in sorted({r["densita"] for r in righe}):
        rs = [r for r in righe if r["densita"] == d]
        ns = [r["n"] for r in rs]
        ks = [max(1, r["mediana_conflitti"]) for r in rs]
        bb = base(ns, ks)
        basi.append((d, bb))
        a.plot(ns, ks, "o-", label=f"densità {d} (base {bb:.3f})")
    a.set_yscale("log")
    a.set_xlabel("variabili")
    a.set_ylabel("conflitti del CDCL (mediana, solo insoddisfacibili)")
    a.set_title("A. Più clausole, meno fatica")
    a.legend(fontsize=8)
    b.plot([d for d, _ in basi], [bb for _, bb in basi], "s-")
    b.axhline(1, color="black", lw=0.6)
    b.set_xscale("log")
    b.set_xlabel("densità (clausole per variabile)")
    b.set_ylabel("base dell'esponente misurata")
    b.set_title("B. La base scende verso 1, ma non la raggiunge")
    fig.suptitle("3-SAT casuale insoddisfacibile: quanta conoscenza in più serve", fontsize=13)
    fig.tight_layout()
    fig.savefig("casuali.png", dpi=130)
    print("basi:", ", ".join(f"densità {d}: {bb:.3f}" for d, bb in basi))
    print("scritti casuali.csv, casuali_densita.csv e casuali.png")


if __name__ == "__main__":
    main()
