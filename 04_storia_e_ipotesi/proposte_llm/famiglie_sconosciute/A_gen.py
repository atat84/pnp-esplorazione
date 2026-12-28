"""Generator of extended-resolution refutations for Tseitin formulas (odd total charge)
on arbitrary graphs (here: random 4-regular graphs).  Usage: A_gen.py <cnf> <json>
Construction: balanced binary tree of vertex sets; for every node X the parity of its
boundary edges delta(X) is represented by an XOR chain over delta(X) sorted by edge index;
the unit 'chain_end(X) = charge(X)' is derived; children are merged by a linear merge walk."""
import sys, json, collections, itertools

def read(f):
    cl=[]; nv=0
    for l in open(f):
        t=l.split()
        if not t or t[0]=='c': continue
        if t[0]=='p': nv=int(t[2]); continue
        cl.append([int(x) for x in t if x!='0'])
    return nv, cl

def xor_clauses(vs, c):
    """CNF of XOR(vs)=c (vs = variables, may contain literals as signed ints)."""
    out=[]
    for bits in itertools.product([0,1], repeat=len(vs)):
        # forbidden assignment: parity of (literal values) != c
        if sum(bits)%2 != c:
            out.append([(-v if b else v) for v,b in zip(vs,bits)])
    return out

def main(inp, outp):
    nv, cl = read(inp)
    groups=collections.defaultdict(list)
    for c in cl: groups[tuple(sorted(abs(x) for x in c))].append(c)
    cons=[]  # (edges, charge)
    for k,v in groups.items():
        par={sum(1 for x in c if x<0)%2 for c in v}
        assert len(par)==1 and len(v)==2**(len(k)-1), "not a full XOR constraint"
        cons.append((list(k), 1-par.pop()))
    occ=collections.defaultdict(list)
    for i,(es,_) in enumerate(cons):
        for e in es: occ[e].append(i)
    assert all(len(o)==2 for o in occ.values()), "each variable must be an edge (2 occurrences)"
    assert sum(c for _,c in cons)%2==1, "total charge even: satisfiable"
    n=len(cons)
    adj=collections.defaultdict(list)
    for e,(a,b) in occ.items(): adj[a].append(b); adj[b].append(a)
    # vertex order: BFS (locality keeps boundaries small; correctness does not depend on it)
    order=[]; seen=set()
    for s in range(n):
        if s in seen: continue
        seen.add(s); q=[s]
        for u in q:
            order.append(u)
            for w in sorted(adj[u]):
                if w not in seen: seen.add(w); q.append(w)
    defs=[]; lem=[]
    nxt=[nv+1]
    def new(d):
        v=nxt[0]; nxt[0]+=1; d['nuova']=v; defs.append(d); return v
    def zero():
        z=new({'or_di_and':[[1,-1]]}); lem.append([-z]); return z
    def chain(edges):
        """prefix vars P0..Pk with P0=false, Pi=P(i-1) xor e_i"""
        P=[zero()]
        for e in edges: P.append(new({'xor':[P[-1], e]}))
        return P
    def split_derive(target_vars, c, s):
        for C in xor_clauses(target_vars, c):
            lem.append(C+[s]); lem.append(C+[-s]); lem.append(C)
    def leaf(v):
        es, c = cons[v]; es=sorted(es)
        P=chain(es)
        # J_i : P_i xor e_{i+1..k} = c  ; J_0 is the original constraint (P_0 false)
        for i in range(1,len(es)+1):
            split_derive([P[i]]+es[i:], c, es[i-1])
        lit = P[-1] if c==1 else -P[-1]
        return es, P, c   # unit for P[-1] already derived (J_k)
    def merge(A, B):
        LA, PA, cA = A; LB, PB, cB = B
        sA, sB = set(LA), set(LB)
        LM = sorted(sA ^ sB)
        PM=[zero()]
        i=j=0
        # invariant: M xor A_i xor B_j = 0  (initially all false units -> trivially RUP)
        for C in xor_clauses([PM[0],PA[0],PB[0]],0): lem.append(C)
        while i<len(LA) or j<len(LB):
            ea = LA[i] if i<len(LA) else None
            eb = LB[j] if j<len(LB) else None
            if eb is None or (ea is not None and ea<eb):
                e=ea; i+=1; PM.append(new({'xor':[PM[-1],e]}))
            elif ea is None or eb<ea:
                e=eb; j+=1; PM.append(new({'xor':[PM[-1],e]}))
            else:
                e=ea; i+=1; j+=1
            split_derive([PM[-1],PA[i],PB[j]], 0, e)
        c=(cA+cB)%2
        lem.append([PM[-1] if c else -PM[-1]])
        return LM, PM, c
    def build(vs):
        if len(vs)==1: return leaf(vs[0])
        h=len(vs)//2
        return merge(build(vs[:h]), build(vs[h:]))
    L,P,c = build(order)
    assert L==[] and c==1
    lem.append([])
    com=("Family: Tseitin formula on a random 4-regular graph (%d vertices, %d edges), odd total charge.\n"
         "Each group of 8 width-4 clauses on the same 4 variables is XOR(e1..e4)=charge; every variable occurs in exactly 2 groups (= an edge).\n"
         "Proof: balanced binary tree over BFS-ordered vertices. For each tree node X the XOR of its boundary edges (sorted by index)\n"
         "is an extension chain P_0=false, P_i=P_{i-1} xor e_i; invariant unit P_last(X)=charge(X).\n"
         "Leaves: derive P_i xor e_{i+1..4}=c step by step (split on e_i). Internal: linear merge walk keeping M xor A_i xor B_j = 0;\n"
         "shared edges cancel (A,B advance, M not). Root boundary empty -> M=false but charge=1 -> [].")%(n,len(occ))
    json.dump({'commento':com,'definizioni':defs,'lemmi':lem}, open(outp,'w'))
    print(inp, "vars",nv,"clauses",len(cl),"defs",len(defs),"lemmas",len(lem))

if __name__=='__main__': main(sys.argv[1], sys.argv[2])
