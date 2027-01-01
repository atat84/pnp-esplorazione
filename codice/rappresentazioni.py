"""Laboratorio: la tecnica delle rappresentazioni, dallo zaino alle soglie.

A. ZAINO (una soglia con il segno di uguale: w.x = T, pesi casuali grandi, densita' 1,
   soluzione con n/2 oggetti). Tre metodi, lavoro contato come numero di elementi
   messi in lista:
     - forza bruta: 2^n;
     - incontro a meta' strada (Horowitz e Sahni): due liste da 2^(n/2);
     - rappresentazioni (Howgrave-Graham e Joux, 2010, versione a un livello): la
       soluzione x si scrive in circa C(n/2, n/4) modi come y + z con |y| = |z| = n/4.
       Si sceglie M circa uguale al numero di modi e un resto R a caso; si costruiscono
       L1 = {y : w.y = R mod M} e L2 = {z : w.z = T - R mod M} (ognuna dividendo le
       variabili in due meta' con n/8 oggetti per parte) e si cerca y + z = x.
       In media sopravvive una rappresentazione. Se nessuna sopravvive si cambia R.

B. SOGLIE.
   B1. Sistemi di UGUAGLIANZE con pesi piccoli (come il "market split"): si fondono le
       m equazioni in una sola con pesi enormi (base B piu' grande di ogni somma) e si
       applicano le rappresentazioni. Funziona quando l'equazione fusa ha densita' <= 1.
   B2. DISUGUAGLIANZE con margine negativo (il nostro caso critico): il filtro ha bisogno
       del valore esatto della somma. Per usarlo bisogna indovinare i valori delle somme
       di k soglie: si misura quanto costano i tentativi e quante soluzioni restano per
       tentativo, e se il totale puo' scendere sotto 2^n.
Ogni riga si salva appena fatta (rappresentazioni.csv).
"""
import csv
import itertools
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])

sys.stdout.reconfigure(encoding="utf-8")
FILE = "rappresentazioni.csv"


# ---------------------------------------------------------------------------
# A. Zaino
# ---------------------------------------------------------------------------

def istanza_zaino(n, rng, bit=None):
    bit = bit or n                                    # pesi fino a 2^bit: densita' n/bit
    w = rng.integers(1, 2 ** min(bit, 62), size=n, dtype=np.int64) if bit <= 62 else None
    x = np.zeros(n, np.int64); x[rng.choice(n, n // 2, replace=False)] = 1
    return w, int(w @ x), x


def somme_combinazioni(w_parte, k):
    """Tutte le scelte di k elementi della parte: (maschere come tuple di indici, somme)."""
    idx = list(itertools.combinations(range(len(w_parte)), k))
    if not idx:
        return np.zeros((0, k), np.int64), np.zeros(0, np.int64)
    I = np.array(idx, dtype=np.int64)
    return I, w_parte[I].sum(axis=1)


def lista_residuo(w, A, B, k, M, R):
    """L = {y : |y| = 2k (k in A, k in B), w.y = R mod M}. Restituisce (maschere, somme, lavoro)."""
    IA, SA = somme_combinazioni(w[A], k)
    IB, SB = somme_combinazioni(w[B], k)
    lavoro = len(SA) + len(SB)
    rB = [int(v) % M for v in SB]
    posti = {}
    for j, r in enumerate(rB):
        posti.setdefault(int(r), []).append(j)
    masc, somme = [], []
    for i, s in enumerate(SA):
        for j in posti.get(int((R - s) % M), ()):
            m = np.zeros(len(w), np.int8)
            m[np.array(A)[IA[i]]] = 1
            m[np.array(B)[IB[j]]] = 1
            masc.append(m); somme.append(int(s) + int(SB[j]))
    lavoro += len(masc)
    return masc, somme, lavoro


def rappresentazioni_zaino(w, T, rng, tentativi_max=60):
    """A ogni tentativo si rimescola a caso la divisione in due meta' A e B: le mezze
    soluzioni hanno n/8 oggetti per meta', quindi servono soluzioni con n/4 oggetti in
    ciascuna meta' (succede con probabilita' circa 1/radice(n) per divisione)."""
    n = len(w)
    modi = math.comb(n // 4, n // 8) ** 2            # rappresentazioni bilanciate di una soluzione ben divisa
    M = max(2, modi // 4)                             # un po' meno dei modi: qualche rappresentazione sopravvive
    lavoro = 0
    for _ in range(tentativi_max):
        perm = rng.permutation(n)
        A, B = sorted(perm[: n // 2].tolist()), sorted(perm[n // 2:].tolist())
        R = int(rng.integers(0, M))
        L1, S1, l1 = lista_residuo(w, A, B, n // 8, M, R)
        L2, S2, l2 = lista_residuo(w, A, B, n // 8, M, (T - R) % M)
        lavoro += l1 + l2
        per_somma = {}
        for j, s in enumerate(S2):
            per_somma.setdefault(s, []).append(j)
        for i, s in enumerate(S1):
            lavoro += 1
            for j in per_somma.get(T - s, ()):
                if not np.any(L1[i] & L2[j]):
                    return True, lavoro
    return False, lavoro


def parte_a(righe, fatte, rng):
    print("A. ZAINO a densita' 1: lavoro (elementi messi in lista), log2", flush=True)
    print("     n   forza bruta   meta' strada   rappresentazioni   trovata", flush=True)
    for n in (24, 32, 40, 48, 56):
        k = ("A", str(n))
        if k in fatte:
            r = next(r for r in righe if r["parte"] == "A" and r["n"] == str(n))
        else:
            lav, ok = [], []
            for _ in range(3):
                w, T, _ = istanza_zaino(n, rng)
                t0 = time.time()
                o, l = rappresentazioni_zaino(w, T, rng)
                ok.append(o); lav.append(l)
            r = dict(parte="A", n=str(n), forza_bruta=round(n, 2), meta_strada=round(math.log2(2 * 2 ** (n / 2)), 2),
                     rappresentazioni=round(math.log2(float(np.mean(lav))), 2), trovata=f"{sum(ok)} su 3")
            righe.append(r); fatte.add(k); salva(righe)
        print(f"   {n:>4}      {float(r['forza_bruta']):>6.1f}        {float(r['meta_strada']):>6.1f}          {float(r['rappresentazioni']):>6.1f}          {r['trovata']}", flush=True)
    aa = [r for r in righe if r["parte"] == "A"]
    x = np.array([float(r["n"]) for r in aa]); y = np.array([float(r["rappresentazioni"]) for r in aa])
    a, b = np.polyfit(x, y, 1)
    print(f"   esponente misurato delle rappresentazioni: 2^({a:.3f} n)   (meta' strada: 2^(0,5 n); questa versione a un livello: tra 2^(0,31 n) e 2^(0,41 n), piu' i tentativi)", flush=True)


# ---------------------------------------------------------------------------
# B1. Sistemi di uguaglianze (come il market split)
# ---------------------------------------------------------------------------

def parte_b1(righe, fatte, rng):
    n = 40
    print(f"\nB1. SISTEMI DI UGUAGLIANZE con pesi 0..99 (n = {n}): fondere le m equazioni in una sola", flush=True)
    print("     m   bit dell'equazione fusa   densita'   rappresentazioni: trovata   lavoro (log2)   forza bruta 40", flush=True)
    for m in (1, 2, 4, 6, 8):
        k = ("B1", str(m))
        if k in fatte:
            r = next(r for r in righe if r["parte"] == "B1" and r["m"] == str(m))
        else:
            W = rng.integers(0, 100, size=(m, n))
            x = np.zeros(n, np.int64); x[rng.choice(n, n // 2, replace=False)] = 1
            b = W @ x
            base = 100 * n + 1                          # piu' grande di ogni somma: la fusione non perde informazione
            a = sum((base ** g) * W[g].astype(object) for g in range(m))
            T = sum((base ** g) * int(b[g]) for g in range(m))
            bit = max(int(v) for v in a).bit_length()
            # pesi enormi: interi di precisione arbitraria (una prima versione con interi a 64 bit
            # traboccava per m >= 6 e dava falsi "non trovata")
            w = np.array([int(v) for v in a], dtype=object)
            ok, lav = rappresentazioni_zaino(w, int(T), rng)
            r = dict(parte="B1", m=str(m), n=str(n), bit=str(bit), densita=round(n / bit, 2), trovata=str(ok),
                     lavoro=round(math.log2(max(lav, 1)), 2))
            righe.append(r); fatte.add(k); salva(righe)
        print(f"   {r['m']:>3}            {r['bit']:>4}               {float(r['densita']):>4.2f}          {r['trovata']:<6}               {float(r['lavoro']):>5.1f}", flush=True)
    print("   (con densita' molto sopra 1 le soluzioni dell'equazione sono tantissime: il filtro non isola la nostra,"
          " e 'trovata' vuol dire una soluzione qualsiasi dell'equazione fusa)", flush=True)


def rappresentazioni_modulo(w, T, P, rng):
    """Come rappresentazioni_zaino ma con somme prese modulo P (pesi enormi)."""
    n = len(w)
    M = max(2, math.comb(n // 4, n // 8) ** 2 // 4)
    lavoro = 0
    wP = w % P
    for _ in range(60):
        perm = rng.permutation(n)
        A, B = sorted(perm[: n // 2].tolist()), sorted(perm[n // 2:].tolist())
        R = int(rng.integers(0, M))
        L1, S1, l1 = lista_residuo(wP, A, B, n // 8, M, R)
        L2, S2, l2 = lista_residuo(wP, A, B, n // 8, M, (T - R) % M)
        lavoro += l1 + l2
        per_somma = {}
        for j, s in enumerate(S2):
            per_somma.setdefault(s % P, []).append(j)
        for i, s in enumerate(S1):
            lavoro += 1
            for j in per_somma.get((T - s) % P, ()):
                if not np.any(L1[i] & L2[j]):
                    return True, lavoro
    return False, lavoro


# ---------------------------------------------------------------------------
# B2. Disuguaglianze con margine negativo (il nostro caso)
# ---------------------------------------------------------------------------

def parte_b2(righe, fatte, rng):
    from cascata import istanza
    n = 20
    X = ((np.arange(1 << n)[:, None] >> np.arange(n)) & 1).astype(np.int64)
    print(f"\nB2. DISUGUAGLIANZE (il nostro caso critico, n = {n}, n^1,5 soglie dense): il prezzo di indovinare le somme", flush=True)
    print("   Per usare il filtro servono k uguaglianze: si indovinano i valori delle somme di k soglie (che devono", flush=True)
    print("   superare la soglia). Costo totale >= tentativi x max(1, soluzioni per tentativo). Confronto con 2^n.", flush=True)
    print("   pesi    k   tentativi (log2)   soluzioni per tentativo (log2)   costo minimo (log2)   forza bruta", flush=True)
    for peso in (3, 1000):
        k_ = ("B2", str(peso))
        if k_ in fatte:
            continue
        W, t = istanza(n, int(n ** 1.5), n, peso, critica=True)
        S = X @ W.T
        migliore = None
        for k in range(1, 9):
            # valori ammessi per ciascuna delle k soglie: quelli che la somma puo' davvero prendere sopra la soglia
            tent = 0.0
            for g in range(k):
                valori = np.unique(S[:, g]); tent += math.log2(max(1, int(np.sum(valori >= t[g]))))
            # soluzioni medie per tentativo: ingressi che soddisfano le k soglie diviso i tentativi
            buoni = np.all(S[:, :k] >= t[:k][None, :], axis=1).sum()
            per_tent = math.log2(max(buoni, 1)) - tent
            costo = tent + max(0.0, per_tent)
            migliore = costo if migliore is None else min(migliore, costo)
            righe.append(dict(parte="B2", pesi=str(peso), k=str(k), tentativi=round(tent, 2), per_tentativo=round(per_tent, 2),
                              costo=round(costo, 2), n=str(n)))
            print(f"   {peso:>5}  {k:>3}        {tent:>6.1f}                   {per_tent:>6.1f}                      {costo:>6.1f}            {n}", flush=True)
        fatte.add(k_); salva(righe)


def salva(righe):
    chiavi = sorted({k for r in righe for k in r})
    with open(FILE + ".tmp", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=chiavi); w.writeheader(); w.writerows(righe)
    os.replace(FILE + ".tmp", FILE)


def main():
    righe = []
    if os.path.exists(FILE) and "--daccapo" not in sys.argv:
        with open(FILE, encoding="utf-8") as fh:
            righe = list(csv.DictReader(fh))
    fatte = {(r["parte"], r.get("n") if r["parte"] == "A" else r.get("m") if r["parte"] == "B1" else r.get("pesi")) for r in righe}
    rng = np.random.default_rng(2027)
    parte_a(righe, fatte, rng)
    parte_b1(righe, fatte, rng)
    parte_b2(righe, fatte, rng)
    print("\nscritto " + FILE)


if __name__ == "__main__":
    main()
