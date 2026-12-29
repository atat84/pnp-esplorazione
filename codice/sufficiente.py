"""Statistica sufficiente minima (bisimulazione) contro le somme parziali.

Si fissano gli interruttori uno alla volta. Dopo l interruttori, ogni ramo parziale ha
un "futuro": l'insieme dei completamenti che accendono la lampadina (la funzione
residua sugli n - l interruttori rimasti). Due rami con lo stesso futuro sono
BISIMILI: un motore che va interruttore per interruttore puo' fonderli.
  - statistica sufficiente minima al livello l = numero di futuri diversi
    (larghezza del diagramma di decisione binario ridotto, OBDD);
  - il nostro motore "stati" ricorda invece il vettore delle somme parziali di tutte le
    soglie (piu' i rami morti fusi in uno): e' sufficiente, ma forse non minimo.
Il massimo sui livelli dice quanta memoria serve davvero a un motore di questo tipo.
"""
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from cascata import istanza  # noqa: E402
from dicotomia import circuito  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")


def larghezze(n, W, t, ordine):
    Wo = W[:, ordine]
    X = ((np.arange(1 << n)[:, None] >> np.arange(n)) & 1).astype(np.int64)   # bit i = interruttore i dell'ordine
    f = np.all(X @ Wo.T >= t[None, :], axis=1)
    somme_max, minima_max = 0, 0
    for l in range(1, n):
        # ingresso = prefisso (primi l interruttori) + resto; indice = prefisso + resto * 2^l
        tabella = f.reshape(1 << (n - l), 1 << l).T                     # riga = prefisso, colonne = futuro
        futuri = len(np.unique(np.packbits(tabella, axis=1), axis=0))
        P = X[: 1 << l, :l] @ Wo[:, :l].T                              # somme parziali dei prefissi
        # il motore vero non sa quali rami hanno un futuro: tiene quelli che superano i
        # controlli che puo' fare davvero (anche col meglio rimasto, ogni soglia ce la fa)
        meglio = np.clip(Wo[:, l:], 0, None).sum(axis=1)
        vivi = np.all(P + meglio[None, :] >= t[None, :], axis=1)
        somme = len(np.unique(P[vivi], axis=0)) + (1 if (~vivi).any() else 0)
        somme_max, minima_max = max(somme_max, somme), max(minima_max, futuri)
    return somme_max, minima_max


def main():
    print("Memoria massima di un motore che fissa gli interruttori uno alla volta")
    print("(somme parziali = il nostro motore 'stati', sui rami che superano i controlli veri;")
    print(" minima = rami con futuro diverso, cioe' bisimulazione: per calcolarla bisogna conoscere il futuro)\n")
    print("   circuito                   n   soglie   somme parziali   statistica minima   rapporto   2^(n/2)", flush=True)
    for n in (14, 16, 18, 20):
        prove = [("critico denso, pesi 1", lambda: istanza(n, int(n ** 1.5), n, 1, critica=True)),
                 ("critico denso, pesi 1000", lambda: istanza(n, int(n ** 1.5), n, 1000, critica=True)),
                 ("molte soluzioni, pesi 1", lambda: istanza(n, n // 4, n, 1)),
                 ("molte soluzioni, pesi 1000", lambda: istanza(n, n // 4, n, 1000)),
                 ("banda", lambda: circuito("banda", n, 3))]
        for nome, crea in prove:
            W, t = crea()
            ordine = np.argsort(-np.abs(W).sum(axis=0)) if "banda" not in nome else __import__("dicotomia").ordine_strutturale(W)
            s, mn = larghezze(n, W, t, ordine)
            print(f"   {nome:<27} {n:>2}   {W.shape[0]:>5}   {s:>14,}   {mn:>17,}   {s / max(mn, 1):>8.1f}   {2 ** (n // 2):>7,}".replace(",", "."), flush=True)


if __name__ == "__main__":
    main()
