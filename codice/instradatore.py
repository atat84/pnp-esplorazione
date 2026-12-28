"""
Instradatore: guarda una formula e sceglie la "conoscenza" da applicare.

Riceve una formula scritta solo in clausole (nessun suggerimento su cosa sia) e:

  0. SMASCHERA i gruppi di 2 o 3 variabili che la formula usa solo attraverso
     una loro combinazione (per esempio x = a E b, x = a diverso da b,
     x = maggioranza di a, b, c) e li fonde in una variabile sola
  1. cerca EQUAZIONI DI PARITA' nascoste nelle clausole  -> algebra (Gauss)
  2. cerca gruppi "AL MASSIMO UNO" nascosti nelle clausole, qualunque sia il
     segno delle variabili                               -> conteggio (CP-SAT)
  3. se non riconosce nulla -> GARA: fa avanzare a turno piu' metodi con
     budget crescenti e tiene il primo che conclude

Garanzie:
  - ogni risposta "la soluzione esiste" e' accompagnata dalla soluzione,
    ricontrollata sulla formula ORIGINALE;
  - ogni "non esiste" trovato con Gauss e' ricontrollato sommando le equazioni;
  - gli altri "non esiste" si fidano del solver (nel banco di prova sono
    confrontati con il CDCL).
L'instradatore non sbaglia risposta. Non garantisce invece di essere veloce.

Banco di prova (campagna "rosso contro blu", vedi campagna.md): ogni formula
in sei versioni
  - in chiaro       : come esce dai generatori di esperimento_sat.py
  - mescolata       : variabili rinominate, clausole in ordine casuale
  - invertita       : meta' delle variabili scambiate con la loro negazione
  - mascherata E    : ogni variabile x sostituita da (a E b)
  - mascherata XOR  : ogni variabile x sostituita da (a diverso da b)
  - mascherata MAG  : ogni variabile x sostituita da maggioranza(a, b, c)
piu' i "cassetti binari": lo stesso problema dei cassetti scritto in un altro
modo, senza nessuna variabile sostituita.

Tutto il lavoro di riconoscimento viene contato e riportato: non e' gratis.

Uso (dalla cartella del tema):  ..\\.venv\\Scripts\\python ..\\codice\\instradatore.py
Produce: instradatore.png e instradatore.csv
"""

import csv
import itertools
import random
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ortools.sat.python import cp_model
from pysat.solvers import Glucose4

from esperimento_sat import cassetti, parita, regine, sat_casuale

LIMITE_SECONDI_CONTEGGIO = 60
LIMITE_SECONDI_CONTROLLO = 15   # per la colonna "solo CP-SAT"
LIMITE_CONFLITTI_CDCL = 2_000_000
BUDGET_GARA = [1_000, 8_000, 64_000]   # conflitti concessi a ogni giro di gara


# --------------------------------------------------------------------------
# Solver di base (restituiscono anche la soluzione, quando esiste)
# --------------------------------------------------------------------------

def _modello_da_lista(valori):
    return {abs(l): l > 0 for l in valori}


def cdcl(clausole, limite=LIMITE_CONFLITTI_CDCL):
    """Regole imparate (Glucose).
    Restituisce (esiste, modello, conflitti + 1); esiste e' None se supera
    il limite."""
    with Glucose4(bootstrap_with=clausole) as solver:
        solver.conf_budget(limite)
        esito = solver.solve_limited()
        passi = solver.accum_stats()["conflicts"] + 1
        if esito is None:
            return None, None, passi
        modello = _modello_da_lista(solver.get_model()) if esito else None
        return esito, modello, passi


def _letterale(x, l):
    return x[l] if l > 0 else x[-l].Not()


def conteggio(variabili, gruppi, altre, limite_conflitti=None):
    """CP-SAT: ogni gruppo di letterali diventa "somma <= 1", ogni altra
    clausola "somma >= 1".
    Restituisce (esiste, modello, conflitti + 1); esiste e' None se non
    conclude entro i limiti."""
    # Se in un gruppo una variabile compare negata, si lavora direttamente
    # sulla sua negazione: cosi' il solver vede somme di variabili semplici.
    rovesciate = {abs(l) for gruppo in gruppi for l in gruppo if l < 0}
    rovesciate -= {l for gruppo in gruppi for l in gruppo if l > 0}

    def orienta(c):
        return [-l if abs(l) in rovesciate else l for l in c]

    modello = cp_model.CpModel()
    x = [None] + [modello.new_bool_var(f"x{i}") for i in range(1, variabili + 1)]
    for gruppo in gruppi:
        modello.add(sum(_letterale(x, l) for l in orienta(gruppo)) <= 1)
    for c in altre:
        modello.add(sum(_letterale(x, l) for l in orienta(c)) >= 1)
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.max_time_in_seconds = LIMITE_SECONDI_CONTEGGIO
    if limite_conflitti:
        solver.parameters.max_number_of_conflicts = limite_conflitti
    stato = solver.solve(modello)
    passi = solver.num_conflicts + 1
    if stato == cp_model.INFEASIBLE:
        return False, None, passi
    if stato in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        valori = {v: bool(solver.value(x[v])) != (v in rovesciate)
                  for v in range(1, variabili + 1)}
        return True, valori, passi
    return None, None, passi


def gauss(equazioni):
    """Somma le equazioni pari/dispari tra loro.
    Restituisce (esiste, modello, somme + 1, certificato). Se la soluzione
    non esiste, il certificato e' l'elenco delle equazioni che sommate
    danno "0 = 1"."""
    somme = 0
    ridotte = []  # (variabile guida, riga, insieme delle equazioni sommate)
    for indice, (variabili, resto) in enumerate(equazioni):
        riga = 0
        for v in variabili:
            riga ^= 1 << v
        riga |= resto
        usate = {indice}
        for guida, altra, usate_altra in ridotte:
            if riga >> guida & 1:
                riga ^= altra
                usate ^= usate_altra
                somme += 1
        if riga == 1:
            return False, None, somme + 1, sorted(usate)
        if riga:
            ridotte.append((riga.bit_length() - 1, riga, usate))
    valori = defaultdict(bool)
    for guida, riga, _ in reversed(ridotte):
        valore = riga & 1
        for v in range(1, guida):
            if riga >> v & 1 and valori[v]:
                valore ^= 1
        valori[guida] = bool(valore)
    return True, valori, somme + 1, None


def controlla_certificato_gauss(equazioni, certificato):
    """Vero se le equazioni indicate, sommate, danno davvero "0 = 1"."""
    conteggi, resto = defaultdict(int), 0
    for indice in certificato:
        variabili, r = equazioni[indice]
        resto ^= r
        for v in variabili:
            conteggi[v] ^= 1
    return resto == 1 and not any(conteggi.values())


def soddisfa(modello, clausole):
    """Vero se l'assegnazione rende vere tutte le clausole."""
    return all(any(modello.get(abs(l), False) == (l > 0) for l in c)
               for c in clausole)


# --------------------------------------------------------------------------
# Passo -1: pre-elaborazione standard (propagazione delle unita', eliminazione
# delle variabili con poche occorrenze). E' quello che ogni solver fa prima di
# cominciare; senza, basta aggiungere variabili "di passaggio" per accecare
# il riconoscimento (secondo rosso, mosse 1-3).
# --------------------------------------------------------------------------

def pre_elabora(clausole, limite_occorrenze=8):
    """Restituisce (clausole semplificate, ricostruzione, passi).
    `ricostruzione` e' una lista di passi da rifare all'indietro per
    completare una soluzione della formula semplificata."""
    formula = _Formula(clausole)
    ricostruzione = []
    passi = sum(len(c) for c in clausole)
    cambiato = True
    while cambiato:
        cambiato = False
        # Propagazione delle unita'
        unita = next((c for c in formula.clausole.values() if len(c) == 1), None)
        if unita is not None:
            l = next(iter(unita))
            ricostruzione.append(("fissa", l))
            for indice in list(formula.dove[abs(l)]):
                c = formula.clausole[indice]
                formula.togli(indice)
                passi += 1
                if l in c:
                    continue
                resto = c - {-l}
                if not resto:              # clausola vuota: insoddisfacibile
                    formula.aggiungi([l])
                    formula.aggiungi([-l])
                    return formula.lista(), ricostruzione, passi
                formula.aggiungi(resto)
            cambiato = True
            continue
        # Eliminazione di una variabile per risoluzione, se non fa crescere
        # la formula: tipico delle variabili "di passaggio" introdotte da
        # una riscrittura (compaiono una o due volte per segno).
        for v in sorted(formula.dove, key=lambda v: len(formula.dove[v])):
            indici = formula.dove[v]
            if not indici:
                continue
            if len(indici) > limite_occorrenze:
                break
            pos = [formula.clausole[i] for i in indici if v in formula.clausole[i]]
            neg = [formula.clausole[i] for i in indici if -v in formula.clausole[i]]
            risolventi = set()
            tautologie = 0
            for a in pos:
                for b in neg:
                    r = (a - {v}) | (b - {-v})
                    passi += 1
                    if any(-l in r for l in r):
                        tautologie += 1
                    else:
                        risolventi.add(frozenset(r))
            if len(risolventi) > len(indici):
                continue
            ricostruzione.append(("risolvi", v, [set(c) for c in pos + neg]))
            for indice in list(indici):
                formula.togli(indice)
            for r in risolventi:
                if not r:
                    formula.aggiungi([v])
                    formula.aggiungi([-v])
                    return formula.lista(), ricostruzione, passi
                formula.aggiungi(r)
            cambiato = True
            break
    return formula.lista(), ricostruzione, passi


def ricostruisci(modello, ricostruzione):
    """Completa una soluzione della formula pre-elaborata."""
    completo = dict(modello)
    for passo in reversed(ricostruzione):
        if passo[0] == "fissa":
            completo[abs(passo[1])] = passo[1] > 0
        else:
            _, v, clausole = passo
            # v deve rendere vere le sue clausole originali: si prova un
            # valore, e se una clausola resta falsa si prende l'altro.
            completo[v] = True
            if not soddisfa(completo, clausole):
                completo[v] = False
    return completo


# --------------------------------------------------------------------------
# Passo 0: smascherare i gruppi di variabili usati come una sola
# --------------------------------------------------------------------------

class _Formula:
    """Clausole con un indice "variabile -> clausole in cui compare"."""

    def __init__(self, clausole):
        self.clausole = {}
        self.presenti = {}
        self.dove = defaultdict(set)
        self.prossimo = 0
        for c in clausole:
            self.aggiungi(c)

    def aggiungi(self, c):
        c = frozenset(c)
        if c in self.presenti or any(-l in c for l in c):
            return
        self.clausole[self.prossimo] = c
        self.presenti[c] = self.prossimo
        for l in c:
            self.dove[abs(l)].add(self.prossimo)
        self.prossimo += 1

    def togli(self, indice):
        c = self.clausole.pop(indice)
        del self.presenti[c]
        for l in c:
            self.dove[abs(l)].discard(indice)

    def lista(self):
        return [sorted(c, key=abs) for c in self.clausole.values()]


def _esamina(formula, gruppo):
    """La formula usa le variabili del gruppo solo attraverso una loro
    combinazione? Per ogni "resto" di clausola si raccolgono le combinazioni
    di valori del gruppo che quella parte di formula vieta. Se i divieti
    sono sempre lo stesso insieme P, il suo complementare, o tutto, allora
    conta solo se il gruppo "sta in P": una variabile nuova basta.
    Restituisce (P, divieti per resto, clausole coinvolte, passi) oppure None."""
    k = len(gruppo)
    posizione = {v: i for i, v in enumerate(gruppo)}
    tutto = (1 << (1 << k)) - 1
    indici = set().union(*(formula.dove[v] for v in gruppo))
    divieti = defaultdict(int)
    for indice in indici:
        resto, fissi = [], {}
        for l in formula.clausole[indice]:
            if abs(l) in posizione:
                fissi[posizione[abs(l)]] = l < 0   # valore che rende falso l
            else:
                resto.append(l)
        maschera = 0
        for combinazione in range(1 << k):
            if all((combinazione >> i & 1) == valore for i, valore in fissi.items()):
                maschera |= 1 << combinazione
        divieti[frozenset(resto)] |= maschera
    p = None
    for maschera in divieti.values():
        if maschera == tutto:
            continue
        if p is None:
            p = maschera
        elif maschera != p and maschera != tutto ^ p:
            return None, len(indici)
    if p is None:
        return None, len(indici)
    return (p, divieti, indici), len(indici)


def _candidati(formula, v, quanti):
    """Le variabili che compaiono piu' spesso insieme a v."""
    conteggi = defaultdict(int)
    for indice in formula.dove[v]:
        for l in formula.clausole[indice]:
            if abs(l) != v:
                conteggi[abs(l)] += 1
    return sorted(conteggi, key=lambda w: (-conteggi[w], w))[:quanti]


def _gemelli(formula, v):
    """Variabili che hanno una clausola identica a una di v, a parte v."""
    trovati = set()
    for indice in list(formula.dove[v])[:2]:
        c = formula.clausole[indice]
        l = next(x for x in c if abs(x) == v)
        resto = c - {l}
        if not resto:
            continue
        # tra le clausole di una variabile del resto, quelle uguali a
        # "resto + un altro letterale"
        w = abs(next(iter(resto)))
        for altro in formula.dove[w]:
            d = formula.clausole[altro]
            if len(d) == len(c) and resto < d:
                trovati.add(abs(next(iter(d - resto))))
    trovati.discard(v)
    return trovati


def smaschera(clausole, taglie=(2, 3)):
    """Fonde ripetutamente in una variabile sola i gruppi di 2 o 3 variabili
    che la formula usa solo attraverso una loro combinazione.
    Restituisce (clausole semplificate, fusioni, passi di riconoscimento).
    Ogni fusione e' (rappresentante, gruppo, combinazione che lo rende vero,
    combinazione che lo rende falso)."""
    formula = _Formula(clausole)
    fusioni = []
    passi = sum(len(c) for c in clausole)
    cambiato = True
    while cambiato:
        cambiato = False
        for k in taglie:
            for v in sorted(formula.dove):
                if not formula.dove[v]:
                    continue
                vicini = _candidati(formula, v, 4 if k == 2 else 8)
                vicini = list(dict.fromkeys(vicini + sorted(_gemelli(formula, v))))
                passi += len(formula.dove[v])
                validi = []
                for altri in itertools.combinations(vicini, k - 1):
                    gruppo = (v,) + altri
                    esito, costo = _esamina(formula, gruppo)
                    passi += costo
                    if esito is not None:
                        validi.append((gruppo, esito))
                        if len(validi) > 1:
                            break
                # Si fonde solo se il gruppo e' unico: con piu' gruppi validi
                # la scelta e' ambigua (per esempio una coppia dentro una
                # terna) e si rimanda.
                if len(validi) == 1:
                    gruppo, (p, divieti, indici) = validi[0]
                    tutto = (1 << (1 << k)) - 1
                    for indice in indici:
                        formula.togli(indice)
                    for resto, maschera in divieti.items():
                        if maschera == tutto:
                            if resto:
                                formula.aggiungi(resto)
                            else:              # contraddizione gia' evidente
                                formula.aggiungi([v])
                                formula.aggiungi([-v])
                        else:
                            formula.aggiungi(resto | {-v if maschera == p else v})
                    dentro = next(c for c in range(1 << k) if p >> c & 1)
                    fuori = next(c for c in range(1 << k) if not p >> c & 1)
                    fusioni.append((v, gruppo, dentro, fuori, p))  # p: combinazioni che rendono vero il rappresentante
                    cambiato = True
            if cambiato:
                break   # si ricomincia dai gruppi piccoli
    return formula.lista(), fusioni, passi


def rialza_modello(modello, fusioni):
    """Riporta una soluzione della formula smascherata su quella originale."""
    completo = dict(modello)
    for rappresentante, gruppo, dentro, fuori, *_ in reversed(fusioni):
        combinazione = dentro if completo.get(rappresentante, False) else fuori
        for i, v in enumerate(gruppo):
            completo[v] = bool(combinazione >> i & 1)
    return completo


# --------------------------------------------------------------------------
# Passi 1 e 2: riconoscere parita' e gruppi "al massimo uno"
# --------------------------------------------------------------------------

def trova_parita(clausole):
    """Un'equazione pari/dispari su k variabili compare come 2^(k-1) clausole
    sulle stesse variabili, tutte con lo stesso numero (pari o dispari) di
    negazioni. Restituisce (equazioni, clausole non spiegate, passi)."""
    gruppi = defaultdict(set)
    for c in clausole:
        gruppi[frozenset(abs(l) for l in c)].add(tuple(sorted(c)))
    equazioni, resto = [], []
    for variabili, gruppo in gruppi.items():
        k = len(variabili)
        negazioni = {sum(l < 0 for l in c) % 2 for c in gruppo}
        completo = all(len(c) == k for c in gruppo) and len(gruppo) == 2 ** (k - 1)
        if k >= 2 and completo and len(negazioni) == 1:
            equazioni.append((sorted(variabili), 1 - negazioni.pop()))
        else:
            resto.extend(list(c) for c in gruppo)
    return equazioni, resto, sum(len(c) for c in clausole)


def trova_al_massimo_uno(clausole):
    """Gruppi di letterali di cui al massimo uno puo' essere vero. La clausola
    (p O q) dice che "non p" e "non q" non possono essere veri insieme: si
    cercano gruppi in cui questo vale per ogni coppia.
    Restituisce (gruppi di letterali, altre clausole, passi)."""
    vicini = defaultdict(set)
    altre = []
    passi = len(clausole)
    for c in clausole:
        if len(c) == 2 and abs(c[0]) != abs(c[1]):
            a, b = -c[0], -c[1]
            vicini[a].add(b)
            vicini[b].add(a)
        else:
            altre.append(c)
    gruppi = []
    for a in sorted(vicini, key=lambda l: (abs(l), l)):
        while vicini[a]:
            b = min(vicini[a], key=lambda l: (abs(l), l))
            gruppo = [a, b]
            candidati = vicini[a] & vicini[b]
            while candidati:
                c = min(candidati, key=lambda l: (abs(l), l))
                gruppo.append(c)
                candidati &= vicini[c]
                passi += 1
            for x, y in itertools.combinations(gruppo, 2):
                vicini[x].discard(y)
                vicini[y].discard(x)
                passi += 1
            gruppi.append(gruppo)
    return gruppi, altre, passi


# --------------------------------------------------------------------------
# Passo 3: la gara tra metodi
# --------------------------------------------------------------------------

def gara(variabili, clausole):
    """Nessuna struttura riconosciuta: fa avanzare a turno CDCL e CP-SAT con
    budget crescenti. Il costo riportato e' la somma di TUTTO il lavoro
    speso, anche quello dei tentativi abbandonati."""
    spesi = 0
    with Glucose4(bootstrap_with=clausole) as solver:
        for budget in BUDGET_GARA:
            solver.conf_budget(budget)
            esito = solver.solve_limited()
            if esito is not None:
                modello = _modello_da_lista(solver.get_model()) if esito else None
                return "Gara: vince CDCL", esito, modello, \
                    spesi + solver.accum_stats()["conflicts"] + 1
            esito, modello, passi = conteggio(variabili, [], clausole, budget)
            spesi += passi
            if esito is not None:
                return "Gara: vince CP-SAT", esito, modello, \
                    spesi + solver.accum_stats()["conflicts"]
        solver.conf_budget(LIMITE_CONFLITTI_CDCL)
        esito = solver.solve_limited()
        modello = _modello_da_lista(solver.get_model()) if esito else None
        return "Gara: vince CDCL", esito, modello, \
            spesi + solver.accum_stats()["conflicts"] + 1


# --------------------------------------------------------------------------
# L'instradatore
# --------------------------------------------------------------------------

def instrada(variabili, clausole):
    """Restituisce un dizionario con: metodo, esiste (True/False/None),
    passi, riconoscimento, fusioni, controllo."""
    ridotte, ricostruzione, riconoscimento = pre_elabora(clausole)
    semplici, fusioni, passi = smaschera(ridotte)
    riconoscimento += passi

    def esito(metodo, esiste, modello, passi, controllo="mi fido del solver"):
        if esiste:
            completo = ricostruisci(rialza_modello(modello, fusioni), ricostruzione)
            if not soddisfa(completo, clausole):
                raise AssertionError(f"{metodo}: soluzione non valida")
            controllo = "soluzione ricontrollata"
        return {"metodo": metodo, "esiste": esiste, "passi": passi,
                "riconoscimento": riconoscimento, "fusioni": len(fusioni),
                "eliminate": len(ricostruzione),
                "controllo": controllo if esiste is not None else "nessuna risposta"}

    equazioni, resto, passi = trova_parita(semplici)
    riconoscimento += passi
    if equazioni:
        esiste, modello, somme, certificato = gauss(equazioni)
        if not esiste:
            if not controlla_certificato_gauss(equazioni, certificato):
                raise AssertionError("Gauss: certificato non valido")
            return esito("Algebra (Gauss)", False, None, somme,
                         "contraddizione ricontrollata")
        if not resto:
            return esito("Algebra (Gauss)", True, modello, somme)

    gruppi, altre, passi = trova_al_massimo_uno(semplici)
    riconoscimento += passi
    if any(len(g) >= 3 for g in gruppi):
        esiste, modello, passi = conteggio(variabili, gruppi, altre)
        if esiste is not None:
            return esito("Conteggio", esiste, modello, passi)

    metodo, esiste, modello, passi = gara(variabili, semplici)
    return esito(metodo, esiste, modello, passi)


# --------------------------------------------------------------------------
# Travestimenti (le mosse della squadra rossa)
# --------------------------------------------------------------------------

def mescola(variabili, clausole):
    """Rinomina le variabili a caso e rimescola clausole e letterali."""
    nomi = list(range(1, variabili + 1))
    random.shuffle(nomi)
    nuove = [[(nomi[abs(l) - 1] if l > 0 else -nomi[abs(l) - 1]) for l in c]
             for c in clausole]
    for c in nuove:
        random.shuffle(c)
    random.shuffle(nuove)
    return variabili, nuove


def inverti(variabili, clausole):
    """Scambia meta' delle variabili con la loro negazione."""
    scambiate = set(random.sample(range(1, variabili + 1), variabili // 2))
    return variabili, [[-l if abs(l) in scambiate else l for l in c]
                       for c in clausole]


def _sostituisci(variabili, clausole, k, positivo, negativo):
    """Sostituisce ogni variabile x con una formula su k variabili nuove.
    `positivo(*nuove)` e `negativo(*nuove)` danno le clausole che esprimono
    rispettivamente "x" e "non x"."""
    risultato = []
    for c in clausole:
        pezzi = []
        for l in c:
            nuove = [k * (abs(l) - 1) + i + 1 for i in range(k)]
            pezzi.append(positivo(*nuove) if l > 0 else negativo(*nuove))
        for scelta in itertools.product(*pezzi):
            risultato.append(sorted({l for parte in scelta for l in parte}, key=abs))
    return k * variabili, risultato


def maschera_e(variabili, clausole):
    """x diventa (a E b)."""
    return _sostituisci(variabili, clausole, 2,
                        lambda a, b: [[a], [b]],
                        lambda a, b: [[-a, -b]])


def maschera_xor(variabili, clausole):
    """x diventa (a diverso da b)."""
    return _sostituisci(variabili, clausole, 2,
                        lambda a, b: [[a, b], [-a, -b]],
                        lambda a, b: [[a, -b], [-a, b]])


def maschera_maggioranza(variabili, clausole):
    """x diventa "almeno due tra a, b, c sono vere"."""
    return _sostituisci(variabili, clausole, 3,
                        lambda a, b, c: [[a, b], [a, c], [b, c]],
                        lambda a, b, c: [[-a, -b], [-a, -c], [-b, -c]])


def cassetti_binari(bit):
    """Lo stesso problema dei cassetti, scritto in un altro modo: i cassetti
    sono 2^bit e ogni piccione scrive in binario il numero del suo cassetto.
    Per ogni coppia di piccioni e ogni cassetto: non possono indicare
    entrambi quel cassetto. Nessuna variabile "piccione p nel cassetto c"."""
    cassetti_n = 2 ** bit
    piccioni = cassetti_n + 1

    def var(p, i):
        return p * bit + i + 1

    clausole = []
    for p1 in range(piccioni):
        for p2 in range(p1 + 1, piccioni):
            for c in range(cassetti_n):
                # falsa esattamente quando p1 e p2 scrivono entrambi c
                clausole.append([(-var(p, i) if c >> i & 1 else var(p, i))
                                 for p in (p1, p2) for i in range(bit)])
    return piccioni * bit, clausole


VERSIONI = [
    ("in chiaro", lambda v, c: (v, c)),
    ("mescolata", mescola),
    ("invertita", inverti),
    ("mascherata E", maschera_e),
    ("mascherata XOR", maschera_xor),
    ("mascherata MAG", maschera_maggioranza),
]


# --------------------------------------------------------------------------
# Banco di prova
# --------------------------------------------------------------------------

def formule_di_prova():
    """Elenco di (nome, versione, variabili, clausole)."""
    random.seed(2026)
    v_parita, _, c_parita = parita(30)
    basi = [
        ("Cassetti (5)", *cassetti(5)),
        ("Parita' (30 nodi)", v_parita, c_parita),
        ("Regine (8)", *regine(8)),
        ("Casuale (80 var.)", *sat_casuale(80)),
    ]
    prove = [(nome, versione, *trasforma(v, c))
             for nome, v, c in basi for versione, trasforma in VERSIONI]
    for bit in (2, 3):   # con 4 bit (17 piccioni) ogni metodo supera i limiti
        prove.append((f"Cassetti binari ({2 ** bit})", "altra scrittura",
                      *cassetti_binari(bit)))
    return prove


def solo_cpsat(variabili, clausole):
    """Controllo: CP-SAT sulle clausole cosi' come sono, senza il nostro
    riconoscimento. Restituisce i conflitti + 1, o None oltre il tempo."""
    global LIMITE_SECONDI_CONTEGGIO
    salvato, LIMITE_SECONDI_CONTEGGIO = LIMITE_SECONDI_CONTEGGIO, LIMITE_SECONDI_CONTROLLO
    try:
        esiste, _, passi = conteggio(variabili, [], clausole)
    finally:
        LIMITE_SECONDI_CONTEGGIO = salvato
    return passi if esiste is not None else None


def esegui():
    righe = []
    print(f"{'formula':<21} {'versione':<16} {'var.':>5} {'solo CDCL':>10} "
          f"{'solo CP-SAT':>11} {'instrad.':>9} {'scelta':<19} {'fuse':>5} "
          f"{'riconosc.':>10}  controllo")
    for nome, versione, variabili, clausole in formule_di_prova():
        esiste_cdcl, _, passi_cdcl = cdcl(clausole)
        passi_cpsat = solo_cpsat(variabili, clausole)
        r = instrada(variabili, clausole)
        if None not in (esiste_cdcl, r["esiste"]):
            assert r["esiste"] == esiste_cdcl, f"risposte diverse: {nome} {versione}"
        righe.append((nome, versione, variabili,
                      passi_cdcl if esiste_cdcl is not None else None,
                      r["metodo"], r["passi"] if r["esiste"] is not None else None,
                      r["riconoscimento"], r["fusioni"], r["controllo"],
                      passi_cpsat))
        print(f"{nome:<21} {versione:<16} {variabili:>5} "
              f"{righe[-1][3] or 'troppo':>10} {passi_cpsat or 'troppo':>11} "
              f"{righe[-1][5] or 'troppo':>9} {r['metodo']:<19} "
              f"{r['fusioni']:>5} {r['riconoscimento']:>10}  {r['controllo']}",
              flush=True)
    return righe


COLORI = {"Algebra (Gauss)": "#7d3c98", "Conteggio": "#2e8b57",
          "Gara: vince CDCL": "#1f6fb2", "Gara: vince CP-SAT": "#c77d00"}


def disegna(righe):
    etichette = [f"{r[0]}\n{r[1]}" for r in righe]
    posizioni = range(len(righe))
    solo_cdcl = [r[3] or LIMITE_CONFLITTI_CDCL for r in righe]
    instradato = [r[5] or LIMITE_CONFLITTI_CDCL for r in righe]
    fig, asse = plt.subplots(figsize=(11, 16))
    asse.barh([p - 0.2 for p in posizioni], solo_cdcl, height=0.38,
              color="#b0b0b0", label="Solo CDCL (barra piena = oltre il limite)")
    for metodo, colore in COLORI.items():
        punti = [(p, v) for p, v, r in zip(posizioni, instradato, righe)
                 if r[4] == metodo]
        if punti:
            asse.barh([p + 0.2 for p, _ in punti], [v for _, v in punti],
                      height=0.38, color=colore,
                      label=f"Instradatore -> {metodo}")
    asse.set_xscale("log")
    asse.set_yticks(list(posizioni))
    asse.set_yticklabels(etichette, fontsize=9)
    asse.invert_yaxis()
    asse.set_xlabel("vicoli ciechi o somme (scala logaritmica)")
    asse.set_title("Instradatore contro CDCL da solo, dopo cinque giri di travestimenti")
    asse.grid(True, axis="x", alpha=0.3)
    asse.legend(loc="upper center", bbox_to_anchor=(0.5, -0.04), ncol=2)
    fig.tight_layout()
    fig.savefig("instradatore.png", dpi=130)


if __name__ == "__main__":
    risultati = esegui()
    with open("instradatore.csv", "w", newline="", encoding="utf-8") as f:
        scrittore = csv.writer(f)
        scrittore.writerow(["formula", "versione", "variabili", "passi_solo_cdcl",
                            "metodo_scelto", "passi_instradatore",
                            "passi_riconoscimento", "variabili_fuse", "controllo",
                            "passi_solo_cpsat"])
        scrittore.writerows(risultati)
    disegna(risultati)
    print("\nCreati instradatore.png e instradatore.csv")
