"""
Generatori di prove STRUTTURATE per due famiglie che il layer chiudeva solo con la rete di sicurezza.

SASSOLINI (pebbling su una piramide, due variabili per nodo):
  clausole: sorgenti (a1 O a2); propagazione (-x -y v1 v2) per x del primo predecessore e
  y del secondo; cima falsa (-t1), (-t2).
  Prova: per induzione dal basso, per ogni nodo il lemma (v1 O v2), ottenuto dividendo i casi
  sulle prime variabili dei due predecessori (7 lemmi per nodo). In cima: contraddizione.

ORDINAMENTO (un ordine parziale su n elementi senza elemento minimo):
  clausole: antisimmetria (-x_ij -x_ji); transitivita' (-x_ij -x_jl x_il); "i non e' minimo"
  (OR_j x_ji) per ogni i.
  Prova (risoluzione estesa): m_k[i] = "i e' minimale tra i primi k elementi".
    m_1[0] = vero;  per i < k: m_{k+1}[i] = m_k[i] E non x_{k,i};
    p_{k,i} = m_k[i] E x_{k,i};  m_{k+1}[k] = OR_i p_{k,i}.
  Per induzione: (1) minimalita': m_k[i] -> non x_{j,i} per ogni j < k; (2) almeno un
  minimale tra i primi k. In fondo il minimale contraddice "i non e' minimo".
  Circa n^3 lemmi.

Ogni lemma si ottiene con la sola propagazione unitaria (eventualmente dopo una divisione in casi).
Uso:  python strutturati_gen.py <istanza.cnf> <prova.json>
"""
import json
import sys
from collections import defaultdict

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from gauss_gen import leggi_cnf  # noqa: E402


class Prova:
    def __init__(self, variabili):
        self.prossima = variabili + 1
        self.definizioni, self.lemmi = [], []
        self.T = self.nuova([[1], [-1]])
        self.lemmi.append([self.T])

    def nuova(self, or_di_and):
        v = self.prossima
        self.prossima += 1
        self.definizioni.append({"nuova": v, "or_di_and": or_di_and})
        return v

    def con_casi(self, clausola, su):
        def ricorri(prefisso, resto):
            if resto:
                v = resto[0]
                ricorri(prefisso + [v], resto[1:])
                ricorri(prefisso + [-v], resto[1:])
            self.lemmi.append(clausola + prefisso)
        ricorri([], list(su))


# ---------------------------------------------------------------------------
# Sassolini
# ---------------------------------------------------------------------------

def sassolini(variabili, clausole):
    sorgenti = [tuple(sorted(c)) for c in clausole if len(c) == 2 and c[0] > 0 and c[1] > 0]
    cima = [-c[0] for c in clausole if len(c) == 1 and c[0] < 0]
    prop = [c for c in clausole if len(c) == 4 and sum(l < 0 for l in c) == 2]
    if not sorgenti or len(cima) != 2 or not prop:
        raise SystemExit("non riconosco una formula dei sassolini")
    coppia_di = {}
    for s in sorgenti:
        for x in s:
            coppia_di[x] = s
    preds = defaultdict(set)
    for c in prop:
        pos = tuple(sorted(l for l in c if l > 0))
        for x in pos:
            coppia_di[x] = pos
        for l in c:
            if l < 0:
                preds[pos].add(-l)
    # predecessori come coppie
    pred_coppie = {}
    for v, vs in preds.items():
        cp = sorted({coppia_di[x] for x in vs if x in coppia_di})
        if len(cp) != 2:
            raise SystemExit("un nodo non ha esattamente due predecessori")
        pred_coppie[v] = cp
    prova = Prova(variabili)
    fatti = set(sorgenti)
    da_fare = set(pred_coppie)
    while da_fare:
        pronti = [v for v in da_fare if all(p in fatti for p in pred_coppie[v])]
        if not pronti:
            raise SystemExit("la piramide non e' un grafo aciclico")
        for v in sorted(pronti):
            a, b = pred_coppie[v]
            prova.con_casi(list(v), [a[0], b[0]])
            fatti.add(v); da_fare.discard(v)
    prova.lemmi.append([])
    return prova, f"sassolini: {len(pred_coppie)} nodi interni, induzione dal basso"


# ---------------------------------------------------------------------------
# Ordinamento
# ---------------------------------------------------------------------------

def ordinamento(variabili, clausole):
    antisim = {}
    for c in clausole:
        if len(c) == 2 and c[0] < 0 and c[1] < 0:
            antisim[-c[0]] = -c[1]; antisim[-c[1]] = -c[0]
    non_minimo = [sorted(c) for c in clausole if len(c) >= 2 and all(l > 0 for l in c)]
    n = len(non_minimo)
    if n < 2:
        raise SystemExit("non riconosco il principio dell'ordinamento")
    elem_di = {}
    for i, c in enumerate(non_minimo):
        for v in c:
            elem_di[v] = i                        # v = x(j, i): "qualcuno (j) viene prima di i"
    X = {}
    for v, i in elem_di.items():
        partner = antisim.get(v)
        if partner is None or partner not in elem_di:
            raise SystemExit("antisimmetria incompleta")
        j = elem_di[partner]                      # partner = x(i, j), sta nella clausola di j
        X[(j, i)] = v
    if len(X) != n * (n - 1):
        raise SystemExit("variabili d'ordine incomplete")
    P = Prova(variabili)
    m = {0: P.T}                                  # m_1[0] = vero
    P.lemmi.append([P.T])                         # almeno un minimale tra i primi 1
    for k in range(1, n):
        nuovo, p = {}, {}
        for i in range(k):
            nuovo[i] = P.nuova([[m[i], -X[(k, i)]]])
            p[i] = P.nuova([[m[i], X[(k, i)]]])
        nuovo[k] = P.nuova([[p[i]] for i in range(k)])
        # (a) minimalita' per i < k
        for i in range(k):
            for j in range(k + 1):
                if j != i:
                    P.lemmi.append([-nuovo[i], -X[(j, i)]])
        # (b) minimalita' per il nuovo elemento k
        for j in range(k):
            for i in range(k):
                P.lemmi.append([-p[i], -X[(j, k)]])
            P.lemmi.append([-nuovo[k], -X[(j, k)]])
        # (c) almeno un minimale tra i primi k + 1
        for i in range(k):
            P.lemmi.append([nuovo[i], p[i], -m[i]])
        P.lemmi.append([nuovo[i] for i in range(k + 1)])
        m = nuovo
    for i in range(n):
        P.lemmi.append([-m[i]])
    P.lemmi.append([])
    return P, f"ordinamento: {n} elementi, minimo per induzione"


def genera(variabili, clausole):
    errori = []
    for fn in (sassolini, ordinamento):
        try:
            prova, commento = fn(variabili, clausole)
            return {"commento": commento, "definizioni": prova.definizioni, "lemmi": prova.lemmi}
        except SystemExit as e:
            errori.append(str(e))
    raise SystemExit("; ".join(errori))


if __name__ == "__main__":
    v, c = leggi_cnf(sys.argv[1])
    r = genera(v, c)
    with open(sys.argv[2], "w") as f:
        json.dump(r, f)
    print(r["commento"], "|", len(r["definizioni"]), "definizioni,", len(r["lemmi"]), "lemmi")
