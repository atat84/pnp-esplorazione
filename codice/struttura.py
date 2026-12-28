"""
Due misure sulla STRUTTURA delle formule, per chiudere il capitolo del
"layer di riduzione".

1. COMPRESSIONE. Quanto si restringe una formula con il pre-processamento
   standard (propagazione delle unita' + eliminazione per risoluzione delle
   variabili di passaggio)? Se un "layer" che riscrive le istanze in forma
   semplice esistesse, dovrebbe far calare il rapporto letterali_dopo /
   letterali_prima verso zero al crescere di n sulle famiglie dure. Si
   misura anche se la compressione cambia la difficolta' (conflitti CDCL
   prima e dopo).

2. TREEWIDTH. L'idea "spezzare la formula in pezzi piccoli tenuti insieme
   dai vincoli, risolverli in parallelo e ricomporre" ha un nome:
   decomposizione ad albero. Il costo di quel metodo e' 2^(larghezza) volte
   un polinomio, dove la larghezza (treewidth) e' la taglia del pezzo piu'
   grande che resta legato al resto. Si misura sul grafo delle variabili
   (due variabili sono vicine se stanno nella stessa clausola):
     - un limite superiore con l'euristica min-fill (una decomposizione
       vera, quindi un costo che si potrebbe davvero pagare);
     - un limite inferiore con la degenerazione del grafo (nessuna
       decomposizione, per quanto astuta, scende sotto);
     - il numero di pezzi gia' indipendenti dopo il pre-processamento.
   Se la larghezza cresce come una frazione fissa di n, il metodo costa
   2^(c*n) su quella famiglia, cioe' e' esponenziale come la forza bruta.

Uso (dalla cartella del tema):  ..\\.venv\\Scripts\\python ..\\codice\\struttura.py [cartella SATLIB]
Produce: struttura.csv e struttura.png
"""

import csv
import os
import random
import statistics
import sys
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from backdoor import leggi_cnf
from esperimento_sat import cassetti, parita, regine, sat_casuale
from instradatore import cdcl, pre_elabora

LIMITE_CDCL = 2_000_000


# --------------------------------------------------------------------------
# Grafo delle variabili
# --------------------------------------------------------------------------

def grafo_primale(clausole):
    vicini = {}
    for c in clausole:
        vs = {abs(l) for l in c}
        for v in vs:
            vicini.setdefault(v, set()).update(vs - {v})
    return vicini


def componenti(vicini):
    visti, quante = set(), 0
    for radice in vicini:
        if radice in visti:
            continue
        quante += 1
        pila = [radice]
        visti.add(radice)
        while pila:
            v = pila.pop()
            for u in vicini[v]:
                if u not in visti:
                    visti.add(u)
                    pila.append(u)
    return quante


def treewidth_min_fill(vicini):
    """Limite superiore: elimina a ogni passo il nodo che aggiunge meno
    archi tra i suoi vicini; la larghezza e' il massimo grado al momento
    dell'eliminazione."""
    g = {v: set(n) for v, n in vicini.items()}
    larghezza = 0
    while g:
        migliore, costo_migliore = None, None
        for v, n in g.items():
            lista = list(n)
            costo = sum(1 for i in range(len(lista)) for j in range(i + 1, len(lista))
                        if lista[j] not in g[lista[i]])
            if costo_migliore is None or costo < costo_migliore:
                migliore, costo_migliore = v, costo
                if costo == 0:
                    break
        n = g.pop(migliore)
        larghezza = max(larghezza, len(n))
        for u in n:
            g[u].discard(migliore)
            g[u].update(n - {u})
    return larghezza


def degenerazione(vicini):
    """Limite inferiore: il massimo, su tutti i sottografi, del grado minimo.
    Si ottiene togliendo sempre il nodo di grado minimo."""
    g = {v: set(n) for v, n in vicini.items()}
    minimo_massimo = 0
    while g:
        v = min(g, key=lambda x: len(g[x]))
        minimo_massimo = max(minimo_massimo, len(g[v]))
        for u in g.pop(v):
            g[u].discard(v)
    return minimo_massimo


# --------------------------------------------------------------------------
# Misura di una formula
# --------------------------------------------------------------------------

def misura(famiglia, parametro, variabili, clausole):
    lett_prima = sum(len(c) for c in clausole)
    var_prima = len({abs(l) for c in clausole for l in c})
    ridotta, _, _ = pre_elabora(clausole)
    lett_dopo = sum(len(c) for c in ridotta)
    var_dopo = len({abs(l) for c in ridotta for l in c})
    g = grafo_primale(ridotta)
    pezzi = componenti(g) if g else 0
    t0 = time.perf_counter()
    tw_sup = treewidth_min_fill(g) if g else 0
    tw_inf = degenerazione(g) if g else 0
    tempo_tw = time.perf_counter() - t0
    _, _, conflitti_prima = cdcl(clausole)
    _, _, conflitti_dopo = cdcl(ridotta) if ridotta else (True, {}, 1)
    riga = dict(famiglia=famiglia, parametro=parametro,
                variabili=var_prima, clausole=len(clausole), letterali=lett_prima,
                variabili_dopo=var_dopo, clausole_dopo=len(ridotta), letterali_dopo=lett_dopo,
                compressione=lett_dopo / lett_prima if lett_prima else 0,
                pezzi=pezzi, tw_sup=tw_sup, tw_inf=tw_inf,
                tw_sup_su_n=tw_sup / var_prima if var_prima else 0,
                tw_inf_su_n=tw_inf / var_prima if var_prima else 0,
                conflitti_prima=conflitti_prima, conflitti_dopo=conflitti_dopo,
                tempo_tw=round(tempo_tw, 2))
    print(f"{famiglia:<18} {str(parametro):<18} n={var_prima:>4} "
          f"compr={riga['compressione']:.2f} pezzi={pezzi:>2} "
          f"tw=[{tw_inf},{tw_sup}] tw/n={riga['tw_sup_su_n']:.2f} "
          f"confl {conflitti_prima}->{conflitti_dopo}", flush=True)
    return riga


def mediana(righe):
    out = dict(righe[0])
    for k, v in righe[0].items():
        if isinstance(v, (int, float)) and k != "parametro":
            out[k] = statistics.median(r[k] for r in righe)
    return out


def famiglie_nostre():
    random.seed(2026)
    for n in range(3, 11):
        yield misura("Cassetti", n, *cassetti(n))
    for n in (10, 20, 30, 40, 60, 80, 100):
        v, _, c = parita(n)
        yield misura("Parita'", n, v, c)
    for n in (4, 6, 8, 10, 12, 14):
        yield misura("Regine", n, *regine(n))
    for n in (20, 40, 60, 80, 100, 150, 200):
        yield mediana([misura("Casuale 4.26", n, *sat_casuale(n)) for _ in range(3)])


def famiglie_reali(cartella, quante=3):
    random.seed(7)
    for famiglia in sorted(os.listdir(cartella)):
        percorso = os.path.join(cartella, famiglia)
        if not os.path.isdir(percorso):
            continue
        file = sorted(f for f in os.listdir(percorso) if f.endswith(".cnf"))
        for nome in sorted(random.sample(file, min(quante, len(file)))):
            v, c = leggi_cnf(os.path.join(percorso, nome))
            if v > 1500:
                continue
            yield misura("SATLIB " + famiglia, nome, v, c)


# --------------------------------------------------------------------------
# Grafico
# --------------------------------------------------------------------------

def disegna(righe):
    import math
    fig, assi = plt.subplots(2, 2, figsize=(13, 10))
    nostre = [r for r in righe if not r["famiglia"].startswith("SATLIB")]
    reali = [r for r in righe if r["famiglia"].startswith("SATLIB")]
    famiglie = sorted({r["famiglia"] for r in nostre})
    colori = dict(zip(famiglie, plt.cm.tab10.colors))

    ax = assi[0][0]
    for f in famiglie:
        rs = [r for r in nostre if r["famiglia"] == f]
        ax.plot([r["variabili"] for r in rs], [r["compressione"] for r in rs],
                "o-", label=f, color=colori[f])
    for r in reali:
        ax.plot(r["variabili"], r["compressione"], "x", color="gray")
    ax.plot([], [], "x", color="gray", label="SATLIB")
    ax.axhline(1, color="black", lw=0.6, alpha=0.5)
    ax.set_xscale("log"); ax.set_ylim(0, 1.6)
    ax.set_xlabel("variabili"); ax.set_ylabel("letterali dopo / prima (sopra 1: la formula cresce)")
    ax.set_title("A. Compressione del pre-processamento")
    ax.legend(fontsize=8)

    ax = assi[0][1]
    for f in famiglie:
        rs = [r for r in nostre if r["famiglia"] == f]
        ax.plot([r["variabili"] for r in rs], [r["tw_sup_su_n"] for r in rs],
                "o-", label=f + " (sup)", color=colori[f])
        ax.plot([r["variabili"] for r in rs], [r["tw_inf_su_n"] for r in rs],
                "o--", color=colori[f], alpha=0.5)
    for r in reali:
        ax.plot(r["variabili"], r["tw_sup_su_n"], "x", color="gray")
    ax.plot([], [], "--", color="black", alpha=0.5, label="tratteggio: limite inferiore")
    ax.set_xscale("log"); ax.set_ylim(0, 1.05)
    ax.set_xlabel("variabili"); ax.set_ylabel("treewidth / variabili")
    ax.set_title("B. Larghezza d'albero in rapporto a n")
    ax.legend(fontsize=7)

    ax = assi[1][0]
    for f in famiglie:
        rs = [r for r in nostre if r["famiglia"] == f]
        ax.plot([r["tw_sup"] for r in rs],
                [math.log2(max(1, r["conflitti_dopo"])) for r in rs],
                "o", label=f, color=colori[f])
    for r in reali:
        ax.plot(r["tw_sup"], math.log2(max(1, r["conflitti_dopo"])), "x", color="gray")
    ax.set_xscale("log")
    ax.set_xlabel("treewidth (limite superiore)"); ax.set_ylabel("log2 conflitti CDCL")
    ax.set_title("C. Larghezza contro fatica del solver")
    ax.legend(fontsize=8)

    ax = assi[1][1]
    for f in famiglie:
        rs = [r for r in nostre if r["famiglia"] == f]
        ax.plot([r["variabili"] for r in rs], [r["pezzi"] for r in rs],
                "o-", label=f, color=colori[f])
    for r in reali:
        ax.plot(r["variabili"], r["pezzi"], "x", color="gray")
    ax.set_xscale("log")
    ax.set_xlabel("variabili"); ax.set_ylabel("pezzi indipendenti dopo il pre-processamento")
    ax.set_title("D. Quanti pezzi separati ci sono davvero")
    ax.legend(fontsize=8)

    fig.suptitle("Struttura delle formule: compressione e decomposizione", fontsize=14)
    fig.tight_layout()
    fig.savefig("struttura.png", dpi=130)


def rileggi():
    with open("struttura.csv", encoding="utf-8") as f:
        righe = []
        for r in csv.DictReader(f):
            for k, v in r.items():
                if k not in ("famiglia", "parametro"):
                    r[k] = float(v)
            righe.append(r)
    return righe


def main():
    if "--solo-grafico" in sys.argv:
        disegna(rileggi())
        return
    righe = list(famiglie_nostre())
    if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]):
        righe += list(famiglie_reali(sys.argv[1]))
    with open("struttura.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(righe[0].keys()))
        w.writeheader()
        w.writerows(righe)
    disegna(righe)
    print("scritti struttura.csv e struttura.png")


if __name__ == "__main__":
    main()
