"""Pipeline di appiattimento per circuiti a soglia (filone 2).

Lo stesso schema della pipeline per le formule, applicato al CIRCUITO: n interruttori,
m soglie (righe della matrice dei pesi W), la lampadina si accende se scattano tutte.

  circuito (struttura nascosta)
    -> TRASFORMAZIONI: polarita' (x -> 1 - x dove i pesi sono per lo piu' negativi),
       normalizzazione delle righe (divisione per il massimo comun divisore),
       AGGREGAZIONE (soglie con gli stessi pesi: basta la piu' severa),
       RINORMALIZZAZIONE (interruttori con la stessa colonna di pesi: si fondono in un
       "interruttore efficace" che conta quanti sono accesi), riordino Cuthill-McKee
    -> RILEVATORI: soglie distinte, colonne distinte, banda, rango effettivo
    -> VALUTAZIONE: lavoro dei motori (struttura e cascata) contro la forza bruta equa
    -> ITERAZIONE (golosa, al massimo 4 giri)

Circuiti con struttura nascosta APPOSTA, e circuiti densi casuali come CONTROLLO.
"""
import csv
import math
import os
import sys
from functools import reduce

import numpy as np

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from cascata import cascata, forza_bruta_equa, frequenza_scatto  # noqa: E402
from dicotomia import motore_struttura, ordine_strutturale  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
FILE = "pipeline_soglie.csv"


# ---------------------------------------------------------------------------
# Circuiti con struttura nascosta
# ---------------------------------------------------------------------------

def soglia_mediana(W, rng, q=0.5):
    prova = rng.integers(0, 2, size=(20000, W.shape[1]))
    t = np.quantile(prova @ W.T, 1 - q, axis=0, method="higher").astype(np.int64)
    return np.minimum(t, np.clip(W, 0, None).sum(axis=1))


def circuito(tipo, n, rng):
    if tipo == "banda":
        W = np.zeros((n - 3, n), np.int64)
        for i in range(n - 3):
            W[i, i:i + 4] = rng.integers(1, 4, size=4) * rng.choice((-1, 1), size=4)
    elif tipo == "prototipi":
        # molte soglie dense, ma solo 4 tipi di pesi (con soglie diverse)
        proto = rng.integers(1, 4, size=(4, n)) * rng.choice((-1, 1), size=(4, n))
        W = proto[rng.integers(0, 4, size=3 * n)]
    elif tipo == "gemelli":
        # soglie dense, ma gli interruttori vengono a gruppi di 4 con la stessa colonna di pesi
        base = rng.integers(1, 4, size=(2 * n, n // 4)) * rng.choice((-1, 1), size=(2 * n, n // 4))
        W = np.repeat(base, 4, axis=1)
    else:  # denso casuale: il controllo
        W = rng.integers(1, 4, size=(int(n ** 1.5), n)) * rng.choice((-1, 1), size=(int(n ** 1.5), n))
    q = 2.0 ** (-n / W.shape[0]) if tipo != "banda" else 0.5
    return W, soglia_mediana(W, rng, q)


def offusca(W, t, tipo, rng):
    W, t = W.copy(), t.copy()
    m, n = W.shape
    if "permuta" in tipo:
        W = W[:, rng.permutation(n)]
        p = rng.permutation(m); W, t = W[p], t[p]
    if "nega" in tipo:
        neg = rng.random(n) < 0.5            # x -> 1 - x:  w x -> w - w x
        t = t - W[:, neg].sum(axis=1)
        W[:, neg] = -W[:, neg]
    if "scala" in tipo:
        k = rng.integers(1, 6, size=m)
        W, t = W * k[:, None], t * k
    if "ridondanti" in tipo:
        # copie piu' deboli di soglie esistenti (implicate dall'originale)
        sc = rng.integers(0, m, size=m)
        W = np.vstack([W, W[sc]]); t = np.concatenate([t, t[sc] - rng.integers(1, 4, size=m)])
    return W, t


# ---------------------------------------------------------------------------
# Trasformazioni (ognuna restituisce un circuito equivalente: stesse soluzioni,
# a meno di rinominare o fondere interruttori)
# ---------------------------------------------------------------------------

def t_polarita(W, t, pesi_colonna):
    neg = W.sum(axis=0) < 0
    t2 = t - W[:, neg].sum(axis=1)
    W2 = W.copy(); W2[:, neg] = -W2[:, neg]
    return W2, t2, pesi_colonna


def t_normalizza(W, t, pesi_colonna):
    W2, t2 = W.copy(), t.copy()
    for g in range(W.shape[0]):
        d = reduce(math.gcd, [abs(int(x)) for x in W[g] if x] or [1])
        if d > 1:
            W2[g] //= d
            t2[g] = -((-t[g]) // d)          # w x >= t  <=>  (w/d) x >= ceil(t/d)
    return W2, t2, pesi_colonna


def t_aggrega(W, t, pesi_colonna):
    """Soglie con gli stessi pesi: tutte devono scattare, quindi basta la piu' severa."""
    migliori = {}
    for g in range(W.shape[0]):
        k = W[g].tobytes()
        if k not in migliori or t[g] > t[migliori[k]]:
            migliori[k] = g
    idx = sorted(migliori.values())
    return W[idx], t[idx], pesi_colonna


def t_rinormalizza(W, t, pesi_colonna):
    """Interruttori con la stessa colonna di pesi si fondono in un blocco: conta solo
    QUANTI sono accesi. Si rappresenta tenendo una colonna per blocco e la molteplicita'
    in pesi_colonna (il blocco vale 0..k)."""
    gruppi = {}
    for j in range(W.shape[1]):
        gruppi.setdefault(W[:, j].tobytes(), []).append(j)
    cols = [g[0] for g in gruppi.values()]
    molt = np.array([sum(pesi_colonna[j] for j in g) for g in gruppi.values()])
    return W[:, cols], t, molt


def t_riordina(W, t, pesi_colonna):
    o = ordine_strutturale(W)
    return W[:, o], t, pesi_colonna[o]


TRASFORMAZIONI = {"polarita'": t_polarita, "normalizza righe": t_normalizza, "aggrega soglie": t_aggrega,
                  "rinormalizza interruttori": t_rinormalizza, "riordina": t_riordina}


# ---------------------------------------------------------------------------
# Rilevatori e valutazione
# ---------------------------------------------------------------------------

def rileva(W, t):
    s = np.linalg.svd(W.astype(float), compute_uv=False)
    e = np.cumsum(s ** 2) / max(np.sum(s ** 2), 1e-12)
    nz = W != 0
    span = max((np.nonzero(r)[0].max() - np.nonzero(r)[0].min() + 1) for r in nz if r.any())
    return dict(soglie=W.shape[0], interruttori=W.shape[1], rango=int(np.searchsorted(e, 0.99) + 1),
                banda=round(span / W.shape[1], 2))


def lavoro(W, t, molt, n_orig):
    """Lavoro del miglior motore. Con blocchi rinormalizzati il motore conta per ogni blocco
    i valori 0..k (con il numero di modi binomiale): lo si simula espandendo il blocco in
    un interruttore 'contatore' solo nel conto delle combinazioni."""
    cand = []
    if np.all(molt == 1):
        n = W.shape[1]
        q = frequenza_scatto(n, W, t)
        r, _ = cascata(n, W, t, q=q)
        cand.append(min(r.values()))
        lav, _ = motore_struttura(n, W, t, ordine_strutturale(W), tetto=200_000)
        if lav is not None:
            cand.append(lav)
    else:
        # programmazione dinamica sui blocchi: stati = vettori di somme parziali delle soglie
        m = W.shape[0]
        stati = {tuple(np.zeros(m, np.int64)): 1}
        lav = 0.0
        for j in range(W.shape[1]):
            nuovi = {}
            for s in stati:
                s_ = np.array(s)
                for valore in range(int(molt[j]) + 1):
                    s2 = s_ + valore * W[:, j]
                    lav += m
                    k = tuple(s2)
                    nuovi[k] = 1
            stati = nuovi
            if len(stati) > 300_000:
                stati = None
                break
        if stati is not None:
            cand.append(lav)
    return min(cand) if cand else float(2 ** n_orig * W.shape[0])


def pipeline(W, t, n_orig, giri=4):
    molt = np.ones(W.shape[1], np.int64)
    corrente = (W, t, molt)
    costo = lavoro(W, t, molt, n_orig)
    percorso = []
    for _ in range(giri):
        prove = []
        for nome, T in TRASFORMAZIONI.items():
            W2, t2, m2 = T(*corrente)
            if (W2.shape == corrente[0].shape and np.array_equal(W2, corrente[0]) and np.array_equal(t2, corrente[1])):
                continue
            prove.append((lavoro(W2, t2, m2, n_orig), nome, (W2, t2, m2)))
        if not prove:
            break
        k, nome, nuovo = min(prove, key=lambda x: x[0])
        if k >= costo * 0.98:
            # nessun guadagno di lavoro: si accetta comunque una trasformazione che riduce soglie o interruttori
            riduce = [p for p in prove if p[2][0].shape[0] < corrente[0].shape[0] or p[2][0].shape[1] < corrente[0].shape[1]]
            if not riduce:
                break
            k, nome, nuovo = min(riduce, key=lambda x: (x[2][0].size, x[0]))
        percorso.append(nome)
        corrente, costo = nuovo, min(costo, k)
    return corrente, costo, percorso


def main():
    righe = []
    if os.path.exists(FILE) and "--daccapo" not in sys.argv:
        with open(FILE, encoding="utf-8") as fh:
            righe = list(csv.DictReader(fh))
    fatte = {(r["circuito"], r["offuscamento"], r["n"]) for r in righe}
    print("circuito    offuscamento                      n   prima: soglie x interr. (rango)  ->  dopo           risparmio prima -> dopo   percorso", flush=True)
    for tipo in ("banda", "prototipi", "gemelli", "denso casuale"):
        for off in ("nessuno", "permuta + nega", "permuta + nega + scala + ridondanti"):
            for n in (16, 20):
                if (tipo, off, str(n)) in fatte:
                    continue
                rng = np.random.default_rng(1000 * n + hash(tipo + off) % 997)
                W0, t0 = circuito(tipo, n, rng)
                W, t = offusca(W0, t0, off, rng)
                base = forza_bruta_equa(n, W, t)
                lav0 = lavoro(W, t, np.ones(n, np.int64), n)
                r0 = rileva(W, t)
                (W1, t1, m1), lav1, percorso = pipeline(W, t, n)
                r1 = rileva(W1, t1)
                riga = dict(circuito=tipo, offuscamento=off, n=n, soglie_prima=r0["soglie"], interruttori_prima=r0["interruttori"],
                            rango_prima=r0["rango"], soglie_dopo=r1["soglie"], interruttori_dopo=r1["interruttori"], rango_dopo=r1["rango"],
                            risparmio_prima=round(math.log2(base / max(lav0, 1)), 1), risparmio_dopo=round(math.log2(base / max(lav1, 1)), 1),
                            percorso=" -> ".join(percorso) or "(niente)")
                righe.append(riga)
                with open(FILE + ".tmp", "w", newline="", encoding="utf-8") as fh:
                    w = csv.DictWriter(fh, fieldnames=list(riga.keys())); w.writeheader(); w.writerows(righe)
                os.replace(FILE + ".tmp", FILE)
                print(f"{tipo:<11} {off:<34} {n:>2}   {r0['soglie']:>4} x {r0['interruttori']:>2} ({r0['rango']:>2})   ->  {r1['soglie']:>4} x {r1['interruttori']:>2} ({r1['rango']:>2})"
                      f"      {riga['risparmio_prima']:>5} -> {riga['risparmio_dopo']:>5}      {riga['percorso']}", flush=True)
    print("\nscritto " + FILE)


if __name__ == "__main__":
    main()
