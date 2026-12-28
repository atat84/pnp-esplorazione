"""
L'instradatore su formule che non abbiamo costruito noi (libreria SATLIB).

Confronta, formula per formula, il solver CDCL da solo con l'instradatore.
Si contano i vicoli ciechi; il riconoscimento e' riportato a parte.

Uso (dalla cartella del tema):  ..\\.venv\\Scripts\\python ..\\codice\\istanze_reali.py CARTELLA [quante per famiglia]
      CARTELLA contiene una sottocartella per famiglia, con file .cnf dentro.
Produce: istanze_reali.csv e istanze_reali.png
"""

import csv
import os
import random
import statistics
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from instradatore import cdcl, instrada

random.seed(2026)


def leggi_cnf(percorso):
    """Legge un file DIMACS. Restituisce (variabili, clausole)."""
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


def esegui(cartella, quante):
    righe = []
    for famiglia in sorted(os.listdir(cartella)):
        percorso = os.path.join(cartella, famiglia)
        if not os.path.isdir(percorso):
            continue
        file = sorted(f for f in os.listdir(percorso) if f.endswith(".cnf"))
        if len(file) > quante:
            file = random.sample(file, quante)
        for nome in sorted(file):
            variabili, clausole = leggi_cnf(os.path.join(percorso, nome))
            esiste_cdcl, _, passi_cdcl = cdcl(clausole)
            r = instrada(variabili, clausole)
            if None not in (esiste_cdcl, r["esiste"]):
                assert r["esiste"] == esiste_cdcl, f"risposte diverse su {nome}"
            righe.append((famiglia, nome, variabili, len(clausole),
                          esiste_cdcl, passi_cdcl, r["metodo"], r["passi"],
                          r["riconoscimento"], r["fusioni"]))
            print(f"{famiglia:<12} {nome:<22} var {variabili:>5} cl {len(clausole):>6} "
                  f"{'SAT' if esiste_cdcl else 'UNSAT':<5} cdcl {passi_cdcl:>8} "
                  f"instr {r['passi']:>8} {r['metodo']:<19} ricon {r['riconoscimento']:>8}",
                  flush=True)
    return righe


def riassunto(righe):
    print("\nMediane per famiglia")
    print(f"{'famiglia':<12} {'n':>4} {'cdcl':>9} {'instrad.':>9} {'ricon.':>9}  metodi scelti")
    for famiglia in sorted({r[0] for r in righe}):
        gruppo = [r for r in righe if r[0] == famiglia]
        metodi = {}
        for r in gruppo:
            metodi[r[6]] = metodi.get(r[6], 0) + 1
        print(f"{famiglia:<12} {len(gruppo):>4} "
              f"{statistics.median(r[5] for r in gruppo):>9.0f} "
              f"{statistics.median(r[7] for r in gruppo):>9.0f} "
              f"{statistics.median(r[8] for r in gruppo):>9.0f}  "
              + ", ".join(f"{m} x{n}" for m, n in sorted(metodi.items())))


def disegna(righe):
    fig, asse = plt.subplots(figsize=(8, 8))
    famiglie = sorted({r[0] for r in righe})
    colori = plt.cm.tab10(range(len(famiglie)))
    for famiglia, colore in zip(famiglie, colori):
        gruppo = [r for r in righe if r[0] == famiglia]
        asse.scatter([r[5] for r in gruppo], [r[7] for r in gruppo],
                     s=28, color=colore, label=famiglia, alpha=0.8)
    massimo = max(max(r[5], r[7]) for r in righe) * 2
    asse.plot([1, massimo], [1, massimo], "--", color="#888", linewidth=1,
              label="stesso costo")
    asse.set_xscale("log")
    asse.set_yscale("log")
    asse.set_xlabel("solo CDCL: vicoli ciechi")
    asse.set_ylabel("instradatore: vicoli ciechi o somme")
    asse.set_title("Istanze reali (SATLIB): sotto la diagonale l'instradatore vince")
    asse.grid(True, alpha=0.3)
    asse.legend(fontsize=9)
    fig.tight_layout()
    fig.savefig("istanze_reali.png", dpi=130)


if __name__ == "__main__":
    cartella = sys.argv[1]
    quante = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    risultati = esegui(cartella, quante)
    with open("istanze_reali.csv", "w", newline="", encoding="utf-8") as f:
        scrittore = csv.writer(f)
        scrittore.writerow(["famiglia", "file", "variabili", "clausole", "sat",
                            "passi_solo_cdcl", "metodo_scelto",
                            "passi_instradatore", "passi_riconoscimento",
                            "variabili_fuse"])
        scrittore.writerows(risultati)
    riassunto(risultati)
    disegna(risultati)
    print("\nCreati istanze_reali.csv e istanze_reali.png")
