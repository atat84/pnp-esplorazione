"""
Catena di lemmi per le PARITA' di Tseitin (seguito di ipotesi1.md).

Una formula di parita' su un grafo chiede, per ogni nodo, che il numero di
archi "veri" attorno al nodo sia pari (dispari per un solo nodo). Sommando
tutte le equazioni ogni arco conta due volte, quindi la somma e' pari, ma
il lato destro e' dispari: contraddizione. La risoluzione non lo sa fare
in tempo polinomiale sui grafi espansori (Urquhart 1987); la risoluzione
ESTESA si', perche' puo' DEFINIRE variabili nuove per le somme parziali
(Tseitin 1968).

La catena di riferimento costruita qui e' l'eliminazione di Gauss scritta
in clausole:
  - F e' una variabile definita sempre falsa (F := x1 e non x1).
  - Il "taglio" e' l'insieme degli archi che toccano un nodo gia' elaborato
    e uno no. La somma degli archi del taglio e' rappresentata da una CATENA
    di variabili nuove: c_j = c_(j-1) XOR arco_j, con c_0 = F, archi in
    ordine fisso.
  - Lemma portante: "fine della catena = somma dei lati destri dei nodi
    elaborati" (una clausola di un solo letterale).
  - Elaborare un nodo = inserire o togliere i suoi tre archi dal taglio.
    Ogni inserimento/rimozione crea una catena nuova dal punto che cambia in
    poi, e si prova per lemmi (uno per posizione, con divisione in casi su
    una sola variabile) che la nuova catena vale la vecchia XOR l'arco.
  - Alla fine il taglio e' vuoto: la fine della catena e' F, il lemma dice
    F = 1, ma F = 0 per definizione: clausola vuota.
Ogni lemma segue dai precedenti per sola propagazione delle unita' (RUP),
e il controllore qui sotto lo verifica senza fidarsi di nulla.

Uso:
  ..\\.venv\\Scripts\\python ..\\codice\\catena_parita.py                 esperimento completo
  ..\\.venv\\Scripts\\python ..\\codice\\catena_parita.py controlla F.cnf P.json
        controlla una catena proposta (definizioni + lemmi) sul file F.cnf
Produce: catena_parita.csv e catena_parita.png
"""

import bisect
import csv
import itertools
import json
import random
import sys
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pysat.solvers import Glucose4

from esperimento_sat import parita


# --------------------------------------------------------------------------
# Controllore RUP con indice (non si fida del solver ne' di chi propone)
# --------------------------------------------------------------------------

class Controllore:
    def __init__(self, clausole):
        self.clausole = []
        self.indice = {}          # letterale -> indici delle clausole che lo contengono
        for c in clausole:
            self.aggiungi(c)

    def aggiungi(self, c):
        c = list(c)
        i = len(self.clausole)
        self.clausole.append(c)
        for l in c:
            self.indice.setdefault(l, []).append(i)

    def segue(self, lemma):
        """Vero se negando `lemma` la propagazione delle unita' trova una
        contraddizione (RUP)."""
        valore = {}
        coda = []
        for l in lemma:
            if valore.get(abs(l), l < 0) != (l < 0):
                return True                       # lemma tautologico
            valore[abs(l)] = l < 0                # negazione del lemma
            coda.append(l)                        # l e' diventato falso
        # RUP standard: si parte propagando anche le unita' gia' presenti
        for c in self.clausole:
            if len(c) == 1:
                l = c[0]
                if valore.get(abs(l), l > 0) != (l > 0):
                    return True
                if abs(l) not in valore:
                    valore[abs(l)] = l > 0
                    coda.append(-l)
        while coda:
            falso = coda.pop()                    # letterale appena reso falso
            for i in self.indice.get(falso, ()):
                liberi, vera = [], False
                for l in self.clausole[i]:
                    v = valore.get(abs(l))
                    if v is None:
                        liberi.append(l)
                    elif v == (l > 0):
                        vera = True
                        break
                if vera:
                    continue
                if not liberi:
                    return True
                if len(liberi) == 1:
                    l = liberi[0]
                    valore[abs(l)] = l > 0
                    coda.append(-l)
        return False


# --------------------------------------------------------------------------
# Catena di riferimento
# --------------------------------------------------------------------------

def xor_clausole(z, a, b):
    """z = a XOR b (a, b letterali; z variabile) in 4 clausole."""
    return [[-z, a, b], [-z, -a, -b], [z, -a, b], [z, a, -b]]


def eq_xor_clausole(z, a, b):
    """Le 4 clausole di 'z = a XOR b' viste come LEMMA da provare."""
    return xor_clausole(z, a, b)


class Catena:
    """Costruisce definizioni e lemmi per parita(n)."""

    def __init__(self, variabili, equazioni):
        self.prossima = variabili + 1
        self.definizioni = []
        self.lemmi = []
        self.equazioni = equazioni
        # F := x1 AND NOT x1, sempre falsa
        self.F = self.nuova()
        self.definizioni += [[-self.F, 1], [-self.F, -1], [self.F, -1, 1]]
        self.lemmi.append([-self.F])

    def nuova(self):
        v = self.prossima
        self.prossima += 1
        return v

    def definisci_xor(self, a, b):
        z = self.nuova()
        self.definizioni += xor_clausole(z, a, b)
        return z

    def prova_eq_xor(self, z, a, b, caso=None):
        """Aggiunge i lemmi che provano z = a XOR b. Se `caso` e' una
        variabile, prima prova le 4 clausole con il caso aggiunto, poi le
        clausole pulite."""
        for cl in eq_xor_clausole(z, a, b):
            if caso is not None:
                self.lemmi.append(cl + [-caso])
                self.lemmi.append(cl + [caso])
            self.lemmi.append(cl)

    def costruisci(self):
        # taglio: lista ordinata di archi; catena: variabili c_0..c_m
        taglio, catena = [], [self.F]
        somma_destra = 0
        for archi, r in self.equazioni:
            fine_prima = catena[-1]
            fini = []
            for arco in archi:
                taglio, catena = self.aggiorna(taglio, catena, arco)
                fini.append(catena[-1])
            # fine3 = fine_prima XOR e1 XOR e2 XOR e3 e' gia' provato a pezzi;
            # ora: fine3 = somma_destra XOR r, per casi su e1, e2
            nuovo = somma_destra ^ r
            unita = fini[-1] if nuovo else -fini[-1]
            e1, e2 = archi[0], archi[1]
            for a, b in itertools.product((e1, -e1), (e2, -e2)):
                self.lemmi.append([unita, -a, -b])
            self.lemmi.append([unita, -e1])
            self.lemmi.append([unita, e1])
            self.lemmi.append([unita])
            somma_destra = nuovo
        assert not taglio, "il taglio deve essere vuoto alla fine"
        self.lemmi.append([])
        return self.definizioni, self.lemmi

    def aggiorna(self, taglio, catena, arco):
        p = bisect.bisect_left(taglio, arco)
        if p < len(taglio) and taglio[p] == arco:
            # rimozione: T' = T senza T[p]; nuova[j] = catena[j] per j <= p,
            # poi nuova[j] = nuova[j-1] XOR T'[j-1]. Lemma per j >= p:
            # nuova[j] = catena[j+1] XOR arco (caso sulla variabile T'[j-1]).
            nuovo_taglio = taglio[:p] + taglio[p + 1:]
            nuova = catena[:p + 1]
            for j in range(p + 1, len(nuovo_taglio) + 1):
                nuova.append(self.definisci_xor(nuova[j - 1], nuovo_taglio[j - 1]))
            for j in range(p, len(nuovo_taglio) + 1):
                if j == p:
                    self.prova_eq_xor(nuova[j], catena[j + 1], arco, caso=None)
                else:
                    self.prova_eq_xor(nuova[j], catena[j + 1], arco, caso=nuovo_taglio[j - 1])
            return nuovo_taglio, nuova
        else:
            # inserimento in posizione p: d_j = c_(j-1) XOR arco per j >= p+1
            nuovo_taglio = taglio[:p] + [arco] + taglio[p:]
            nuova = catena[:p + 1]
            for j in range(p + 1, len(nuovo_taglio) + 1):
                nuova.append(self.definisci_xor(nuova[j - 1], nuovo_taglio[j - 1]))
            for j in range(p + 1, len(nuovo_taglio) + 1):
                if j == p + 1:
                    self.prova_eq_xor(nuova[j], catena[j - 1], arco, caso=None)
                else:
                    self.prova_eq_xor(nuova[j], catena[j - 1], arco, caso=nuovo_taglio[j - 1])
            return nuovo_taglio, nuova


def controlla(clausole, definizioni, lemmi):
    """Verifica la catena; restituisce (ok, lemmi verificati, indice del
    primo fallito o None, secondi)."""
    t0 = time.perf_counter()
    c = Controllore(clausole + definizioni)
    for i, lemma in enumerate(lemmi):
        if not c.segue(lemma):
            return False, i, i, time.perf_counter() - t0
        c.aggiungi(lemma)
        if not lemma:
            return True, i + 1, None, time.perf_counter() - t0
    return False, len(lemmi), None, time.perf_counter() - t0


# --------------------------------------------------------------------------
# Esperimento
# --------------------------------------------------------------------------

def cdcl(clausole, limite=2_000_000):
    s = Glucose4(bootstrap_with=clausole)
    s.conf_budget(limite)
    esito = s.solve_limited()
    k = s.accum_stats()["conflicts"]
    s.delete()
    return esito, k


def riga(n, caso, **k):
    r = dict(n=n, caso=caso, **k)
    print(" ".join(f"{a}={b}" for a, b in r.items()), flush=True)
    return r


def esperimento():
    random.seed(2026)
    righe = []
    for n in (10, 16, 20, 30, 40, 60, 80):
        variabili, equazioni, clausole = parita(n)
        cat = Catena(variabili, equazioni)
        definizioni, lemmi = cat.costruisci()
        ok, verificati, fallito, secondi = controlla(clausole, definizioni, lemmi)
        righe.append(riga(n, "catena di riferimento", variabili=variabili, clausole=len(clausole),
                          definizioni=len(definizioni), lemmi=len(lemmi), verifica="si" if ok else f"NO al lemma {fallito}",
                          secondi=round(secondi, 2)))
        esito, k = cdcl(clausole)
        righe.append(riga(n, "a. nuda", conflitti=k, esito=esito))
        esito, k = cdcl(clausole + definizioni)
        righe.append(riga(n, "c. con definizioni", conflitti=k, esito=esito))
        esito, k = cdcl(clausole + definizioni + lemmi[:-1])
        righe.append(riga(n, "d. con definizioni e catena", conflitti=k, esito=esito))
    return righe


def disegna(righe):
    fig, ax = plt.subplots(figsize=(9, 6))
    for caso in ("a. nuda", "c. con definizioni", "d. con definizioni e catena"):
        rs = [r for r in righe if r["caso"] == caso]
        ax.plot([r["n"] for r in rs], [max(1, r["conflitti"]) for r in rs], "o-", label=caso + " (conflitti CDCL)")
    rs = [r for r in righe if r["caso"] == "catena di riferimento"]
    ax.plot([r["n"] for r in rs], [r["definizioni"] + r["lemmi"] for r in rs], "k--",
            label="catena di riferimento (righe, verificate)")
    ax.set_yscale("log")
    ax.set_xlabel("n (nodi del grafo; variabili = 3n/2)")
    ax.set_ylabel("conflitti / righe")
    ax.set_title("Parita' di Tseitin: catena di lemmi contro CDCL")
    ax.legend()
    fig.tight_layout()
    fig.savefig("catena_parita.png", dpi=130)


def leggi_cnf(percorso):
    from backdoor import leggi_cnf as _l
    return _l(percorso)


def controlla_file(cnf, proposta):
    """Controlla una catena proposta: JSON con "definizioni" (lista di
    {"nuova": v, "or_di_and": [[...], ...]} oppure {"nuova": v, "xor": [a, b]})
    e "lemmi" (lista di clausole, l'ultima vuota)."""
    from definizioni import clausole_definizione
    variabili, clausole = leggi_cnf(cnf)
    with open(proposta, encoding="utf-8") as f:
        p = json.load(f)
    definizioni, massimo = [], variabili
    for d in p["definizioni"]:
        q = d["nuova"]
        usate = [abs(l) for t in d.get("or_di_and", []) for l in t] + [abs(l) for l in d.get("xor", [])]
        if q <= massimo or any(u >= q for u in usate):
            print(f"definizione non valida: {d}")
            return
        massimo = q
        if "xor" in d:
            definizioni += xor_clausole(q, d["xor"][0], d["xor"][1])
        else:
            definizioni += clausole_definizione(q, d["or_di_and"])
    ok, verificati, fallito, secondi = controlla(clausole, definizioni, p["lemmi"])
    print(f"definizioni: {len(p['definizioni'])}  lemmi: {len(p['lemmi'])}  verificati: {verificati}  "
          f"{'CATENA COMPLETA E CORRETTA' if ok else ('fallito il lemma ' + str(fallito) + ': ' + str(p['lemmi'][fallito]) if fallito is not None else 'non arriva alla clausola vuota')}  "
          f"({secondi:.2f} s)")
    return ok


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "controlla":
        controlla_file(sys.argv[2], sys.argv[3])
    else:
        righe = esperimento()
        chiavi = []
        for r in righe:
            for k in r:
                if k not in chiavi:
                    chiavi.append(k)
        with open("catena_parita.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=chiavi)
            w.writeheader()
            w.writerows(righe)
        disegna(righe)
        print("scritti catena_parita.csv e catena_parita.png")
