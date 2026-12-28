"""
Esperimento SAT: quanto aiuta la "conoscenza" nella ricerca di una soluzione?

Confronta piu' metodi sullo stesso problema (SAT):

  1. FORZA BRUTA  - prova tutte le combinazioni (il "provo tutte le strade").
                    Misura: numero di combinazioni provate.
  2. DPLL         - ricerca con deduzione: quando una scelta forza le altre,
                    le applica subito e scarta i rami impossibili.
                    Misura: numero di scelte (bivi) esplorate.
  3. CDCL         - come DPLL, ma da ogni vicolo cieco IMPARA una regola nuova
                    che riusa in seguito ("conoscenza accumulata").
                    Misura: numero di vicoli ciechi (conflitti) incontrati.

  4. CONTEGGIO    - pannelli B e D: un solver (OR-Tools CP-SAT) che sa
                    ragionare con le somme ("al massimo 1 piccione per
                    cassetto" come disuguaglianza, non come elenco di coppie).
                    Misura: numero di vicoli ciechi (conflitti) incontrati.
  5. ALGEBRA      - solo nel pannello D: eliminazione di Gauss sulle equazioni
                    pari/dispari (si sommano le equazioni tra loro).
                    Misura: numero di somme tra equazioni.

su quattro famiglie di formule:

  A. 3-SAT casuale "difficile" (rapporto clausole/variabili = 4,26)
  B. Principio dei cassetti: n+1 piccioni in n cassetti (sempre SENZA soluzione)
  C. N regine: problema strutturato (sempre CON soluzione per N >= 4)
  D. Parita': equazioni pari/dispari su un grafo casuale (sempre SENZA soluzione)

Si contano i passi, non i secondi: cosi' il risultato non dipende dal computer.

Uso (dalla cartella del tema):  ..\\.venv\\Scripts\\python ..\\codice\\esperimento_sat.py
      .venv\\Scripts\\python esperimento_sat.py --solo-conteggio
      .venv\\Scripts\\python esperimento_sat.py --solo-parita
          (ricalcolano solo una parte e ridisegnano, riusando risultati_sat.csv)
Produce: risultati_sat.png e risultati_sat.csv
"""

import csv
import random
import statistics
import sys
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from ortools.sat.python import cp_model
from pysat.solvers import Glucose4

sys.setrecursionlimit(100000)
random.seed(2026)

LIMITE_SECONDI_DPLL = 60       # oltre questo tempo il DPLL viene interrotto
LIMITE_CONFLITTI_CDCL = 5_000_000
LIMITE_SECONDI_CONTEGGIO = 30  # per formula, nel pannello D


# --------------------------------------------------------------------------
# Generatori di formule. Una formula e' una lista di clausole; una clausola e'
# una lista di interi: 3 significa "variabile 3 vera", -3 "variabile 3 falsa".
# --------------------------------------------------------------------------

def sat_casuale(n, rapporto=4.26):
    """3-SAT casuale con n variabili, vicino alla soglia di difficolta'."""
    clausole = []
    for _ in range(round(rapporto * n)):
        variabili = random.sample(range(1, n + 1), 3)
        clausole.append([v if random.random() < 0.5 else -v for v in variabili])
    return n, clausole


def cassetti(n):
    """n+1 piccioni in n cassetti, al massimo uno per cassetto: impossibile."""
    def var(p, c):
        return p * n + c + 1

    clausole = [[var(p, c) for c in range(n)] for p in range(n + 1)]
    for c in range(n):
        for p1 in range(n + 1):
            for p2 in range(p1 + 1, n + 1):
                clausole.append([-var(p1, c), -var(p2, c)])
    return n * (n + 1), clausole


def regine(n):
    """n regine su una scacchiera n x n senza che si attacchino."""
    def var(r, c):
        return r * n + c + 1

    clausole = [[var(r, c) for c in range(n)] for r in range(n)]
    celle = [(r, c) for r in range(n) for c in range(n)]
    for i, (r1, c1) in enumerate(celle):
        for r2, c2 in celle[i + 1:]:
            if r1 == r2 or c1 == c2 or abs(r1 - r2) == abs(c1 - c2):
                clausole.append([-var(r1, c1), -var(r2, c2)])
    return n * n, clausole


def grafo_3_regolare(n):
    """Grafo casuale connesso in cui ogni nodo ha esattamente 3 archi."""
    while True:
        estremi = [v for v in range(n) for _ in range(3)]
        random.shuffle(estremi)
        archi = {tuple(sorted(estremi[i:i + 2])) for i in range(0, 3 * n, 2)}
        if len(archi) != 3 * n // 2 or any(a == b for a, b in archi):
            continue
        vicini = {v: [] for v in range(n)}
        for a, b in archi:
            vicini[a].append(b)
            vicini[b].append(a)
        visti, coda = {0}, [0]
        while coda:
            for w in vicini[coda.pop()]:
                if w not in visti:
                    visti.add(w)
                    coda.append(w)
        if len(visti) == n:
            return sorted(archi)


def parita(n):
    """Formule di parita' (Tseitin) su un grafo con n nodi (n pari).
    Ogni arco e' una variabile. Ogni nodo chiede che il numero dei suoi archi
    veri sia pari, tranne il nodo 0 che lo vuole dispari. Impossibile: ogni
    arco tocca due nodi, quindi il totale e' per forza pari.
    Restituisce (variabili, equazioni, clausole); un'equazione e'
    (lista di variabili, 0 se pari / 1 se dispari)."""
    archi = grafo_3_regolare(n)
    equazioni = [([i + 1 for i, arco in enumerate(archi) if v in arco],
                  1 if v == 0 else 0) for v in range(n)]
    clausole = []
    for variabili, resto in equazioni:
        for maschera in range(8):
            valori = [(maschera >> k) & 1 for k in range(3)]
            if sum(valori) % 2 != resto:  # combinazione vietata dal nodo
                clausole.append([-x if v else x
                                 for x, v in zip(variabili, valori)])
    return len(archi), equazioni, clausole


# --------------------------------------------------------------------------
# 1. Forza bruta
# --------------------------------------------------------------------------

def forza_bruta(n, clausole):
    """Prova le 2^n combinazioni in ordine. Restituisce quante ne ha provate
    prima di trovare una soluzione (tutte, se la soluzione non esiste)."""
    combinazioni = np.arange(2 ** n, dtype=np.uint32)
    valida = np.ones(2 ** n, dtype=bool)
    for clausola in clausole:
        soddisfatta = np.zeros(2 ** n, dtype=bool)
        for lit in clausola:
            bit = (combinazioni >> (abs(lit) - 1)) & 1
            soddisfatta |= (bit == 1) if lit > 0 else (bit == 0)
        valida &= soddisfatta
    if valida.any():
        return int(np.argmax(valida)) + 1
    return 2 ** n


# --------------------------------------------------------------------------
# 2. DPLL: ricerca + deduzione, senza memoria
# --------------------------------------------------------------------------

class TempoScaduto(Exception):
    pass


def _assegna(clausole, lit):
    """Rende vero `lit`. Restituisce la formula semplificata, o None se una
    clausola diventa impossibile (vicolo cieco)."""
    nuove = []
    for c in clausole:
        if lit in c:
            continue
        if -lit in c:
            c = [x for x in c if x != -lit]
            if not c:
                return None
        nuove.append(c)
    return nuove


def dpll(clausole):
    """Restituisce (esiste_soluzione, numero_di_scelte)."""
    scelte = 0
    scadenza = time.time() + LIMITE_SECONDI_DPLL

    def risolvi(clausole):
        nonlocal scelte
        # Deduzione: una clausola con un solo letterale obbliga quel valore.
        while True:
            unita = next((c[0] for c in clausole if len(c) == 1), None)
            if unita is None:
                break
            clausole = _assegna(clausole, unita)
            if clausole is None:
                return False
        if not clausole:
            return True
        if time.time() > scadenza:
            raise TempoScaduto
        # Bivio: si sceglie una variabile dalla clausola piu' corta.
        lit = min(clausole, key=len)[0]
        scelte += 1
        for tentativo in (lit, -lit):
            ridotta = _assegna(clausole, tentativo)
            if ridotta is not None and risolvi(ridotta):
                return True
        return False

    try:
        return risolvi(clausole), scelte
    except TempoScaduto:
        return None, None


# --------------------------------------------------------------------------
# 3. CDCL: ricerca + deduzione + regole imparate (solver Glucose)
# --------------------------------------------------------------------------

def cdcl(clausole):
    """Restituisce (esiste_soluzione, conflitti). None se supera il limite."""
    with Glucose4(bootstrap_with=clausole) as solver:
        solver.conf_budget(LIMITE_CONFLITTI_CDCL)
        esito = solver.solve_limited()
        if esito is None:
            return None, None
        # +1 per poter disegnare lo zero su una scala logaritmica
        return esito, solver.accum_stats()["conflicts"] + 1


# --------------------------------------------------------------------------
# 4. Conteggio: lo stesso problema dei cassetti, scritto con le somme
# --------------------------------------------------------------------------

def conteggio_cassetti(n):
    """n+1 piccioni in n cassetti per un solver che sa sommare.
    Stessi vincoli della funzione cassetti(), ma espressi come disuguaglianze:
    ogni piccione sta in almeno 1 cassetto, ogni cassetto ne ospita al massimo 1.
    Restituisce il numero di conflitti (+1, come per il CDCL)."""
    modello = cp_model.CpModel()
    x = [[modello.new_bool_var(f"p{p}c{c}") for c in range(n)]
         for p in range(n + 1)]
    for p in range(n + 1):
        modello.add(sum(x[p]) >= 1)
    for c in range(n):
        modello.add(sum(x[p][c] for p in range(n + 1)) <= 1)
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.max_time_in_seconds = 60
    stato = solver.solve(modello)
    if stato != cp_model.INFEASIBLE:
        return None
    return solver.num_conflicts + 1


def conteggio_parita(equazioni, variabili):
    """Le equazioni di parita' per il solver che sa sommare: "x+y+z e' pari"
    diventa x + y + z = 2k. Restituisce i conflitti (+1), None se non
    conclude entro il tempo limite."""
    modello = cp_model.CpModel()
    x = [None] + [modello.new_bool_var(f"x{i}")
                  for i in range(1, variabili + 1)]
    for j, (vs, resto) in enumerate(equazioni):
        k = modello.new_int_var(0, 1, f"k{j}")
        modello.add(sum(x[v] for v in vs) == 2 * k + resto)
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.max_time_in_seconds = LIMITE_SECONDI_CONTEGGIO
    stato = solver.solve(modello)
    if stato != cp_model.INFEASIBLE:
        return None
    return solver.num_conflicts + 1


# --------------------------------------------------------------------------
# 5. Algebra: eliminazione di Gauss sulle equazioni pari/dispari
# --------------------------------------------------------------------------

def gauss(equazioni):
    """Somma le equazioni tra loro (modulo 2) finche' trova una contraddizione
    "0 = 1" oppure le ha ridotte tutte. Restituisce
    (esiste_soluzione, numero di somme tra equazioni + 1)."""
    # Ogni equazione e' un intero: il bit i e' la variabile i, il bit 0 il resto.
    somme = 0
    ridotte = []  # (posizione della variabile guida, equazione)
    for variabili, resto in equazioni:
        riga = sum(1 << v for v in variabili) | resto
        for guida, altra in ridotte:
            if riga >> guida & 1:
                riga ^= altra
                somme += 1
        if riga == 1:
            return False, somme + 1
        if riga:
            ridotte.append((riga.bit_length() - 1, riga))
    return True, somme + 1


# --------------------------------------------------------------------------
# Esecuzione degli esperimenti
# --------------------------------------------------------------------------

righe = []  # (famiglia, parametro, variabili, metodo, passi)
CASSETTI = range(3, 12)


def registra(famiglia, parametro, variabili, metodo, passi):
    if passi is not None:
        righe.append((famiglia, parametro, variabili, metodo, passi))


def esperimento_casuale():
    print("\nA. 3-SAT casuale (mediana su 11 formule per ogni dimensione)")
    print(f"{'variabili':>10} {'forza bruta':>14} {'DPLL':>10} {'CDCL':>10}")
    for n in [10, 14, 18, 22, 30, 40, 50, 60, 80, 100, 150, 200, 250, 300]:
        formule = [sat_casuale(n)[1] for _ in range(11)]
        valori = {}
        if n <= 22:
            valori["Forza bruta"] = [forza_bruta(n, f) for f in formule]
        if n <= 100:
            esiti = [dpll(f)[1] for f in formule]
            if None not in esiti:
                valori["DPLL"] = [e + 1 for e in esiti]
        esiti = [cdcl(f)[1] for f in formule]
        if None not in esiti:
            valori["CDCL"] = esiti
        mediane = {m: statistics.median(v) for m, v in valori.items()}
        for metodo, passi in mediane.items():
            registra("casuale", n, n, metodo, passi)
        print(f"{n:>10} {mediane.get('Forza bruta', '-'):>14} "
              f"{mediane.get('DPLL', '-'):>10} {mediane.get('CDCL', '-'):>10}")


def esperimento_cassetti():
    print("\nB. Principio dei cassetti (nessuna soluzione esiste)")
    print(f"{'cassetti':>10} {'variabili':>10} {'forza bruta':>14} "
          f"{'DPLL':>10} {'CDCL':>10} {'conteggio':>10}")
    dpll_attivo = True
    for n in CASSETTI:
        variabili, formula = cassetti(n)
        # Senza soluzione la forza bruta deve provare tutto: esattamente 2^var.
        bruta = 2 ** variabili
        registra("cassetti", n, variabili, "Forza bruta", bruta)
        passi_dpll = None
        if dpll_attivo:
            passi_dpll = dpll(formula)[1]
            if passi_dpll is None:
                dpll_attivo = False
            else:
                passi_dpll += 1
                registra("cassetti", n, variabili, "DPLL", passi_dpll)
        passi_cdcl = cdcl(formula)[1]
        registra("cassetti", n, variabili, "CDCL", passi_cdcl)
        passi_conteggio = conteggio_cassetti(n)
        registra("cassetti", n, variabili, "Conteggio", passi_conteggio)
        print(f"{n:>10} {variabili:>10} {bruta:>14.2e} "
              f"{passi_dpll or 'troppo':>10} {passi_cdcl or 'troppo':>10} "
              f"{passi_conteggio or 'troppo':>10}")
        if passi_cdcl is None:
            break


def carica_csv(scarta):
    """Rilegge risultati_sat.csv, saltando le righe per cui scarta(r) e' vero."""
    with open("risultati_sat.csv", newline="", encoding="utf-8") as f:
        for r in list(csv.reader(f))[1:]:
            if not scarta(r):
                passi = float(r[4])
                righe.append((r[0], int(r[1]), int(r[2]), r[3],
                              int(passi) if passi.is_integer() else passi))


def solo_conteggio():
    """Riusa risultati_sat.csv e ricalcola soltanto il conteggio sui cassetti."""
    carica_csv(lambda r: r[0] == "cassetti" and r[3] == "Conteggio")
    print("\nB. Principio dei cassetti - metodo con conteggio")
    print(f"{'cassetti':>10} {'conteggio':>10}")
    for n in CASSETTI:
        passi = conteggio_cassetti(n)
        registra("cassetti", n, n * (n + 1), "Conteggio", passi)
        print(f"{n:>10} {passi or 'troppo':>10}")


def esperimento_regine():
    print("\nC. N regine (problema strutturato, la soluzione esiste)")
    print(f"{'N':>10} {'variabili':>10} {'forza bruta':>14} "
          f"{'DPLL':>10} {'CDCL':>10}")
    dpll_attivo = True
    for n in [4, 5, 6, 8, 10, 12, 16, 20, 24, 28, 32, 36, 40]:
        variabili, formula = regine(n)
        passi_bruta = None
        if variabili <= 25:
            passi_bruta = forza_bruta(variabili, formula)
            registra("regine", n, variabili, "Forza bruta", passi_bruta)
        passi_dpll = None
        if dpll_attivo:
            passi_dpll = dpll(formula)[1]
            if passi_dpll is None:
                dpll_attivo = False
            else:
                passi_dpll += 1
                registra("regine", n, variabili, "DPLL", passi_dpll)
        passi_cdcl = cdcl(formula)[1]
        registra("regine", n, variabili, "CDCL", passi_cdcl)
        print(f"{n:>10} {variabili:>10} {passi_bruta or '-':>14} "
              f"{passi_dpll or 'troppo':>10} {passi_cdcl or 'troppo':>10}")


def esperimento_parita():
    print("\nD. Formule di parita' (nessuna soluzione; mediana su 5 grafi)")
    print(f"{'nodi':>10} {'variabili':>10} {'forza bruta':>14} {'DPLL':>10} "
          f"{'CDCL':>10} {'conteggio':>10} {'Gauss':>10}")
    attivo = {"DPLL": True, "CDCL": True, "Conteggio": True}
    for n in [10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 150, 200]:
        formule = [parita(n) for _ in range(5)]
        variabili = formule[0][0]
        if n > 100:  # oltre questa dimensione si misura solo Gauss
            attivo = dict.fromkeys(attivo, False)
        metodi = {
            "DPLL": lambda f: (lambda p: None if p is None else p + 1)(
                dpll(f[2])[1]),
            "CDCL": lambda f: cdcl(f[2])[1],
            "Conteggio": lambda f: conteggio_parita(f[1], f[0]),
        }
        mediane = {"Forza bruta": 2 ** variabili}
        for metodo, esegui in metodi.items():
            if not attivo[metodo]:
                continue
            esiti = []
            for f in formule:
                esiti.append(esegui(f))
                if esiti[-1] is None:  # limite superato: metodo abbandonato
                    attivo[metodo] = False
                    break
            if attivo[metodo]:
                mediane[metodo] = statistics.median(esiti)
        mediane["Algebra (Gauss)"] = statistics.median(
            gauss(f[1])[1] for f in formule)
        for metodo, passi in mediane.items():
            registra("parita", n, variabili, metodo, passi)
        print(f"{n:>10} {variabili:>10} {mediane['Forza bruta']:>14.2e} "
              f"{mediane.get('DPLL', 'troppo'):>10} "
              f"{mediane.get('CDCL', 'troppo'):>10} "
              f"{mediane.get('Conteggio', 'troppo'):>10} "
              f"{mediane['Algebra (Gauss)']:>10}", flush=True)


def solo_parita():
    """Riusa risultati_sat.csv e ricalcola soltanto il pannello D."""
    carica_csv(lambda r: r[0] == "parita")
    esperimento_parita()


# --------------------------------------------------------------------------
# Grafici
# --------------------------------------------------------------------------

COLORI = {"Forza bruta": "#c0392b", "DPLL": "#e08a00", "CDCL": "#1f6fb2",
          "Conteggio": "#2e8b57", "Algebra (Gauss)": "#7d3c98"}
PANNELLI = [
    ("casuale", "A. 3-SAT casuale difficile", "numero di variabili"),
    ("cassetti", "B. Principio dei cassetti\n(nessuna soluzione)",
     "numero di cassetti"),
    ("regine", "C. N regine\n(problema strutturato)", "N (scacchiera N x N)"),
    ("parita", "D. Formule di parita'\n(nessuna soluzione)",
     "numero di nodi del grafo"),
]


def disegna():
    fig, assi = plt.subplots(2, 2, figsize=(14, 11))
    for asse, (famiglia, titolo, etichetta_x) in zip(assi.flat, PANNELLI):
        for metodo, colore in COLORI.items():
            punti = [(r[1], r[4]) for r in righe
                     if r[0] == famiglia and r[3] == metodo]
            if punti:
                x, y = zip(*punti)
                asse.plot(x, y, marker="o", color=colore, label=metodo,
                          linewidth=2)
        asse.set_yscale("log")
        asse.set_ylim(0.6, 1e12)
        asse.set_title(titolo, fontsize=12)
        asse.set_xlabel(etichetta_x)
        asse.grid(True, which="major", alpha=0.3)
        asse.legend()
    for asse in assi[:, 0]:
        asse.set_ylabel("passi necessari (scala logaritmica)")
    fig.suptitle(
        "Quanto aiuta la conoscenza nella ricerca?\n"
        "Su scala logaritmica una retta che sale = crescita esponenziale",
        fontsize=13)
    fig.tight_layout()
    fig.savefig("risultati_sat.png", dpi=130)


if __name__ == "__main__":
    inizio = time.time()
    if "--solo-conteggio" in sys.argv:
        solo_conteggio()
    elif "--solo-parita" in sys.argv:
        solo_parita()
    else:
        esperimento_casuale()
        esperimento_cassetti()
        esperimento_regine()
        esperimento_parita()
    with open("risultati_sat.csv", "w", newline="", encoding="utf-8") as f:
        scrittore = csv.writer(f)
        scrittore.writerow(["famiglia", "parametro", "variabili", "metodo",
                            "passi"])
        scrittore.writerows(righe)
    disegna()
    print(f"\nFatto in {time.time() - inizio:.0f} secondi. "
          "Creati risultati_sat.png e risultati_sat.csv")
