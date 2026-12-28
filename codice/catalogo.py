"""
Il catalogo delle famiglie di formule insoddisfacibili note, per spingere al
limite il layer (normalizzatori + generatori di prove).

Oltre alle famiglie gia' usate nel progetto, qui ci sono i classici della
complessita' delle prove che non avevamo ancora: scacchiera mutilata,
principio dell'ordinamento, formule dei sassolini, Urquhart, conteggio modulo
k, Ramsey, somma di sottoinsiemi, fattorizzazione.

Ogni voce e' (nome, famiglia teorica, funzione che da' (variabili, clausole)).
"""

import itertools
import random

from esperimento_sat import cassetti, parita, regine, sat_casuale
from proposte5 import (casuale_4sat, conteggio_mod3, cassetti_sparsi,
                       fattorizza_primo, ramsey44, somma_sottoinsieme,
                       tseitin_grado4, xor_misto)


def _numera():
    """Fabbrica di numeri di variabile."""
    stato = {"n": 0}

    def nuova():
        stato["n"] += 1
        return stato["n"]
    return nuova, stato


# --------------------------------------------------------------------------
# Scacchiera mutilata: coprire con tessere da due caselle una scacchiera a cui
# sono stati tolti due angoli dello stesso colore. Impossibile per parita' del
# colore; e' un cassetto travestito da copertura.
# --------------------------------------------------------------------------

def scacchiera_mutilata(n):
    caselle = [(r, c) for r in range(n) for c in range(n)
               if (r, c) not in {(0, 0), (n - 1, n - 1)}]
    insieme = set(caselle)
    tessere = []
    for (r, c) in caselle:
        for (dr, dc) in ((0, 1), (1, 0)):
            if (r + dr, c + dc) in insieme:
                tessere.append(((r, c), (r + dr, c + dc)))
    var = {t: i + 1 for i, t in enumerate(tessere)}
    clausole = []
    for casella in caselle:
        coinvolte = [var[t] for t in tessere if casella in t]
        clausole.append(coinvolte)                       # almeno una tessera copre
        for a, b in itertools.combinations(coinvolte, 2):
            clausole.append([-a, -b])                    # al massimo una
    return len(tessere), clausole


# --------------------------------------------------------------------------
# Principio dell'ordinamento (least number principle): un ordine totale su n
# elementi senza elemento minimo. Impossibile. E' il classico esempio di
# formula facile per la risoluzione ma dura per i metodi "a larghezza".
# --------------------------------------------------------------------------

def ordinamento(n):
    var = {}
    k = 0
    for i in range(n):
        for j in range(n):
            if i != j:
                k += 1
                var[(i, j)] = k          # "i viene prima di j"
    clausole = []
    for i in range(n):
        for j in range(n):
            if i != j:
                clausole.append([-var[(i, j)], -var[(j, i)]])      # antisimmetria
        clausole.append([var[(j, i)] for j in range(n) if j != i])  # i non e' minimo
    for i, j, l in itertools.permutations(range(n), 3):
        clausole.append([-var[(i, j)], -var[(j, l)], var[(i, l)]])  # transitivita'
    return k, clausole


# --------------------------------------------------------------------------
# Formule dei sassolini (pebbling) su una piramide: le sorgenti sono vere, la
# regola di propagazione e' vera, ma la cima e' falsa.
# --------------------------------------------------------------------------

def sassolini(altezza):
    nodi = {}
    nuova, stato = _numera()
    livello = [[nuova(), nuova()] for _ in range(altezza)]   # due variabili per nodo (disgiunzione)
    strati = [livello]
    while len(strati[-1]) > 1:
        sopra = [[nuova(), nuova()] for _ in range(len(strati[-1]) - 1)]
        strati.append(sopra)
    clausole = []
    for coppia in strati[0]:
        clausole.append(list(coppia))                        # sorgenti vere
    for s in range(1, len(strati)):
        for i, coppia in enumerate(strati[s]):
            a, b = strati[s - 1][i], strati[s - 1][i + 1]
            for x in a:
                for y in b:
                    clausole.append([-x, -y] + list(coppia))  # propagazione
    for x in strati[-1][0]:
        clausole.append([-x])                                 # cima falsa
    return stato["n"], clausole


# --------------------------------------------------------------------------
# Urquhart: Tseitin su un grafo bipartito completo "a scala", il classico
# esempio di formula dura per la risoluzione (Urquhart 1987).
# --------------------------------------------------------------------------

def urquhart(m):
    """Griglia toroidale m x m: ogni nodo ha 4 archi, carica dispari su uno."""
    archi = {}
    k = 0
    for i in range(m):
        for j in range(m):
            for d in ((0, 1), (1, 0)):
                a = (i, j)
                b = ((i + d[0]) % m, (j + d[1]) % m)
                chiave = tuple(sorted((a, b)))
                if chiave not in archi:
                    k += 1
                    archi[chiave] = k
    clausole = []
    for i in range(m):
        for j in range(m):
            v = (i, j)
            incidenti = [archi[c] for c in archi if v in c]
            r = 1 if v == (0, 0) else 0
            for maschera in range(1 << len(incidenti)):
                valori = [(maschera >> t) & 1 for t in range(len(incidenti))]
                if sum(valori) % 2 != r:
                    clausole.append([-x if b else x for x, b in zip(incidenti, valori)])
    return k, clausole


# --------------------------------------------------------------------------
# Conteggio modulo k generale (Count_k): n oggetti in gruppi da k, con n non
# multiplo di k.
# --------------------------------------------------------------------------

def conteggio_mod(n, k):
    gruppi = list(itertools.combinations(range(n), k))
    var = {g: i + 1 for i, g in enumerate(gruppi)}
    clausole = []
    for p in range(n):
        dentro = [var[g] for g in gruppi if p in g]
        clausole.append(dentro)
        for a, b in itertools.combinations(dentro, 2):
            clausole.append([-a, -b])
    return len(gruppi), clausole


# --------------------------------------------------------------------------
# Cassetti "funzionali" e "su grafo": varianti classiche
# --------------------------------------------------------------------------

def cassetti_funzionali(n):
    """Come i cassetti, ma ogni piccione sta in ESATTAMENTE un cassetto."""
    v, c = cassetti(n)
    clausole = list(c)
    for p in range(n + 1):
        vs = [p * n + h + 1 for h in range(n)]
        for a, b in itertools.combinations(vs, 2):
            clausole.append([-a, -b])
    return v, clausole


def cassetti_su_grafo(n, grado=3, seme=5):
    return cassetti_sparsi(n) if grado == 4 else _sparsi(n, grado, seme)


def _sparsi(n, grado, seme):
    rng = random.Random(seme)
    cl, var, k = [], {}, 0
    for p in range(n + 1):
        for h in rng.sample(range(n), grado):
            k += 1
            var[(p, h)] = k
        cl.append([var[(p, h)] for h in range(n) if (p, h) in var])
    for h in range(n):
        ps = [var[(p, h)] for p in range(n + 1) if (p, h) in var]
        cl += [[-a, -b] for a, b in itertools.combinations(ps, 2)]
    return k, cl


# --------------------------------------------------------------------------
# Il catalogo
# --------------------------------------------------------------------------

def _casuale_unsat(n, seme, rapporto=4.5):
    """Prima formula casuale insoddisfacibile a partire dal seme."""
    from pysat.solvers import Glucose4
    rng = random.Random(seme)
    while True:
        random.seed(rng.randrange(1 << 30))
        v, c = sat_casuale(n, rapporto)
        s = Glucose4(bootstrap_with=c)
        s.conf_budget(2_000_000)
        esito = s.solve_limited()
        s.delete()
        if esito is False:
            return v, c


CATALOGO = [
    # (nome, gruppo teorico, funzione)
    ("Cassetti densi 7",            "conteggio",  lambda: cassetti(7)),
    ("Cassetti densi 9",            "conteggio",  lambda: cassetti(9)),
    ("Cassetti funzionali 7",       "conteggio",  lambda: cassetti_funzionali(7)),
    ("Cassetti su grafo grado 3",   "conteggio",  lambda: _sparsi(20, 3, 5)),
    ("Cassetti su grafo grado 4",   "conteggio",  lambda: cassetti_sparsi(20)),
    ("Cassetti su grafo grado 5",   "conteggio",  lambda: _sparsi(16, 5, 7)),
    ("Scacchiera mutilata 6",       "conteggio",  lambda: scacchiera_mutilata(6)),
    ("Scacchiera mutilata 8",       "conteggio",  lambda: scacchiera_mutilata(8)),
    ("Conteggio modulo 3",          "conteggio",  lambda: conteggio_mod(7, 3)),
    ("Conteggio modulo 4",          "conteggio",  lambda: conteggio_mod(9, 4)),
    ("Parita' grafo grado 3",       "lineare",    lambda: (lambda t: (t[0], t[2]))(parita(24))),
    ("Parita' grafo grado 4",       "lineare",    lambda: tseitin_grado4(16)),
    ("Parita' grafo grado 4 (24)",  "lineare",    lambda: tseitin_grado4(24)),
    ("Urquhart griglia 4x4",        "lineare",    lambda: urquhart(4)),
    ("Urquhart griglia 5x5",        "lineare",    lambda: urquhart(5)),
    ("XOR + 3-SAT",                 "misto",      lambda: xor_misto(60)),
    ("Ordinamento 7",               "ordine",     lambda: ordinamento(7)),
    ("Ordinamento 9",               "ordine",     lambda: ordinamento(9)),
    ("Sassolini piramide 5",        "implicazione", lambda: sassolini(5)),
    ("Sassolini piramide 7",        "implicazione", lambda: sassolini(7)),
    ("Ramsey R(4,4) su 18",         "ricerca",    lambda: ramsey44(18)),
    ("Somma di sottoinsiemi",       "aritmetica", lambda: somma_sottoinsieme(10)),
    ("Fattorizzazione di un primo", "aritmetica", lambda: fattorizza_primo(6)),
    ("Casuale 3-SAT n=60 (UNSAT)",  "casuale",    lambda: _casuale_unsat(60, 11)),
    ("Casuale 3-SAT n=100 (UNSAT)", "casuale",    lambda: _casuale_unsat(100, 12)),
    ("Casuale 4-SAT 9.9",           "casuale",    lambda: casuale_4sat(50)),
]
