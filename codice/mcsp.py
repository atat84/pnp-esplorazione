"""
Meta-complessita' in laboratorio: il problema del circuito minimo (MCSP)
scritto come formula SAT.

MCSP: data la tabella di verita' di una funzione booleana di n ingressi
(2^n bit) e un numero s, esiste un circuito con al piu' s porte (a due
ingressi, qualunque delle 16 funzioni) che la calcola? E' il problema
simbolo della meta-complessita': chiede "quanto e' complessa questa
funzione?". Non si sa se sia NP-difficile (aperto dal 1979 almeno).

La formula (codifica standard di sintesi esatta, Kojevnikov-Kulikov-
Yaroslavtsev 2009):
  - per ogni porta i: una coppia di ingressi scelta tra ingressi e porte
    precedenti (esattamente una), 4 bit che dicono quale funzione calcola,
    e il suo valore su ognuna delle 2^n righe;
  - coerenza: se la porta i legge (j, k) e su una riga j vale a e k vale b,
    allora la porta i vale f_i(a, b);
  - l'ultima porta deve coincidere con la tabella su ogni riga.
Soddisfacibile con s porte = esiste un circuito di taglia s.
INSODDISFACIBILE con s-1 porte = la funzione NON ha circuiti piu' piccoli:
e' un limite inferiore, cioe' il "certificato per il NO" del problema
della complessita'.

Si misura, per funzioni di 3 e 4 ingressi: la taglia minima, e quanta
fatica costa al solver trovare il circuito (SAT) e dimostrare che non ce
n'e' uno piu' piccolo (UNSAT).

Uso (dalla cartella del tema):  ..\\.venv\\Scripts\\python ..\\codice\\mcsp.py
Produce: mcsp.csv e mcsp.png
"""

import csv
import itertools
import random
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Glucose4

LIMITE = 5_000_000


def formula(tabella, n, s, restituisci_pool=False):
    """Clausole per 'esiste un circuito con s porte che calcola tabella'.
    Con restituisci_pool=True restituisce anche la legenda delle variabili."""
    pool = IDPool()
    righe = range(2 ** n)
    clausole = []

    def val(nodo, t):
        """Valore del nodo sulla riga t: costante per gli ingressi, variabile per le porte."""
        if nodo < n:
            return bool((t >> nodo) & 1)
        return pool.id(("v", nodo, t))

    for i in range(n, n + s):
        coppie = list(itertools.combinations(range(i), 2))
        sel = [pool.id(("s", i, j, k)) for j, k in coppie]
        clausole += CardEnc.equals(lits=sel, bound=1, vpool=pool,
                                   encoding=EncType.seqcounter).clauses
        f = {(a, b): pool.id(("f", i, a, b)) for a in (0, 1) for b in (0, 1)}
        # porta non banale: non costante e non uguale a un solo ingresso
        clausole.append([f[0, 0], f[0, 1], f[1, 0], f[1, 1]])
        clausole.append([-f[0, 0], -f[0, 1], -f[1, 0], -f[1, 1]])
        for (j, k), x in zip(coppie, sel):
            for t in righe:
                vi = pool.id(("v", i, t))
                vj, vk = val(j, t), val(k, t)
                for a in (0, 1):
                    for b in (0, 1):
                        premessa = [-x]
                        ok = True
                        for vv, bit in ((vj, a), (vk, b)):
                            if isinstance(vv, bool):
                                if vv != bool(bit):
                                    ok = False
                            else:
                                premessa.append(-vv if bit else vv)
                        if not ok:
                            continue
                        # premessa -> (vi <-> f[a,b])
                        clausole.append(premessa + [-vi, f[a, b]])
                        clausole.append(premessa + [vi, -f[a, b]])
    uscita = n + s - 1
    for t in righe:
        v = pool.id(("v", uscita, t))
        clausole.append([v] if tabella[t] else [-v])
    if restituisci_pool:
        return clausole, pool
    return clausole


def risolvi(clausole):
    s = Glucose4(bootstrap_with=clausole)
    s.conf_budget(LIMITE)
    t0 = time.perf_counter()
    esito = s.solve_limited()
    tempo = time.perf_counter() - t0
    k = s.accum_stats()["conflicts"]
    s.delete()
    return esito, k, tempo


def taglia_minima(tabella, n, massimo=12):
    """Prova s = 1, 2, ... e restituisce (s minimo, conflitti SAT a s,
    conflitti UNSAT a s-1, secondi UNSAT) oppure None se supera i limiti."""
    if all(not b for b in tabella) or all(tabella):
        return 0, 0, 0, 0.0
    for i in range(n):  # la funzione e' un ingresso o la sua negazione? taglia 0 o 1
        col = [bool((t >> i) & 1) for t in range(2 ** n)]
        if list(tabella) == col:
            return 0, 0, 0, 0.0
    precedente = (0, 0.0)
    for s in range(1, massimo + 1):
        esito, k, tempo = risolvi(formula(tabella, n, s))
        if esito is None:
            return None
        if esito:
            return s, k, precedente[0], precedente[1]
        precedente = (k, tempo)
    return None


def funzioni_note(n):
    righe = range(2 ** n)
    bit = lambda t, i: (t >> i) & 1
    yield "parita'", [sum(bit(t, i) for i in range(n)) % 2 for t in righe]
    yield "maggioranza", [int(sum(bit(t, i) for i in range(n)) * 2 > n) for t in righe]
    yield "AND", [int(all(bit(t, i) for i in range(n))) for t in righe]
    yield "uguali tutti", [int(len({bit(t, i) for i in range(n)}) == 1) for t in righe]
    if n >= 4:
        yield "somma >= 2", [int(sum(bit(t, i) for i in range(n)) >= 2) for t in righe]
        yield "x0x1 xor x2x3", [(bit(t, 0) & bit(t, 1)) ^ (bit(t, 2) & bit(t, 3)) for t in righe]


def main():
    rng = random.Random(2026)
    righe = []
    for n, casuali in ((3, 40), (4, 40)):
        casi = list(funzioni_note(n))
        for k in range(casuali):
            casi.append((f"casuale {k}", [rng.randrange(2) for _ in range(2 ** n)]))
        for nome, tab in casi:
            t0 = time.perf_counter()
            r = taglia_minima(tab, n)
            if r is None:
                print(f"n={n} {nome:<16} oltre il limite", flush=True)
                righe.append(dict(n=n, funzione=nome, tabella="".join(map(str, tab)),
                                  taglia=-1, conflitti_sat=-1, conflitti_unsat=-1,
                                  secondi_unsat=-1, secondi_totali=round(time.perf_counter() - t0, 2)))
                continue
            s, ks, ku, tu = r
            righe.append(dict(n=n, funzione=nome, tabella="".join(map(str, tab)), taglia=s,
                              conflitti_sat=ks, conflitti_unsat=ku, secondi_unsat=round(tu, 3),
                              secondi_totali=round(time.perf_counter() - t0, 2)))
            print(f"n={n} {nome:<16} taglia minima={s:<3} conflitti per trovarlo={ks:<8} "
                  f"per dimostrare che non c'e' di meglio={ku:<9} ({tu:.2f} s)", flush=True)
    with open("mcsp.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(righe[0].keys()))
        w.writeheader()
        w.writerows(righe)
    disegna(righe)


def disegna(righe):
    fig, assi = plt.subplots(1, 2, figsize=(13, 5.5))
    for ax, n in zip(assi, (3, 4)):
        rs = [r for r in righe if r["n"] == n and r["taglia"] > 0]
        ax.scatter([r["taglia"] - 0.1 for r in rs], [max(1, r["conflitti_sat"]) for r in rs],
                   s=18, label="trovare il circuito (SAT)")
        ax.scatter([r["taglia"] + 0.1 for r in rs], [max(1, r["conflitti_unsat"]) for r in rs],
                   s=18, marker="s", label="dimostrare che non c'è di meglio (UNSAT)")
        for r in rs:
            if not r["funzione"].startswith("casuale"):
                ax.annotate(r["funzione"], (r["taglia"] + 0.15, max(1, r["conflitti_unsat"])), fontsize=7)
        ax.set_yscale("log")
        ax.set_xlabel("taglia minima del circuito (porte)")
        ax.set_ylabel("conflitti del solver")
        ax.set_title(f"Funzioni di {n} ingressi")
        ax.legend(fontsize=8)
    fig.suptitle("Calcolare la complessità di una funzione è a sua volta un problema SAT", fontsize=13)
    fig.tight_layout()
    fig.savefig("mcsp.png", dpi=130)
    print("scritti mcsp.csv e mcsp.png")


if __name__ == "__main__":
    main()
