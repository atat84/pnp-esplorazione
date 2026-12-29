"""Laboratorio: struttura contro casualita'.

Idea (dicotomia): un circuito o ha STRUTTURA (le soglie si toccano poco e in
modo ordinato) e allora si decompone, oppure e' DISORDINATO e allora si usano
limiti che guardano tutte le soglie insieme. Il caso di mezzo e' il banco di prova.

Problema: n interruttori, m soglie, tutte devono scattare; si contano le soluzioni.

Circuiti (la struttura e' NASCOSTA: i nomi degli interruttori sono rimescolati):
  - banda: la soglia i legge gli interruttori i, i+1, ..., i+w-1 (una catena);
  - banda + poche dense: la catena piu' 2 soglie che leggono tutti gli interruttori;
  - banda + tante dense: la catena piu' n/4 soglie dense;
  - casuale denso: n^1,5 soglie che leggono tutto.

Motori:
  - STRUTTURA: si ritrova un ordine degli interruttori (Cuthill-McKee sul grafo
    "stessa soglia") e si va interruttore per interruttore ricordando solo le somme
    delle soglie ancora APERTE (lette in parte); una soglia finita si controlla e si
    dimentica. Rami che non possono piu' far scattare una soglia aperta si buttano.
  - CASUALITA': la cascata con limiti combinati (laboratorio H2).
  - ARBITRO: prova il motore della struttura con un budget piccolo di stati; se
    esplode ripiega sulla casualita'. Il lavoro sprecato nel tentativo si conta.
Lavoro contato in operazioni; riferimento: forza bruta che si ferma alla prima
soglia che non scatta.
"""
import csv
import math
import sys

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import reverse_cuthill_mckee

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from cascata import RNG, forza_bruta_conta, forza_bruta_equa, frequenza_scatto  # noqa: E402
from cascata_lp import cascata_combinata  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
TETTO_STATI = 300_000          # oltre, il motore della struttura si dichiara esploso
BUDGET_ARBITRO = 20_000        # stati concessi al tentativo dell'arbitro prima di ripiegare


def costruisci(n, supporti, peso):
    m = len(supporti)
    W = np.zeros((m, n), dtype=np.int64)
    for g, S in enumerate(supporti):
        W[g, S] = RNG.integers(1, peso + 1, size=len(S)) * RNG.choice((-1, 1), size=len(S))
    q = 2.0 ** (-n / m)                        # zona critica: circa una soluzione attesa
    prova = RNG.integers(0, 2, size=(20000, n))
    t = np.quantile(prova @ W.T, 1 - q, axis=0, method="higher").astype(np.int64)
    t = np.minimum(t, np.clip(W, 0, None).sum(axis=1))
    perm = RNG.permutation(n)                  # struttura nascosta
    return W[:, perm], t


def circuito(tipo, n, peso, w=4):
    banda = [list(range(i, min(i + w, n))) for i in range(n - w + 1)]
    densa = lambda: list(range(n))
    if tipo == "banda":
        sup = banda
    elif tipo == "banda + 2 dense":
        sup = banda + [densa() for _ in range(2)]
    elif tipo == "banda + n/4 dense":
        sup = banda + [densa() for _ in range(n // 4)]
    else:
        sup = [densa() for _ in range(int(n ** 1.5))]
    return costruisci(n, sup, peso)


def ordine_strutturale(W):
    A = (W != 0).astype(np.int64)
    G = csr_matrix((A.T @ A) > 0)
    return reverse_cuthill_mckee(G, symmetric_mode=True)


def stima_stati(W, ordine):
    """log2 del numero massimo di vettori di somme delle soglie aperte, stimato dall'alto."""
    pos = np.empty(len(ordine), dtype=int); pos[ordine] = np.arange(len(ordine))
    peggio = 0.0
    nz = [np.nonzero(W[g])[0] for g in range(W.shape[0])]
    inizio = [pos[s].min() for s in nz]
    fine = [pos[s].max() for s in nz]
    for i in range(len(ordine)):
        tot = 0.0
        for g, s in enumerate(nz):
            if inizio[g] <= i < fine[g]:
                letti = s[pos[s] <= i]
                tot += math.log2(np.abs(W[g, letti]).sum() + 1)
        peggio = max(peggio, tot)
    return peggio


def motore_struttura(n, W, t, ordine, tetto=None):
    tetto = TETTO_STATI if tetto is None else tetto
    """Programmazione dinamica sulle somme delle soglie aperte. Restituisce (lavoro, soluzioni) o (None, None)."""
    m = W.shape[0]
    Wo = W[:, ordine]
    attive = Wo != 0
    fine = np.array([np.nonzero(attive[g])[0].max() if attive[g].any() else -1 for g in range(m)])
    pos = np.clip(Wo, 0, None); neg = np.clip(Wo, None, 0)
    resto_max = np.concatenate([np.cumsum(pos[:, ::-1], axis=1)[:, ::-1], np.zeros((m, 1), np.int64)], axis=1)
    # soglie vuote: controllo immediato
    if np.any((fine < 0) & (t > 0)):
        return 1.0, 0
    stati = {tuple(np.zeros(m, dtype=np.int64)): 1}
    lavoro = 0.0
    chiuse = np.zeros(m, dtype=bool)
    for i in range(n):
        col = Wo[:, i]
        nuove = {}
        aperte = ~chiuse
        for s, c in stati.items():
            s = np.array(s)
            for v in (0, 1):
                s2 = s + v * col
                lavoro += float(aperte.sum())
                # rami morti: una soglia aperta non puo' piu' arrivare
                if np.any(aperte & (s2 + resto_max[:, i + 1] < t)):
                    continue
                k = tuple(s2)
                nuove[k] = nuove.get(k, 0) + c
        # soglie che finiscono qui: gia' controllate (resto_max = 0), si dimenticano
        finite = (fine == i)
        chiuse |= finite
        compatte = {}
        for k, c in nuove.items():
            a = np.array(k); a[chiuse] = 0
            kk = tuple(a)
            compatte[kk] = compatte.get(kk, 0) + c
        stati = compatte
        if len(stati) > tetto:
            return None, lavoro
    return lavoro + len(stati), int(sum(stati.values()))


def main():
    print("Controllo: il motore della struttura conta le stesse soluzioni della forza bruta (n=16)", flush=True)
    for tipo in ("banda", "banda + 2 dense", "banda + n/4 dense"):
        W, t = circuito(tipo, 16, 3)
        lav, sol = motore_struttura(16, W, t, ordine_strutturale(W))
        fb = forza_bruta_conta(16, W, t)
        assert sol == fb, (tipo, sol, fb)
        print(f"  {tipo:<20} {sol} soluzioni, uguali alla forza bruta", flush=True)

    righe = []
    print("\nInterruttori risparmiati (log2 forza bruta equa / lavoro); '-' = il motore esplode", flush=True)
    print("  tipo                pesi    n   stati stimati   struttura   casualita'   arbitro sceglie   arbitro", flush=True)
    for tipo in ("banda", "banda + 2 dense", "banda + n/4 dense", "casuale denso"):
        for peso in (1, 1000):
            for n in (16, 20, 24, 28):
                if tipo == "casuale denso" and n > 20:
                    continue
                W, t = circuito(tipo, n, peso)
                q = frequenza_scatto(n, W, t)
                base = forza_bruta_equa(n, W, t)
                ordine = ordine_strutturale(W)
                stima = stima_stati(W, ordine)
                lav_s, _ = motore_struttura(n, W, t, ordine)
                r_c, _, _ = cascata_combinata(n, W, t, q, True)
                lav_c = min(r_c.values())
                prova_s, spreco = motore_struttura(n, W, t, ordine, tetto=BUDGET_ARBITRO)
                if prova_s is not None:
                    scelta, lav_a = "struttura", prova_s
                else:
                    scelta, lav_a = "casualita'", spreco + lav_c
                rs = math.log2(base / lav_s) if lav_s else None
                rc = math.log2(base / max(lav_c, 1))
                ra = math.log2(base / max(lav_a, 1))
                righe.append(dict(tipo=tipo, pesi=peso, n=n, stati_stimati=round(stima, 1),
                                  struttura=None if rs is None else round(rs, 2), casualita=round(rc, 2),
                                  scelta=scelta, arbitro=round(ra, 2)))
                cs = f"{rs:6.1f} ({100 * rs / n:>3.0f}%)" if rs is not None else "      -     "
                print(f"  {tipo:<18} {peso:>5}  {n:>3}   2^{stima:>5.1f}    {cs}  {rc:6.1f} ({100 * rc / n:>3.0f}%)   {scelta:<12}  {ra:6.1f} ({100 * ra / n:>3.0f}%)", flush=True)

    with open("struttura.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(righe[0].keys())); w.writeheader(); w.writerows(righe)
    disegna(righe)
    print("\nscritti struttura.csv e struttura.png")


def disegna(righe):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    tipi = list(dict.fromkeys(r["tipo"] for r in righe))
    fig, assi = plt.subplots(1, 2, figsize=(14, 5.2), sharey=True)
    colori = dict(zip(tipi, ("tab:green", "tab:blue", "tab:orange", "tab:red")))
    for ax, peso in zip(assi, (1, 1000)):
        for tp in tipi:
            rr = [r for r in righe if r["tipo"] == tp and r["pesi"] == peso]
            ax.plot([r["n"] for r in rr], [100 * r["arbitro"] / r["n"] for r in rr], "o-", color=colori[tp], label=f"{tp}: arbitro")
            ax.plot([r["n"] for r in rr], [100 * r["casualita"] / r["n"] for r in rr], "x:", color=colori[tp], alpha=0.7, label=f"{tp}: solo casualità")
        ax.axhline(0, color="black", lw=0.6)
        ax.set_xlabel("interruttori (n)"); ax.set_title(f"pesi fino a {peso}")
        ax.legend(fontsize=7)
    assi[0].set_ylabel("interruttori risparmiati (% di n)")
    fig.suptitle("Struttura contro casualità: l'arbitro sceglie il motore")
    fig.tight_layout()
    fig.savefig("struttura.png", dpi=110)


if __name__ == "__main__":
    main()
