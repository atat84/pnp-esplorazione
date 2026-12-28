"""Generator of extended-resolution refutations for (graph / sparse) pigeonhole formulas.
Usage: python B_gen.py <input.cnf> <output.json>
Structure recognized: long clauses = pigeons (disjoint "at least one" clauses), binary negative
clauses = conflict graph whose connected components must be cliques = holes.
Proof: Cook-style ER reduction PHP(m+1 -> m) to PHP(m -> m-1), repeated down to 1 pigeon / 0 holes."""
import sys, json, collections

def read(fn):
    nv = 0; cl = []
    for line in open(fn):
        s = line.split()
        if not s or s[0] == 'c': continue
        if s[0] == 'p': nv = int(s[2]); continue
        l = [int(x) for x in s][:-1]
        cl.append(l)
    return nv, cl

def main(inp, out):
    nv, cl = read(inp)
    pig = [c for c in cl if len(c) > 2 or (c and all(x > 0 for x in c))]
    bins = [c for c in cl if c not in pig]
    assert all(len(c) == 2 and c[0] < 0 and c[1] < 0 for c in bins), "unexpected clause shape"
    assert all(x > 0 for c in pig for x in c), "pigeon clauses must be positive"
    adj = collections.defaultdict(set)
    allv = set(x for c in pig for x in c)
    for a, b in bins:
        adj[-a].add(-b); adj[-b].add(-a)
        allv |= {-a, -b}
    # holes = connected components of conflict graph
    hole_of = {}; holes = []
    for v in sorted(allv):
        if v in hole_of: continue
        comp = []; st = [v]; hole_of[v] = len(holes)
        while st:
            u = st.pop(); comp.append(u)
            for w in adj[u]:
                if w not in hole_of: hole_of[w] = len(holes); st.append(w)
        for u in comp:
            assert len(adj[u]) == len(comp) - 1, "component is not a clique: not a pigeonhole structure"
        holes.append(comp)
    H = len(holes); P = len(pig)
    assert P >= H + 1, "fewer pigeons than holes+1 (%d,%d)" % (P, H)
    pig = pig[:H + 1]  # extra pigeons are not needed
    defs = []; lem = []
    nxt = [nv + 1]
    def newvar(terms):
        v = nxt[0]; nxt[0] += 1
        defs.append({"nuova": v, "or_di_and": terms}); return v
    # initial matrix
    Q = {}
    for i, c in enumerate(pig):
        byh = collections.defaultdict(list)
        for x in c: byh[hole_of[x]].append(x)
        for j, vs in byh.items():
            vs = sorted(set(vs))
            if len(vs) == 1: Q[i, j] = vs[0]
            else:
                q = newvar([[x] for x in vs]); Q[i, j] = q

    # pigeon clauses and hole clauses in terms of Q (only needed when OR-vars introduced)
    Ps = list(range(len(pig))); Hs = list(range(H))
    for i in Ps:
        row = [Q[i, j] for j in Hs if (i, j) in Q]
        if any(abs(q) > nv for q in row): lem.append(row)
    for j in Hs:
        col = [i for i in Ps if (i, j) in Q]
        for a in range(len(col)):
            for b in range(a + 1, len(col)):
                qa, qb = Q[col[a], j], Q[col[b], j]
                if qa > nv and qb > nv:
                    for x in pig[col[b]]:
                        if hole_of[x] == j: lem.append([-qa, -x])
                if qa > nv or qb > nv: lem.append([-qa, -qb])
    while Hs:
        # choose (m,h) minimizing fill-in
        rowmask = {i: sum(1 << j for j in Hs if (i, j) in Q) for i in Ps}
        best = None
        for m in Ps:
            for h in Hs:
                fill = 0
                rm = rowmask[m] & ~(1 << h)
                for i in Ps:
                    if i != m and (i, h) in Q:
                        fill += bin(rm & ~rowmask[i]).count('1')
                key = (fill, -bin(rowmask[m]).count('1'))
                if best is None or key < best[0]: best = (key, m, h)
        _, m, h = best
        nPs = [i for i in Ps if i != m]; nHs = [j for j in Hs if j != h]
        NQ = {}; alias = set()
        for i in nPs:
            for j in nHs:
                a = Q.get((i, j)); b = Q.get((i, h)); c = Q.get((m, j))
                terms = []
                if a is not None: terms.append([a])
                if b is not None and c is not None: terms.append([b, c])
                if not terms: continue
                if terms == [[a]]: NQ[i, j] = a; alias.add((i, j))
                else: NQ[i, j] = newvar(terms)
        done = False
        for i in nPs:
            row = [NQ[i, j] for j in nHs if (i, j) in NQ]
            if not row: lem.append([]); done = True; break
            if not all((i, j) in alias for j in nHs if (i, j) in NQ) or len(row) < len([j for j in Hs if (i, j) in Q]):
                lem.append(row)
        if done: break
        for j in nHs:
            col = [i for i in nPs if (i, j) in NQ]
            c = Q.get((m, j))
            for a in range(len(col)):
                for b in range(a + 1, len(col)):
                    ia, ib = col[a], col[b]
                    if (ia, j) in alias and (ib, j) in alias: continue
                    x, y = NQ[ia, j], NQ[ib, j]
                    if c is not None: lem.append([-x, -y, -c])
                    lem.append([-x, -y])
        Q, Ps, Hs = NQ, nPs, nHs
    if not lem or lem[-1] != []: lem.append([])
    com = ("Family: graph pigeonhole principle. Long positive clauses are pigeons (%d), binary negative clauses "
           "form a conflict graph whose connected components are cliques = holes (%d). "
           "Proof: Cook's ER reduction applied %d times: remove pigeon m and hole h, define "
           "q'[i][j] = q[i][j] OR (q[i][h] AND q[m][j]) (missing edges = FALSE, trivial defs aliased), "
           "derive pigeon clauses OR_j q'[i][j] (RUP) and hole clauses -q'[i][j] v -q'[k][j] via the case "
           "lemma (-q'ij v -q'kj v -q[m][j]). Elimination order chosen greedily to minimize fill-in. "
           "Ends with 1 pigeon/0 holes = empty clause." % (len(pig), H, H))
    json.dump({"commento": com, "definizioni": defs, "lemmi": lem}, open(out, 'w'))
    print("defs", len(defs), "lemmas", len(lem), "lits", sum(len(l) for l in lem))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
