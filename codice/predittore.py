"""
L'unico punto aperto di esclusioni.md: esiste una MISURA calcolabile in fretta
che prevede la fatica del solver meglio di backdoor, treewidth e taglia della
prova?

Perche' conta. Le sette porte escludono i metodi per RISOLVERE SAT. Nessuna
esclude una misura che DESCRIVA quanto un'istanza e' dura. Una misura del
genere non dimostra niente su P vs NP, ma e' un risultato pubblicabile per se'
(scelta del solver, scelta della codifica, stima del tempo) e, se fosse molto
buona, direbbe qualcosa su dove vive la difficolta'.

Protocollo onesto, deciso prima di guardare i risultati:
  - si misurano 14 candidati, tutti calcolabili in tempo al piu' quasi-lineare
    o con un budget fisso, su ogni istanza;
  - il bersaglio e' log2(conflitti del CDCL + 1) con un limite di conflitti;
  - si riporta la correlazione di Spearman (rango) di ogni candidato con il
    bersaglio, e, cosa che conta di piu', la correlazione PARZIALE a parita' di
    numero di variabili: una misura che prevede solo perche' cresce con n non
    serve a niente, lo sapevamo gia';
  - si confrontano i candidati con le tre misure gia' note (treewidth con
    min-fill, backdoor minimo con un budget, e il numero di variabili).
Le istanze vengono da tutte le famiglie del progetto piu' quelle della strada
5 e le SATLIB, in modo che nessuna famiglia domini il campione.

Uso (dalla cartella del tema):  ..\\.venv\\Scripts\\python ..\\codice\\predittore.py [cartella SATLIB]
Produce: predittore.csv, predittore_correlazioni.csv e predittore.png
"""

import csv
import math
import os
import random
import statistics
import sys
import time
from collections import Counter

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ortools.sat.python import cp_model
from pysat.solvers import Glucose4

import proposte5
from backdoor import leggi_cnf
from esperimento_sat import cassetti, parita, regine, sat_casuale
from instradatore import inverti, maschera_xor, mescola, pre_elabora
from struttura import componenti, degenerazione, grafo_primale, treewidth_min_fill

LIMITE_CONFLITTI = 2_000_000
BUDGET_BACKDOOR = 5.0


# --------------------------------------------------------------------------
# I candidati: ognuno prende (variabili, clausole) e restituisce un numero
# --------------------------------------------------------------------------

def _occorrenze(clausole):
    c = Counter()
    for cl in clausole:
        for l in cl:
            c[l] += 1
    return c


def densita(v, clausole):
    return len(clausole) / max(1, v)


def lunghezza_media(v, clausole):
    return statistics.mean(len(c) for c in clausole)


def squilibrio_segni(v, clausole):
    """Media di |positivi - negativi| / (positivi + negativi) per variabile.
    Vicino a 0: ogni variabile e' usata in modo simmetrico (tipico delle
    istanze dure); vicino a 1: la formula ha una direzione preferita."""
    occ = _occorrenze(clausole)
    valori = []
    for x in {abs(l) for l in occ}:
        p, n = occ.get(x, 0), occ.get(-x, 0)
        if p + n:
            valori.append(abs(p - n) / (p + n))
    return statistics.mean(valori) if valori else 0.0


def frazione_horn(v, clausole):
    return sum(1 for c in clausole if sum(1 for l in c if l > 0) <= 1) / max(1, len(clausole))


def frazione_binarie(v, clausole):
    return sum(1 for c in clausole if len(c) <= 2) / max(1, len(clausole))


def grado_medio(v, clausole):
    g = grafo_primale(clausole)
    return statistics.mean(len(n) for n in g.values()) if g else 0.0


def disomogeneita_grado(v, clausole):
    """Deviazione standard del grado diviso la media: 0 = grafo regolare.
    Le famiglie dure costruite (cassetti, parita') sono regolari."""
    g = grafo_primale(clausole)
    if not g:
        return 0.0
    gradi = [len(n) for n in g.values()]
    m = statistics.mean(gradi)
    return statistics.pstdev(gradi) / m if m else 0.0


def resistenza_pre_elaborazione(v, clausole):
    """Quanto SOPRAVVIVE al pre-processamento: letterali dopo / prima.
    Piu' e' alta, meno la formula si lascia semplificare."""
    ridotta, _, _ = pre_elabora(clausole)
    prima = sum(len(c) for c in clausole)
    return sum(len(c) for c in ridotta) / max(1, prima)


def degenerazione_su_n(v, clausole):
    g = grafo_primale(clausole)
    return degenerazione(g) / max(1, v) if g else 0.0


def componenti_su_n(v, clausole):
    g = grafo_primale(clausole)
    return componenti(g) / max(1, v) if g else 0.0


def _unita_implicate(v, clausole, budget=400):
    """Quante variabili sono forzate da una sola decisione (sondaggio).
    Misura quanto la formula 'propaga': le istanze dure propagano poco."""
    s = Glucose4(bootstrap_with=clausole)
    variabili = sorted({abs(l) for c in clausole for l in c})
    rng = random.Random(1)
    campione = variabili if len(variabili) <= budget else rng.sample(variabili, budget)
    totale = 0
    for x in campione:
        for segno in (x, -x):
            ok, implicate = s.propagate(assumptions=[segno])
            totale += len(implicate) if ok else len(variabili)
    s.delete()
    return totale / (2 * len(campione) * max(1, len(variabili)))


def propagazione(v, clausole):
    return _unita_implicate(v, clausole)


def sondaggio_cdcl(v, clausole, limite=2000):
    """Conflitti in un budget fisso: quanto il solver fatica nei primi passi.
    E' la misura 'barare un po'': usa il solver, ma per un tempo costante."""
    s = Glucose4(bootstrap_with=clausole)
    s.conf_budget(limite)
    esito = s.solve_limited()
    k = s.accum_stats()["conflicts"]
    s.delete()
    return math.log2(1 + k) + (0 if esito is None else -10)


def larghezza_clausole_imparate(v, clausole, limite=2000):
    """Lunghezza media delle clausole che il solver impara in un budget fisso.
    La teoria (Ben-Sasson e Wigderson) lega la LARGHEZZA alla lunghezza della
    refutazione: e' il candidato con una ragione teorica dietro."""
    s = Glucose4(bootstrap_with=clausole, with_proof=True)
    s.conf_budget(limite)
    s.solve_limited()
    prova = [r for r in s.get_proof() if not r.startswith("d")]
    s.delete()
    if not prova:
        return 0.0
    return statistics.mean(len(r.split()) - 1 for r in prova)


def salto_di_larghezza(v, clausole, limite=2000):
    """Larghezza media delle clausole imparate diviso lunghezza media delle
    clausole originali: quanto il solver e' costretto ad allargare."""
    media = lunghezza_media(v, clausole)
    return larghezza_clausole_imparate(v, clausole, limite) / max(1e-9, media)


CANDIDATI = [
    ("densita'", densita),
    ("lunghezza media", lunghezza_media),
    ("squilibrio dei segni", squilibrio_segni),
    ("frazione Horn", frazione_horn),
    ("frazione binarie", frazione_binarie),
    ("grado medio", grado_medio),
    ("disomogeneita' del grado", disomogeneita_grado),
    ("resistenza al pre-processamento", resistenza_pre_elaborazione),
    ("degenerazione / n", degenerazione_su_n),
    ("componenti / n", componenti_su_n),
    ("propagazione", propagazione),
    ("sondaggio CDCL 2000", sondaggio_cdcl),
    ("larghezza imparata", larghezza_clausole_imparate),
    ("salto di larghezza", salto_di_larghezza),
]


# --------------------------------------------------------------------------
# Le tre misure note, per il confronto
# --------------------------------------------------------------------------

def treewidth_su_n(v, clausole):
    g = grafo_primale(clausole)
    if not g or len(g) > 400:
        return None
    return treewidth_min_fill(g) / max(1, v)


def backdoor_su_n(v, clausole, budget=BUDGET_BACKDOOR):
    classi = {"Horn": (lambda l: l > 0, 1), "duale-Horn": (lambda l: l < 0, 1),
              "2-SAT": (lambda l: True, 2)}
    migliore = None
    for conta, limite in classi.values():
        m = cp_model.CpModel()
        b = {}
        for x in {abs(l) for c in clausole for l in c}:
            b[x] = m.new_bool_var(f"b{x}")
        for c in clausole:
            rilevanti = [abs(l) for l in c if conta(l)]
            if len(rilevanti) > limite:
                m.add(sum(1 - b[x] for x in rilevanti) <= limite)
        m.minimize(sum(b.values()))
        s = cp_model.CpSolver()
        s.parameters.num_workers = 4
        s.parameters.max_time_in_seconds = budget
        st = s.solve(m)
        if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            val = int(round(s.objective_value))
            migliore = val if migliore is None else min(migliore, val)
    return migliore / max(1, v) if migliore is not None else None


# --------------------------------------------------------------------------
# Campione di istanze
# --------------------------------------------------------------------------

def campione(cartella=None):
    random.seed(2026)
    for n in range(5, 11):
        yield "Cassetti", n, *cassetti(n)
    for n in (6, 8, 10, 12, 14):
        yield "Regine", n, *regine(n)
    for n in (20, 40, 60, 80, 100):
        v, _, c = parita(n)
        yield "Parita'", n, v, c
    for n in (50, 100, 150, 200):
        for k in range(2):
            yield "Casuale 4.26", n, *sat_casuale(n)
    for n in (6, 7, 8):
        v, c = cassetti(n)
        yield "Cassetti mascherati", n, *mescola(*maschera_xor(v, c))
    for n in (7, 8, 9):
        v, c = cassetti(n)
        yield "Cassetti rinominati", n, *mescola(*inverti(v, c))
    for nome, f, ns in proposte5.FAMIGLIE:
        for n in ns:
            v, c = f(n)
            if v <= 600:
                yield "Strada 5: " + nome, n, v, c
    if cartella and os.path.isdir(cartella):
        for famiglia in sorted(os.listdir(cartella)):
            p = os.path.join(cartella, famiglia)
            if not os.path.isdir(p):
                continue
            file = sorted(x for x in os.listdir(p) if x.endswith(".cnf"))
            for nome in sorted(random.sample(file, min(4, len(file)))):
                v, c = leggi_cnf(os.path.join(p, nome))
                if v <= 700:
                    yield "SATLIB " + famiglia, v, v, c


def bersaglio(clausole):
    s = Glucose4(bootstrap_with=clausole)
    s.conf_budget(LIMITE_CONFLITTI)
    t0 = time.perf_counter()
    esito = s.solve_limited()
    tempo = time.perf_counter() - t0
    k = s.accum_stats()["conflicts"]
    s.delete()
    return math.log2(1 + k), k, {True: "SAT", False: "UNSAT", None: "limite"}[esito], tempo


# --------------------------------------------------------------------------
# Correlazioni
# --------------------------------------------------------------------------

def ranghi(xs):
    ordinati = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(ordinati):
        j = i
        while j + 1 < len(ordinati) and xs[ordinati[j + 1]] == xs[ordinati[i]]:
            j += 1
        media = (i + j) / 2 + 1
        for k in range(i, j + 1):
            r[ordinati[k]] = media
        i = j + 1
    return r


def pearson(a, b):
    ma, mb = statistics.mean(a), statistics.mean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return num / den if den else 0.0


def spearman(a, b):
    return pearson(ranghi(a), ranghi(b))


def parziale(a, b, c):
    """Correlazione di rango tra a e b tenendo fisso c."""
    ra, rb, rc = ranghi(a), ranghi(b), ranghi(c)
    rab, rac, rbc = pearson(ra, rb), pearson(ra, rc), pearson(rb, rc)
    den = math.sqrt(max(1e-12, (1 - rac ** 2) * (1 - rbc ** 2)))
    return (rab - rac * rbc) / den


def main():
    cartella = sys.argv[1] if len(sys.argv) > 1 else None
    righe = []
    for famiglia, n, v, c in campione(cartella):
        r = dict(famiglia=famiglia, n=n, variabili=v, clausole=len(c))
        y, conflitti, esito, tempo = bersaglio(c)
        r.update(bersaglio=round(y, 3), conflitti=conflitti, esito=esito, secondi=round(tempo, 2))
        for nome, f in CANDIDATI:
            t0 = time.perf_counter()
            try:
                r[nome] = round(float(f(v, c)), 5)
            except Exception as e:
                r[nome] = None
            r["t_" + nome] = round(time.perf_counter() - t0, 3)
        r["treewidth / n"] = treewidth_su_n(v, c)
        r["backdoor / n"] = backdoor_su_n(v, c)
        righe.append(r)
        print(f"{famiglia:<28} n={n:<5} var={v:<5} {esito:<6} conflitti={conflitti:<9} "
              f"tw={r['treewidth / n']} bd={r['backdoor / n']}", flush=True)

    with open("predittore.csv", "w", newline="", encoding="utf-8") as f:
        chiavi = list(righe[0].keys())
        w = csv.DictWriter(f, fieldnames=chiavi)
        w.writeheader()
        w.writerows(righe)

    # correlazioni, solo sulle istanze con valore definito
    nomi = [n for n, _ in CANDIDATI] + ["treewidth / n", "backdoor / n", "variabili"]
    corr = []
    for nome in nomi:
        valide = [r for r in righe if r.get(nome) is not None]
        if len(valide) < 10:
            continue
        xs = [float(r[nome]) for r in valide]
        ys = [float(r["bersaglio"]) for r in valide]
        ns = [float(r["variabili"]) for r in valide]
        tempo = statistics.median(r.get("t_" + nome, 0) or 0 for r in valide)
        corr.append(dict(misura=nome, istanze=len(valide),
                         spearman=round(spearman(xs, ys), 3),
                         a_parita_di_n=round(parziale(xs, ys, ns), 3),
                         secondi_mediani=round(tempo, 3)))
    corr.sort(key=lambda d: -abs(d["a_parita_di_n"]))
    with open("predittore_correlazioni.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(corr[0].keys()))
        w.writeheader()
        w.writerows(corr)
    print("\nCorrelazione con log2(conflitti), ordinata per forza a parita' di variabili:")
    for d in corr:
        print(f"  {d['misura']:<34} spearman={d['spearman']:+.3f}  "
              f"a parita' di n={d['a_parita_di_n']:+.3f}  ({d['istanze']} istanze, "
              f"{d['secondi_mediani']} s)")
    disegna(righe, corr)
    print("scritti predittore.csv, predittore_correlazioni.csv e predittore.png")


def disegna(righe, corr):
    fig = plt.figure(figsize=(15, 9))
    ax = fig.add_subplot(2, 2, 1)
    nomi = [d["misura"] for d in corr][::-1]
    valori = [d["a_parita_di_n"] for d in corr][::-1]
    pieni = [d["spearman"] for d in corr][::-1]
    y = range(len(nomi))
    ax.barh([i + 0.2 for i in y], pieni, height=0.4, label="correlazione grezza")
    ax.barh([i - 0.2 for i in y], valori, height=0.4, label="a parità di variabili")
    ax.set_yticks(list(y))
    ax.set_yticklabels(nomi, fontsize=7)
    ax.axvline(0, color="black", lw=0.6)
    ax.set_xlabel("correlazione di rango con log2(conflitti)")
    ax.set_title("A. Quanto ogni misura prevede la fatica del solver")
    ax.legend(fontsize=7)

    migliori = [d["misura"] for d in corr[:3]]
    for k, nome in enumerate(migliori):
        ax = fig.add_subplot(2, 2, k + 2)
        famiglie = list(dict.fromkeys(r["famiglia"].split(":")[0] for r in righe))
        colori = dict(zip(famiglie, plt.cm.tab20.colors))
        for r in righe:
            if r.get(nome) is None:
                continue
            ax.plot(float(r[nome]), r["bersaglio"], "o", ms=4,
                    color=colori[r["famiglia"].split(":")[0]])
        ax.set_xlabel(nome)
        ax.set_ylabel("log2(conflitti)")
        d = next(x for x in corr if x["misura"] == nome)
        ax.set_title(f"{'BCD'[k]}. {nome}: a parità di n {d['a_parita_di_n']:+.2f}")
    fig.suptitle("Cercare una misura veloce che preveda la difficoltà", fontsize=14)
    fig.tight_layout()
    fig.savefig("predittore.png", dpi=130)


if __name__ == "__main__":
    main()
