"""
Libreria di NORMALIZZATORI: riportare una formula riscritta alla sua forma
naturale, con certificato.

Un generatore di prove (per esempio quello dei cassetti, B_gen.py, o quello
delle parita', A_gen.py) riconosce una famiglia solo nella sua scrittura
naturale. Ogni normalizzatore annulla una famiglia di riscritture note.

REGOLA COMUNE, che rende sicura qualunque combinazione: un normalizzatore puo'
soltanto
  - introdurre DEFINIZIONI nuove (q := funzione di variabili esistenti), che
    non cambiano la risposta;
  - aggiungere clausole che SEGUONO da quelle presenti, ognuna verificata
    subito con il controllore RUP (eventualmente con una piccola divisione in
    casi su variabili indicate dal normalizzatore);
  - togliere clausole (sempre lecito per dimostrare che non c'e' soluzione).
Alla fine la prova del generatore, scritta sulla formula normalizzata, viene
messa in coda: il certificato complessivo vale sulla formula ORIGINALE.

I normalizzatori:
  N1 polarita'       rinomina x <-> non x per avere le clausole lunghe positive
  N2 fusione         gruppi di 2-3 variabili usati come una sola (maschere
                     XOR, E, maggioranza); usa `smaschera` dell'instradatore
  N3 passaggio       elimina le variabili di passaggio per risoluzione e
                     propaga le unita' (catene di Tseitin, indebolimento,
                     interruttore)
  N4 lineare         cambio di base su GF(2) a coppie sovrapposte (XOR
                     sovrapposto): ritrova le x = y_a XOR y_b
  N5 logaritmica     blocchi di bit che scrivono in binario un valore
                     (cassetti in binario): definisce "il blocco vale c"
  N6 al massimo uno  estrae per propagazione i vincoli "al massimo uno" tra le
                     variabili principali, qualunque codifica li esprima
                     (sequenziale, binaria, a comandanti, prodotto, a scala)

Uso (dalla cartella del tema):
  ..\\.venv\\Scripts\\python ..\\codice\\normalizzatori.py <generatore.py> <istanza.cnf> <prova.json>
"""

import itertools
import json
import os
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backdoor import leggi_cnf                         # noqa: E402
from catena_parita import Controllore, xor_clausole    # noqa: E402
from definizioni import clausole_definizione           # noqa: E402
from instradatore import smaschera                     # noqa: E402


def esegui_con_limite(comando, limite):
    """Come subprocess.run con un limite di tempo, ma uccide l'INTERO albero
    di processi. Su Windows serve davvero: l'eseguibile dell'ambiente virtuale
    e' un tramite che ne lancia un altro, e uccidendo solo il primo il secondo
    resta attaccato ai tubi e l'attesa non finisce mai.
    Restituisce (codice, uscita, errori); codice None vuol dire oltre il tempo."""
    p = subprocess.Popen(comando, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        uscita, errori = p.communicate(timeout=limite)
        return p.returncode, uscita, errori
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        try:
            uscita, errori = p.communicate(timeout=20)
        except subprocess.TimeoutExpired:
            uscita, errori = "", ""
        return None, uscita, errori


LIMITE_GENERATORE = 150     # secondi per un singolo generatore di prove


class Fallito(Exception):
    pass


# --------------------------------------------------------------------------
# Stato condiviso: formula corrente, definizioni, lemmi, controllore
# --------------------------------------------------------------------------

class Stato:
    def __init__(self, variabili, clausole):
        self.originali = [list(c) for c in clausole]
        self.corrente = [list(c) for c in clausole]
        self.prossima = variabili + 1
        self.definizioni = []
        self.lemmi = []
        self.controllo = Controllore(self.originali)
        self.diario = []

    def nuova(self):
        v = self.prossima
        self.prossima += 1
        return v

    def definisci_or_di_and(self, termini):
        q = self.nuova()
        self.definizioni.append({"nuova": q, "or_di_and": termini})
        for c in clausole_definizione(q, termini):
            self.controllo.aggiungi(c)
        return q

    def definisci_xor(self, a, b):
        q = self.nuova()
        self.definizioni.append({"nuova": q, "xor": [a, b]})
        for c in xor_clausole(q, a, b):
            self.controllo.aggiungi(c)
        return q

    def _lemma(self, c):
        self.lemmi.append(list(c))
        self.controllo.aggiungi(list(c))

    def deriva(self, clausola, supporto=()):
        """Aggiunge `clausola` come lemma; se non segue subito, divide i casi
        sulle variabili di `supporto` (albero completo, foglie verificate)."""
        clausola = list(dict.fromkeys(clausola))
        if self.controllo.segue(clausola):
            self._lemma(clausola)
            return True
        supporto = [v for v in dict.fromkeys(supporto) if v not in {abs(l) for l in clausola}]
        inizio = len(self.lemmi)

        def ricorri(prefisso, resto):
            lemma = clausola + prefisso
            if self.controllo.segue(lemma):
                self._lemma(lemma)
                return True
            if not resto:
                return False
            v = resto[0]
            if not ricorri(prefisso + [v], resto[1:]) or not ricorri(prefisso + [-v], resto[1:]):
                return False
            self._lemma(lemma)
            return True

        if ricorri([], supporto):
            return True
        # non riuscito: si tolgono i lemmi parziali dal registro (restano
        # comunque veri, ma il controllore li ha gia' visti: si ricostruisce)
        del self.lemmi[inizio:]
        self.controllo = Controllore(self.originali + self._clausole_definizioni() + self.lemmi)
        return False

    def _clausole_definizioni(self):
        out = []
        for d in self.definizioni:
            if "xor" in d:
                out += xor_clausole(d["nuova"], *d["xor"])
            else:
                out += clausole_definizione(d["nuova"], d["or_di_and"])
        return out


def _indice(clausole):
    dove = defaultdict(list)
    for i, c in enumerate(clausole):
        for l in c:
            dove[abs(l)].append(i)
    return dove


def _propaga(clausole, assunti):
    """Propagazione delle unita' su una lista di clausole. Restituisce
    l'insieme dei letterali veri, o None se trova una contraddizione."""
    per_letterale = defaultdict(list)
    for i, c in enumerate(clausole):
        for l in c:
            per_letterale[l].append(i)
    vero = set()
    coda = []
    for l in assunti:
        if -l in vero:
            return None
        if l not in vero:
            vero.add(l)
            coda.append(l)
    for c in clausole:
        if len(c) == 1 and c[0] not in vero:
            if -c[0] in vero:
                return None
            vero.add(c[0])
            coda.append(c[0])
    while coda:
        l = coda.pop()
        for i in per_letterale.get(-l, ()):
            c = clausole[i]
            if any(x in vero for x in c):
                continue
            liberi = [x for x in c if -x not in vero]
            if not liberi:
                return None
            if len(liberi) == 1:
                vero.add(liberi[0])
                coda.append(liberi[0])
    return vero


# --------------------------------------------------------------------------
# N1 polarita'
# --------------------------------------------------------------------------

def n1_polarita(stato):
    segno = {}
    for c in stato.corrente:
        if len(c) >= 3:
            for l in c:
                if segno.setdefault(abs(l), l > 0) != (l > 0):
                    raise Fallito("polarita': una variabile ha entrambi i segni nelle clausole lunghe")
    negate = {v for v, positivo in segno.items() if not positivo}
    stato.negate = negate
    stato.diario.append(f"polarita': {len(negate)} variabili rinominate")
    return bool(negate)


# --------------------------------------------------------------------------
# N2 fusione di gruppi (maschere XOR, E, maggioranza)
# --------------------------------------------------------------------------

def n2_fusione(stato, taglie=(2, 3)):
    fuse, fusioni, _ = smaschera(stato.corrente, taglie=taglie)
    if not fusioni:
        stato.diario.append("fusione: nessun gruppo")
        return False
    nome, base = {}, {}
    for rappresentante, gruppo, _, _, p in fusioni:
        membri = [nome.get(x, x) for x in gruppo]
        termini = [[m if comb >> i & 1 else -m for i, m in enumerate(membri)]
                   for comb in range(1 << len(membri)) if p >> comb & 1]
        q = stato.definisci_or_di_and(termini)
        base[q] = membri
        nome[rappresentante] = q

    def supporto(c, tutte):
        scelte, coda = [], [abs(l) for l in c if abs(l) in base]
        while coda:
            q = coda.pop()
            membri = base[q]
            coda += [m for m in membri if m in base]
            semplici = [m for m in membri if m not in base]
            scelte += semplici if tutte or len(semplici) < len(membri) else semplici[:-1]
        return scelte

    nuove = []
    for c in fuse:
        t = [(nome[abs(l)] if l > 0 else -nome[abs(l)]) if abs(l) in nome else l for l in c]
        if not stato.deriva(t, supporto(t, False)) and not stato.deriva(t, supporto(t, True)):
            raise Fallito("fusione: non riesco a derivare una clausola fusa")
        nuove.append(t)
    stato.corrente = nuove
    stato.diario.append(f"fusione: {len(fusioni)} gruppi fusi")
    return True


def n2e_fusione_e(stato):
    """Maschera E (o O, per simmetria dei segni): x scritta come (la E lb).
    Firma: ogni clausola che contiene la senza lb ha una gemella identica con
    lb al posto di la, e dove compaiono negate compaiono insieme. Si definisce
    q := la E lb e si traducono le clausole, una coppia alla volta."""
    fuse = 0
    while True:
        insieme = {frozenset(c) for c in stato.corrente}
        coppia_trovata = None
        candidati = Counter()
        for c in stato.corrente:
            negati = [l for l in c]
            for x, y in itertools.combinations(negati, 2):
                if abs(x) != abs(y):
                    candidati[(-x, -y) if abs(x) < abs(y) else (-y, -x)] += 1
        for (la, lb), _ in candidati.most_common():
            con_a = [c for c in insieme if la in c and lb not in c]
            con_b = [c for c in insieme if lb in c and la not in c]
            if not con_a or len(con_a) != len(con_b):
                continue
            if any((c - {la}) | {lb} not in insieme for c in con_a):
                continue
            altrove = [c for c in insieme if (-la in c) != (-lb in c)]
            if altrove:
                continue
            coppia_trovata = (la, lb, con_a)
            break
        if coppia_trovata is None:
            break
        la, lb, con_a = coppia_trovata
        q = stato.definisci_or_di_and([[la, lb]])
        nuove = set()
        for c in insieme:
            if la in c and lb not in c:
                t = (c - {la}) | {q}
            elif lb in c and la not in c:
                continue           # gemella: gia' rappresentata
            elif -la in c and -lb in c:
                t = (c - {-la, -lb}) | {-q}
            elif la in c and lb in c:
                t = (c - {la, lb}) | {la, lb}   # resta com'e' (non capita nella maschera)
            else:
                nuove.add(c)
                continue
            if not stato.deriva(sorted(t, key=abs), [abs(la), abs(lb)]):
                raise Fallito("fusione E: clausola tradotta non verificata")
            nuove.add(frozenset(t))
        stato.corrente = [sorted(c, key=abs) for c in nuove]
        fuse += 1
    stato.diario.append(f"fusione E: {fuse} coppie (a E b) fuse" if fuse else "fusione E: nessuna coppia")
    return fuse > 0


# --------------------------------------------------------------------------
# N3 variabili di passaggio (risoluzione) e unita'
# --------------------------------------------------------------------------

def n3_passaggio(stato, massimo_per_segno=2, prudente=False):
    clausole = [frozenset(c) for c in stato.corrente]
    eliminate = unita = 0
    cambiato = True
    while cambiato:
        cambiato = False
        # unita'
        un = next((c for c in clausole if len(c) == 1), None)
        if un is not None:
            l = next(iter(un))
            nuove = []
            for c in clausole:
                if l in c and c != un:
                    continue
                if -l in c:
                    r = c - {-l}
                    if not stato.deriva(sorted(r, key=abs)):
                        raise Fallito("passaggio: propagazione non verificata")
                    nuove.append(frozenset(r))
                else:
                    nuove.append(c)
            # l'unita' stessa non serve piu' alla forma naturale
            clausole = [c for c in nuove if c != un]
            if any(len(c) == 0 for c in clausole):
                break
            unita += 1
            cambiato = True
            continue
        conta = Counter(l for c in clausole for l in c)
        for v in sorted({abs(l) for l in conta}):
            p, n = conta.get(v, 0), conta.get(-v, 0)
            if not (1 <= p <= massimo_per_segno and 1 <= n <= massimo_per_segno):
                continue
            pos = [c for c in clausole if v in c]
            neg = [c for c in clausole if -v in c]
            risolventi = set()
            for a in pos:
                for b in neg:
                    r = (a - {v}) | (b - {-v})
                    if not any(-x in r for x in r):
                        risolventi.add(frozenset(r))
            if len(risolventi) > len(pos) + len(neg):
                continue
            if prudente:
                # non eliminare se un risolvente mescola segni che nei genitori erano coerenti:
                # e' il caso delle variabili vere (cassetti con due soli piccioni), non di quelle di passaggio
                coerente = lambda parte: len({l > 0 for l in parte}) <= 1
                if any((coerente(a - {v}) or coerente(b - {-v})) and not coerente((a - {v}) | (b - {-v}))
                       for a in pos for b in neg):
                    continue
            for r in risolventi:
                if not stato.deriva(sorted(r, key=abs)):
                    raise Fallito("passaggio: risolvente non verificato")
            clausole = [c for c in clausole if v not in c and -v not in c] + list(risolventi)
            eliminate += 1
            cambiato = True
            break
    if not eliminate and not unita:
        stato.diario.append("passaggio: niente da eliminare")
        return False
    stato.corrente = [sorted(c, key=abs) for c in dict.fromkeys(clausole)]
    stato.diario.append(f"passaggio: {eliminate} variabili eliminate, {unita} unita' propagate")
    return True


# --------------------------------------------------------------------------
# N4 cambio di base lineare a coppie (XOR sovrapposto)
# --------------------------------------------------------------------------

def n4_lineare(stato):
    insieme = {frozenset(c) for c in stato.corrente}
    candidati = Counter()
    for c in stato.corrente:
        fc = frozenset(c)
        for a, b in itertools.combinations(c, 2):
            if abs(a) == abs(b):
                continue
            if (fc - {a, b}) | {-a, -b} in insieme:
                candidati[frozenset((abs(a), abs(b)))] += 1
    if not candidati:
        stato.diario.append("lineare: nessuna coppia")
        return False
    grado = Counter(v for coppia in candidati for v in coppia)
    if max(grado.values()) > 2:
        stato.diario.append("lineare: le coppie non formano catene (grado > 2), non applicabile")
        return False
    coppie = [tuple(sorted(c)) for c in candidati]
    per_var = defaultdict(list)
    for e in coppie:
        for v in e:
            per_var[v].append(e)
    nuove_var = {e: stato.definisci_xor(e[0], e[1]) for e in coppie}
    tradotte = set()
    for c in stato.corrente:
        # l'assegnamento che rende falsa la clausola: ogni y vale il contrario del suo letterale
        falso = {abs(l): l < 0 for l in c}
        contenute = [e for e in coppie if e[0] in falso and e[1] in falso]
        if {v for e in contenute for v in e} != set(falso):
            continue          # clausola non spiegata dalle coppie: si lascia cadere
        # in quell'assegnamento x_e = y_a XOR y_b; la clausola tradotta vieta proprio quei valori
        t = frozenset(-nuove_var[e] if falso[e[0]] != falso[e[1]] else nuove_var[e] for e in contenute)
        tradotte.add(t)
    if not tradotte:
        stato.diario.append("lineare: nessuna clausola traducibile")
        return False
    # prima si derivano le clausole tradotte direttamente
    ordine = sorted(tradotte, key=len, reverse=True)
    for t in ordine:
        t = sorted(t, key=abs)
        varx = {abs(x) for x in t}
        sup = [min(e) for e in coppie if nuove_var[e] in varx]
        if not stato.deriva(t, sup) and not stato.deriva(t, [v for e in coppie if nuove_var[e] in varx for v in e]):
            raise Fallito("lineare: clausola tradotta non verificata")
    # poi la chiusura per risoluzione su coppie (C O x), (C O non x) -> C:
    # quando due x vicine condividono una y, compare una x in piu' con entrambi i segni
    tutte = set(tradotte)
    cambiato = True
    while cambiato:
        cambiato = False
        for t in sorted(tutte, key=len):
            for l in t:
                r = t - {l}
                if r not in tutte and (r | {-l}) in tutte and r:
                    if not stato.deriva(sorted(r, key=abs)):
                        raise Fallito("lineare: risolvente non verificato")
                    tutte.add(r)
                    cambiato = True
    minimali = [t for t in tutte if not any(u < t for u in tutte)]
    stato.corrente = [sorted(t, key=abs) for t in minimali]
    stato.diario.append(f"lineare: {len(coppie)} coppie y_a XOR y_b ritrovate")
    return True


# --------------------------------------------------------------------------
# N5 decodifica logaritmica (blocchi di bit che scrivono un valore)
# --------------------------------------------------------------------------

def n5_logaritmica(stato, massimo_bit=6):
    incidenza = defaultdict(set)
    for i, c in enumerate(stato.corrente):
        for l in c:
            incidenza[abs(l)].add(i)
    classi = defaultdict(list)
    for v, inc in incidenza.items():
        classi[frozenset(inc)].append(v)
    blocchi = [sorted(vs) for vs in classi.values()]
    if all(len(b) == 1 for b in blocchi) or any(len(b) > massimo_bit for b in blocchi):
        stato.diario.append("logaritmica: nessun blocco di bit")
        return False
    blocco_di = {v: i for i, b in enumerate(blocchi) for v in b}
    valore = {}
    for i, b in enumerate(blocchi):
        for codice in range(1 << len(b)):
            termine = [v if codice >> j & 1 else -v for j, v in enumerate(b)]
            valore[(i, codice)] = stato.definisci_or_di_and([termine])
    nuove = []
    # ogni blocco vale almeno un codice
    for i, b in enumerate(blocchi):
        alo = [valore[(i, c)] for c in range(1 << len(b))]
        if not stato.deriva(alo, b):
            raise Fallito("logaritmica: 'almeno un valore' non verificato")
        nuove.append(alo)
    # ogni clausola vieta una combinazione di valori
    for c in stato.corrente:
        parti = defaultdict(dict)
        for l in c:
            parti[blocco_di[abs(l)]][abs(l)] = l
        t = []
        for i, lits in parti.items():
            b = blocchi[i]
            if set(lits) != set(b):
                raise Fallito("logaritmica: una clausola tocca un blocco solo in parte")
            # la clausola e' falsa quando ogni bit vale il contrario del letterale
            codice = sum(1 << j for j, v in enumerate(b) if lits[v] < 0)
            t.append(-valore[(i, codice)])
        if not stato.deriva(t):
            raise Fallito("logaritmica: clausola tradotta non verificata")
        nuove.append(t)
    stato.corrente = nuove
    stato.diario.append(f"logaritmica: {len(blocchi)} blocchi da {len(blocchi[0])} bit decodificati")
    return True


# --------------------------------------------------------------------------
# N6 "al massimo uno" estratto per propagazione
# --------------------------------------------------------------------------

def n6_al_massimo_uno(stato):
    # le clausole "almeno uno" vere hanno tutti i segni uguali: a parita' di lunghezza si preferiscono
    uniforme = lambda c: len({l > 0 for l in c}) == 1
    lunghe = sorted((c for c in stato.corrente if len(c) >= 3), key=lambda c: (len(c), uniforme(c)), reverse=True)
    scelte, prese = [], set()
    for c in lunghe:
        vs = {abs(l) for l in c}
        if vs & prese:
            continue
        scelte.append(c)
        prese |= vs
    principali = prese
    ausiliarie = {abs(l) for c in stato.corrente for l in c} - principali
    if not scelte or not ausiliarie:
        stato.diario.append("al massimo uno: nessuna variabile ausiliaria da togliere")
        return False
    letterale = {abs(l): l for c in scelte for l in c}      # segno con cui compaiono nelle clausole "almeno uno"
    coppie = set()
    for v, l in letterale.items():
        vero = _propaga(stato.corrente, [l])
        if vero is None:
            continue
        for w, m in letterale.items():
            if w != v and -m in vero:
                coppie.add(frozenset((v, w)))
    if not coppie:
        stato.diario.append("al massimo uno: nessun vincolo trovato")
        return False
    nuove = [c for c in stato.corrente if not ({abs(l) for l in c} & ausiliarie)]
    for coppia in coppie:
        v, w = tuple(coppia)
        clausola = [-letterale[v], -letterale[w]]
        if not stato.deriva(clausola):
            raise Fallito("al massimo uno: coppia non verificata")
        nuove.append(clausola)
    stato.corrente = [list(c) for c in dict.fromkeys(tuple(sorted(c, key=abs)) for c in nuove)]
    stato.diario.append(f"al massimo uno: {len(coppie)} coppie estratte, {len(ausiliarie)} ausiliarie tolte")
    return True


# --------------------------------------------------------------------------
# N7 accoppiamento: da "copri ogni casella con una tessera" ai cassetti
# --------------------------------------------------------------------------

def _versi(clausole):
    """Per ogni variabile, con che segno compare quando la tessera e' usata.
    Si parte dalle clausole lunghe (che sono coperture: i conflitti sono
    coppie) e si propaga lungo le binarie: in una coppia di conflitto
    entrambi i letterali sono il segno "non usata", in una copertura a due
    entrambi sono "usata"."""
    verso = {}
    for c in clausole:
        if len(c) >= 3:
            for l in c:
                if verso.setdefault(abs(l), l > 0) != (l > 0):
                    return None
    cambiato = True
    while cambiato:
        cambiato = False
        for c in clausole:
            if len(c) != 2 or abs(c[0]) == abs(c[1]):
                continue
            noti = [l for l in c if abs(l) in verso]
            if len(noti) != 1:
                continue
            l, altro = noti[0], next(x for x in c if abs(x) not in verso)
            usata = (l > 0) == verso[abs(l)]
            # copertura a due: entrambi usati; conflitto: entrambi non usati
            verso[abs(altro)] = (altro > 0) if usata else (altro < 0)
            cambiato = True
    return verso


def _accoppiamento_con_verso(stato, positivo, verso=None):
    """Prova a leggere la formula come copertura. `positivo` vale quando
    tutte le tessere hanno lo stesso segno; `verso` da' il segno variabile
    per variabile quando i segni sono mescolati."""
    def usata(l):
        return (l > 0) == (verso[abs(l)] if verso else positivo)

    def copertura(c):
        return len(c) >= 2 and all(abs(l) in (verso or {abs(l): 0}) and usata(l) for l in c)

    def conflitto(c):
        return len(c) == 2 and all(abs(l) in (verso or {abs(l): 0}) and not usata(l) for l in c)

    coperture = [c for c in stato.corrente if copertura(c)]
    conflitti = [c for c in stato.corrente if conflitto(c)]
    if len(coperture) < 3 or len(conflitti) < 3:
        return None
    if len(coperture) + len(conflitti) < len(stato.corrente) * 0.95:
        return None                      # la formula contiene altro: non e' una copertura
    dove = defaultdict(list)
    for i, c in enumerate(coperture):
        for l in c:
            dove[abs(l)].append(i)
    if any(len(g) != 2 for g in dove.values()):
        return None                      # ogni tessera deve coprire esattamente due caselle
    vicini = defaultdict(set)
    archi = {}
    for v, (a, b) in dove.items():
        archi[v] = (a, b)
        vicini[a].add(b)
        vicini[b].add(a)
    colore = {}
    for radice in list(vicini):
        if radice in colore:
            continue
        colore[radice] = 0
        coda = [radice]
        while coda:
            x = coda.pop()
            for y in vicini[x]:
                if y not in colore:
                    colore[y] = 1 - colore[x]
                    coda.append(y)
                elif colore[y] == colore[x]:
                    return None          # non bipartito
    lato0 = [i for i, c in colore.items() if c == 0]
    lato1 = [i for i, c in colore.items() if c == 1]
    if not lato0 or not lato1:
        return None
    piccioni, cassetti = (lato0, lato1) if len(lato0) > len(lato1) else (lato1, lato0)
    if len(piccioni) <= len(cassetti):
        return None
    lato_cassetti = set(cassetti)
    per_cassetto = defaultdict(list)
    for v, (a, b) in archi.items():
        for x in (a, b):
            if x in lato_cassetti:
                per_cassetto[x].append(v)
    segno = lambda v: v if (verso[v] if verso else positivo) else -v
    tenute = [list(coperture[i]) for i in piccioni]
    for gruppo in per_cassetto.values():
        tenute += [[-segno(a), -segno(b)] for a, b in itertools.combinations(sorted(gruppo), 2)]
    return len(piccioni), len(cassetti), [sorted(c, key=abs) for c in dict.fromkeys(tuple(c) for c in tenute)]


def n7_accoppiamento(stato):
    """Scacchiera mutilata e simili: ogni variabile (tessera) copre DUE
    caselle, e ogni casella ha sia "almeno una tessera" sia "al massimo una".
    Il generatore dei cassetti non lo riconosce perche' ogni variabile sta in
    due clausole di copertura invece che in una.

    La struttura e' un grafo: le caselle sono nodi, le tessere archi. Se il
    grafo e' bipartito (e lo e' per la scacchiera: chiare e scure) e un lato
    ha piu' nodi dell'altro, e' un cassetto su grafo: i nodi del lato grande
    sono i piccioni, quelli del lato piccolo i cassetti.

    Si tengono solo le clausole che servono a quel cassetto e si buttano le
    altre. Buttare clausole e' sempre lecito quando si dimostra che non c'e'
    soluzione: se basta un pezzo della formula, basta a maggior ragione tutta.
    Nessun lemma da verificare."""
    tentativi = [(True, None), (False, None)]
    v = _versi(stato.corrente)
    if v and len(v) >= len({abs(l) for c in stato.corrente for l in c}) * 0.95:
        tentativi.append((None, v))
    for positivo, verso in tentativi:
        esito = _accoppiamento_con_verso(stato, positivo, verso)
        if esito is not None:
            piccioni, cassetti, clausole = esito
            stato.corrente = clausole
            stato.diario.append(f"accoppiamento: {piccioni} caselle da coprire contro {cassetti} "
                                f"disponibili, clausole in eccesso tolte")
            return True
    stato.diario.append("accoppiamento: non e' una copertura bipartita sbilanciata")
    return False


# --------------------------------------------------------------------------
# Regista: prova le combinazioni, dalla piu' leggera alla piu' aggressiva
# --------------------------------------------------------------------------

PASSI = {"polarita'": n1_polarita, "fusione": n2_fusione,
         "fusione a coppie": lambda stato: n2_fusione(stato, taglie=(2,)),
         "fusione E": n2e_fusione_e, "accoppiamento": n7_accoppiamento, "passaggio": n3_passaggio,
         "passaggio prudente": lambda stato: n3_passaggio(stato, prudente=True),
         "lineare": n4_lineare, "logaritmica": n5_logaritmica, "al massimo uno": n6_al_massimo_uno}

# Ordine: prima i passi economici e prudenti, poi quelli costosi (lo
# smascheratore puo' girare a lungo su formule costruite per confonderlo).
COMBINAZIONI = [
    [],
    ["passaggio prudente"],
    ["passaggio"],
    ["al massimo uno"],
    ["logaritmica"],
    ["lineare"],
    ["accoppiamento"],
    ["fusione a coppie"],
    ["fusione E"],
    ["fusione"],
    ["passaggio", "fusione a coppie"],
    ["passaggio prudente", "al massimo uno"],
    ["passaggio", "accoppiamento"],
    ["fusione a coppie", "accoppiamento"],
    ["lineare", "accoppiamento"],
    ["passaggio", "fusione a coppie", "fusione E", "accoppiamento", "lineare", "logaritmica", "al massimo uno"],
]


def _scrivi_cnf(percorso, variabili, clausole):
    with open(percorso, "w") as f:
        f.write(f"p cnf {variabili} {len(clausole)}\n")
        for c in clausole:
            f.write(" ".join(map(str, c)) + " 0\n")


def _ritraduci(x, negate):
    if isinstance(x, int):
        return -x if abs(x) in negate else x
    if isinstance(x, list):
        return [_ritraduci(y, negate) for y in x]
    return x


def prova_combinazione(generatore, variabili, clausole, combinazione):
    stato = Stato(variabili, clausole)
    for nome in combinazione:
        PASSI[nome](stato)
    stato.negate = set()
    try:
        n1_polarita(stato)
    except Fallito as e:
        stato.diario.append(str(e))
    orientate = [[-l if abs(l) in stato.negate else l for l in c] for c in stato.corrente]
    with tempfile.TemporaryDirectory() as d:
        cnf = os.path.join(d, "n.cnf")
        out = os.path.join(d, "p.json")
        _scrivi_cnf(cnf, stato.prossima - 1, orientate)
        codice, _, errori = esegui_con_limite([sys.executable, "-I", generatore, cnf, out],
                                              LIMITE_GENERATORE)
        if codice is None:
            raise Fallito(f"generatore oltre i {LIMITE_GENERATORE} s")
        if codice != 0:
            ultima = (errori.strip().splitlines() or ["?"])[-1]
            raise Fallito(f"generatore rifiuta: {ultima[:90]}")
        with open(out, encoding="utf-8") as f:
            p = json.load(f)
    defs = [{k: (_ritraduci(v, stato.negate) if k != "nuova" else v) for k, v in dd.items()} for dd in p["definizioni"]]
    lemmi_gen = _ritraduci(p["lemmi"], stato.negate)
    # il generatore puo' aver letto male la formula: si verifica la sua prova prima di accettarla
    ctrl = Controllore(stato.originali + stato._clausole_definizioni() + stato.lemmi)
    for dd in defs:
        for c in (xor_clausole(dd["nuova"], *dd["xor"]) if "xor" in dd else clausole_definizione(dd["nuova"], dd["or_di_and"])):
            ctrl.aggiungi(c)
    for i, lemma in enumerate(lemmi_gen):
        if not ctrl.segue(lemma):
            raise Fallito(f"la prova del generatore non regge al lemma {i}: ha letto male la formula")
        ctrl.aggiungi(lemma)
        if not lemma:
            break
    else:
        raise Fallito("la prova del generatore non arriva alla clausola vuota")
    return {"definizioni": stato.definizioni + defs,
            "lemmi": stato.lemmi + lemmi_gen,
            "normalizzazione": combinazione, "diario": stato.diario,
            "lemmi_normalizzazione": len(stato.lemmi)}


def normalizza(generatore, cnf, uscita=None, verboso=True):
    """`generatore` puo' essere un percorso o una lista di percorsi: per ogni
    combinazione di normalizzatori si provano i generatori nell'ordine."""
    generatori = [generatore] if isinstance(generatore, str) else list(generatore)
    # la rete di sicurezza (prova del risolutore) si usa solo se nessun generatore
    # strutturato funziona con nessuna combinazione di normalizzatori
    reti = [g for g in generatori if os.path.basename(g).startswith("rete_")]
    cercatori = [g for g in generatori if os.path.basename(g).startswith("invarianti")]
    generatori = [g for g in generatori if g not in reti and g not in cercatori]
    variabili, clausole = leggi_cnf(cnf)
    tentativi = []
    if cercatori:
        # invarianti lineari modulo p: rapidissimi e, quando ci sono, il certificato piu' corto.
        # Il certificato e' algebrico (equazioni + moltiplicatori) e viene ricontrollato da zero.
        sys.path.insert(0, os.path.dirname(os.path.abspath(cercatori[0])))
        import farkas_cricche
        import invarianti
        # due cercatori algebrici: invarianti modulo p (parita', conteggi modulo p) e Farkas su
        # cricche (conteggi "uno a uno": cassetti, scacchiera). Certificati ricontrollati da zero.
        for modulo, nome_gen in ((invarianti, "invarianti.py"), (farkas_cricche, "farkas_cricche.py")):
            cert = modulo.cerca(variabili, clausole)
            if cert is not None and modulo.verifica(clausole, cert):
                if uscita:
                    with open(uscita, "w", encoding="utf-8") as f:
                        json.dump(cert, f)
                if verboso:
                    print("accettata con: " + cert["commento"])
                dim = len(cert["equazioni"]) if "equazioni" in cert else len(cert["vincoli"])
                return {"definizioni": [], "lemmi": [], "normalizzazione": [], "generatore": nome_gen,
                        "certificato": cert, "dimensione": dim, "diario": [cert["commento"]],
                        "tentativi": tentativi}
            tentativi.append(([], f"{nome_gen}: nessun certificato"))
    giri = [(c, generatori) for c in COMBINAZIONI] + [([], reti)] if reti else [(c, generatori) for c in COMBINAZIONI]
    for combinazione, generatori in giri:
        risultato = None
        for gen in generatori:
            try:
                risultato = prova_combinazione(gen, variabili, clausole, combinazione)
                risultato["generatore"] = os.path.basename(gen)
                break
            except Fallito as e:
                tentativi.append((combinazione, f"{os.path.basename(gen)}: {e}"))
        if risultato is None:
            continue
        if uscita:
            with open(uscita, "w", encoding="utf-8") as f:
                json.dump({"commento": "normalizzatori: " + " + ".join(combinazione or ["nessuno"]) + " | generatore: " + risultato["generatore"],
                           "definizioni": risultato["definizioni"], "lemmi": risultato["lemmi"]}, f)
        if verboso:
            print("accettata con:", " + ".join(combinazione) or "nessun normalizzatore", "| generatore:", risultato["generatore"])
            for riga in risultato["diario"]:
                print("   ", riga)
        risultato["tentativi"] = tentativi
        return risultato
    if verboso:
        print("nessuna combinazione funziona; ultimi motivi:")
        for comb, motivo in tentativi[-3:]:
            print("   ", " + ".join(comb) or "nessuno", "->", motivo)
    return {"tentativi": tentativi}


if __name__ == "__main__":
    # Uso: normalizzatori.py <generatore[,generatore...]> <istanza.cnf> <prova.json>
    # Stampa una riga finale che comincia con ESITO o FALLITO, cosi' chi lo
    # lancia da fuori (con un limite di tempo) puo' leggerne il risultato.
    _gen = sys.argv[1].split(",")
    _r = normalizza(_gen if len(_gen) > 1 else _gen[0], sys.argv[2], sys.argv[3])
    if "definizioni" in _r:
        print("ESITO|" + (" + ".join(_r["normalizzazione"]) or "nessuno")
              + "|" + _r.get("generatore", "") + "|" + str(_r.get("dimensione", len(_r["lemmi"]))))
    else:
        print("FALLITO|" + (_r["tentativi"][-1][1].replace("|", " ") if _r["tentativi"] else ""))
