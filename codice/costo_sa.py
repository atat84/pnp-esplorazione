"""A che n il limite non lineare (Sherali-Adams livello 1, mirato) ripaga il suo prezzo?

Per n crescenti, circuiti casuali densi con n^1,5 soglie (zona critica).
A profondita' fissa in proporzione (rho * n interruttori fissati) si prendono a caso
rami che superano i controlli singoli e si misura:
  - quota tagliata dal controllo mirato;
  - valore di un taglio: 2^(liberi) completamenti per i controlli attesi;
  - prezzo del controllo: 10 x elementi non nulli del sistema.
Guadagno per controllo = quota x valore - prezzo. Se il rapporto quota x valore / prezzo
supera 1, controllare a quella profondita' conviene.
"""
import csv
import math
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from cascata import controlli_medi, frequenza_scatto, istanza  # noqa: E402
from cascata_lp import sa1_mirato  # noqa: E402
from nonlineare import nodi_a_caso  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")


def main():
    righe = []
    print("Controllo mirato (3 interruttori) a profondita' fissa: quota tagliata e rapporto valore/prezzo")
    print("    n  soglie  pesi   rho   quota tagliata   valore di un taglio   prezzo   rapporto (log2)", flush=True)
    for n in (14, 16, 18, 20, 22, 24):
        m = int(n ** 1.5)
        for peso in (1, 1000):
            istanze = []
            for _ in range(3):                       # tre istanze per punto: i dati di una sola ballano troppo
                W, t = istanza(n, m, n, peso, critica=True)
                istanze.append((W, t, frequenza_scatto(n, W, t)))
            for rho in (0.3, 0.4, 0.5):
                d = int(round(rho * n))
                tagliati, prezzi, vive_l, qs = 0, [], [], []
                for W, t, q in istanze:
                    nodi, _ = nodi_a_caso(n, W, t, d, 30)
                    for A, b in nodi:
                        if A.shape[0] < 2:
                            continue
                        ok, nnz = sa1_mirato(A, b, 3)
                        tagliati += (not ok)
                        prezzi.append(10.0 * nnz)
                        vive_l.append(A.shape[0]); qs.append(q)
                if not prezzi:
                    continue
                quota = tagliati / len(prezzi)
                vive = int(np.mean(vive_l)); q = float(np.mean(qs))
                valore = (1 << (n - d)) * float(controlli_medi(vive, q))
                prezzo = float(np.mean(prezzi))
                rapp = math.log2(max(quota * valore, 1e-9) / prezzo)
                righe.append(dict(n=n, m=m, pesi=peso, rho=rho, profondita=d, quota=round(quota, 3),
                                  valore=round(valore), prezzo=round(prezzo), rapporto_log2=round(rapp, 2)))
                print(f"   {n:>2}  {m:>5}  {peso:>5}  {rho:>4}       {100 * quota:>5.0f}%         {valore:>14,.0f}   {prezzo:>9,.0f}      {rapp:>6.1f}".replace(",", "."), flush=True)
    with open("costo_sa.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(righe[0].keys())); w.writeheader(); w.writerows(righe)
    # stima del pareggio: per ogni (pesi, rho) retta del rapporto contro n
    print("\nStima di dove il rapporto supera 0 (cioe' il taglio ripaga il prezzo):", flush=True)
    for peso in (1, 1000):
        for rho in (0.3, 0.4, 0.5):
            rr = [r for r in righe if r["pesi"] == peso and r["rho"] == rho and r["quota"] > 0]   # solo punti in cui qualcosa si taglia
            if len(rr) < 3:
                continue
            x = np.array([r["n"] for r in rr], float); y = np.array([r["rapporto_log2"] for r in rr], float)
            a, b = np.polyfit(x, y, 1)
            pareggio = -b / a if a > 0 else float("inf")
            gia = [r["n"] for r in rr if r["rapporto_log2"] > 0]
            testo = f"gia' sopra da n = {min(gia)}" if gia else (f"circa n = {pareggio:.0f}" if a > 0 else "mai: il rapporto non cresce")
            print(f"   pesi {peso:>4}, rho {rho}: pendenza {a:+.2f} per interruttore -> {testo}", flush=True)
    print("\nscritto costo_sa.csv")


if __name__ == "__main__":
    main()
