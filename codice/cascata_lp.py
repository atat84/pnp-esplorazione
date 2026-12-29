"""Laboratorio H2: la cascata con limiti combinati.

La cascata del laboratorio H controlla una soglia alla volta: "anche con il
meglio rimasto, questa soglia ce la fa?". Con tante soglie facili da
soddisfare una per una, ma impossibili tutte insieme, quel controllo non pota.

Limite combinato: si cerca se esiste un modo di sistemare gli interruttori
liberi con valori frazionari tra 0 e 1 che faccia scattare TUTTE le soglie vive
insieme (programmazione lineare). Se nemmeno con le frazioni ci si riesce, non
ci si riesce neanche con 0 e 1: il ramo si butta. Questo controllo vede ogni
somma pesata delle soglie (lemma di Farkas), quindi anche i conflitti tra soglie.

Lavoro contato: come nel laboratorio H, piu' il costo di ogni programma
lineare, contato come (soglie vive) x (interruttori liberi) x 10 operazioni.
E' una stima ottimista ma polinomiale: conta solo se il risparmio cresce con n.
"""
import csv
import math
import sys

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from cascata import RNG, controlli_medi, forza_bruta_conta, forza_bruta_equa, frequenza_scatto, istanza  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
TETTO_PL = 6000          # programmi lineari al massimo per livello
TETTO_SA = 1500          # sistemi di livello 1 al massimo per livello


def fattibile_frazionario(A, b):
    """Esiste y in [0,1]^k con A y >= b ?"""
    if A.shape[0] == 0:
        return True
    if A.shape[1] == 0:
        return bool(np.all(b <= 0))
    r = linprog(np.zeros(A.shape[1]), A_ub=-A, b_ub=-b, bounds=[(0, 1)] * A.shape[1], method="highs")
    return r.status != 2          # 2 = impossibile


def sa1_fattibile(A, b):
    """Livello 1 di Sherali e Adams per {A y >= b, y in {0,1}^k}, costruito in modo vettoriale.
    Restituisce (fattibile, numero di elementi non nulli del sistema)."""
    from scipy.sparse import coo_matrix
    m, k = A.shape
    if m == 0:
        return True, 0
    if k == 0:
        return bool(np.all(b <= 0)), 0
    P = np.zeros((k, k), dtype=np.int64)
    iu = np.triu_indices(k, 1)
    idx = k + np.arange(len(iu[0]))
    P[iu] = idx; P[(iu[1], iu[0])] = idx; P[np.arange(k), np.arange(k)] = np.arange(k)
    nv = k + len(iu[0])
    G, J, I = np.meshgrid(np.arange(m), np.arange(k), np.arange(k), indexing="ij")     # riga (g, j), termine i
    r1 = (G * k + J).ravel()
    # tipo 1: (A_g y - b_g) y_j >= 0
    righe = [r1, (G * k + J)[:, :, 0].ravel()]
    colonne = [P[I, J].ravel(), np.tile(np.arange(k), m)]
    valori = [A[G, I].ravel(), -np.repeat(b, k)]
    # tipo 2: (A_g y - b_g)(1 - y_j) >= 0  ->  A_g y - sum_i A_gi y_ij + b_g y_j >= b_g
    off = m * k
    righe += [r1 + off, r1 + off, (G * k + J)[:, :, 0].ravel() + off]
    colonne += [I.ravel(), P[I, J].ravel(), np.tile(np.arange(k), m)]
    valori += [A[G, I].ravel(), -A[G, I].ravel(), np.repeat(b, k)]
    rhs = [np.zeros(m * k), np.repeat(b, k)]
    # coerenza dei prodotti: y_ij <= y_i, y_ij <= y_j, y_ij >= y_i + y_j - 1
    off2 = 2 * m * k
    q = len(iu[0]); rr = np.arange(q)
    righe += [off2 + rr, off2 + rr, off2 + q + rr, off2 + q + rr, off2 + 2 * q + rr, off2 + 2 * q + rr, off2 + 2 * q + rr]
    colonne += [iu[0], idx, iu[1], idx, idx, iu[0], iu[1]]
    valori += [np.ones(q), -np.ones(q), np.ones(q), -np.ones(q), np.ones(q), -np.ones(q), -np.ones(q)]
    rhs += [np.zeros(q), np.zeros(q), -np.ones(q)]
    M = coo_matrix((np.concatenate(valori).astype(float), (np.concatenate(righe), np.concatenate(colonne))),
                   shape=(off2 + 3 * q, nv)).tocsr()
    res = linprog(np.zeros(nv), A_ub=-M, b_ub=-np.concatenate(rhs), bounds=[(0, 1)] * nv, method="highs")
    return res.status != 2, M.nnz


def sa1_mirato(A, b, r):
    """Livello 1 di Sherali e Adams ristretto: i vincoli si moltiplicano solo per gli
    r interruttori liberi piu' pesanti (e per 1 meno ciascuno). E' un sottoinsieme
    dei vincoli del livello 1, quindi resta un controllo valido, ma costa circa k/r
    volte meno. Restituisce (fattibile, elementi non nulli)."""
    from scipy.sparse import coo_matrix
    m, k = A.shape
    if m == 0:
        return True, 0
    if k == 0:
        return bool(np.all(b <= 0)), 0
    R = np.argsort(-np.abs(A).sum(axis=0))[:min(r, k)]
    coppie = {}
    for j in R:
        for i in range(k):
            if i != j:
                key = (min(i, j), max(i, j))
                if key not in coppie:
                    coppie[key] = k + len(coppie)
    P = {}
    for (i, j), c in coppie.items():
        P[(i, j)] = c; P[(j, i)] = c
    righe, colonne, valori, rhs = [], [], [], []
    riga = 0
    for g in range(m):
        nz = np.nonzero(A[g])[0]
        for j in R:
            # (A_g y - b_g) y_j >= 0
            for i in nz:
                righe.append(riga); colonne.append(j if i == j else P[(i, j)]); valori.append(A[g, i])
            righe.append(riga); colonne.append(j); valori.append(-b[g]); rhs.append(0.0); riga += 1
            # (A_g y - b_g)(1 - y_j) >= 0
            for i in nz:
                righe.append(riga); colonne.append(i); valori.append(A[g, i])
                righe.append(riga); colonne.append(j if i == j else P[(i, j)]); valori.append(-A[g, i])
            righe.append(riga); colonne.append(j); valori.append(b[g]); rhs.append(float(b[g])); riga += 1
    for (i, j), c in coppie.items():
        for a_, b_, v_ in ((i, c, 0.0), (j, c, 0.0)):
            righe += [riga, riga]; colonne += [a_, b_]; valori += [1.0, -1.0]; rhs.append(v_); riga += 1
        righe += [riga, riga, riga]; colonne += [c, i, j]; valori += [1.0, -1.0, -1.0]; rhs.append(-1.0); riga += 1
    nv = k + len(coppie)
    M = coo_matrix((np.array(valori, float), (np.array(righe), np.array(colonne))), shape=(riga, nv)).tocsr()
    res = linprog(np.zeros(nv), A_ub=-M, b_ub=-np.array(rhs), bounds=[(0, 1)] * nv, method="highs")
    return res.status != 2, M.nnz


def cascata_combinata(n, W, t, q, combinati=True, conta_soluzioni=False, prezzo=10.0, solo_se_conviene=False, r_mirato=3):
    m = W.shape[0]
    ordine = np.argsort(-np.abs(W).sum(axis=0))
    Wo = W[:, ordine]
    pos, neg = np.clip(Wo, 0, None), np.clip(Wo, None, 0)
    resto_max = np.concatenate([np.cumsum(pos[:, ::-1], axis=1)[:, ::-1], np.zeros((m, 1), np.int64)], axis=1)
    resto_min = np.concatenate([np.cumsum(neg[:, ::-1], axis=1)[:, ::-1], np.zeros((m, 1), np.int64)], axis=1)

    S = np.zeros((1, m), dtype=np.int64)
    vive = np.ones((1, m), dtype=bool)
    lavoro = 0.0
    risultati, stati = {}, {}
    programmi = 0

    def chiudi(l, S, vive):
        nvive = vive.sum(axis=1)
        return lavoro + float(np.sum(controlli_medi(nvive, q))) * (1 << (n - l)) + int(np.sum(nvive == 0))

    risultati[0] = chiudi(0, S, vive); stati[0] = (S, vive)
    tetto_nodi = min(2_000_000, 40_000_000 // max(m, 1))
    for l in range(n):
        if len(S) * 2 > tetto_nodi:
            break
        S = np.concatenate([S, S + Wo[:, l][None, :]])
        vive = np.concatenate([vive, vive])
        lavoro += float(vive.sum())
        rmax, rmin = resto_max[:, l + 1], resto_min[:, l + 1]
        impossibile = vive & (S + rmax[None, :] < t[None, :])
        sicura = vive & (S + rmin[None, :] >= t[None, :])
        tenere = ~impossibile.any(axis=1)
        S, vive = S[tenere], (vive & ~sicura)[tenere]
        liberi = n - (l + 1)
        if combinati and 0 < len(S) <= (TETTO_PL if combinati is True else TETTO_SA) and liberi > 0:
            buoni = np.ones(len(S), dtype=bool)
            Wl = Wo[:, l + 1:]
            for i in range(len(S)):
                v = vive[i]
                if v.sum() < 2:
                    continue            # con una soglia sola il controllo singolo basta gia'
                if solo_se_conviene:
                    # il controllo si fa solo se il lavoro che puo' salvare supera il suo prezzo stimato
                    r_ = min(r_mirato, liberi) if combinati == "mirato" else liberi
                    stima = 2 * v.sum() * r_ * (liberi + 1) + 7 * liberi * r_
                    if (1 << liberi) * float(controlli_medi(v.sum(), q)) <= prezzo * stima:
                        continue
                programmi += 1
                A_, b_ = Wl[v].astype(float), (t[v] - S[i][v]).astype(float)
                if combinati == "sa1":
                    ok, nnz = sa1_fattibile(A_, b_)
                    lavoro += prezzo * nnz
                elif combinati == "mirato":
                    ok, nnz = sa1_mirato(A_, b_, r_mirato)
                    lavoro += prezzo * nnz
                else:
                    ok = fattibile_frazionario(A_, b_)
                    lavoro += prezzo * v.sum() * liberi
                if not ok:
                    buoni[i] = False
            S, vive = S[buoni], vive[buoni]
        risultati[l + 1] = chiudi(l + 1, S, vive); stati[l + 1] = (S, vive)
        if len(S) == 0:
            break
    soluzioni = None
    if conta_soluzioni:
        f = min(risultati, key=risultati.get)
        Sf, vf = stati[f]
        resto = n - f
        X = ((np.arange(1 << resto)[:, None] >> np.arange(resto)) & 1).astype(np.int64)
        contrib = X @ Wo[:, f:].T
        soluzioni = 0
        for s, v in zip(Sf, vf):
            soluzioni += (1 << resto) if not v.any() else int(np.all(s[v][None, :] + contrib[:, v] >= t[v][None, :], axis=1).sum())
    return risultati, soluzioni, programmi


def main():
    print("Controllo: con i limiti combinati si contano le stesse soluzioni della forza bruta (n=16)", flush=True)
    for m, peso in ((16, 1), (64, 1000), (256, 1)):
        W, t = istanza(16, m, 16, peso, critica=True)
        q = frequenza_scatto(16, W, t)
        _, sol, _ = cascata_combinata(16, W, t, q, conta_soluzioni=True)
        fb = forza_bruta_conta(16, W, t)
        assert sol == fb, (sol, fb)
        print(f"  {m:>3} soglie, pesi {peso:>4}: {sol} soluzioni, uguali alla forza bruta", flush=True)

    righe = []
    print("\nSoglie che leggono tutti gli interruttori, zona critica. Interruttori risparmiati (log2 forza bruta equa / lavoro)", flush=True)
    print("                          n=16                    n=20                    n=24", flush=True)
    print("   soglie   pesi    singoli  combinati      singoli  combinati      singoli  combinati", flush=True)
    for nome_m, m_di in (("n", lambda n: n), ("n^1,5", lambda n: int(n ** 1.5)), ("n^2", lambda n: n * n)):
        for peso in (1, 1000):
            celle = []
            for n in (16, 20, 24):
                m = m_di(n)
                rs, rc = [], []
                for _ in range(2):
                    W, t = istanza(n, m, n, peso, critica=True)
                    q = frequenza_scatto(n, W, t)
                    base = forza_bruta_equa(n, W, t)
                    r1, _, _ = cascata_combinata(n, W, t, q, combinati=False)
                    r2, _, npl = cascata_combinata(n, W, t, q, combinati=True)
                    rs.append(math.log2(base / max(min(r1.values()), 1)))
                    rc.append(math.log2(base / max(min(r2.values()), 1)))
                a, b = float(np.mean(rs)), float(np.mean(rc))
                celle.append((a, b))
                meta = float(np.mean(W @ np.full(n, 0.5) >= t))    # quante soglie scattano con tutti gli interruttori "a meta'"
                righe.append(dict(soglie=nome_m, pesi=peso, n=n, m=m, meta_soddisfatte=round(meta, 3), singoli=round(a, 2), combinati=round(b, 2),
                                  frazione_singoli=round(a / n, 3), frazione_combinati=round(b / n, 3)))
            print(f"   {nome_m:>6}  {peso:>5}  " + "   ".join(
                f"{a:>6.1f} ({100 * a / nn:>2.0f}%) {b:>5.1f} ({100 * b / nn:>2.0f}%)" for (a, b), nn in zip(celle, (16, 20, 24))), flush=True)

    print("\nPerche': frazione di soglie che scattano con tutti gli interruttori a 0,5 (ultima istanza di ogni gruppo)", flush=True)
    for r in righe:
        print(f"   {r['soglie']:>6} soglie, pesi {r['pesi']:>4}, n={r['n']}: {100 * r['meta_soddisfatte']:.0f}%", flush=True)
    with open("cascata_lp.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(righe[0].keys())); w.writeheader(); w.writerows(righe)
    disegna(righe)
    print("\nscritti cascata_lp.csv e cascata_lp.png")


def disegna(righe):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, assi = plt.subplots(1, 2, figsize=(14, 5.2), sharey=True)
    for ax, peso in zip(assi, (1, 1000)):
        for nome_m, colore in (("n", "tab:blue"), ("n^1,5", "tab:orange"), ("n^2", "tab:red")):
            rr = [r for r in righe if r["soglie"] == nome_m and r["pesi"] == peso]
            ax.plot([r["n"] for r in rr], [100 * r["frazione_singoli"] for r in rr], "o--", color=colore, label=f"{nome_m} soglie, controlli singoli")
            ax.plot([r["n"] for r in rr], [100 * r["frazione_combinati"] for r in rr], "s-", color=colore, label=f"{nome_m} soglie, limiti combinati")
        ax.axhline(0, color="black", lw=0.6)
        ax.set_xlabel("interruttori (n)"); ax.set_title(f"soglie su tutti gli interruttori, pesi fino a {peso}")
        ax.legend(fontsize=7)
    assi[0].set_ylabel("interruttori risparmiati (% di n)")
    fig.suptitle("Laboratorio H2: la cascata con limiti combinati")
    fig.tight_layout()
    fig.savefig("cascata_lp.png", dpi=110)


if __name__ == "__main__":
    main()
