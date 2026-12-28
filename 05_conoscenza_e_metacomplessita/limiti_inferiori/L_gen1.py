# L_gen1.py -- structured RUP proof that "all four inputs equal" (EQ4) has no
# circuit with 4 fan-in-2 gates.  No SAT solver is used.
#
# Ingredients (see the report for the argument in words):
#  (1) "difference calculus": for a pair of rows P=(t,t') and a gate g,
#      D_g(P) := v(g,t) XOR v(g,t').  General lemma, for every gate g and every
#      pair (j,k) it may read that contains no input on which t,t' differ:
#          s(g,j,k) & ~D_j & ~D_k  ->  ~D_g      ("no difference in, none out")
#      Used forward (no difference can appear) and backward (if the output
#      differs, the difference must come through the only input that can carry it).
#  (2) case analysis on the wiring of the LIVE part of the circuit, from the
#      output down (dead gates are never wired); a branch closes as soon as some
#      input cannot reach the output (difference calculus on rows 0 / e_x).
#  (3) on each surviving wiring, a short argument:
#      cut-2  : a live gate G reads inputs a,b and nobody else live reads them:
#               G would need 3 distinct values on rows ab=00,11,01 (pigeonhole)
#      cut-3  : S (3 inputs) reaches the output only through G, G does not see w:
#               odd cycle of "must differ / cannot differ" constraints on G
#      shape A/B : the two wirings where one input is read twice (see report)
import itertools, json, sys, collections

BASE = 'C:/Users/atat8/AppData/Local/Temp/claude/s/070223681904/scratchpad/circuiti/'
CNF = BASE + 'C1_tutti_uguali_4porte.cnf'
LEG = BASE + 'C1_tutti_uguali_4porte_legenda.json'
OUT = BASE + 'L_prova1.json'

def leggi_cnf(p):
    cl = []; nv = 0
    for line in open(p):
        if line.startswith('p'):
            nv = int(line.split()[2]); continue
        if line.startswith('c') or not line.strip(): continue
        x = [int(t) for t in line.split()]
        cl.append(x[:-1])
    return nv, cl

nv, CL = leggi_cnf(CNF)
leg = json.load(open(LEG))
TT = leg['tabella_di_verita']; N = leg['ingressi']; S = leg['porte']
GATES = list(range(N, N + S)); OUTG = GATES[-1]
SV, FV, VV = {}, {}, {}
for k, v in leg['legenda'].items():
    k = int(k)
    if v[0] == 's': SV[(v[1], v[2], v[3])] = k
    elif v[0] == 'f': FV[(v[1], v[2], v[3])] = k
    elif v[0] == 'v': VV[(v[1], v[2])] = k
ROWS = 1 << N
def bit(t, x): return (t >> x) & 1
PAIRS = {g: list(itertools.combinations(range(g), 2)) for g in GATES}

defs = []; lemmas = []
nxt = [nv + 1]
def newvar():
    v = nxt[0]; nxt[0] += 1; return v

# ---------------- difference calculus ----------------
DV = {}          # (P, g) -> var
dcalc_done = set()
cnt = collections.Counter()

def lit_eq(var, val):    # literal that is true iff var == val
    return var if val else -var

def D(P, g):
    return DV[(P, g)]

NEED = collections.defaultdict(set)   # P -> set of (g, pair) used
CUR_TOP = [None]
def ensure_P(P, only=None):
    """record that P is used at the current node (with its decided wiring);
    `only`: restrict to these gates"""
    P = (min(P), max(P)); t, u = P
    if P not in dcalc_done:
        dcalc_done.add(P)
    diff = [x for x in range(N) if bit(t, x) != bit(u, x)]
    for g, (j, k) in CUR_TOP[0].items():
        if only is not None and g not in only: continue
        if (j < N and j in diff) or (k < N and k in diff): continue
        NEED[P].add((g, (j, k)))

def emit_dcalc():
    out = []
    for P in sorted(NEED):
        t, u = P
        for g in GATES:
            d = newvar(); DV[(P, g)] = d
            defs.append({"nuova": d, "xor": [VV[(g, t)], VV[(g, u)]]})
    for P in sorted(NEED):
        t, u = P
        for g, (j, k) in sorted(NEED[P]):
            base = [-SV[(g, j, k)]] + [D(P, m) for m in (j, k) if m >= N] + [-D(P, g)]
            gv = [m for m in (j, k) if m >= N]
            for vals in itertools.product((0, 1), repeat=len(gv)):
                val = dict(zip(gv, vals))
                for m in (j, k):
                    if m < N: val[m] = bit(t, m)
                fv = FV[(g, val[j], val[k])]
                ctx = [-lit_eq(VV[(m, t)], val[m]) for m in gv]
                out.append(base + ctx + [-fv]); out.append(base + ctx + [fv]); out.append(base + ctx)
            if len(gv) == 2:
                for a in (0, 1): out.append(base + [-lit_eq(VV[(gv[0], t)], a)])
            if gv: out.append(base)
    cnt['dcalc'] = len(out)
    return out

# ---------------- wiring analysis helpers ----------------
def possible(top, k, P):
    """structural forward set of nodes that may differ on P
    (undecided gates < k are 'may differ')"""
    t, u = P
    poss = {x for x in range(N) if bit(t, x) != bit(u, x)}
    for g in GATES:
        if g in top:
            if poss & set(top[g]): poss.add(g)
        elif g < k: poss.add(g)
    return poss

def reach_closed(top, k):
    for x in range(N):
        P = (0, 1 << x)
        if OUTG not in possible(top, k, P): return P
    return None

def back_unique(top, P, G):
    """True if backward propagation from the output reaches G through nodes
    with a single possibly-differing input (so D_G(P)=1 by unit propagation)"""
    poss = possible(top, -1, P)
    m = OUTG
    while m != G:
        if m < N or m not in top: return False
        c = [z for z in top[m] if z in poss]
        if len(c) != 1: return False
        m = c[0]
    return True

def forced(top, k, P, G):
    """backward chain from the output to G, each decided node having exactly one
    possibly-differing input (undecided gates < k count as possibly differing)"""
    poss = possible(top, k, P)
    m = OUTG
    while m != G:
        if m < N or m not in top: return False
        c = [z for z in top[m] if z in poss]
        if len(c) != 1: return False
        m = c[0]
    return True

def chain(top, k, P, G):
    poss = possible(top, k, P); m = OUTG; out = []
    while m != G:
        out.append(m); m = [z for z in top[m] if z in poss][0]
    return out

def cone(top, G):
    C = {G}; V = set()
    for g in sorted(top, reverse=True):
        if g in C:
            for z in top[g]:
                (V if z < N else C).add(z)
    return C, V

def reach_avoid(top, x, G):
    R = {x}
    for g in sorted(top):
        if g == G: continue
        if R & set(top[g]): R.add(g)
    return OUTG in R

# ---------------- leaf arguments ----------------
def emit_split(prefix, splits, closer=None):
    """lemmas for a binary case tree over the literals in `splits` (list of vars);
    every leaf must close by unit propagation; then merge."""
    def rec(ctx, i):
        if i == len(splits):
            lemmas.append(prefix + ctx); return
        v = splits[i]
        rec(ctx + [-v], i + 1); rec(ctx + [v], i + 1)
        lemmas.append(prefix + ctx)
    rec([], 0)
    lemmas.pop()   # the root (= prefix) is emitted by the caller

def leaf_argument(top, prefix):
    live = sorted(top)
    readers = collections.defaultdict(list)
    for g in live:
        for z in top[g]: readers[z].append(g)
    # cut-2
    for G in live:
        a, b = top[G]
        if a < N and b < N and readers[a] == [G] and readers[b] == [G]:
            P1 = (0, (1 << a) | (1 << b)); P2 = (0, 1 << b); P3 = (ROWS - 1, ROWS - 1 - (1 << a))
            if all(back_unique(top, P, G) for P in (P1, P2, P3)):
                for P in (P1, P2, P3): ensure_P(P)
                emit_split(prefix, [FV[(G, 0, 0)]]); return 'cut2'
            else:
                for P in (P1, P2, P3): ensure_P(P)
                g00, g11, g01 = FV[(G, 0, 0)], FV[(G, 1, 1)], FV[(G, 0, 1)]
                for a_ in (0, 1):
                    for b_ in (0, 1):
                        ctx = [-lit_eq(g00, a_), -lit_eq(g11, b_)]
                        if a_ == b_: lemmas.append(prefix + ctx)
                        else: emit_split(prefix + ctx, [g01]); lemmas.append(prefix + ctx)
                    lemmas.append(prefix + [-lit_eq(g00, a_)])
                return 'cut2f'
    # cut-3
    for G in live:
        if G == OUTG: continue
        C, V = cone(top, G)
        if len(V) == 3 and not any(reach_avoid(top, x, G) for x in V):
            w = [x for x in range(N) if x not in V][0]
            s_ = min(V)
            es, ew, F = 1 << s_, 1 << w, ROWS - 1
            Ps = [(0, es), (es, es | ew), (es | ew, F), (F - ew, F), (0, F - ew)]
            for P in Ps: ensure_P(P)
            ones = [(0, es), (es | ew, F), (0, F - ew)]
            if all(back_unique(top, P, G) for P in ones):
                emit_split(prefix, [VV[(G, 0)]]); return 'cut3'
            rows = [0, es, es | ew, F, F - ew]
            emit_split(prefix, [VV[(G, r)] for r in rows]); return 'cut3f'
    # shapes with one input read twice
    if len(live) == 4:
        r = OUTG; A, B = top[r]
        # shape B: r = (x, q3), q3=(c,q2), q2=(b,q1), q1=(x,a)
        if A < N and B >= N:
            x, q3 = A, B
            c, q2 = top[q3]
            if c < N and q2 >= N:
                b, q1 = top[q2]
                if b < N and q1 >= N and x in top[q1]:
                    a = [z for z in top[q1] if z != x][0]
                    if a < N:
                        F = ROWS - 1
                        for P in [(0, 1 << a), (F, F - (1 << a)), (0, 1 << c), (1 << c, (1 << c) | (1 << x)),
                                  ((1 << c) | (1 << x), F), (F - (1 << x), F), (0, F - (1 << x)),
                                  (0, (1 << x) | (1 << a))]:
                            ensure_P(P)
                        c1 = FV[(q1, 0, 0)]; d1 = FV[(q1, 1, 1)]
                        # case tree: c1, d1; if c1!=d1 split p; if equal split p,y
                        p = VV[(q3, 0)]; y = VV[(q2, 0)]
                        for cv in (0, 1):
                            for dv in (0, 1):
                                ctx = [-lit_eq(c1, cv), -lit_eq(d1, dv)]
                                if cv != dv:
                                    emit_split(prefix + ctx, [p]); lemmas.append(prefix + ctx)
                                else:
                                    emit_split(prefix + ctx, [p, y]); lemmas.append(prefix + ctx)
                            lemmas.append(prefix + [-lit_eq(c1, cv)])
                        return 'shapeB'
        # shape A: r = (l2, q1) (either order); l2 = (a2, l1); l1 = (x, a1); q1 = (x, b)
        if A >= N and B >= N:
            for l2, q1 in ((A, B), (B, A)):
                a2, l1 = top[l2]
                if not (a2 < N and l1 >= N): continue
                if not (top[l1][0] < N and top[l1][1] < N and top[q1][0] < N and top[q1][1] < N): continue
                xs = set(top[l1]) & set(top[q1])
                if len(xs) != 1: continue
                x = xs.pop(); a1 = [z for z in top[l1] if z != x][0]; b = [z for z in top[q1] if z != x][0]
                F = ROWS - 1
                for P in [(0, 1 << a1), (F, F - (1 << a1)), (0, 1 << b), (F, F - (1 << b)),
                          (0, (1 << x) | (1 << a1)), (0, F - (1 << a2)), (0, 1 << x), (0, (1 << x) | (1 << b))]:
                    ensure_P(P)
                emit_split(prefix, [FV[(l1, 0, 0)], FV[(l1, 1, 1)], FV[(q1, 0, 0)]])
                return 'shapeA'
    return None

# ---------------- wiring tree ----------------
stats = collections.Counter()
unhandled = []

def rec(top, k):
    CUR_TOP[0] = top
    prefix = [-SV[(g,) + top[g]] for g in sorted(top, reverse=True)]
    Pc = reach_closed(top, k)
    if Pc:
        ensure_P(Pc, only=[g for g in top if g not in possible(top, k, Pc)])
        stats['closed'] += 1
        if prefix: lemmas.append(prefix)
        return
    g = k - 1
    while g >= N:
        if g == OUTG or any(g in top[i] for i in top): break
        g -= 1
    if g < N:
        kind = leaf_argument(top, prefix)
        stats[kind] += 1
        if kind is None: unhandled.append(dict(top))
        lemmas.append(prefix)
        return
    for p in PAIRS[g]:
        t = dict(top); t[g] = p
        if p[0] < N and p[1] < N:
            auto = None
            for x in range(N):
                if x in p: continue
                P = (0, 1 << x)
                if forced(top, g + 1, P, g): auto = P; break
            if auto:
                pz = possible(top, g + 1, auto)
                CUR_TOP[0] = t; ensure_P(auto, only=[h for h in top if h not in pz] + chain(top, g + 1, auto, g) + [g]); CUR_TOP[0] = top
                stats['auto'] += 1
                continue
        rec(t, g)
    CUR_TOP[0] = top
    lemmas.append(prefix)

rec({}, OUTG + 1)
tree = lemmas
dl = emit_dcalc()
for l in dl:   # D-variables were created after the tree: tree lemmas reference DV only via UP, fine
    pass
lemmas = dl + tree
print(stats, 'unhandled', len(unhandled), unhandled[:5])
print('defs', len(defs), 'lemmas', len(lemmas), 'dcalc', cnt['dcalc'], 'P', len(dcalc_done))
json.dump({"commento": "EQ4, 4 porte: calcolo delle differenze tra righe + analisi del cablaggio vivo + argomenti di taglio (vedi L_gen1.py)",
           "definizioni": defs, "lemmi": lemmas}, open(OUT, 'w'))
if '-v' in sys.argv:
    for P in sorted(NEED):
        c = sum({0:3,1:7,2:15}[sum(1 for m in pr if m>=N)] for g,pr in NEED[P])
        print(P, bin(P[0]^P[1]).count('1'), len(NEED[P]), c)
