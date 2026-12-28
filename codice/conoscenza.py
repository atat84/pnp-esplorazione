"""
Seguito di conoscenza.md: la comprimibilita' dell'istanza come misura di
"quanta conoscenza contiene".

La complessita' di Kolmogorov di una stringa e' la lunghezza del programma
piu' corto che la produce: misura quanta informazione c'e' davvero dentro.
Non si puo' calcolare, ma un compressore (qui LZMA) ne da' un limite
superiore. Domanda: le istanze piu' comprimibili, cioe' piu' "regolari",
sono piu' facili o piu' difficili per il solver?

Per non misurare solo i nomi delle variabili, la formula viene prima messa
in forma canonica debole: variabili rinumerate in ordine di prima
apparizione, letterali ordinati dentro ogni clausola, clausole ordinate.
Si usano le stesse 94 istanze di predittore.py, nello stesso ordine, e il
bersaglio (log2 dei conflitti) gia' calcolato in predittore.csv.

Uso (dalla cartella del tema):  ..\\.venv\\Scripts\\python ..\\codice\\conoscenza.py [cartella SATLIB]
Produce: conoscenza.csv e conoscenza.png
"""

import csv
import lzma
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from predittore import campione, parziale, spearman


def canonica(clausole):
    nomi = {}
    for c in clausole:
        for l in c:
            if abs(l) not in nomi:
                nomi[abs(l)] = len(nomi) + 1
    nuove = sorted(tuple(sorted((nomi[abs(l)] if l > 0 else -nomi[abs(l)]) for l in c))
                   for c in clausole)
    return nuove


def testo(clausole):
    return "\n".join(" ".join(map(str, c)) + " 0" for c in clausole).encode()


def rapporto(clausole):
    t = testo(canonica(clausole))
    return len(lzma.compress(t, preset=9)) / max(1, len(t))


def main():
    cartella = sys.argv[1] if len(sys.argv) > 1 else None
    # predittore.csv sta nella cartella del layer di riduzione; si cerca anche qui
    percorso = "predittore.csv"
    if not os.path.exists(percorso):
        percorso = os.path.join("..", "03_layer_di_riduzione", "predittore.csv")
    with open(percorso, encoding="utf-8") as f:
        riferimento = list(csv.DictReader(f))
    righe = []
    for (famiglia, n, v, c), r in zip(campione(cartella), riferimento):
        assert r["famiglia"] == famiglia and int(r["clausole"]) == len(c), (famiglia, r["famiglia"])
        righe.append(dict(famiglia=famiglia, n=n, variabili=v, clausole=len(c),
                          bersaglio=float(r["bersaglio"]),
                          comprimibilita=round(rapporto(c), 4),
                          disomogeneita=float(r["disomogeneita' del grado"])))
    assert len(righe) == len(riferimento)
    with open("conoscenza.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(righe[0].keys()))
        w.writeheader()
        w.writerows(righe)
    xs = [r["comprimibilita"] for r in righe]
    ys = [r["bersaglio"] for r in righe]
    ns = [float(r["variabili"]) for r in righe]
    ds = [r["disomogeneita"] for r in righe]
    print(f"istanze: {len(righe)}")
    print(f"comprimibilita' (rapporto compresso/originale) contro log2 conflitti:")
    print(f"  spearman {spearman(xs, ys):+.3f}   a parita' di n {parziale(xs, ys, ns):+.3f}")
    print(f"  a parita' di disomogeneita' del grado {parziale(xs, ys, ds):+.3f}")
    print(f"  correlazione con la disomogeneita' del grado {spearman(xs, ds):+.3f}")

    fig, ax = plt.subplots(figsize=(9, 6))
    famiglie = list(dict.fromkeys(r["famiglia"].split(":")[0] for r in righe))
    colori = dict(zip(famiglie, plt.cm.tab20.colors))
    for f in famiglie:
        rs = [r for r in righe if r["famiglia"].split(":")[0] == f]
        ax.plot([r["comprimibilita"] for r in rs], [r["bersaglio"] for r in rs], "o",
                ms=5, color=colori[f], label=f)
    ax.set_xlabel("rapporto di compressione LZMA della forma canonica (piu' basso = piu' regolare)")
    ax.set_ylabel("log2(conflitti del CDCL)")
    ax.set_title(f"Comprimibilita' contro difficolta': a parita' di n {parziale(xs, ys, ns):+.2f}")
    ax.legend(fontsize=6, ncol=2)
    fig.tight_layout()
    fig.savefig("conoscenza.png", dpi=130)
    print("scritti conoscenza.csv e conoscenza.png")


if __name__ == "__main__":
    main()
