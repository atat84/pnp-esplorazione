"""
Squadra rossa, secondo attacco: sei travestimenti nuovi contro l'instradatore.

Ogni mossa e' una funzione  nome(variabili, clausole) -> (nuove_variabili, nuove_clausole)
che conserva esattamente la soddisfacibilita' (equisoddisfacibile: le variabili
nuove sono ausiliarie e, fissate le originali, si possono sempre scegliere).
Solo libreria standard. Le mosse sono deterministiche (seme fisso).

Bersagli dell'instradatore (instradatore.py):
  - smaschera(): fonde gruppi di 2-3 variabili usati SOLO tramite una loro
    combinazione, e solo se il gruppo valido e' unico;
  - trova_parita(): vuole, per ogni insieme di k variabili, ESATTAMENTE
    2^(k-1) clausole lunghe k con la stessa parita' di negazioni;
  - trova_al_massimo_uno(): cerca cricche (>= 3) nel grafo dei conflitti
    dato dalle clausole BINARIE;
  - nessun passo fa propagazione unitaria o eliminazione di variabili.
"""

import itertools
import random


def _pulisci(clausole):
    """Toglie tautologie e duplicati, ordina i letterali."""
    viste, uscita = set(), []
    for c in clausole:
        s = frozenset(c)
        if any(-l in s for l in s) or s in viste:
            continue
        viste.add(s)
        uscita.append(sorted(s, key=abs))
    return uscita


# --------------------------------------------------------------------------
# 1. Catena di Tseitin: ogni clausola spezzata in una catena di anelli
# --------------------------------------------------------------------------

def catena_tseitin(variabili, clausole):
    """Ogni clausola (l1 O l2 O ... O lk) diventa la catena
        (l1 O y1), (non y1 O l2 O y2), ..., (non y_{k-1} O lk)
    con y nuove e diverse per ogni clausola. E' la classica "clause splitting":
    risolvendo sulle y si riottiene la clausola originale, quindi la formula
    e' equisoddisfacibile.
    Perche' batte l'instradatore: nessuna clausola originale sopravvive.
    - Parita': gli insiemi di variabili diventano {l1,y1}, {y1,l2,y2}, ...:
      mai 2^(k-1) clausole sullo stesso insieme -> Gauss non parte.
    - Al massimo uno: le clausole binarie (non a O non b) diventano
      (non a O y), (non y O non b): il conflitto diretto a-b sparisce, resta
      un cammino lungo 2 -> nessuna cricca.
    - Smaschera: ogni y collega due anelli diversi con resti diversi; per
      fondere servirebbe un'eliminazione di variabile, che il passo 0 non fa.
    Costo per il rosso: 8 righe."""
    nuove, prossima = [], variabili
    for c in clausole:
        if len(c) < 2:
            nuove.append(list(c))
            continue
        precedente = None
        for i, l in enumerate(c):
            anello = [l] if precedente is None else [-precedente, l]
            if i < len(c) - 1:
                prossima += 1
                anello.append(prossima)
                precedente = prossima
            nuove.append(anello)
    return prossima, _pulisci(nuove)


# --------------------------------------------------------------------------
# 2. Indebolimento per risoluzione: C -> (C O z), (C O non z)
# --------------------------------------------------------------------------

def indebolimento(variabili, clausole, quota=1.0, seme=7):
    """Ogni clausola C (con probabilita' `quota`) viene sostituita dalle due
    clausole (C O z) e (C O non z), con z nuova per ogni clausola. Le due
    clausole insieme equivalgono a C (risolvendo su z), quindi le soluzioni
    sulle variabili originali sono le stesse.
    Perche' batte l'instradatore:
    - Parita': un'equazione su k variabili ora appare come 2^k clausole su
      k+1 variabili, ma con DUE variabili z diverse in clausole diverse: ogni
      insieme {x1..xk, z} ha solo 2 clausole, non 2^k -> mai "completo".
    - Al massimo uno: non resta nessuna clausola binaria tra originali.
    - Smaschera: per la z di C i gruppi (z, x) validi sono tanti quanti i
      letterali di C (tutti spiegano la coppia allo stesso modo) -> la regola
      "fondo solo se il gruppo e' unico" rimanda all'infinito.
    E' la mossa "rumore di clausole implicate" portata all'estremo: le
    clausole nuove sono conseguenze, quelle vecchie spariscono.
    Costo: 6 righe."""
    caso = random.Random(seme)
    nuove, prossima = [], variabili
    for c in clausole:
        if caso.random() < quota:
            prossima += 1
            nuove.append(list(c) + [prossima])
            nuove.append(list(c) + [-prossima])
        else:
            nuove.append(list(c))
    return prossima, _pulisci(nuove)


# --------------------------------------------------------------------------
# 3. Interruttore globale: tutte le clausole "spente" da una variabile
# --------------------------------------------------------------------------

def interruttore(variabili, clausole):
    """Si aggiunge una variabile f a OGNI clausola (C diventa C O f) e poi si
    obbliga f a essere falsa con la coppia (non f O g), (non f O non g), con
    g nuova. Fissato f = falso si torna alla formula originale; f = vero e'
    impossibile. Equisoddisfacibile (anzi: stesse soluzioni, con f = falso).
    Perche' batte l'instradatore: e' una trasformazione GLOBALE che un solo
    passo di propagazione unitaria cancella, ma l'instradatore non propaga
    prima di riconoscere.
    - Parita': ogni insieme di variabili contiene f -> un'equazione su k
      variabili ha 2^(k-1) clausole lunghe k+1 su k+1 variabili: la regola
      vuole 2^k -> rifiutata.
    - Al massimo uno: le binarie diventano ternarie -> nessuna cricca.
    - Smaschera: il gruppo (f, g) viene fuso in una sola variabile v, ma il
      risultato e' ancora "C O v" piu' un'unita' su v: nessun pattern torna.
    Il solver puro propaga f = falso al livello 0 e non se ne accorge.
    Costo: 3 righe."""
    f, g = variabili + 1, variabili + 2
    nuove = [list(c) + [f] for c in clausole]
    nuove += [[-f, g], [-f, -g]]
    return variabili + 2, _pulisci(nuove)


# --------------------------------------------------------------------------
# 4. XOR sovrapposto: x_i = y_i diverso da y_{i+1} lungo una catena casuale
# --------------------------------------------------------------------------

def xor_sovrapposto(variabili, clausole, seme=11):
    """Cambio di base lineare sopra GF(2): le variabili originali, in ordine
    casuale x_p(1), ..., x_p(n), vengono riscritte come
        x_p(i) = y_i XOR y_{i+1}      (n+1 variabili y nuove)
    e ogni clausola viene espansa in CNF (tautologie tolte). La mappa da y a x
    e' suriettiva (scelto y_1 a piacere, y_{i+1} = x_p(i) XOR y_i), quindi la
    formula e' equisoddisfacibile.
    Perche' batte l'instradatore: e' la maschera XOR del giro 3, ma le
    coppie si SOVRAPPONGONO (ogni y serve due x vicine). Nessun gruppo di
    2-3 y e' usato "solo attraverso una combinazione": y_{i+1} compare sia
    in x_p(i) sia in x_p(i+1) -> smaschera non trova nulla da fondere.
    - Parita': l'equazione resta lineare, ma quando due x consecutive
      condividono una y l'espansione cancella letterali e produce clausole
      di lunghezze diverse -> il conteggio "2^(k-1) clausole lunghe k" salta.
    - Al massimo uno: (non a O non b) diventa 4 clausole lunghe 4.
    E' un cambio di rappresentazione GLOBALE ma costa una riga in piu' della
    maschera XOR.
    Costo: 10 righe."""
    caso = random.Random(seme)
    ordine = list(range(1, variabili + 1))
    caso.shuffle(ordine)
    coppia = {x: (variabili + i + 1, variabili + i + 2) for i, x in enumerate(ordine)}

    def pezzi(l):
        a, b = coppia[abs(l)]
        if l > 0:   # a diverso da b
            return [[a, b], [-a, -b]]
        return [[a, -b], [-a, b]]   # a uguale a b

    nuove = []
    for c in clausole:
        for scelta in itertools.product(*(pezzi(l) for l in c)):
            nuove.append([l for parte in scelta for l in parte])
    return 2 * variabili + 1, _pulisci(nuove)


# --------------------------------------------------------------------------
# Supporto per 5 e 6: trovare i gruppi "al massimo uno" scritti a coppie
# --------------------------------------------------------------------------

def _gruppi_a_coppie(clausole):
    """Cricche golose nel grafo dei conflitti delle clausole binarie (stessa
    idea dell'instradatore, ma dal lato del rosso: sa dove guardare).
    Restituisce (gruppi di letterali di taglia >= 3, clausole binarie usate)."""
    vicini = {}
    for c in clausole:
        if len(c) == 2 and abs(c[0]) != abs(c[1]):
            a, b = -c[0], -c[1]
            vicini.setdefault(a, set()).add(b)
            vicini.setdefault(b, set()).add(a)
    gruppi, usate = [], set()
    for a in sorted(vicini, key=lambda l: (abs(l), l)):
        while vicini[a]:
            b = min(vicini[a], key=lambda l: (abs(l), l))
            gruppo = [a, b]
            candidati = vicini[a] & vicini[b]
            while candidati:
                c = min(candidati, key=lambda l: (abs(l), l))
                gruppo.append(c)
                candidati &= vicini[c]
            for x, y in itertools.combinations(gruppo, 2):
                vicini[x].discard(y)
                vicini[y].discard(x)
            if len(gruppo) >= 3:
                gruppi.append(gruppo)
                usate |= {frozenset((-x, -y)) for x, y in itertools.combinations(gruppo, 2)}
            # le coppie isolate restano come clausole binarie normali
    return gruppi, usate


def _ricodifica_amo(variabili, clausole, codifica):
    gruppi, usate = _gruppi_a_coppie(clausole)
    nuove = [list(c) for c in clausole if frozenset(c) not in usate]
    prossima = variabili
    for gruppo in gruppi:
        prossima, aggiunte = codifica(gruppo, prossima)
        nuove += aggiunte
    return prossima, _pulisci(nuove)


# --------------------------------------------------------------------------
# 5. "Al massimo uno" sequenziale (Sinz) con le ausiliarie in ordine casuale
# --------------------------------------------------------------------------

def amo_sequenziale(variabili, clausole, seme=13):
    """Ogni gruppo "al massimo uno" scritto a coppie (n(n-1)/2 clausole) viene
    riscritto con la codifica sequenziale di Sinz (contatore unario):
        s_i = "almeno uno tra l_1..l_i e' vero"
        (non l_i O s_i), (non s_{i-1} O s_i), (non l_i O non s_{i-1}).
    Equisoddisfacibile: dato un assegnamento con al massimo un l vero, le s
    sono determinate; viceversa due l veri forzano una contraddizione.
    I letterali del gruppo sono messi in ordine casuale prima di codificare.
    Perche' batte l'instradatore: le coppie (non l_i O non l_j) spariscono;
    l'"al massimo uno" diventa una CONSEGUENZA della catena. Il grafo dei
    conflitti ha solo triangoli (l_i, s_{i-1}, non s_i): l'instradatore
    trovera' cricche di 3 SBAGLIATE (pezzi di catena, non il gruppo vero) e
    passera' a CP-SAT un modello che non contiene il vincolo di cassetto.
    Costo: 8 righe (piu' la ricerca delle cricche, che il rosso conosce gia'
    perche' ha scritto la formula)."""
    caso = random.Random(seme)

    def codifica(gruppo, prossima):
        gruppo = gruppo[:]
        caso.shuffle(gruppo)
        k = len(gruppo)
        s = list(range(prossima + 1, prossima + k))   # s_1..s_{k-1}
        cl = [[-gruppo[0], s[0]]]
        for i in range(1, k - 1):
            cl += [[-gruppo[i], s[i]], [-s[i - 1], s[i]], [-gruppo[i], -s[i - 1]]]
        cl.append([-gruppo[k - 1], -s[k - 2]])
        return prossima + k - 1, cl

    return _ricodifica_amo(variabili, clausole, codifica)


# --------------------------------------------------------------------------
# 6. "Al massimo uno" binario (bitwise / Frisch)
# --------------------------------------------------------------------------

def amo_binario(variabili, clausole, seme=17):
    """Ogni gruppo "al massimo uno" scritto a coppie viene riscritto con la
    codifica BINARIA: m = ceil(log2 k) bit nuovi b_1..b_m, e ogni letterale
    l_i del gruppo, se vero, impone che i bit scrivano un codice suo, diverso
    da quello degli altri: (non l_i O [+/-] b_j) per ogni j. Due letterali
    veri imporrebbero due codici diversi -> impossibile. Equisoddisfacibile.
    I codici sono assegnati con una permutazione casuale.
    E' il "cassetto in binario" del giro 5, ma applicato in automatico a
    QUALUNQUE formula che contenga gruppi "al massimo uno", non solo ai
    cassetti.
    Perche' batte l'instradatore: il grafo dei conflitti diventa bipartito
    (letterali da una parte, bit dall'altra): nessun triangolo, quindi
    nessuna cricca >= 3 -> il passo 2 non parte mai. Smaschera vede ogni bit
    usato da k letterali con segni diversi: nessun gruppo fondibile.
    Costo: 6 righe."""
    caso = random.Random(seme)

    def codifica(gruppo, prossima):
        k = len(gruppo)
        m = max(1, (k - 1).bit_length())
        bit = list(range(prossima + 1, prossima + m + 1))
        codici = caso.sample(range(1 << m), k)
        cl = [[-l, b if codice >> j & 1 else -b]
              for l, codice in zip(gruppo, codici) for j, b in enumerate(bit)]
        return prossima + m, cl

    return _ricodifica_amo(variabili, clausole, codifica)


MOSSE = [
    ("catena di Tseitin", catena_tseitin),
    ("indebolimento per risoluzione", indebolimento),
    ("interruttore globale", interruttore),
    ("XOR sovrapposto", xor_sovrapposto),
    ("al massimo uno sequenziale", amo_sequenziale),
    ("al massimo uno binario", amo_binario),
]
