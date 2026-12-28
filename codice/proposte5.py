"""Otto famiglie CNF candidate a essere difficili. Ogni funzione: n -> (variabili, clausole)."""
import itertools
import random


# ---------- utilita' ----------
class _Nuovo:
    def __init__(self, base=0):
        self.n = base
        self.cl = []

    def var(self):
        self.n += 1
        return self.n

    def xor3(self, a, b, c):  # s = a^b^c
        s = self.var()
        for m in range(8):
            va, vb, vc = m & 1, (m >> 1) & 1, (m >> 2) & 1
            vs = va ^ vb ^ vc
            self.cl.append([-a if va else a, -b if vb else b, -c if vc else c,
                            s if vs else -s])
        return s

    def maj(self, a, b, c):
        r = self.var()
        for m in range(8):
            va, vb, vc = m & 1, (m >> 1) & 1, (m >> 2) & 1
            vr = 1 if va + vb + vc >= 2 else 0
            self.cl.append([-a if va else a, -b if vb else b, -c if vc else c,
                            r if vr else -r])
        return r

    def xor2(self, a, b):
        s = self.var()
        for va in (0, 1):
            for vb in (0, 1):
                vs = va ^ vb
                self.cl.append([-a if va else a, -b if vb else b, s if vs else -s])
        return s

    def and2(self, a, b):
        r = self.var()
        self.cl += [[-r, a], [-r, b], [r, -a, -b]]
        return r

    def comprimi(self, colonne, uscita_bits):
        """colonne[w] = lista di letterali di peso 2^w. Restituisce i bit del totale
        (letterali) per w < uscita_bits; i riporti oltre vengono forzati a 0."""
        colonne = [list(c) for c in colonne] + [[] for _ in range(uscita_bits + 2)]
        out = []
        w = 0
        while w < len(colonne):
            c = colonne[w]
            while len(c) >= 3:
                a, b, d = c.pop(), c.pop(), c.pop()
                c.insert(0, self.xor3(a, b, d))
                colonne[w + 1].append(self.maj(a, b, d)) if w + 1 < len(colonne) else None
            if len(c) == 2:
                a, b = c.pop(), c.pop()
                c.insert(0, self.xor2(a, b))
                if w + 1 < len(colonne):
                    colonne[w + 1].append(self.and2(a, b))
            out.append(c[0] if c else None)
            w += 1
        return out


def _regolare(nodi, grado, rng):
    while True:
        est = [v for v in range(nodi) for _ in range(grado)]
        rng.shuffle(est)
        archi = set()
        ok = True
        for i in range(0, len(est), 2):
            a, b = sorted((est[i], est[i + 1]))
            if a == b or (a, b) in archi:
                ok = False
                break
            archi.add((a, b))
        if not ok:
            continue
        vic = {v: [] for v in range(nodi)}
        for a, b in archi:
            vic[a].append(b)
            vic[b].append(a)
        vis, st = {0}, [0]
        while st:
            for w in vic[st.pop()]:
                if w not in vis:
                    vis.add(w)
                    st.append(w)
        if len(vis) == nodi:
            return sorted(archi)


# ---------- 1. Tseitin grado 4 ----------
def tseitin_grado4(n):
    """Tseitin su grafo casuale 4-regolare con n nodi (archi = 2n variabili), carica dispari
    su un nodo. UNSAT. Previsione: piu' difficile del grado 3 a parita' di variabili
    (larghezza di risoluzione ~ espansione; i solver CDCL non fanno Gauss); 8 clausole/nodo."""
    rng = random.Random(1000 + n)
    archi = _regolare(n, 4, rng)
    cl = []
    for v in range(n):
        vs = [i + 1 for i, e in enumerate(archi) if v in e]
        r = 1 if v == 0 else 0
        for m in range(16):
            val = [(m >> k) & 1 for k in range(4)]
            if sum(val) % 2 != r:
                cl.append([-x if b else x for x, b in zip(vs, val)])
    return len(archi), cl


# ---------- 2. Counting mod 3 ----------
def conteggio_mod3(n):
    """Count_3: n punti (n non multiplo di 3) da partizionare in triple; var = tripla scelta.
    Ogni punto in esattamente una tripla. UNSAT. Previsione: difficile per risoluzione
    (richiede grado/larghezza alti) e anche per CP-SAT: la rilassazione LP e' frazionaria-
    mente soddisfacibile (ogni tripla a peso 3/C(n-1,2)... ) quindi niente aiuto dal LP."""
    triple = list(itertools.combinations(range(n), 3))
    idx = {t: i + 1 for i, t in enumerate(triple)}
    cl = []
    for p in range(n):
        con = [idx[t] for t in triple if p in t]
        cl.append(con)
        for a, b in itertools.combinations(con, 2):
            cl.append([-a, -b])
    return len(triple), cl


# ---------- 3. PHP su grafo bipartito sparso ----------
def cassetti_sparsi(n):
    """n+1 piccioni, n cassetti, ogni piccione ammesso in 4 cassetti casuali; al massimo un
    piccione per cassetto; ogni piccione in >=1 cassetto ammesso. UNSAT quasi certamente
    (Hall violato). Previsione: difficile per CDCL (espansori => larghezza lineare), meno
    di PHP completo in numero di variabili (4(n+1) var), ma CP-SAT lo risolve col LP."""
    rng = random.Random(2000 + n)
    cl = []
    var = {}
    k = 0
    for p in range(n + 1):
        for c in rng.sample(range(n), 4):
            k += 1
            var[(p, c)] = k
        cl.append([var[(p, c)] for c in range(n) if (p, c) in var])
    for c in range(n):
        ps = [var[(p, c)] for p in range(n + 1) if (p, c) in var]
        for a, b in itertools.combinations(ps, 2):
            cl.append([-a, -b])
    return k, cl


# ---------- 4. 4-SAT casuale alla soglia ----------
def casuale_4sat(n):
    """4-SAT casuale con rapporto 9.9 (soglia ~9.93). Mix SAT/UNSAT. Previsione: a pari
    variabili molto piu' difficile del 3-SAT a 4.26 (alberi di risoluzione 2^(c*n) con c
    maggiore); le istanze UNSAT dominano il costo."""
    rng = random.Random(3000 + n)
    cl = []
    for _ in range(round(9.9 * n)):
        vs = rng.sample(range(1, n + 1), 4)
        cl.append([v if rng.random() < .5 else -v for v in vs])
    return n, cl


# ---------- 5. Fattorizzazione di un primo (UNSAT) ----------
def _primo_sotto(m):
    def e_primo(x):
        if x < 2:
            return False
        i = 2
        while i * i <= x:
            if x % i == 0:
                return False
            i += 1
        return True
    while not e_primo(m):
        m -= 1
    return m


def fattorizza_primo(n):
    """a*b = P con a,b di n bit, a,b >= 2 (qualche bit alto della parte >=2 acceso), P primo
    di circa 2n bit. UNSAT. Previsione: costo cresce ~ esponenziale (circuito moltiplicatore:
    nessuna struttura che la risoluzione sfrutti); con n=6 gia' decine di migliaia di
    conflitti. Il circuito e' sbilanciato in XOR/MAJ."""
    P = _primo_sotto(2 ** (2 * n) - 1)
    g = _Nuovo(2 * n)
    a = list(range(1, n + 1))
    b = list(range(n + 1, 2 * n + 1))
    colonne = [[] for _ in range(2 * n + 2)]
    for i in range(n):
        for j in range(n):
            colonne[i + j].append(g.and2(a[i], b[j]))
    bits = g.comprimi(colonne, 2 * n)
    for w, l in enumerate(bits):
        want = (P >> w) & 1
        if l is None:
            if want:
                g.cl.append([])  # impossibile, non accade con P < 2^(2n)
            continue
        g.cl.append([l if want else -l])
    g.cl.append(a[1:])   # a >= 2
    g.cl.append(b[1:])   # b >= 2
    g.cl = [c for c in g.cl if c]
    return g.n, g.cl


# ---------- 6. Subset sum ----------
def somma_sottoinsieme(n):
    """n numeri casuali di n bit, somma dei selezionati = bersaglio casuale (meta' del totale
    +- rumore). Densita' ~1 => regione dura. Verificato UNSAT per n=8,10,12 (bersaglio non
    raggiungibile). Previsione: costo esponenziale in n:
    gli addizionatori nascondono la struttura ai solver clausali."""
    rng = random.Random(4000 + n)
    nums = [rng.randrange(2 ** (n - 1), 2 ** n) for _ in range(n)]
    tot = sum(nums)
    T = tot // 2 + rng.randrange(-2 ** (n - 3), 2 ** (n - 3))
    g = _Nuovo(n)
    x = list(range(1, n + 1))
    nb = tot.bit_length()
    colonne = [[] for _ in range(nb + 2)]
    for i, v in enumerate(nums):
        for w in range(n):
            if v >> w & 1:
                colonne[w].append(x[i])
    bits = g.comprimi(colonne, nb)
    for w in range(nb):
        want = (T >> w) & 1
        l = bits[w] if w < len(bits) else None
        if l is None:
            if want:
                g.cl.append([])
            continue
        g.cl.append([l if want else -l])
    g.cl = [c for c in g.cl if c]
    return g.n, g.cl


# ---------- 7. Ramsey R(4,4) ----------
def ramsey44(n):
    """Colorazione 2-colori degli archi di K_n senza K4 monocromatico. SAT per n<=17
    (unica soluzione a 17: Paley), UNSAT per n>=18. Previsione: n=16,17 durissimi
    (simmetrie enormi, soluzioni rarissime); n=17 ha 136 var, 4760 clausole."""
    idx = {}
    for e in itertools.combinations(range(n), 2):
        idx[e] = len(idx) + 1
    cl = []
    for q in itertools.combinations(range(n), 4):
        es = [idx[e] for e in itertools.combinations(q, 2)]
        cl.append(es)
        cl.append([-e for e in es])
    return len(idx), cl


# ---------- 8. XOR misto a clausole ----------
def xor_misto(n):
    """0.85*n equazioni XOR a 3 variabili casuali (sotto soglia: da sole SAT, ma un sistema
    lineare ridondante) + 3*n clausole 3-SAT casuali. Un solver clausale non fa Gauss,
    il solo CP-SAT non ha XOR nativi. Previsione: mix SAT/UNSAT, costo esponenziale nel
    punto in cui XOR e clausole interagiscono."""
    rng = random.Random(5000 + n)
    cl = []
    for _ in range(int(0.85 * n)):
        vs = rng.sample(range(1, n + 1), 3)
        r = rng.randrange(2)
        for m in range(8):
            val = [(m >> k) & 1 for k in range(3)]
            if sum(val) % 2 != r:
                cl.append([-x if b else x for x, b in zip(vs, val)])
    for _ in range(3 * n):
        vs = rng.sample(range(1, n + 1), 3)
        cl.append([v if rng.random() < .5 else -v for v in vs])
    return n, cl


FAMIGLIE = [
    ("Tseitin grado 4", tseitin_grado4, [16, 24, 32, 40, 48]),
    ("Counting mod 3", conteggio_mod3, [4, 5, 7, 8]),
    ("PHP sparso (grado 4)", cassetti_sparsi, [20, 30, 36]),
    ("4-SAT casuale 9.9", casuale_4sat, [40, 50, 60, 70, 80]),
    ("Fattorizzazione di un primo", fattorizza_primo, [4, 5, 6, 7]),
    ("Subset sum", somma_sottoinsieme, [8, 10, 12]),
    ("Ramsey R(4,4)", ramsey44, [14, 15, 16, 17]),
    ("XOR + 3-SAT", xor_misto, [40, 60, 80, 100]),
]

if __name__ == "__main__":
    for nome, f, ns in FAMIGLIE:
        for n in ns:
            v, cl = f(n)
            assert all(c and all(isinstance(l, int) and l != 0 and abs(l) <= v for l in c)
                       for c in cl), (nome, n)
            print(f"{nome:30s} n={n:3d} var={v:4d} clausole={len(cl)}")
