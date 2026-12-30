"""Pipeline per la struttura nascosta.

Come il layer di riduzione: ogni stadio porta il suo contributo.

  formula (struttura nascosta)
    -> TRASFORMAZIONI esplorative: polarita', eliminazione delle variabili di
       collegamento, sottoassunzione, riordini (Cuthill-McKee, spettrale, canonico)
    -> RILEVATORI di regolarita': invarianti modulo p, larghezza ad albero,
       simmetria (raffinamento dei colori), comprimibilita' (Kolmogorov in pratica), banda
    -> VALUTAZIONE: costo del miglior motore che la struttura trovata rende possibile,
       in "interruttori risparmiati" rispetto alla forza bruta
    -> ITERAZIONE: si tiene la trasformazione migliore e si riparte (al massimo 3 giri)

Banco: famiglie del catalogo OFFUSCATE apposta (rinomina e segni casuali; piu' catene di
Tseitin che spezzano ogni clausola) e, come CONTROLLO, formule casuali: li' la pipeline
non deve trovare niente. Ogni riga si salva appena fatta (pipeline_struttura.csv).
"""
import csv
import math
import os
import random
import sys
import zlib
from collections import defaultdict

import numpy as np

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
import catalogo  # noqa: E402
import invarianti  # noqa: E402
from rosso2 import catena_tseitin  # noqa: E402
from struttura import grafo_primale, treewidth_min_fill  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
FILE = "pipeline_struttura.csv"


# ---------------------------------------------------------------------------
# Offuscamenti
# ---------------------------------------------------------------------------

def offusca(v, c, tipo, seme):
    rng = random.Random(seme)
    if "tseitin" in tipo:
        v, c = catena_tseitin(v, c)
    if "rinomina" in tipo:
        perm = list(range(1, v + 1)); rng.shuffle(perm)
        segno = [rng.choice((-1, 1)) for _ in range(v)]
        c = [[segno[abs(l) - 1] * (1 if l > 0 else -1) * perm[abs(l) - 1] for l in cl] for cl in c]
        rng.shuffle(c)
    return v, [list(cl) for cl in c]


# ---------------------------------------------------------------------------
# Trasformazioni esplorative
# ---------------------------------------------------------------------------

def rinumera(c, ordine):
    """ordine: lista di variabili vecchie nell'ordine nuovo."""
    nuovo = {old: i + 1 for i, old in enumerate(ordine)}
    return len(ordine), [[(1 if l > 0 else -1) * nuovo[abs(l)] for l in cl] for cl in c]


def variabili_usate(c):
    return sorted({abs(l) for cl in c for l in cl})


def t_polarita(v, c):
    """Forma naturale dei segni: clausole lunghe positive, binarie negative."""
    voto = defaultdict(int)
    for cl in c:
        for l in cl:
            peso = 1 if len(cl) >= 3 else -1
            voto[abs(l)] += peso * (1 if l > 0 else -1)
    gira = {x for x, s in voto.items() if s < 0}
    return v, [[-l if abs(l) in gira else l for l in cl] for cl in c]


def t_collegamenti(v, c):
    """Elimina solo i veri COLLEGAMENTI: variabili che compaiono una volta positive e una
    volta negative (come quelle delle catene di Tseitin). Risolvendo su di loro si ricompone
    la clausola spezzata, senza toccare le variabili del problema."""
    return t_elimina(v, c, solo_collegamenti=True)


def t_elimina(v, c, limite_lunghezza=24, solo_collegamenti=False):
    """Eliminazione di variabili per risoluzione quando non fa crescere la formula."""
    c = [list(dict.fromkeys(cl)) for cl in c]
    cambiato = True
    while cambiato:
        cambiato = False
        occ = defaultdict(list)
        for i, cl in enumerate(c):
            for l in cl:
                occ[l].append(i)
        candidati = sorted(variabili_usate(c), key=lambda x: len(occ[x]) * len(occ[-x]))
        for x in candidati:
            P, N = occ[x], occ[-x]
            if solo_collegamenti and (len(P) != 1 or len(N) != 1):
                continue
            if not P or not N or len(P) * len(N) > len(P) + len(N) + 2:
                continue
            risolventi = []
            for i in P:
                for j in N:
                    r = sorted(set(l for l in c[i] if l != x) | set(l for l in c[j] if l != -x))
                    if any(-l in r for l in r):
                        continue
                    risolventi.append(r)
            if len(risolventi) > len(P) + len(N) or any(len(r) > limite_lunghezza for r in risolventi):
                continue
            togli = set(P) | set(N)
            c = [cl for i, cl in enumerate(c) if i not in togli] + risolventi
            cambiato = True
            break
    usate = variabili_usate(c)
    return rinumera(c, usate)


def t_sottoassunzione(v, c):
    insiemi = sorted({tuple(sorted(cl)) for cl in c}, key=len)
    tenute = []
    for s in insiemi:
        S = set(s)
        if not any(set(t) <= S for t in tenute if len(t) <= len(s)):
            tenute.append(s)
    return v, [list(t) for t in tenute]


def t_cuthill(v, c):
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import reverse_cuthill_mckee
    usate = variabili_usate(c)
    idx = {x: i for i, x in enumerate(usate)}
    r, k = [], []
    for cl in c:
        vs = [idx[abs(l)] for l in cl]
        for a in vs:
            for b in vs:
                r.append(a); k.append(b)
    G = csr_matrix((np.ones(len(r)), (r, k)), shape=(len(usate), len(usate)))
    perm = reverse_cuthill_mckee(G, symmetric_mode=True)
    return rinumera(c, [usate[i] for i in perm])


def t_spettrale(v, c):
    usate = variabili_usate(c)
    idx = {x: i for i, x in enumerate(usate)}
    A = np.zeros((len(usate), len(usate)))
    for cl in c:
        vs = [idx[abs(l)] for l in cl]
        for a in vs:
            for b in vs:
                if a != b:
                    A[a, b] += 1
    L = np.diag(A.sum(1)) - A
    w, V = np.linalg.eigh(L)
    fiedler = V[:, 1] if len(w) > 1 else V[:, 0]
    return rinumera(c, [usate[i] for i in np.argsort(fiedler)])


def colori_wl(c, giri=5):
    """Raffinamento dei colori (Weisfeiler-Leman) sul grafo clausole-letterali."""
    usate = variabili_usate(c)
    col = {x: 0 for x in usate}
    for _ in range(giri):
        firme = {}
        for x in usate:
            firme[x] = []
        for cl in c:
            fc = tuple(sorted((col[abs(l)], l > 0) for l in cl))
            for l in cl:
                firme[abs(l)].append((l > 0, fc))
        nuove = {x: (col[x], tuple(sorted(firme[x]))) for x in usate}
        mappa = {f: i for i, f in enumerate(sorted(set(nuove.values()), key=repr))}
        nuovo = {x: mappa[nuove[x]] for x in usate}
        if len(set(nuovo.values())) == len(set(col.values())):
            col = nuovo
            break
        col = nuovo
    return col


def t_canonico(v, c):
    col = colori_wl(c)
    usate = variabili_usate(c)
    return rinumera(c, sorted(usate, key=lambda x: (col[x], x)))


TRASFORMAZIONI = {"polarita'": t_polarita, "elimina collegamenti": t_collegamenti, "eliminazione generale": t_elimina, "sottoassunzione": t_sottoassunzione,
                  "ordine Cuthill-McKee": t_cuthill, "ordine spettrale": t_spettrale, "ordine canonico": t_canonico}


# ---------------------------------------------------------------------------
# Rilevatori e valutazione
# ---------------------------------------------------------------------------

def comprimibilita(v, c, seme=0):
    """Rapporto tra la formula compressa nell'ordine attuale e la stessa con nomi a caso
    (sotto 1: l'ordine rivela una regolarita')."""
    def byte(cc):
        return " ".join(" ".join(map(str, sorted(cl, key=abs))) + " 0" for cl in sorted(cc, key=lambda x: sorted(map(abs, x)))).encode()
    a = len(zlib.compress(byte(c), 9))
    usate = variabili_usate(c)
    rng = random.Random(seme); perm = usate[:]; rng.shuffle(perm)
    _, cr = rinumera(c, perm)
    return a / len(zlib.compress(byte(cr), 9))


def banda(c):
    b = 0
    for cl in c:
        vs = [abs(l) for l in cl]
        b = max(b, max(vs) - min(vs))
    return b / max(len(variabili_usate(c)), 1)


def rileva(v, c):
    n = len(variabili_usate(c))
    cert = invarianti.cerca(v, c)
    tw = treewidth_min_fill(grafo_primale(c)) if n <= 400 else n
    col = colori_wl(c)
    return dict(n=n, clausole=len(c), invariante=(f"modulo {cert['modulo']}" if cert else ""),
                eq_invariante=len(cert["equazioni"]) if cert else 0, larghezza=tw,
                classi_simmetria=len(set(col.values())), comprimibilita=round(comprimibilita(v, c), 3), banda=round(banda(c), 3))


def costo(r):
    """log2 del costo del miglior motore reso possibile dalla struttura trovata."""
    candidati = {"programmazione dinamica": r["larghezza"] + math.log2(max(r["clausole"] * r["n"], 2))}
    if r["invariante"]:
        candidati["invariante"] = math.log2(max(r["eq_invariante"] * r["n"], 2))
    motore = min(candidati, key=candidati.get)
    return candidati[motore], motore


def conflitti_cdcl(c):
    from pysat.solvers import Glucose4
    with Glucose4(bootstrap_with=c) as s:
        s.conf_budget(200_000)
        s.solve_limited()
        return s.accum_stats().get("conflicts", 0)


def pipeline(v, c, giri=3):
    r0 = rileva(v, c)
    migliore_costo, motore = costo(r0)
    percorso = []
    corrente = (v, c, r0)
    for _ in range(giri):
        candidati = []
        for nome, T in TRASFORMAZIONI.items():
            try:
                v2, c2 = T(corrente[0], corrente[1])
            except Exception:
                continue
            r2 = rileva(v2, c2)
            k2, m2 = costo(r2)
            candidati.append((k2, r2["comprimibilita"], nome, v2, c2, r2, m2))
        if not candidati:
            break
        k2, comp2, nome, v2, c2, r2, m2 = min(candidati, key=lambda x: (round(x[0], 3), x[1]))
        migliora = k2 < migliore_costo - 1e-9 or comp2 < corrente[2]["comprimibilita"] - 0.02
        if not migliora:
            break
        percorso.append(nome)
        migliore_costo, motore = min(migliore_costo, k2), (m2 if k2 < migliore_costo else motore)
        corrente = (v2, c2, r2)
    return r0, corrente[2], percorso, migliore_costo, motore


def mappa(c, ax, titolo):
    usate = variabili_usate(c)
    idx = {x: i for i, x in enumerate(usate)}
    M = np.zeros((len(c), len(usate)))
    righe = sorted(range(len(c)), key=lambda i: (np.mean([idx[abs(l)] for l in c[i]]), len(c[i])))
    for r, i in enumerate(righe):
        for l in c[i]:
            M[r, idx[abs(l)]] = 1 if l > 0 else -1
    ax.imshow(M, aspect="auto", cmap="bwr", vmin=-1, vmax=1, interpolation="nearest")
    ax.set_title(titolo, fontsize=9); ax.set_xticks([]); ax.set_yticks([])
    ax.set_xlabel("interruttori", fontsize=8); ax.set_ylabel("vincoli", fontsize=8)


def disegna_mappe():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fam = {n: f for n, _, f in catalogo.CATALOGO}
    casi = [("Parita' grafo grado 3", "parità su grafo"), ("Scacchiera mutilata 6", "scacchiera mutilata"),
            ("Casuale 3-SAT n=60 (UNSAT)", "3-SAT casuale (controllo)")]
    fig, assi = plt.subplots(len(casi), 3, figsize=(13, 3.6 * len(casi)))
    for r, (nome, etichetta) in enumerate(casi):
        v, c = fam[nome]()
        mappa(c, assi[r, 0], f"{etichetta}: originale")
        v2, c2 = offusca(v, c, "rinomina + segni", 5)
        mappa(c2, assi[r, 1], f"{etichetta}: nomi e segni rimescolati")
        v3, c3 = t_polarita(*t_cuthill(v2, c2))
        mappa(c3, assi[r, 2], f"{etichetta}: dopo riordino e polarità")
    fig.suptitle("La mappa vincoli × interruttori (rosso = interruttore acceso nel vincolo, blu = spento)")
    fig.tight_layout()
    fig.savefig("pipeline_mappe.png", dpi=100)


BANCO = ["Parita' grafo grado 3", "Urquhart griglia 4x4", "Conteggio modulo 3", "Scacchiera mutilata 6",
         "Cassetti densi 7", "Cassetti su grafo grado 3", "Sassolini piramide 5", "Ordinamento 7",
         "XOR + 3-SAT", "Casuale 3-SAT n=60 (UNSAT)", "Casuale 4-SAT 9.9"]
OFFUSCAMENTI = ["nessuno", "rinomina + segni", "rinomina + segni + tseitin"]


def main():
    righe = []
    if os.path.exists(FILE) and "--daccapo" not in sys.argv:
        with open(FILE, encoding="utf-8") as fh:
            righe = list(csv.DictReader(fh))
    fatte = {(r["famiglia"], r["offuscamento"]) for r in righe}
    fam = {n: f for n, _, f in catalogo.CATALOGO}
    print("famiglia                      offuscamento                 prima: invariante | larghezza | simmetria   ->  dopo           percorso                          risparmio pipeline | risolvente generico")
    for nome in BANCO:
        for k, off in enumerate(OFFUSCAMENTI):
            if (nome, off) in fatte:
                continue
            v, c = fam[nome]()
            n_orig = v
            v, c = offusca(v, c, off, seme=100 + k)
            base = n_orig + math.log2(len(c))
            r0, r1, percorso, kbest, motore = pipeline(v, c)
            cdcl = math.log2(conflitti_cdcl(c) * len(c) + 1)
            riga = dict(famiglia=nome, offuscamento=off,
                        prima_invariante=r0["invariante"], prima_larghezza=r0["larghezza"], prima_simmetria=r0["classi_simmetria"],
                        prima_comprimibilita=r0["comprimibilita"],
                        dopo_invariante=r1["invariante"], dopo_larghezza=r1["larghezza"], dopo_simmetria=r1["classi_simmetria"],
                        dopo_comprimibilita=r1["comprimibilita"], percorso=" -> ".join(percorso) or "(niente)", motore=motore,
                        risparmio_pipeline=round(base - kbest, 1), risparmio_cdcl=round(base - cdcl, 1), n=n_orig)
            righe.append(riga)
            with open(FILE + ".tmp", "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=list(riga.keys())); w.writeheader(); w.writerows(righe)
            os.replace(FILE + ".tmp", FILE)
            prima = f"{r0['invariante'] or '-':>9} | {r0['larghezza']:>3} | {r0['classi_simmetria']:>3}"
            dopo = f"{r1['invariante'] or '-':>9} | {r1['larghezza']:>3} | {r1['classi_simmetria']:>3}"
            print(f"{nome[:28]:<29} {off:<28} {prima}  ->  {dopo}   {riga['percorso'][:32]:<33} {riga['risparmio_pipeline']:>6} ({motore[:12]}) | {riga['risparmio_cdcl']:>6}", flush=True)
    disegna_mappe()
    print("\nscritti " + FILE + " e pipeline_mappe.png")


if __name__ == "__main__":
    main()
