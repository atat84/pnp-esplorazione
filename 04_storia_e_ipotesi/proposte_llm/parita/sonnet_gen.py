import json, itertools, sys
D=r"C:\Users\atat8\AppData\Local\Temp\claude\s\070223681904\scratchpad\catena\\"
cl=[]
for l in open(D+"parita16.cnf"):
    if l[0] in "pc": continue
    cl.append([int(x) for x in l.split()[:-1]])
verts=[]  # (vars, rhs)
for i in range(0,64,4):
    vs=sorted({abs(l) for l in cl[i]})
    allowed=[a for a in itertools.product([0,1],repeat=3)
             if all(any((l>0)==bool(a[vs.index(abs(l))]) for l in c) for c in cl[i:i+4])]
    par={sum(a)%2 for a in allowed}; assert len(par)==1 and len(allowed)==4
    verts.append((vs,par.pop()))
n=len(verts)
inc={}
for i,(vs,_) in enumerate(verts):
    for v in vs: inc.setdefault(v,[]).append(i)
# greedy ordering minimizing cut
def cut(S): return sorted(v for v,(a,b) in inc.items() if (a in S)!=(b in S))
order=[];S=set()
best=None
import random
random.seed(1)
for trial in range(3000):
    o=[random.randrange(n)];S={o[0]};w=len(cut(S))
    while len(o)<n:
        c=[(len(cut(S|{j})),random.random(),j) for j in range(n) if j not in S]
        _,_,j=min(c);o.append(j);S.add(j);w=max(w,len(cut(S)))
    if best is None or w<best[0]: best=(w,o)
print("width",best[0],best[1],file=sys.stderr)
order=best[1]
# definitions
defs=[];nxt=25
def xorvar(a,b):
    global nxt
    defs.append({"nuova":nxt,"xor":[a,b]});nxt+=1;return nxt-1
Tvar=[];Trhs=[];S=set();r=0
for k in range(n-1):
    S.add(order[k]);r^=verts[order[k]][1]
    c=cut(S);t=c[0]
    for v in c[1:]: t=xorvar(t,v)
    Tvar.append((t,c));Trhs.append(r)
# RUP machinery
allcl=[list(c) for c in cl]
for d in defs:
    z,(a,b)=d["nuova"],d["xor"]
    allcl+= [[-z,a,b],[-z,-a,-b],[z,-a,b],[z,a,-b]]
def up(clauses,assum):
    val={}
    for l in assum:
        if val.get(abs(l),l>0)!=(l>0): return None
        val[abs(l)]=l>0
    ch=True
    while ch:
        ch=False
        for c in clauses:
            un=[];sat=False
            for l in c:
                v=val.get(abs(l))
                if v is None: un.append(l)
                elif v==(l>0): sat=True;break
            if sat: continue
            if not un: return None
            if len(un)==1:
                val[abs(un[0])]=un[0]>0;ch=True
    return val
lem=[]
def add(c): lem.append(c); allcl.append(c)
def prove(c,cand):
    val=up(allcl,[-l for l in c])
    if val is None: add(c);return
    for v in cand:
        if v not in val and v not in [abs(l) for l in c]:
            prove(c+[v],cand);prove(c+[-v],cand);add(c);return
    raise Exception("stuck %s"%c)
for k in range(n-1):
    t,c=Tvar[k]
    # candidates: cut vars of this and previous step, vertex vars, all aux
    cand=list(c)
    if k>0: cand+=Tvar[k-1][1]
    cand+=verts[order[k]][0]
    cand+=[d["nuova"] for d in defs]
    seen=[];[seen.append(x) for x in cand if x not in seen]
    prove([t if Trhs[k] else -t],seen)
prove([],list(range(1,nxt)))
json.dump({"commento":"Tseitin parity on a cubic graph (16 vertex XOR constraints over 24 edge vars, odd total rhs). Order vertices to keep cut small; T_k = XOR of cut edges via xor-chain definitions; lemma T_k=const for each k by case splits on cut vars; final empty clause.","definizioni":defs,"lemmi":lem},open(D+"sonnet_proposta.json","w"))
print(len(defs),len(lem),file=sys.stderr)
