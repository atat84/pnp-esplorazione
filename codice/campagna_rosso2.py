"""
Secondo rosso: sei travestimenti inventati da un modello diverso (rosso2.py),
misurati contro l'instradatore con e senza il pre-processamento standard.

Uso (dalla cartella del tema):  ..\\.venv\\Scripts\\python ..\\codice\\campagna_rosso2.py
Produce: campagna_rosso2.csv
"""

import csv
import random

import instradatore as I
import rosso2 as R

random.seed(3)
vp, _, cp = I.parita(30)
BASI = [("Cassetti (5)", *I.cassetti(5)), ("Parita' (30)", vp, cp),
        ("Regine (8)", *I.regine(8))]

if __name__ == "__main__":
    righe = []
    print(f"{'formula':<14} {'mossa':<30} {'var':>5} {'CDCL':>8} {'instr':>8} "
          f"{'metodo':<19} {'elim':>5} {'fuse':>5} {'ricon':>9}")
    for nome, v, c in BASI:
        for mossa, f in [("nessuna", lambda v, c: (v, c))] + R.MOSSE:
            mv, mc = f(v, c)
            esiste, _, k = I.cdcl(mc)
            r = I.instrada(mv, mc)
            assert esiste is None or r["esiste"] == esiste, (nome, mossa)
            righe.append((nome, mossa, mv, k, r["passi"], r["metodo"],
                          r["eliminate"], r["fusioni"], r["riconoscimento"]))
            print(f"{nome:<14} {mossa:<30} {mv:>5} {k:>8} {r['passi']:>8} "
                  f"{r['metodo']:<19} {r['eliminate']:>5} {r['fusioni']:>5} "
                  f"{r['riconoscimento']:>9}", flush=True)
    with open("campagna_rosso2.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["formula", "mossa", "variabili", "passi_solo_cdcl",
                    "passi_instradatore", "metodo", "variabili_eliminate",
                    "variabili_fuse", "passi_riconoscimento"])
        w.writerows(righe)
    print("\nCreato campagna_rosso2.csv")
