"""
Ipotesi 2 di storia_scoperte.md: SIMMETRIA.

I cassetti hanno prove corte se si puo' usare la simmetria (regola di
Krishnamurthy 1985): "i piccioni sono intercambiabili, quindi basta
considerare un caso per classe". Gli strumenti industriali rilevano le
simmetrie automaticamente, senza sapere che cosa rappresenta la formula:
costruiscono un grafo con un nodo per letterale e per clausola e ne
calcolano il gruppo di automorfismi (e' il problema dell'isomorfismo di
grafi, quasi-polinomiale per Babai 2015, in pratica veloce).

CP-SAT (OR-Tools) ha questo rilevamento dentro: `symmetry_level`
  0 = nessuna simmetria
  2 = simmetrie usate nel pre-processamento
  4 = simmetrie usate anche durante la ricerca (il livello piu' alto)
Si misurano tempo e conflitti con un solo processore (per avere numeri
confrontabili) sulle nostre famiglie, anche mascherate. Le istanze non
sono etichettate: il solver non sa che cosa riceve.

Uso (dalla cartella del tema):  ..\\.venv\\Scripts\\python ..\\codice\\simmetria.py
Produce: simmetria.csv e simmetria.png
"""

import csv
import random
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ortools.sat.python import cp_model

from esperimento_sat import cassetti, parita, regine, sat_casuale
from instradatore import inverti, maschera_xor, mescola

LIVELLI = (0, 2, 4)
LIMITE_SECONDI = 60


def risolvi(variabili, clausole, livello):
    m = cp_model.CpModel()
    x = [None] + [m.new_bool_var(f"x{i}") for i in range(1, variabili + 1)]
    for c in clausole:
        m.add_bool_or([x[l] if l > 0 else x[-l].Not() for l in c])
    s = cp_model.CpSolver()
    s.parameters.num_workers = 1
    s.parameters.symmetry_level = livello
    s.parameters.max_time_in_seconds = LIMITE_SECONDI
    t0 = time.perf_counter()
    stato = s.solve(m)
    tempo = time.perf_counter() - t0
    esito = {cp_model.OPTIMAL: "SAT", cp_model.FEASIBLE: "SAT",
             cp_model.INFEASIBLE: "UNSAT"}.get(stato, "limite")
    return esito, s.num_conflicts, tempo


def istanze():
    random.seed(2026)
    for n in range(6, 13):
        yield "Cassetti", n, *cassetti(n)
    for n in range(6, 13):
        v, c = cassetti(n)
        v, c = mescola(*inverti(v, c))
        yield "Cassetti rinominati e negati", n, v, c
    for n in range(5, 10):
        v, c = cassetti(n)
        v, c = mescola(*maschera_xor(v, c))
        yield "Cassetti mascherati XOR", n, v, c
    for n in (8, 10, 12, 14, 16):
        yield "Regine", n, *regine(n)
    for n in (20, 40, 60, 80):
        v, _, c = parita(n)
        yield "Parita'", n, v, c
    for n in (100, 150, 200, 250):
        yield "Casuale 4.26", n, *sat_casuale(n)


def main():
    righe = []
    for famiglia, n, v, c in istanze():
        for livello in LIVELLI:
            esito, conflitti, tempo = risolvi(v, c, livello)
            r = dict(famiglia=famiglia, n=n, variabili=v, clausole=len(c), livello=livello,
                     esito=esito, conflitti=conflitti, secondi=round(tempo, 3))
            righe.append(r)
            print(f"{famiglia:<30} n={n:<4} livello={livello} {esito:<6} "
                  f"conflitti={conflitti:<9} {tempo:7.2f} s", flush=True)
    with open("simmetria.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(righe[0].keys()))
        w.writeheader()
        w.writerows(righe)
    disegna(righe)
    print("scritti simmetria.csv e simmetria.png")


def disegna(righe):
    famiglie = list(dict.fromkeys(r["famiglia"] for r in righe))
    fig, assi = plt.subplots(2, 3, figsize=(15, 9))
    for ax, f in zip(assi.flat, famiglie):
        for livello, stile in zip(LIVELLI, ("o-", "s--", "^-")):
            rs = [r for r in righe if r["famiglia"] == f and r["livello"] == livello]
            ax.plot([r["n"] for r in rs], [max(r["secondi"], 1e-3) for r in rs], stile,
                    label=f"simmetria livello {livello}")
            for r in rs:
                if r["esito"] == "limite":
                    ax.annotate("limite", (r["n"], r["secondi"]), fontsize=7)
        ax.set_yscale("log")
        ax.set_title(f)
        ax.set_xlabel("n")
        ax.set_ylabel("secondi (1 processore)")
        ax.legend(fontsize=7)
    fig.suptitle("CP-SAT con e senza rilevamento automatico delle simmetrie", fontsize=14)
    fig.tight_layout()
    fig.savefig("simmetria.png", dpi=130)


if __name__ == "__main__":
    main()
