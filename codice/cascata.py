"""Laboratorio H: la cascata di metodi.

Problema di prova (come nel laboratorio dei motori): n interruttori, m soglie,
la lampadina si accende se TUTTE le soglie scattano. Si contano tutte le
soluzioni (nessuno stop alla prima), cosi' il lavoro e' confrontabile.

Cascata:
  1. si fissano gli interruttori uno alla volta, in un ordine scelto con una
     regola (prima quelli che pesano di piu');
  2. a ogni passo, per ogni soglia ancora viva:
       - se anche accendendo il meglio rimasto non ce la fa: ramo buttato;
       - se anche col peggio rimasto ce la fa gia': soglia spenta (sicura);
  3. dopo f interruttori fissati, cio' che resta (pochi interruttori, poche
     soglie vive) si passa al motore di forza bruta.
Lavoro contato: controlli sulle soglie vive a ogni nodo, piu' 2^(n-f) per
soglia viva in ogni ramo rimasto. Si sceglie il miglior f.

Domanda: il guadagno sulla forza bruta e' un fattore costante, o cresce con n
(cioe' risparmia una frazione degli interruttori, come serve al metodo)?
Dipende dai fili (soglie con pochi ingressi o con tutti) e dal numero di soglie?
"""
import csv
import math
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
RNG = np.random.default_rng(11)
TETTO_NODI = 2_000_000


def istanza(n, m, fan, peso, critica=False):
    W = np.zeros((m, n), dtype=np.int64)
    for g in range(m):
        idx = RNG.choice(n, size=min(fan, n), replace=False)
        w = RNG.integers(1, peso + 1, size=len(idx)) * RNG.choice((-1, 1), size=len(idx))
        W[g, idx] = w
    # ogni soglia scatta su circa meta' degli ingressi (soglia alla mediana, mai irraggiungibile);
    # con m = n soglie le soluzioni attese sono circa una: la zona critica, la piu' difficile
    # con critica=True ogni soglia scatta con probabilita' p = 2^(-n/m): soluzioni attese circa una
    # anche quando le soglie sono molte piu' degli interruttori
    q = 2.0 ** (-n / m) if critica else 0.5
    prova = RNG.integers(0, 2, size=(20000, n))
    t = np.quantile(prova @ W.T, 1 - q, axis=0, method="higher").astype(np.int64)
    t = np.minimum(t, np.clip(W, 0, None).sum(axis=1))
    return W, t


def controlli_medi(v, q):
    """Controlli attesi per ingresso con v soglie, fermandosi alla prima che non
    scatta, se ognuna scatta con probabilita' q."""
    v = np.asarray(v, dtype=float)
    return np.where(v > 0, (1 - q ** v) / (1 - q) if q < 1 else v, 0.0)


def frequenza_scatto(n, W, t):
    prova = RNG.integers(0, 2, size=(20000, n))
    return float(np.mean(prova @ W.T >= t[None, :]))


def forza_bruta_equa(n, W, t):
    """Lavoro della forza bruta che si ferma alla prima soglia che non scatta
    (media misurata su ingressi a caso, ordine delle soglie fisso)."""
    prova = RNG.integers(0, 2, size=(20000, n))
    F = prova @ W.T >= t[None, :]
    m = W.shape[0]
    prima = np.where(F.all(axis=1), m, np.argmin(F, axis=1) + 1)
    return (1 << n) * float(prima.mean())


def cascata(n, W, t, conta_soluzioni=False, q=None):
    """Restituisce {f: lavoro} per ogni profondita' f raggiunta, e (se richiesto)
    il numero di soluzioni con la profondita' migliore."""
    m = W.shape[0]
    ordine = np.argsort(-np.abs(W).sum(axis=0))            # regola: prima chi pesa di piu'
    Wo = W[:, ordine]
    pos = np.clip(Wo, 0, None)
    neg = np.clip(Wo, None, 0)
    # resto_max[l] = somma dei pesi positivi degli interruttori l..n-1 (non ancora fissati)
    resto_max = np.concatenate([np.cumsum(pos[:, ::-1], axis=1)[:, ::-1], np.zeros((m, 1), np.int64)], axis=1)
    resto_min = np.concatenate([np.cumsum(neg[:, ::-1], axis=1)[:, ::-1], np.zeros((m, 1), np.int64)], axis=1)

    S = np.zeros((1, m), dtype=np.int64)
    vive = np.ones((1, m), dtype=bool)
    lavoro_albero = 0
    risultati = {}
    stati = {}

    def chiudi(l, S, vive):
        # ramo: 2^(n-l) completamenti, forza bruta sulle sole soglie vive
        # rami senza soglie vive: le soluzioni si contano in un colpo (1 operazione);
        # rami con soglie vive: forza bruta sui 2^(n-l) completamenti, per ogni soglia viva
        nvive = vive.sum(axis=1)
        resto = (1 << (n - l))
        if q is None:
            controlli = float(np.sum(nvive))
        else:
            controlli = float(np.sum(controlli_medi(nvive, q)))   # anche qui ci si ferma alla prima che non scatta
        return lavoro_albero + controlli * resto + int(np.sum(nvive == 0))

    risultati[0] = chiudi(0, S, vive)
    stati[0] = (S.copy(), vive.copy())
    tetto = min(TETTO_NODI, 40_000_000 // max(m, 1))
    for l in range(n):
        if len(S) * 2 > tetto:
            break
        col = Wo[:, l]
        S = np.concatenate([S, S + col[None, :]])
        vive = np.concatenate([vive, vive])
        lavoro_albero += int(vive.sum())
        rmax, rmin = resto_max[:, l + 1], resto_min[:, l + 1]
        impossibile = vive & (S + rmax[None, :] < t[None, :])
        sicura = vive & (S + rmin[None, :] >= t[None, :])
        tenere = ~impossibile.any(axis=1)
        S, vive = S[tenere], (vive & ~sicura)[tenere]
        risultati[l + 1] = chiudi(l + 1, S, vive)
        stati[l + 1] = (S.copy(), vive.copy())
        if len(S) == 0:
            break
    soluzioni = None
    if conta_soluzioni:
        f = min(risultati, key=risultati.get)
        Sf, vf = stati[f]
        resto = n - f
        X = ((np.arange(1 << resto)[:, None] >> np.arange(resto)) & 1).astype(np.int64)
        contrib = X @ Wo[:, f:].T                                  # 2^resto x m
        soluzioni = 0
        for s, v in zip(Sf, vf):
            if not v.any():
                soluzioni += 1 << resto
            else:
                soluzioni += int(np.all(s[v][None, :] + contrib[:, v] >= t[v][None, :], axis=1).sum())
    return risultati, soluzioni


def forza_bruta_conta(n, W, t):
    X = ((np.arange(1 << n)[:, None] >> np.arange(n)) & 1).astype(np.int64)
    return int(np.all(X @ W.T >= t[None, :], axis=1).sum())


def main():
    print("Controllo: la cascata conta le stesse soluzioni della forza bruta (n=16)", flush=True)
    for fan, m, peso in ((3, 8, 1), (3, 16, 1), (6, 16, 1000), (16, 4, 1), (16, 12, 1000), (8, 16, 1)):
        W, t = istanza(16, m, fan, peso)
        _, sol = cascata(16, W, t, conta_soluzioni=True)
        fb = forza_bruta_conta(16, W, t)
        assert sol == fb, (sol, fb)
        print(f"  fili {fan:>2}, soglie {m:>2}, pesi {peso:>4}: {sol} soluzioni, uguali alla forza bruta", flush=True)

    righe = []
    print("\nPARTE 1. Soglie in numero proporzionale agli interruttori", flush=True)
    print("Guadagno della cascata: quanti interruttori 'risparmia' (log2 di forza bruta / cascata)", flush=True)
    print("  forza bruta equa: si ferma alla prima soglia che non scatta; la cascata anche", flush=True)
    print("  se il risparmio cresce con n, la cascata toglie una frazione di interruttori: e' cio' che serve", flush=True)
    for fan_nome, fan_di in (("3 fili per soglia", lambda n: 3), ("6 fili per soglia", lambda n: 6),
                             ("meta' degli interruttori", lambda n: n // 2), ("tutti gli interruttori", lambda n: n)):
        for peso in (1, 1000):
            print(f"\n  {fan_nome}, pesi fino a {peso}", flush=True)
            print("   soglie     n=16          n=20          n=24          n=28      (interruttori risparmiati)", flush=True)
            for rapporto in (0.5, 1, 2):
                celle = []
                for n in (16, 20, 24, 28):
                    m = max(1, int(rapporto * n))
                    risparmi = []
                    for _ in range(3):
                        W, t = istanza(n, m, fan_di(n), peso)
                        q = frequenza_scatto(n, W, t)
                        ris, _ = cascata(n, W, t, q=q)
                        migliore = min(ris.values())
                        risparmi.append(math.log2(forza_bruta_equa(n, W, t) / max(migliore, 1)))
                    r = float(np.mean(risparmi))
                    celle.append(r)
                    righe.append(dict(fili=fan_nome, pesi=peso, soglie_per_interruttore=rapporto, m=m, n=n, risparmio=round(r, 2), frazione=round(r / n, 3)))
                print(f"   {rapporto:>3} n  " + "   ".join(f"{c:>6.1f} ({100 * c / nn:>3.0f}%)" for c, nn in zip(celle, (16, 20, 24, 28))), flush=True)

    print("\nPARTE 2. Oltre il lineare: soglie che leggono tutti gli interruttori, molte piu' degli interruttori", flush=True)
    print("  ogni istanza tarata in zona critica (soluzioni attese circa una)", flush=True)
    print("   soglie        n=16          n=20          n=24          n=28      (interruttori risparmiati)", flush=True)
    righe2 = []
    for nome_m, m_di in (("n", lambda n: n), ("n^1,5", lambda n: int(n ** 1.5)), ("n^2", lambda n: n * n)):
        for peso in (1, 1000):
            celle = []
            for n in (16, 20, 24, 28):
                m = m_di(n)
                risparmi = []
                for _ in range(3):
                    W, t = istanza(n, m, n, peso, critica=True)
                    q = frequenza_scatto(n, W, t)
                    ris, _ = cascata(n, W, t, q=q)
                    risparmi.append(math.log2(forza_bruta_equa(n, W, t) / max(min(ris.values()), 1)))
                r = float(np.mean(risparmi))
                celle.append(r)
                righe2.append(dict(fili="tutti, oltre il lineare", pesi=peso, soglie_per_interruttore=nome_m, m=m, n=n,
                                   risparmio=round(r, 2), frazione=round(r / n, 3)))
            print(f"   {nome_m:>6}, pesi {peso:>4} " + "   ".join(f"{c:>5.1f} ({100 * c / nn:>3.0f}%)" for c, nn in zip(celle, (16, 20, 24, 28))), flush=True)
    righe += righe2

    with open("cascata.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(righe[0].keys())); w.writeheader(); w.writerows(righe)
    disegna(righe)
    print("\nscritti cascata.csv e cascata.png")


def disegna(righe):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fili = list(dict.fromkeys(r["fili"] for r in righe))
    fig, assi = plt.subplots(1, 2, figsize=(14, 5.2), sharey=True)
    for ax, peso in zip(assi, (1, 1000)):
        for f in fili:
            if f == "tutti, oltre il lineare":
                for nm, st in (("n^1,5", "s--"), ("n^2", "^--")):
                    rr = [r for r in righe if r["fili"] == f and r["pesi"] == peso and r["soglie_per_interruttore"] == nm]
                    ax.plot([r["n"] for r in rr], [100 * r["frazione"] for r in rr], st, color="black", label=f"tutti, {nm} soglie")
                continue
            rr = [r for r in righe if r["fili"] == f and r["pesi"] == peso and r["soglie_per_interruttore"] == 1]
            ax.plot([r["n"] for r in rr], [100 * r["frazione"] for r in rr], "o-", label=f"{f}, n soglie")
        ax.set_xlabel("interruttori (n)"); ax.set_title(f"pesi fino a {peso}")
        ax.axhline(0, color="black", lw=0.6)
        ax.legend(fontsize=7)
    assi[0].set_ylabel("interruttori risparmiati (% di n)")
    fig.suptitle("Laboratorio H: la cascata (fissa, butta, spegni, poi forza bruta)")
    fig.tight_layout()
    fig.savefig("cascata.png", dpi=110)


if __name__ == "__main__":
    main()
