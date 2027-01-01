"""
Generatore di prove per SISTEMI DI EQUAZIONI XOR in qualunque base:
l'eliminazione di Gauss scritta come prova di risoluzione estesa.

Il generatore delle parita' scritto da Opus (A_gen.py) vuole un grafo: ogni
variabile in esattamente due equazioni. Dopo un cambio di base lineare (XOR
sovrapposto) il sistema resta lineare, ma ogni variabile compare in molte
equazioni e il grafo sparisce. Gauss non dipende dalla base: questo
generatore funziona su qualunque sistema.

1. Riconoscimento SEMANTICO delle equazioni. Le clausole vengono raggruppate
   per insieme di variabili. Per ogni gruppo si enumerano gli assegnamenti
   delle sue variabili (al piu' 2^14) e si controlla che le soluzioni del
   gruppo siano esattamente quelle di un'equazione XOR su un sottoinsieme T
   (le variabili che si cancellano nel cambio di base restano libere e si
   scartano da sole).
2. Gauss sulle equazioni: trova un sottoinsieme la cui somma da' 0 = 1.
3. Prova estesa:
   - F := x1 E non x1, sempre falsa, con il lemma [non F];
   - per ogni equazione scelta, una catena P_i := P_(i-1) XOR t_i sulle sue
     variabili ordinate, e il lemma unitario "fine catena = lato destro",
     derivato dividendo i casi sulle variabili del gruppo;
   - fusione delle catene una alla volta, con l'invariante M (+) A (+) B = 0
     (quattro clausole) che avanza di una variabile per passo; ogni clausola
     nuova si ottiene dividendo i casi su una sola variabile;
   - alla fine la catena accumulata e' vuota (F) ma il lato destro e' 1:
     clausola vuota.
   Costo: polinomiale (circa 12 lemmi per variabile toccata in ogni fusione,
   piu' 2^|gruppo| per ricavare ogni equazione).

Uso:  python gauss_gen.py <istanza.cnf> <prova.json>
"""

import itertools
import json
import os
import random
import sys
from collections import defaultdict

MASSIMO_GRUPPO = 14
# Manopole per lo scopritore (non cambiano la correttezza, solo la lunghezza della prova):
#   GAUSS_ORDINE = dato | piccole | grandi | caso   (ordine delle equazioni e delle fusioni)
#   GAUSS_SEME   = intero (per "caso": anche l'ordine delle variabili nelle catene)
RANGO = {}


def rango(v):
    return RANGO.get(v, v)


def leggi_cnf(percorso):
    variabili, clausole, corrente = 0, [], []
    for riga in open(percorso):
        riga = riga.strip()
        if not riga or riga[0] in "c%":
            continue
        if riga.startswith("p"):
            variabili = int(riga.split()[2])
            continue
        for t in riga.split():
            l = int(t)
            if l == 0:
                clausole.append(corrente)
                corrente = []
            else:
                corrente.append(l)
    return variabili, clausole


# --------------------------------------------------------------------------
# 1. Equazioni dalla semantica dei gruppi
# --------------------------------------------------------------------------

def equazioni(clausole):
    gruppi = defaultdict(list)
    for c in clausole:
        gruppi[frozenset(abs(l) for l in c)].append(c)
    risultato = []
    for vs, cl in gruppi.items():
        vs = sorted(vs)
        if len(vs) > MASSIMO_GRUPPO:
            raise SystemExit(f"gruppo troppo grande ({len(vs)} variabili)")
        pos = {v: i for i, v in enumerate(vs)}
        soluzioni = []
        for a in range(1 << len(vs)):
            if all(any(((a >> pos[abs(l)]) & 1) == (l > 0) for l in c) for c in cl):
                soluzioni.append(a)
        insieme = set(soluzioni)
        # T = variabili che, invertite, fanno uscire dall'insieme delle soluzioni
        T = [v for v in vs if any((s ^ (1 << pos[v])) not in insieme for s in soluzioni)]
        if not soluzioni or not T:
            raise SystemExit("un gruppo non e' un'equazione XOR (vuoto o banale)")
        maschera = sum(1 << pos[v] for v in T)
        parita = bin(soluzioni[0] & maschera).count("1") & 1
        attese = {a for a in range(1 << len(vs)) if bin(a & maschera).count("1") & 1 == parita}
        if attese != insieme:
            raise SystemExit("un gruppo non e' esattamente un'equazione XOR")
        risultato.append((T, parita, vs))
    return risultato


# --------------------------------------------------------------------------
# 2. Gauss con certificato
# --------------------------------------------------------------------------

def gauss(eqs):
    """Restituisce gli indici di un sottoinsieme di equazioni la cui somma
    e' 0 = 1, oppure None se il sistema e' risolvibile."""
    righe = []      # (maschera variabili, lato destro, maschera equazioni usate)
    for i, (T, c, _) in enumerate(eqs):
        m = 0
        for v in T:
            m |= 1 << v
        righe.append([m, c, 1 << i])
    pivot = {}
    for r in righe:
        m, c, u = r
        while m:
            p = m.bit_length() - 1
            if p in pivot:
                pm, pc, pu = pivot[p]
                m, c, u = m ^ pm, c ^ pc, u ^ pu
            else:
                pivot[p] = (m, c, u)
                break
        if m == 0 and c == 1:
            return [i for i in range(len(eqs)) if u >> i & 1]
    return None


# --------------------------------------------------------------------------
# 3. Prova estesa
# --------------------------------------------------------------------------

def xor_clausole(z, a, b):
    return [[-z, a, b], [-z, -a, -b], [z, -a, b], [z, a, -b]]


def invariante(m, a, b):
    """Le 4 clausole di m (+) a (+) b = 0."""
    return [[-m, a, b], [-m, -a, -b], [m, -a, b], [m, a, -b]]


class Prova:
    def __init__(self, variabili, una_variabile):
        self.prossima = variabili + 1
        self.definizioni, self.lemmi = [], []
        self.F = self.nuova()
        self.definizioni.append({"nuova": self.F, "or_di_and": [[una_variabile, -una_variabile]]})
        self.lemmi.append([-self.F])

    def nuova(self):
        v = self.prossima
        self.prossima += 1
        return v

    def xor(self, a, b):
        z = self.nuova()
        self.definizioni.append({"nuova": z, "xor": [a, b]})
        return z

    def catena(self, variabili):
        """Catena sulle variabili ordinate: restituisce la lista [P_0=F, P_1, ...]."""
        p = [self.F]
        for v in variabili:
            p.append(self.xor(p[-1], v))
        return p

    def con_casi(self, clausola, su):
        """Deriva `clausola` con un albero di casi sulle variabili `su`."""
        def ricorri(prefisso, resto):
            if resto:
                v = resto[0]
                ricorri(prefisso + [v], resto[1:])
                ricorri(prefisso + [-v], resto[1:])
            self.lemmi.append(clausola + prefisso)
        ricorri([], list(su))

    def equazione(self, T, c, gruppo):
        """Catena su T e lemma unitario 'fine catena = c'."""
        p = self.catena(sorted(T, key=rango))
        fine = p[-1]
        self.con_casi([fine] if c else [-fine], [v for v in gruppo])
        return sorted(T, key=rango), p, c

    def fondi(self, A, B):
        """A e B sono (variabili ordinate, catena, lato destro), con il lemma
        unitario gia' derivato per entrambe. Costruisce la catena sulla
        differenza simmetrica e ne deriva il lemma unitario."""
        va, pa, ca = A
        vb, pb, cb = B
        m, vm = [self.F], []
        i = j = 0
        # invariante iniziale F (+) F (+) F = 0: banale
        for cl in invariante(m[-1], pa[0], pb[0]):
            self.lemmi.append(cl)
        while i < len(va) or j < len(vb):
            ea = va[i] if i < len(va) else None
            eb = vb[j] if j < len(vb) else None
            if eb is None or (ea is not None and rango(ea) < rango(eb)):
                e = ea
                m.append(self.xor(m[-1], e))
                vm.append(e)
                i += 1
            elif ea is None or rango(eb) < rango(ea):
                e = eb
                m.append(self.xor(m[-1], e))
                vm.append(e)
                j += 1
            else:
                e = ea
                i += 1
                j += 1
            for cl in invariante(m[-1], pa[i], pb[j]):
                self.con_casi(cl, [e])
        fine = m[-1]
        c = ca ^ cb
        self.lemmi.append([fine] if c else [-fine])
        return vm, m, c


def genera(variabili, clausole):
    eqs = equazioni(clausole)
    ordine = os.environ.get("GAUSS_ORDINE", "dato")
    seme = int(os.environ.get("GAUSS_SEME", "0"))
    caso = random.Random(seme)
    if ordine == "piccole":
        eqs.sort(key=lambda e: len(e[0]))
    elif ordine == "grandi":
        eqs.sort(key=lambda e: -len(e[0]))
    elif ordine == "caso":
        caso.shuffle(eqs)
        tutte = sorted({v for e in eqs for v in e[0]})
        perm = tutte[:]; caso.shuffle(perm)
        RANGO.update({v: i for i, v in enumerate(perm)})
    scelte = gauss(eqs)
    if scelte is None:
        raise SystemExit("il sistema ha soluzione: niente da dimostrare")
    prova = Prova(variabili, 1)
    accumulata = None
    for k in scelte:
        T, c, gruppo = eqs[k]
        e = prova.equazione(T, c, gruppo)
        accumulata = e if accumulata is None else prova.fondi(accumulata, e)
    vm, m, c = accumulata
    assert not vm and c == 1, "la somma deve dare 0 = 1"
    prova.lemmi.append([])
    return {"commento": f"Gauss: {len(eqs)} equazioni riconosciute, {len(scelte)} sommate danno 0 = 1",
            "definizioni": prova.definizioni, "lemmi": prova.lemmi}


if __name__ == "__main__":
    v, c = leggi_cnf(sys.argv[1])
    risultato = genera(v, c)
    with open(sys.argv[2], "w") as f:
        json.dump(risultato, f)
    print(risultato["commento"], "|", len(risultato["definizioni"]), "definizioni,", len(risultato["lemmi"]), "lemmi")
