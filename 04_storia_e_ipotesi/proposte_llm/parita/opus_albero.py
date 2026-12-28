"""
Refutazione in risoluzione estesa di una formula di Tseitin (principio di parita')
con ALBERO BINARIO BILANCIATO sul bordo, invece che con una catena ricostruita.

Uso:  python opus_albero.py <input.cnf> <output.json>

Idea.  Gli m archi sono le foglie, in un ordine globale fissato, di un albero
binario bilanciato di profondita' d = ceil(log2 m).  Ogni foglia porta una
variabile che vale l'arco se l'arco sta nel bordo corrente, e la costante 0
altrimenti; ogni nodo interno e' definito come XOR dei suoi due figli.  La
radice vale quindi lo XOR del bordo.  Aggiungere un vertice al prefisso S
cambia l'appartenenza al bordo di esattamente 3 archi, cioe' tocca 3 soli
cammini foglia-radice: si ridefiniscono O(log m) nodi e tutti gli altri si
riusano.  Di qui la taglia O(n log m), indipendente dalla cutwidth.

Nessun SAT solver: ordine dei vertici fissato, lemmi generati per costruzione.
"""

import json
import sys
import itertools


# ----------------------------------------------------------------- parsing

def leggi(path):
    cls = []
    for line in open(path):
        line = line.strip()
        if not line or line[0] in "pc":
            continue
        lits = [int(x) for x in line.split() if x != "0"]
        if lits:
            cls.append(lits)
    groups = {}
    for c in cls:
        groups.setdefault(tuple(sorted(abs(l) for l in c)), []).append(c)
    verts = []
    for key in sorted(groups):
        g = groups[key]
        assert len(g) == 4, ("blocco non di 4 clausole", key)
        assert len(key) == 3, ("blocco non su 3 variabili", key)
        forb = set(tuple(0 if l > 0 else 1 for l in sorted(c, key=abs)) for c in g)
        ch = None
        for cand in (0, 1):
            if set(a for a in itertools.product((0, 1), repeat=3)
                   if sum(a) % 2 != cand) == forb:
                ch = cand
        assert ch is not None, ("blocco non e' un vincolo XOR", key)
        verts.append((list(key), ch))
    inc = {}
    for i, (k, _) in enumerate(verts):
        for e in k:
            inc.setdefault(e, []).append(i)
    for e, vs in inc.items():
        assert len(vs) == 2, ("la variabile %d non compare in 2 blocchi" % e, vs)
    return verts, sorted(inc), inc


# ------------------------------------------------------------------ albero

class Albero:
    """Albero binario bilanciato con `m` foglie, in ordine."""

    def __init__(self, m):
        self.left = []
        self.right = []
        self.parent = []
        self.leaf_of = {}
        self.root = self._build(0, m)
        self.postorder = []
        self._post(self.root)

    def _new(self, l, r):
        self.left.append(l)
        self.right.append(r)
        self.parent.append(None)
        i = len(self.left) - 1
        if l is not None:
            self.parent[l] = i
            self.parent[r] = i
        return i

    def _build(self, lo, hi):
        if hi - lo == 1:
            n = self._new(None, None)
            self.leaf_of[lo] = n
            return n
        mid = (lo + hi) // 2
        return self._new(self._build(lo, mid), self._build(mid, hi))

    def _post(self, n):
        if self.left[n] is not None:
            self._post(self.left[n])
            self._post(self.right[n])
        self.postorder.append(n)


# ----------------------------------------------------------------- builder

class Catena:
    def __init__(self, nvar):
        self.definizioni = []
        self.lemmi = []
        self.next = max(25, nvar + 1)

    def xor(self, a, b):
        v = self.next
        self.next += 1
        assert v > abs(a) and v > abs(b)
        self.definizioni.append({"nuova": v, "xor": [a, b]})
        return v

    def falso(self):
        v = self.next
        self.next += 1
        self.definizioni.append({"nuova": v, "or_di_and": [[1, -1]]})
        return v

    def lem(self, cl):
        self.lemmi.append(list(cl))

    def split(self, target, variabili):
        """2^k lemmi-caso su `variabili`, poi l'albero di merge fino a target."""
        k = len(variabili)
        for j in range(k, -1, -1):
            for bits in itertools.product((0, 1), repeat=j):
                self.lem(list(target) +
                         [(-v if b else v) for v, b in zip(variabili, bits)])

    def xor3(self, a, b, c):
        """Le 4 clausole che esprimono  a XOR b XOR c = 0."""
        out = []
        for sa, sb, sc in ((-1, 1, 1), (1, -1, 1), (1, 1, -1), (-1, -1, -1)):
            out.append([sa * a, sb * b, sc * c])
        return out


def costruisci(path_cnf, path_json):
    verts, archi, inc = leggi(path_cnf)
    n = len(verts)
    m = len(archi)
    nvar = max(archi)
    pos = {e: i for i, e in enumerate(archi)}       # ordine globale delle foglie

    T = Albero(m)
    C = Catena(nvar)

    # variabile costante 0 di servizio, con il suo lemma unitario
    F0 = C.falso()
    C.lem([-F0])

    # --- albero iniziale: bordo vuoto, tutte le foglie sono costanti 0 -------
    cur = [None] * len(T.left)
    for i in range(m):
        cur[T.leaf_of[i]] = C.falso()
    for nd in T.postorder:
        if T.left[nd] is not None:
            cur[nd] = C.xor(cur[T.left[nd]], cur[T.right[nd]])

    def azzera_albero():
        """Lemmi unitari bottom-up: ogni nodo dell'albero corrente vale 0.

        Attenzione: il checker non fa partire la propagazione dalle clausole
        unitarie gia' nel database (le puo' solo falsificare).  Quindi per un
        nodo interno N = A XOR B il lemma [-N] non segue direttamente da [-A]
        e [-B]: si passa per un case split sui due figli, dove i rami con un
        figlio messo a vero falsificano la sua unitaria.
        """
        for nd in T.postorder:
            N = cur[nd]
            if T.left[nd] is None:
                C.lem([-N])                     # foglia: costante 0, diretto
                continue
            A, B = cur[T.left[nd]], cur[T.right[nd]]
            C.split([-N], [A, B])               # 4 casi + 3 merge

    azzera_albero()                                  # da' [-radice], sigma_0 = 0

    bordo = set()
    sigma = 0

    # --------------------------------------------------------- un vertice ---
    for vi, (edges, carica) in enumerate(verts):
        radici = [cur[T.root]]
        for e in edges:
            # 1) la foglia cambia appartenenza al bordo
            foglia = T.leaf_of[pos[e]]
            vecchio = cur[foglia]
            if e in bordo:
                bordo.discard(e)
                nuovo = C.falso()
            else:
                bordo.add(e)
                nuovo = C.xor(e, F0)
            for cl in C.xor3(nuovo, vecchio, e):
                C.lem(cl)                             # RUP dalle definizioni
            cur[foglia] = nuovo

            # 2) risalita: per ogni antenato, N_nuovo XOR N_vecchio XOR e = 0
            nd = T.parent[foglia]
            while nd is not None:
                fratello = (cur[T.right[nd]] if T.left[nd] == foglia
                            else cur[T.left[nd]])
                p_vecchio = cur[nd]
                p_nuovo = C.xor(nuovo, fratello)
                for cl in C.xor3(p_nuovo, p_vecchio, e):
                    C.split(cl, [vecchio])            # case split sul figlio vecchio
                cur[nd] = p_nuovo
                foglia, vecchio, nuovo, nd = nd, p_vecchio, p_nuovo, T.parent[nd]

            radici.append(cur[T.root])

        # 3) avanzamento dell'invariante unitario sulla radice
        sigma ^= carica
        R = cur[T.root]
        C.split([R if sigma else -R], edges[:2])

    # --- bordo finale vuoto: l'albero vale 0, ma l'invariante dice sigma_n ---
    assert not bordo
    assert sigma == 1, "la somma delle cariche e' pari: la formula e' soddisfacibile"
    R = cur[T.root]
    azzera_albero()                     # bordo vuoto -> [-R], contro [R]
    # chiusura: dalle due clausole [R, a] / [R, -a] dell'ultimo passo (a e' il
    # primo arco dell'ultimo vertice) e da [-R] si ricavano due unitarie
    # complementari su una variabile ORIGINALE, poi la clausola vuota.
    a = verts[-1][0][0]
    C.lem([a])
    C.lem([-a])
    C.lem([])

    commento = (
        "Formula di Tseitin: %d blocchi di 4 clausole su 3 variabili (vertici di un "
        "grafo 3-regolare), %d variabili (archi), ogni arco in esattamente 2 blocchi. "
        "Ogni blocco impone XOR dei suoi 3 archi = carica; la somma delle cariche e' "
        "dispari, quindi sommando tutti i blocchi ogni arco compare due volte e si "
        "cancella: 0 = 1. La risoluzione normale non puo' fare questa somma globale. "
        "Costruzione ad ALBERO BILANCIATO: gli archi sono le foglie, in un ordine "
        "globale fissato, di un albero binario bilanciato di profondita' ceil(log2 m); "
        "ogni foglia porta l'arco se sta nel bordo del prefisso S corrente e la "
        "costante 0 altrimenti, e ogni nodo interno e' definito come XOR dei due figli, "
        "cosi' la radice vale lo XOR del bordo. L'invariante e' il lemma unitario "
        "radice = (somma delle cariche in S) mod 2. Aggiungere un vertice cambia "
        "l'appartenenza al bordo di esattamente 3 archi, cioe' tocca 3 soli cammini "
        "foglia-radice: si ridefiniscono O(log m) nodi e tutti gli altri si riusano. "
        "Per ogni nodo del cammino le 4 clausole di N_nuovo XOR N_vecchio XOR e = 0 si "
        "derivano per RUP con un case split su una sola variabile (il figlio vecchio); "
        "arrivati alla radice, l'invariante avanza con un case split su 2 archi soltanto "
        "(il terzo lo forza l'unit propagation dalle 4 clausole del vertice). La taglia "
        "e' quindi O(n log m) e NON dipende dalla cutwidth del grafo. All'ultimo vertice "
        "il bordo e' vuoto: i lemmi unitari bottom-up danno radice = 0, in contraddizione "
        "con l'invariante radice = 1, e segue la clausola vuota."
        % (n, m)
    )

    prop = {"commento": commento,
            "definizioni": C.definizioni,
            "lemmi": C.lemmi}
    with open(path_json, "w") as f:
        json.dump(prop, f, indent=0)
    d = max(1, (m - 1).bit_length())
    print("%s: n=%d m=%d profondita'=%d -> definizioni %d, lemmi %d"
          % (path_cnf.split("\\")[-1], n, m, d,
             len(C.definizioni), len(C.lemmi)))


if __name__ == "__main__":
    costruisci(sys.argv[1], sys.argv[2])
