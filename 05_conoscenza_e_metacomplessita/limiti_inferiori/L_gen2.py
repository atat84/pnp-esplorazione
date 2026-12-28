# L_gen2.py -- generic version of the structured proof, for any truth table
# (used for C2 = random function, 5 gates; also runs on C1 for comparison).
# No SAT solver.  Arguments used:
#   * difference calculus on pairs of rows (D_g(P) = v(g,t) xor v(g,u)), flow lemma
#       s(g,j,k) & ~D_j & ~D_k -> ~D_g
#   * case analysis on the wiring of the live part of the circuit, top-down;
#     a branch closes when some input can no longer reach the output
#   * on each wiring: "cut / odd cycle" argument at one gate G: for pairs of rows
#     whose differing inputs reach the output only through G and whose outputs
#     differ, G must differ (edge 1); for pairs whose differing inputs do not
#     reach G, G cannot differ (edge 0).  An odd cycle of such constraints is a
#     contradiction (G is a single bit: it cannot separate 3 classes).
#   * if no gate has an odd cycle, the truth table of the lowest unresolved
#     gate is split into its 14 non-constant cases ("gate type"), and the cut
#     argument is retried with that knowledge.  This last part is case
#     enumeration, not structure (see report).
import itertools, json, sys, collections

BASE = 'C:/Users/atat8/AppData/Local/Temp/claude/s/070223681904/scratchpad/circuiti/'
NAME = sys.argv[1] if len(sys.argv) > 1 else 'C2_casuale_5porte'
CNF = BASE + NAME + '.cnf'; LEG = BASE + NAME + '_legenda.json'
OUT = BASE + ('L_prova2.json' if NAME.startswith('C2') else 'L_prova1_generico.json')

def leggi_cnf(p):
    cl = []; nv = 0
    for line in open(p):
        if line.startswith('p'): nv = int(line.split()[2]); continue
        x = [int(t) for t in line.split()]
        if x: cl.append(x[:-1])
    return nv, cl
nv, CL = leggi_cnf(CNF)
leg = json.load(open(LEG))
TT = [int(c) for c in leg['tabella_di_verita']]; N = leg['ingressi']; S = leg['porte']
GATES = list(range(N, N + S)); OUTG = GATES[-1]; ROWS = 1 << N
SV, FV, VV = {}, {}, {}
for k, v in leg['legenda'].items():
    k = int(k)
    {'s': SV, 'f': FV, 'v': VV}[v[0]][tuple(v[1:])] = k
def bit(t, x): return (t >> x) & 1
PAIRS = {g: list(itertools.combinations(range(g), 2)) for g in GATES}
def lit_eq(var, val): return var if val else -var

lemmas = []; defs = []; nxt = [nv + 1]
NEED = collections.defaultdict(set)
stats = collections.Counter()

def use(P, top):
    t, u = P
    for g, (j, k) in top.items():
        if (j < N and bit(t ^ u, j)) or (k < N and bit(t ^ u, k)): continue
        NEED[P].add((g, (j, k)))

# reach pairs: for every input x a pair of rows differing only in x, outputs differ
REACH = []
for x in range(N):
    t = min(t for t in range(ROWS) if TT[t] != TT[t ^ (1 << x)])
    REACH.append((min(t, t ^ (1 << x)), max(t, t ^ (1 << x))))

def status(P, top, k, known, override=None):
    """forward D-status of every node: 0 = surely equal, 1 = surely differs, None = may differ"""
    t, u = P; st = {}
    for x in range(N): st[x] = bit(t ^ u, x)
    for g in GATES:
        if override and g in override: st[g] = override[g]
        elif g in known and known[g][t] is not None and known[g][u] is not None:
            st[g] = int(known[g][t] != known[g][u])
        elif g in top:
            a, b = (st[z] for z in top[g])
            st[g] = 0 if (a == 0 and b == 0) else None
        else: st[g] = None
    return st

def forced(P, top, k, known, G):
    st = status(P, top, k, known); m = OUTG
    while m != G:
        if m not in top: return False
        c = [z for z in top[m] if st[z] != 0]
        if len(c) != 1: return False
        m = c[0]
    return True

# ---------------- odd cycles ----------------
POOL = set(REACH)
def edges_at(G, top, known):
    E = []
    for t in range(ROWS):
        for u in range(t + 1, ROWS):
            P = (t, u)
            st = status(P, top, 0, known)
            if st[G] == 0: E.append((t, u, 0)); continue
            if st[G] is None and TT[t] != TT[u]:
                if status(P, top, 0, known, {G: 0})[OUTG] == 0: E.append((t, u, 1))
    return E

def find_cycle(G, top, known):
    E = edges_at(G, top, known)
    adj = collections.defaultdict(list)
    for t, u, w in E: adj[t].append((u, w)); adj[u].append((t, w))
    best = None
    for root in range(ROWS):
        col = {root: 0}; par = {root: None}; dq = collections.deque([root]); found = None
        while dq and not found:
            a = dq.popleft()
            for b, w in adj[a]:
                if b not in col:
                    col[b] = col[a] ^ w; par[b] = (a, w); dq.append(b)
                elif col[b] != col[a] ^ w:
                    found = (a, b, w); break
        if not found: continue
        a, b, w = found
        def path(z):
            p = [z]
            while par[p[-1]]: p.append(par[p[-1]][0])
            return p
        pa, pb = path(a), path(b)
        sa = set(pa)
        lca = next(z for z in pb if z in sa)
        cyc = pa[:pa.index(lca) + 1] + list(reversed(pb[:pb.index(lca)]))   # a ... lca ... b
        # edges along cyc and closing edge b-a
        wmap = {}
        for t, u, ww in E: wmap[(t, u)] = ww; wmap[(u, t)] = ww
        ed = [(cyc[i], cyc[i + 1], wmap[(cyc[i], cyc[i + 1])]) for i in range(len(cyc) - 1)] + [(cyc[-1], cyc[0], wmap[(cyc[-1], cyc[0])])]
        if sum(e[2] for e in ed) % 2 == 0: continue
        newP = len({(min(x, y), max(x, y)) for x, y, _ in ed} - POOL)
        nonf = sum(1 for x, y, ww in ed if ww == 1 and not forced((min(x, y), max(x, y)), top, 0, known, G))
        cost = (newP * 6 + nonf * 2 + len(ed))
        if best is None or cost < best[0]: best = (cost, cyc, ed)
    return best

def emit_cycle(G, top, known, prefix, cyc, ed):
    for x, y, w in ed:
        P = (min(x, y), max(x, y)); POOL.add(P); use(P, top)
    def walk(ctx, i, cur):
        if i == len(ed) - 1:
            lemmas.append(ctx); return
        x, y, w = ed[i]
        P = (min(x, y), max(x, y))
        if w == 0 or forced(P, top, 0, known, G):
            walk(ctx, i + 1, cur ^ w); return
        nxtv = VV[(G, y)]
        walk(ctx + [-lit_eq(nxtv, cur ^ 1)], i + 1, cur ^ 1)    # the consistent branch
        lemmas.append(ctx + [-lit_eq(nxtv, cur)])               # equal values: closes
        lemmas.append(ctx)
    r0 = VV[(G, cyc[0])]
    for v0 in (0, 1):
        walk(prefix + [-lit_eq(r0, v0)], 0, v0)
    # caller appends prefix

KEYS = [(0, 0), (0, 1), (1, 0), (1, 1)]
def compute_known(top, FB):
    known = {}
    for g in sorted(FB):
        j, k = top[g]
        if any(z >= N and (z not in known or None in known[z]) for z in (j, k)): continue
        def val(z, t): return bit(t, z) if z < N else known[z][t]
        known[g] = tuple(FB[g].get((val(j, t), val(k, t))) for t in range(ROWS))
    return known

def solve(top, FB, prefix):
    known = compute_known(top, FB)
    depth = sum(len(v) for v in FB.values())
    if OUTG in known and any(known[OUTG][t] is not None and known[OUTG][t] != TT[t] for t in range(ROWS)):
        lemmas.append(prefix); stats['values'] += 1; return
    # direct forward contradiction on some pair of rows?
    for P in sorted(POOL) + [(t, u) for t in range(ROWS) for u in range(t + 1, ROWS) if (t, u) not in POOL]:
        if TT[P[0]] != TT[P[1]] and status(P, top, 0, known)[OUTG] == 0:
            POOL.add(P); use(P, top); lemmas.append(prefix); stats['forward'] += 1; return
    best = None
    for G in sorted(top):
        if G in FB or G == OUTG: continue
        c = find_cycle(G, top, known)
        if c and (best is None or c[0] < best[0][0]): best = (c, G)
    if best:
        (cost, cyc, ed), G = best
        emit_cycle(G, top, known, prefix, cyc, ed); lemmas.append(prefix)
        stats['cycle_after_%d_bits' % depth] += 1; return
    # split one more bit of the truth table of the lowest gate whose inputs are known
    g = min(h for h in top if len(FB.get(h, {})) < 4 and all(z < N or (z in known and None not in known[z]) for z in top[h]))
    key = next(kk for kk in KEYS if kk not in FB.get(g, {}))
    stats['split'] += 1
    v = FV[(g,) + key]
    for a_ in (0, 1):
        FB2 = {h: dict(d) for h, d in FB.items()}; FB2.setdefault(g, {})[key] = a_
        ctx = prefix + [-lit_eq(v, a_)]
        if len(FB2[g]) == 4 and len(set(FB2[g].values())) == 1:
            lemmas.append(ctx); stats['constant'] += 1   # constant gate: excluded by the encoding
        else:
            solve(top, FB2, ctx)
    lemmas.append(prefix)

# ---------------- wiring tree ----------------
def reach_closed(top, k):
    for P in REACH:
        st = status(P, top, k, {})
        # undecided gates (< k) may differ; gates >= k not in top are dead: never read
        if st[OUTG] == 0: return P
    return None

def status_tree(P, top, k):
    t, u = P; st = {}
    for x in range(N): st[x] = bit(t ^ u, x)
    for g in GATES:
        if g in top:
            a, b = (st[z] for z in top[g]); st[g] = 0 if (a == 0 and b == 0) else None
        elif g < k: st[g] = None
        else: st[g] = 0      # dead gate: not read by any live gate
    return st

def forced_tree(P, top, k, G):
    st = status_tree(P, top, k); m = OUTG
    while m != G:
        if m not in top: return False
        c = [z for z in top[m] if st[z] != 0]
        if len(c) != 1: return False
        m = c[0]
    return True

def rec(top, k):
    prefix = [-SV[(g,) + top[g]] for g in sorted(top, reverse=True)]
    for P in REACH:
        if status_tree(P, top, k)[OUTG] == 0:
            use(P, top); stats['closed'] += 1
            if prefix: lemmas.append(prefix)
            return
    g = k - 1
    while g >= N:
        if g == OUTG or any(g in top[i] for i in top): break
        g -= 1
    if g < N:
        stats['leaf'] += 1
        solve(top, {}, prefix)
        return
    for p in PAIRS[g]:
        t = dict(top); t[g] = p
        if p[0] < N and p[1] < N:
            auto = None
            for P in REACH:
                if bit(P[0] ^ P[1], p[0]) or bit(P[0] ^ P[1], p[1]): continue
                if forced_tree(P, top, g + 1, g): auto = P; break
            if auto:
                use(auto, t); stats['auto'] += 1; continue
        rec(t, g)
    lemmas.append(prefix)

rec({}, OUTG + 1)
tree = lemmas; lemmas = []
DV = {}
for P in sorted(NEED):
    for g in GATES:
        d = nxt[0]; nxt[0] += 1; DV[(P, g)] = d
        defs.append({"nuova": d, "xor": [VV[(g, P[0])], VV[(g, P[1])]]})
for P in sorted(NEED):
    t, u = P
    for g, (j, k) in sorted(NEED[P]):
        base = [-SV[(g, j, k)]] + [DV[(P, m)] for m in (j, k) if m >= N] + [-DV[(P, g)]]
        gv = [m for m in (j, k) if m >= N]
        for vals in itertools.product((0, 1), repeat=len(gv)):
            val = dict(zip(gv, vals))
            for m in (j, k):
                if m < N: val[m] = bit(t, m)
            fv = FV[(g, val[j], val[k])]
            ctx = [-lit_eq(VV[(m, t)], val[m]) for m in gv]
            lemmas += [base + ctx + [-fv], base + ctx + [fv], base + ctx]
        if len(gv) == 2:
            for a in (0, 1): lemmas.append(base + [-lit_eq(VV[(gv[0], t)], a)])
        if gv: lemmas.append(base)
nd = len(lemmas)
lemmas += tree
print(NAME, dict(stats))
print('defs', len(defs), 'lemmas', len(lemmas), 'dcalc', nd, 'tree+leaves', len(tree), 'P', len(NEED))
json.dump({"commento": "generico: calcolo delle differenze + cablaggio vivo + cicli dispari (tagli) + casi sul tipo di porta (vedi L_gen2.py)",
           "definizioni": defs, "lemmi": lemmas}, open(OUT, 'w'))
