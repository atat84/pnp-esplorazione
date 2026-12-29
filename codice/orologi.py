"""Laboratorio dei tanti orologi piccoli.

Domanda. Un circuito puo' usare piu' orologi (porte "modulo p" per alcuni
primi p). Ogni orologio riceve una formula di grado D negli interruttori e dice
"la mia somma NON e' sullo 0". La lampadina si accende se almeno un orologio lo
dice (porta O sopra gli orologi: e' un circuito ACC di profondita' costante).

Per la soglia [almeno t accesi su k] serve:
  - se gli accesi sono meno di t: tutti gli orologi sullo 0;
  - se sono almeno t: almeno un orologio fuori dallo 0.
Quanto deve essere grande il grado D? Con un orologio solo, il grado cresce
come k (laboratorio dei motori). Con tanti orologi diversi?

Strumento. Ci limitiamo alle formule simmetriche (dipendono solo da quanti
interruttori sono accesi, s). Una formula simmetrica di grado <= D modulo p e'
una combinazione dei coefficienti binomiali C(s, j) con j <= D. Un valore s >= t
puo' essere "visto" dall'orologio p se esiste una formula nulla su tutti gli
s < t e non nulla su s: cioe' se la riga (C(s,j) mod p)_j non sta nello spazio
generato dalle righe degli s < t. Algebra lineare modulo p, esatta.

Si permettono piu' formule per orologio (una porta O piu' larga): e' un
rilassamento, quindi i gradi trovati sono un limite dal basso per la versione
con una formula sola, ma restano un circuito ACC valido.

Controllo: per la porta O (t = 1) la letteratura (Barrington, Beigel e Rudich,
1994) dice che con r primi diversi basta un grado circa k^(1/r).
"""
import csv
import math
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")


def binomiali_mod(k, D, p):
    """Matrice (k+1) x (D+1): C(s, j) mod p."""
    M = np.zeros((k + 1, D + 1), dtype=np.int64)
    for s in range(k + 1):
        riga = 1
        for j in range(D + 1):
            if j > s:
                break
            M[s, j] = riga % p
            riga = riga * (s - j) // (j + 1)
    return M


def base_ridotta(righe, p):
    """Base a scala modulo p: lista di (colonna pivot, riga normalizzata)."""
    base = []
    for r in righe:
        v = r.copy() % p
        for piv, b in base:
            if v[piv]:
                v = (v - v[piv] * b) % p
        nz = np.nonzero(v)[0]
        if len(nz):
            piv = nz[0]
            v = (v * pow(int(v[piv]), -1, p)) % p
            base = [(q, (b - b[piv] * v) % p) for q, b in base]
            base.append((piv, v))
    return base


def fuori_dallo_spazio(base, v, p):
    v = v.copy() % p
    for piv, b in base:
        if v[piv]:
            v = (v - v[piv] * b) % p
    return bool(np.any(v))


def visti(k, t, D, p):
    """Gli s >= t che l'orologio p distingue da tutti gli s < t con grado D."""
    M = binomiali_mod(k, D, p)
    base = base_ridotta(M[:t], p)
    return {s for s in range(t, k + 1) if fuori_dallo_spazio(base, M[s], p)}


def grado_minimo(k, t, primi):
    """Il grado D piu' piccolo con cui gli orologi insieme vedono tutti gli s >= t."""
    def basta(D):
        coperti = set()
        for p in primi:
            coperti |= visti(k, t, D, p)
        return len(coperti) == k - t + 1
    a, b = 0, k
    while a < b:
        c = (a + b) // 2
        if basta(c):
            b = c
        else:
            a = c + 1
    return a


def primi_fino_a_coprire(k):
    """I primi piu' piccoli, quanti ne servono perche' il loro prodotto superi k."""
    primi, prod, q = [], 1, 2
    while prod <= k:
        if all(q % d for d in range(2, int(q ** 0.5) + 1)):
            primi.append(q); prod *= q
        q += 1
    return primi


INSIEMI = [("solo 3", [3]), ("2 e 3 (orologio da 6)", [2, 3]), ("2, 3, 5", [2, 3, 5]), ("2, 3, 5, 7", [2, 3, 5, 7])]
TAGLIE = (16, 32, 64, 128, 256, 512)


def tabella(nome, t_di):
    righe = []
    print(f"\n{nome}", flush=True)
    testa = "      k   " + "".join(f"{n:>24}" for n, _ in INSIEMI) + "      primi che crescono con k"
    print(testa, flush=True)
    for k in TAGLIE:
        t = t_di(k)
        valori = [grado_minimo(k, t, pr) for _, pr in INSIEMI]
        crescenti = primi_fino_a_coprire(k)
        vc = grado_minimo(k, t, crescenti)
        # teorema: una formula simmetrica di grado < t nulla su 0..t-1 e' nulla ovunque,
        # perche' la tabella C(s, j) con s, j < t e' triangolare con 1 sulla diagonale
        assert all(v >= t for v in valori + [vc]), "il grado non puo' scendere sotto t"
        righe.append(dict(funzione=nome, k=k, t=t, **{n: v for (n, _), v in zip(INSIEMI, valori)},
                          crescenti=vc, primi_crescenti=" ".join(map(str, crescenti))))
        print(f"  {k:>5}   " + "".join(f"{v:>24}" for v in valori) +
              f"      {vc:>4}  (primi {', '.join(map(str, crescenti))})", flush=True)
    return righe


def pendenza(righe, chiave):
    a, b = righe[1], righe[-1]
    if a[chiave] == 0 or b[chiave] == 0:
        return float("nan")
    return math.log(b[chiave] / a[chiave]) / math.log(b["k"] / a["k"])


def main():
    print("Il grado D piu' piccolo perche' gli orologi, insieme, riconoscano la funzione")
    r_o = tabella("CONTROLLO. Porta O: almeno 1 acceso (letteratura: grado circa k^(1/r) con r primi)", lambda k: 1)
    print("  esponenti misurati: " + ", ".join(f"{n}: k^{pendenza(r_o, n):.2f}" for n, _ in INSIEMI), flush=True)
    r_m = tabella("ESPERIMENTO. Soglia a meta': almeno k/2 accesi", lambda k: k // 2)
    print("  esponenti misurati: " + ", ".join(f"{n}: k^{pendenza(r_m, n):.2f}" for n, _ in INSIEMI)
          + f", primi che crescono: k^{pendenza(r_m, 'crescenti'):.2f}", flush=True)
    r_q = tabella("ESPERIMENTO. Soglia bassa: almeno k/4 accesi", lambda k: k // 4)
    print("  esponenti misurati: " + ", ".join(f"{n}: k^{pendenza(r_q, n):.2f}" for n, _ in INSIEMI)
          + f", primi che crescono: k^{pendenza(r_q, 'crescenti'):.2f}", flush=True)
    righe = r_o + r_m + r_q
    chiavi = list(righe[0].keys())
    with open("orologi.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=chiavi); w.writeheader(); w.writerows(righe)
    disegna(r_o, r_m)
    print("\nscritti orologi.csv e orologi.png")


def disegna(r_o, r_m):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, assi = plt.subplots(1, 2, figsize=(14, 5.2))
    for ax, righe, titolo in ((assi[0], r_o, "Controllo: porta O (almeno 1 acceso)"),
                              (assi[1], r_m, "Esperimento: soglia a metà (almeno k/2)")):
        k = [r["k"] for r in righe]
        ax.plot(k, k, "k:", label="grado pieno (= k)")
        for n, _ in INSIEMI:
            ax.plot(k, [max(r[n], 0.8) for r in righe], "o-", label=n)
        ax.plot(k, [max(r["crescenti"], 0.8) for r in righe], "s--", color="black", label="primi che crescono con k")
        ax.set_xscale("log", base=2); ax.set_yscale("log", base=2)
        ax.set_xlabel("interruttori (k)"); ax.set_ylabel("grado minimo dentro gli orologi")
        ax.set_title(titolo); ax.legend(fontsize=8)
    fig.suptitle("Tanti orologi piccoli: quanto grado serve")
    fig.tight_layout()
    fig.savefig("orologi.png", dpi=110)


if __name__ == "__main__":
    main()
