import json, itertools

BASE = r"C:\Users\atat8\AppData\Local\Temp\claude\s\070223681904\scratchpad\catena"
CNF = BASE + r"\parita16.cnf"
OUT = BASE + r"\opus_proposta.json"

def parse(path):
    cls = []
    for line in open(path):
        line = line.strip()
        if not line or line[0] in 'pc':
            continue
        lits = [int(x) for x in line.split() if x != '0']
        if lits:
            cls.append(lits)
    return cls

cls = parse(CNF)
groups = {}
for c in cls:
    groups.setdefault(tuple(sorted(abs(l) for l in c)), []).append(c)
verts = []
for key, g in sorted(groups.items()):
    forb = set(tuple(0 if l > 0 else 1 for l in sorted(c, key=abs)) for c in g)
    ch = None
    for cand in (0, 1):
        if set(a for a in itertools.product((0, 1), repeat=3) if sum(a) % 2 != cand) == forb:
            ch = cand
    verts.append((key, ch))

n = len(verts)
E = [set(k) for k, _ in verts]
CH = [ch for _, ch in verts]
inc = {}
for i, (k, _) in enumerate(verts):
    for e in k:
        inc.setdefault(e, []).append(i)
alledges = sorted(inc)

def boundary(mask):
    return set(e for e in alledges if sum(1 for v in inc[e] if (mask >> v) & 1) == 1)

ORDER = [13, 12, 11, 10, 15, 8, 14, 5, 6, 4, 9, 7, 3, 2, 1, 0]
assert sorted(ORDER) == list(range(n))

definizioni = []
nextvar = 25

def make_chain(edges):
    """Return variable whose value is XOR of the given edge variables (positive)."""
    global nextvar
    edges = sorted(edges)
    assert edges
    if len(edges) == 1:
        return edges[0]
    cur = edges[0]
    for e in edges[1:]:
        definizioni.append({"nuova": nextvar, "xor": [cur, e]})
        cur = nextvar
        nextvar += 1
    return cur

lemmi = []

def emit_split(target, split_vars):
    """Emit 2^m case lemmas (target + negated assignment) then merge down to target."""
    m = len(split_vars)
    # level m: full assignments
    level = {}
    for bits in itertools.product((0, 1), repeat=m):
        cl = list(target) + [(-v if b else v) for v, b in zip(split_vars, bits)]
        lemmi.append(cl)
        level[bits] = cl
    for j in range(m - 1, -1, -1):
        nxt = {}
        for bits in itertools.product((0, 1), repeat=j):
            cl = list(target) + [(-v if b else v) for v, b in zip(split_vars, bits)]
            lemmi.append(cl)
            nxt[bits] = cl
        level = nxt

S = 0
sigma = 0
Bprev = None
for step, v in enumerate(ORDER):
    Dset = boundary(S) | E[v]
    Sn = S | (1 << v)
    bnew = boundary(Sn)
    sigma ^= CH[v]
    # choose e3 (forced by the vertex clause) among E(v)
    e3 = max(E[v])
    split_vars = sorted(Dset - {e3})
    if bnew:
        B = make_chain(bnew)
        target = [B if sigma else -B]
    else:
        target = []
    emit_split(target, split_vars)
    S = Sn
    Bprev = target

assert lemmi[-1] == []

commento = (
    "La formula e' una formula di Tseitin (principio di parita' su un grafo). "
    "Tutte le 64 clausole hanno lunghezza 3 e si raggruppano in 16 blocchi di 4 clausole "
    "sullo stesso insieme di 3 variabili: ogni blocco vieta esattamente le 4 assegnazioni "
    "di parita' sbagliata, cioe' impone XOR(a,b,c)=carica. I 16 blocchi sono i vertici di un "
    "grafo 3-regolare e le 24 variabili sono i suoi archi: ogni variabile compare in esattamente "
    "2 blocchi. Le cariche sono 1 per il vertice {1,2,3} e 0 per gli altri 15, somma dispari: "
    "sommando tutte le 16 equazioni XOR ogni arco compare due volte e si cancella, quindi 0=1. "
    "La risoluzione normale non puo' fare questa somma globale, la risoluzione estesa si. "
    "Costruzione: fisso un ordine dei vertici v1..v16 e, per ogni prefisso S_k, definisco con una "
    "catena di porte XOR binarie la variabile B_k = XOR degli archi del bordo di S_k. "
    "L'invariante e' il lemma unitario B_k = (somma delle cariche in S_k) mod 2, una costante. "
    "Il passo k-1 -> k usa solo: il lemma unitario su B_{k-1}, le 4 clausole del vertice v_k e le "
    "definizioni delle due catene; poiche' bordo(S_{k-1}) unione archi(v_k) ha al piu' 6 elementi, "
    "il passo si ottiene con un case split su 5 archi (32 casi) e un albero di merge per risoluzione, "
    "ognuno dei quali e' RUP. All'ultimo vertice il bordo e' vuoto e il target e' la clausola vuota."
)

prop = {"commento": commento, "definizioni": definizioni, "lemmi": lemmi}
json.dump(prop, open(OUT, "w"), indent=0)
print("definizioni", len(definizioni), "lemmi", len(lemmi), "nextvar", nextvar)
