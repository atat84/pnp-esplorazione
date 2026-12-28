"""
Quanto costa il "layer di riduzione"? Misura dei backdoor minimi.

Idea (Williams, Gomes e Selman 2003): un BACKDOOR e' un insieme B di
variabili tale che, eliminate quelle, la formula cade in una classe "prima"
risolvibile in tempo polinomiale. Un layer "prima riduco a un primo, poi
risolvo" costa allora al massimo 2^|B| volte un polinomio: prova tutti i
valori delle variabili di B e risolve il resto con il metodo del primo.

Per Horn e 2-SAT il backdoor "per cancellazione" (si tolgono i letterali di B
dalle clausole) coincide con il backdoor forte (Nishimura, Ragde e Szeider
2004), e si calcola in modo esatto con un piccolo problema di ottimizzazione:

  minimizza |B| tale che ogni clausola, tolti i letterali di B,
    - Horn:        ha al massimo 1 letterale positivo
    - duale-Horn:  ha al massimo 1 letterale negativo
    - 2-SAT:       ha al massimo 2 letterali

Si riporta il backdoor minimo verso ciascuna classe e il migliore dei tre,
in rapporto al numero di variabili. Se il rapporto resta lontano da zero al
crescere di n, il layer costa 2^(c*n) su quella famiglia.

Uso (dalla cartella del tema):  ..\\.venv\\Scripts\\python ..\\codice\\backdoor.py [cartella SATLIB]
Produce: backdoor.csv e backdoor.png
"""

import csv
import os
import random
import statistics
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ortools.sat.python import cp_model

from esperimento_sat import cassetti, parita, regine, sat_casuale

CLASSI = {
    "Horn": lambda l: l > 0,          # letterali che contano verso il limite
    "duale-Horn": lambda l: l < 0,
    "2-SAT": lambda l: True,
}
LIMITI = {"Horn": 1, "duale-Horn": 1, "2-SAT": 2}


def backdoor_minimo(variabili, clausole, classe):
    """Taglia del piu' piccolo backdoor per cancellazione verso `classe`."""
    conta = CLASSI[classe]
    modello = cp_model.CpModel()
    b = [None] + [modello.new_bool_var(f"b{v}") for v in range(1, variabili + 1)]
    for c in clausole:
        rilevanti = [abs(l) for l in c if conta(l)]
        if len(rilevanti) > LIMITI[classe]:
            # letterali rimasti = rilevanti - cancellati <= limite
            modello.add(sum(1 - b[v] for v in rilevanti) <= LIMITI[classe])
    modello.minimize(sum(b[1:]))
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 8
    solver.parameters.max_time_in_seconds = 20
    stato = solver.solve(modello)
    if stato not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return None
    valore = int(round(solver.objective_value))
    return valore if stato == cp_model.OPTIMAL else -valore  # negativo = non certificato ottimo


def misura(nome, parametro, variabili, clausole):
    risultati = {cl: backdoor_minimo(variabili, clausole, cl) for cl in CLASSI}
    validi = [abs(v) for v in risultati.values() if v is not None]
    migliore = min(validi) if validi else None
    return (nome, parametro, variabili, len(clausole),
            risultati["Horn"], risultati["duale-Horn"], risultati["2-SAT"],
            migliore, migliore / variabili if migliore is not None else None)


def leggi_cnf(percorso):
    variabili, clausole, corrente = 0, [], []
    with open(percorso, encoding="utf-8", errors="replace") as f:
        for riga in f:
            riga = riga.strip()
            if not riga or riga[0] in "c%":
                continue
            if riga.startswith("p"):
                variabili = int(riga.split()[2])
                continue
            for pezzo in riga.split():
                l = int(pezzo)
                if l == 0:
                    if corrente:
                        clausole.append(corrente)
                    corrente = []
                else:
                    corrente.append(l)
    if corrente:
        clausole.append(corrente)
    return variabili, clausole


def famiglie_nostre():
    random.seed(2026)
    for n in range(3, 9):
        yield misura("Cassetti", n, *cassetti(n))
    for n in (10, 20, 30, 40, 60, 80):
        v, _, c = parita(n)
        yield misura("Parita'", n, v, c)
    for n in (4, 6, 8, 10, 12):
        yield misura("Regine", n, *regine(n))
    for n in (20, 40, 60, 80, 100):
        righe = [misura("Casuale 4.26", n, *sat_casuale(n)) for _ in range(5)]
        yield tuple(
            statistics.median(r[i] for r in righe) if i >= 2 else righe[0][i]
            for i in range(len(righe[0])))


def famiglie_reali(cartella, quante=3):
    random.seed(7)
    for famiglia in ("uf50-218", "uuf50-218", "uf100-430", "flat50-115",
                     "dubois", "pret", "parity"):
        percorso = os.path.join(cartella, famiglia)
        if not os.path.isdir(percorso):
            continue
        file = sorted(f for f in os.listdir(percorso) if f.endswith(".cnf"))
        for nome in sorted(random.sample(file, min(quante, len(file)))):
            v, c = leggi_cnf(os.path.join(percorso, nome))
            if v > 400:
                continue
            yield misura("SATLIB " + famiglia, nome, v, c)


def stampa(r):
    fmt = lambda x: "?" if x is None else (f"{abs(x)}*" if x < 0 else str(x))
    print(f"{r[0]:<20} {str(r[1]):<16} {r[2]:>5} {r[3]:>6} "
          f"{fmt(r[4]):>6} {fmt(r[5]):>8} {fmt(r[6]):>6} {fmt(r[7]):>8} "
          f"{r[8] if r[8] is None else round(r[8], 2):>7}", flush=True)


def disegna(righe):
    fig, asse = plt.subplots(figsize=(9, 6))
    famiglie = sorted({r[0] for r in righe})
    for famiglia, colore in zip(famiglie, plt.cm.tab10(range(len(famiglie)))):
        punti = [(r[2], r[8]) for r in righe if r[0] == famiglia and r[8] is not None]
        if punti:
            punti.sort()
            asse.plot([p[0] for p in punti], [p[1] for p in punti],
                      marker="o", color=colore, label=famiglia,
                      linestyle="-" if famiglia[:6] != "SATLIB" else "none")
    asse.set_xlabel("numero di variabili")
    asse.set_ylabel("backdoor minimo / variabili")
    asse.set_ylim(0, 1)
    asse.set_title("Quanta parte della formula va \"indovinata\" prima che il resto sia facile\n"
                   "(backdoor minimo verso Horn, duale-Horn o 2-SAT; il layer costa 2^backdoor)")
    asse.grid(True, alpha=0.3)
    asse.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig("backdoor.png", dpi=130)


if __name__ == "__main__":
    print(f"{'famiglia':<20} {'parametro':<16} {'var.':>5} {'claus.':>6} "
          f"{'Horn':>6} {'d-Horn':>8} {'2-SAT':>6} {'migliore':>8} {'/var':>7}")
    print("(* = non certificato ottimo entro il tempo limite)")
    righe = []
    for r in famiglie_nostre():
        righe.append(r)
        stampa(r)
    if len(sys.argv) > 1:
        for r in famiglie_reali(sys.argv[1]):
            righe.append(r)
            stampa(r)
    with open("backdoor.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["famiglia", "parametro", "variabili", "clausole", "horn",
                    "duale_horn", "due_sat", "migliore", "migliore_su_var"])
        w.writerows(righe)
    disegna(righe)
    print("\nCreati backdoor.csv e backdoor.png")
