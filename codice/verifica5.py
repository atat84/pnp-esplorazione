"""
Strada 5, "un LLM propone, un verificatore certifica": il verificatore.

Il proponente (un modello diverso) ha scritto famiglie di formule che prevede
difficili per i solver. Qui si misura, senza fidarsi delle previsioni:

  - conflitti del CDCL (Glucose) e di CP-SAT su ogni istanza;
  - confronto con tre famiglie di riferimento gia' note come difficili,
    a parita' di numero di variabili: cassetti, parita' di Tseitin,
    3-SAT casuale a rapporto 4,26.

Criterio fissato prima: una famiglia proposta "vince" se, a parita' di
variabili (tra 60 e 150), costa al CDCL piu' conflitti del riferimento piu'
difficile. Altrimenti e' battuta.

Uso (dalla cartella del tema):  ..\\.venv\\Scripts\\python ..\\codice\\verifica5.py proposte5.py
Produce: verifica5.csv e verifica5.png
"""

import csv
import importlib.util
import random
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ortools.sat.python import cp_model
from pysat.solvers import Glucose4

from esperimento_sat import cassetti, parita, sat_casuale

LIMITE_CDCL = 2_000_000
LIMITE_SECONDI_CPSAT = 60


def conflitti_cdcl(clausole):
    with Glucose4(bootstrap_with=clausole) as s:
        s.conf_budget(LIMITE_CDCL)
        esito = s.solve_limited()
        return esito, s.accum_stats()["conflicts"] + 1


def conflitti_cpsat(variabili, clausole):
    m = cp_model.CpModel()
    x = [None] + [m.new_bool_var(f"x{i}") for i in range(1, variabili + 1)]
    for c in clausole:
        m.add_bool_or([x[l] if l > 0 else x[-l].Not() for l in c])
    s = cp_model.CpSolver()
    s.parameters.num_workers = 1
    s.parameters.max_time_in_seconds = LIMITE_SECONDI_CPSAT
    stato = s.solve(m)
    esito = {cp_model.OPTIMAL: True, cp_model.FEASIBLE: True,
             cp_model.INFEASIBLE: False}.get(stato)
    return esito, s.num_conflicts + 1


def riferimenti():
    random.seed(2026)
    for n in range(4, 9):
        yield ("Rif. cassetti", n, *cassetti(n))
    for n in (20, 40, 60, 80, 100):
        v, _, c = parita(n)
        yield ("Rif. parita'", n, v, c)
    for n in (60, 80, 100, 120, 150):
        yield ("Rif. casuale 4.26", n, *sat_casuale(n))


def esegui(percorso):
    spec = importlib.util.spec_from_file_location("proposte5", percorso)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    istanze = list(riferimenti())
    for nome, funzione, valori in modulo.FAMIGLIE:
        for n in valori:
            v, c = funzione(n)
            istanze.append((nome, n, v, c))
    righe = []
    print(f"{'famiglia':<28} {'n':>4} {'var.':>5} {'claus.':>6} {'esito':<6} "
          f"{'CDCL':>9} {'CP-SAT':>9} {'CDCL/var':>9}")
    for nome, n, v, c in istanze:
        e1, k1 = conflitti_cdcl(c)
        e2, k2 = conflitti_cpsat(v, c)
        esito = e1 if e1 is not None else e2
        if None not in (e1, e2):
            assert e1 == e2, f"risposte diverse su {nome} {n}"
        righe.append((nome, n, v, len(c), esito, k1 if e1 is not None else None,
                      k2 if e2 is not None else None))
        print(f"{nome:<28} {n:>4} {v:>5} {len(c):>6} "
              f"{'SAT' if esito else ('UNSAT' if esito is False else '?'):<6} "
              f"{k1 if e1 is not None else 'oltre':>9} "
              f"{k2 if e2 is not None else 'oltre':>9} "
              f"{(k1 / v) if e1 is not None else float('inf'):>9.1f}", flush=True)
    return righe


def disegna(righe):
    fig, asse = plt.subplots(figsize=(10, 7))
    famiglie = list(dict.fromkeys(r[0] for r in righe))
    colori = plt.cm.tab20(range(len(famiglie)))
    for fam, col in zip(famiglie, colori):
        punti = sorted((r[2], r[5] or LIMITE_CDCL) for r in righe if r[0] == fam)
        rif = fam.startswith("Rif.")
        asse.plot([p[0] for p in punti], [p[1] for p in punti], marker="o",
                  color=col, label=fam, linewidth=2.5 if rif else 1.2,
                  linestyle="-" if rif else "--")
    asse.set_yscale("log")
    asse.set_xlabel("numero di variabili")
    asse.set_ylabel("conflitti CDCL (scala logaritmica; tetto = oltre il limite)")
    asse.set_title("Famiglie proposte dall'LLM (tratteggiate) contro i riferimenti noti (piene)")
    asse.grid(True, alpha=0.3)
    asse.legend(fontsize=8, ncol=2)
    fig.tight_layout()
    fig.savefig("verifica5.png", dpi=130)


if __name__ == "__main__":
    risultati = esegui(sys.argv[1])
    with open("verifica5.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["famiglia", "n", "variabili", "clausole", "sat",
                    "conflitti_cdcl", "conflitti_cpsat"])
        w.writerows(risultati)
    disegna(risultati)
    print("\nCreati verifica5.csv e verifica5.png")
