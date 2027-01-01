"""
Certificati di Farkas su vincoli di cricca: un invariante lineare su DISUGUAGLIANZE.

1. Dalla formula si riconoscono due tipi di vincolo lineare su x in {0, 1}:
   - "almeno uno": una clausola positiva  ->  x_1 + ... + x_k >= 1;
   - "al massimo uno": una CRICCA di variabili a due a due in conflitto (clausole (-a -b))
      ->  x_1 + ... + x_k <= 1. Le cricche si trovano in modo goloso nel grafo dei conflitti.
2. Programmazione lineare sul rilassamento (0 <= x <= 1). Se non ha soluzione, il lemma di
   Farkas garantisce moltiplicatori y >= 0 tali che la somma pesata dei vincoli dia
   "0 >= c" con c > 0 (i coefficienti delle variabili nella somma sono tutti <= 0, quindi
   per x >= 0 il lato sinistro e' <= 0). I moltiplicatori si leggono dal duale e si rendono
   frazioni esatte.
3. Verifica indipendente, con frazioni esatte: ogni vincolo usato deve venire davvero dalla
   formula (clausola presente, oppure tutte le coppie in conflitto presenti), e la
   combinazione deve dare coefficienti <= 0 e costante > 0.

Esempio (cassetti): piccioni "almeno uno" sommati -> almeno n + 1 caselle accese;
cassetti "al massimo uno" sommati -> al massimo n. Moltiplicatori tutti 1: n + 1 <= n.

Uso:  python farkas_cricche.py <istanza.cnf>
"""
import json
import sys
from collections import defaultdict
from fractions import Fraction

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from gauss_gen import leggi_cnf  # noqa: E402


def cricche(clausole):
    conflitti = defaultdict(set)
    for c in clausole:
        if len(c) == 2 and c[0] < 0 and c[1] < 0:
            a, b = -c[0], -c[1]
            conflitti[a].add(b); conflitti[b].add(a)
    viste, risultato = set(), []
    for v in sorted(conflitti, key=lambda x: -len(conflitti[x])):
        for u in sorted(conflitti[v], key=lambda x: -len(conflitti[x])):
            if frozenset((v, u)) in viste:
                continue
            C = [v, u]
            for w in sorted(conflitti[v] & conflitti[u], key=lambda x: -len(conflitti[x])):
                if all(w in conflitti[z] for z in C):
                    C.append(w)
            for i, a in enumerate(C):
                for b in C[i + 1:]:
                    viste.add(frozenset((a, b)))
            if len(C) >= 2:
                risultato.append(sorted(C))
    return [list(x) for x in {tuple(c) for c in risultato}]


def vincoli(clausole):
    """Lista di (coefficienti {var: a}, b, fonte) per a.x >= b."""
    V = []
    for k, c in enumerate(clausole):
        if len(c) >= 1 and all(l > 0 for l in c):
            V.append(({x: 1 for x in set(c)}, 1, {"tipo": "almeno uno", "clausola": k}))
    for C in cricche(clausole):
        V.append(({x: -1 for x in C}, -1, {"tipo": "al massimo uno", "cricca": C}))
    return V


def cerca(variabili, clausole):
    V = vincoli(clausole)
    if not V:
        return None
    usate = sorted({x for coef, _, _ in V for x in coef})
    idx = {x: i for i, x in enumerate(usate)}
    A = np.zeros((len(V), len(usate)))
    b = np.zeros(len(V))
    for i, (coef, bb, _) in enumerate(V):
        for x, a in coef.items():
            A[i, idx[x]] = a
        b[i] = bb
    # Farkas: y >= 0, y'A <= 0 (componente per componente), y'b = 1. Si minimizza la somma di y.
    r = linprog(np.ones(len(V)), A_ub=A.T, b_ub=np.zeros(len(usate)), A_eq=b[None, :], b_eq=[1.0],
                bounds=[(0, None)] * len(V), method="highs")
    if r.status != 0:
        return None
    y = [Fraction(v).limit_denominator(1000) for v in r.x]
    usati = [i for i, v in enumerate(y) if v > 0]
    cert = {"tipo": "Farkas su cricche", "vincoli": [dict(coefficienti={str(x): a for x, a in V[i][0].items()},
                                                       costante=V[i][1], fonte=V[i][2], moltiplicatore=str(y[i])) for i in usati]}
    if not verifica(clausole, cert):
        return None
    cert["commento"] = f"Farkas su cricche: {len(usati)} vincoli, {sum(len(V[i][0]) for i in usati)} termini"
    return cert


def verifica(clausole, cert):
    insieme = {tuple(sorted(c)) for c in clausole}
    tot = defaultdict(Fraction)
    costante = Fraction(0)
    for v in cert["vincoli"]:
        coef = {int(x): a for x, a in v["coefficienti"].items()}
        y = Fraction(v["moltiplicatore"])
        f = v["fonte"]
        if y < 0:
            return False
        if f["tipo"] == "almeno uno":
            c = clausole[f["clausola"]]
            if not all(l > 0 for l in c) or set(coef) != set(c) or any(a != 1 for a in coef.values()) or v["costante"] != 1:
                return False
        elif f["tipo"] == "al massimo uno":
            C = f["cricca"]
            if set(coef) != set(C) or any(a != -1 for a in coef.values()) or v["costante"] != -1:
                return False
            if not all(tuple(sorted((-a, -b))) in insieme for i, a in enumerate(C) for b in C[i + 1:]):
                return False
        else:
            return False
        for x, a in coef.items():
            tot[x] += y * a
        costante += y * v["costante"]
    return all(a <= 0 for a in tot.values()) and costante > 0


if __name__ == "__main__":
    v, c = leggi_cnf(sys.argv[1])
    cert = cerca(v, c)
    if cert is None:
        raise SystemExit("nessun certificato di Farkas su cricche")
    print(cert["commento"], "| verificato")
    if len(sys.argv) > 2:
        json.dump(cert, open(sys.argv[2], "w"))
