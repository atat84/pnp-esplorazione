"""
Ipotesi 1 di storia_scoperte.md: DEFINIZIONI NUOVE (risoluzione estesa).

I cassetti (n+1 piccioni in n cassetti) non hanno prove corte per la
risoluzione (Haken 1985), ma ne hanno di polinomiali se si possono
DEFINIRE variabili nuove (Cook 1976). L'idea di Cook: dati n+1 piccioni e
n cassetti, si definisce

    q(p, h)  =  x(p, h)  oppure  ( x(p, ultimo) e x(ultimo piccione, h) )

cioe' "il piccione p sta nel cassetto h, oppure p sta nell'ultimo cassetto e
l'ultimo piccione sta in h". Le q descrivono una sistemazione di n piccioni
in n-1 cassetti: il problema si e' ridotto di uno. Ripetendo n volte si
arriva a 2 piccioni in 1 cassetto, che e' una contraddizione immediata.

Questo file misura:
  (a) i conflitti del CDCL sulla formula nuda;
  (b) con le definizioni di Cook del solo primo livello;
  (c) con le definizioni di tutti i livelli;
  (d) con le definizioni di tutti i livelli piu' le clausole dei cassetti
      ridotti (cioe' con la prova gia' scritta: e' il controllo che la prova
      esista e che il solver la accetti);
  (e) con definizioni proposte da un modello linguistico su istanze
      mascherate (file JSON in una cartella).
Per ogni caso estrae la prova DRUP del solver (il CERTIFICATO per il NO) e
la ricontrolla con un verificatore indipendente scritto qui, che non si fida
del solver.

Uso (dalla cartella del tema):  ..\\.venv\\Scripts\\python ..\\codice\\definizioni.py [cartella con proposte *.json]
Produce: definizioni.csv e definizioni.png
"""

import csv
import glob
import json
import os
import sys
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pysat.solvers import Glucose4

from esperimento_sat import cassetti

LIMITE_CONFLITTI = 3_000_000


# --------------------------------------------------------------------------
# Definizioni: una variabile nuova q e' un OR di AND di letterali esistenti
# --------------------------------------------------------------------------

def clausole_definizione(q, or_di_and):
    """q <-> OR_i AND_j l_ij, in clausole (Tseitin), senza variabili ausiliarie
    aggiuntive oltre a q (basta per congiunzioni di 1-3 letterali)."""
    clausole = []
    # ogni AND implica q
    for termine in or_di_and:
        clausole.append([q] + [-l for l in termine])
    # q implica l'OR degli AND: per ogni scelta di un letterale per termine
    import itertools
    for scelta in itertools.product(*or_di_and):
        clausole.append([-q] + list(dict.fromkeys(scelta)))
    return clausole


def definizioni_cook(n, livelli=None):
    """Definizioni di Cook per cassetti(n), dal livello n giu' fino a 2.
    Restituisce (variabili totali, clausole delle definizioni, clausole dei
    cassetti ridotti ad ogni livello, lista di definizioni leggibili)."""
    def var_originale(p, h):
        return p * n + h + 1

    x = {(p, h): var_originale(p, h) for p in range(n + 1) for h in range(n)}
    prossima = n * (n + 1) + 1
    clausole, ridotte, leggibili = [], [], []
    m = n  # cassetti correnti; piccioni m+1
    fatti = 0
    while m >= 2 and (livelli is None or fatti < livelli):
        q = {}
        for p in range(m):
            for h in range(m - 1):
                q[(p, h)] = prossima
                definizione = [[x[(p, h)]], [x[(p, m - 1)], x[(m, h)]]]
                clausole += clausole_definizione(prossima, definizione)
                leggibili.append((prossima, definizione))
                prossima += 1
        # clausole dei cassetti sul livello ridotto (m piccioni, m-1 cassetti)
        for p in range(m):
            ridotte.append([q[(p, h)] for h in range(m - 1)])
        for h in range(m - 1):
            for p1 in range(m):
                for p2 in range(p1 + 1, m):
                    ridotte.append([-q[(p1, h)], -q[(p2, h)]])
        x, m = q, m - 1
        fatti += 1
    return prossima - 1, clausole, ridotte, leggibili


# --------------------------------------------------------------------------
# Solver con prova, e verificatore indipendente della prova (RUP)
# --------------------------------------------------------------------------

def risolvi_con_prova(clausole, limite=LIMITE_CONFLITTI):
    s = Glucose4(bootstrap_with=clausole, with_proof=True)
    s.conf_budget(limite)
    t0 = time.perf_counter()
    esito = s.solve_limited()
    tempo = time.perf_counter() - t0
    conflitti = s.accum_stats()["conflicts"]
    prova = s.get_proof() if esito is False else []
    s.delete()
    return esito, conflitti, tempo, prova


def _propaga(clausole, assegnati):
    """Propagazione delle unita' su un dizionario var -> valore. Restituisce
    False se trova una clausola falsa."""
    cambiato = True
    while cambiato:
        cambiato = False
        for c in clausole:
            liberi, vera = [], False
            for l in c:
                v = assegnati.get(abs(l))
                if v is None:
                    liberi.append(l)
                elif v == (l > 0):
                    vera = True
                    break
            if vera:
                continue
            if not liberi:
                return False
            if len(liberi) == 1:
                assegnati[abs(liberi[0])] = liberi[0] > 0
                cambiato = True
    return True


def controlla_prova(clausole, prova, massimo_passi=400):
    """Verificatore RUP: ogni clausola della prova deve seguire dalle
    precedenti per sola propagazione delle unita' (negandola si arriva a una
    contraddizione). E' lento (quadratico), quindi si usa solo su prove
    corte: restituisce None se la prova e' piu' lunga di `massimo_passi`."""
    passi = [r for r in prova if not r.startswith("d")]
    if len(passi) > massimo_passi:
        return None
    base = [list(c) for c in clausole]
    if not _propaga(base, {}):
        return True  # contraddizione gia' per sola propagazione
    for riga in passi:
        lett = [int(t) for t in riga.split()][:-1]
        assegnati = {abs(l): (l < 0) for l in lett}  # nega la clausola
        if _propaga(base, assegnati):
            return False
        base.append(lett)
        if not lett:
            return True
    return False


def catena_cook(n):
    """La prova estesa di Cook scritta per esteso: definizioni + lemmi,
    nell'ordine in cui ogni lemma segue dai precedenti per sola propagazione
    (RUP). Restituisce (clausole dei cassetti, definizioni, lemmi)."""
    v, c = cassetti(n)
    x = {(p, h): p * n + h + 1 for p in range(n + 1) for h in range(n)}
    prossima = n * (n + 1) + 1
    definizioni, lemmi = [], []
    m = n
    while m >= 2:
        q = {}
        for p in range(m):
            for h in range(m - 1):
                q[(p, h)] = prossima
                definizioni += clausole_definizione(prossima, [[x[(p, h)]], [x[(p, m - 1)], x[(m, h)]]])
                prossima += 1
        for p in range(m):                      # almeno un cassetto, livello ridotto
            lemmi.append([q[(p, h)] for h in range(m - 1)])
        for h in range(m - 1):                  # al massimo uno, con due lemmi d'appoggio
            for p1 in range(m):
                for p2 in range(p1 + 1, m):
                    lemmi.append([-q[(p1, h)], -q[(p2, h)], -x[(p1, h)]])
                    lemmi.append([-q[(p1, h)], -q[(p2, h)], -x[(p2, h)]])
                    lemmi.append([-q[(p1, h)], -q[(p2, h)]])
        x, m = q, m - 1
    lemmi.append([])                            # 2 piccioni in 1 cassetto: vuota
    return c, definizioni, lemmi


def controlla_catena(n):
    """Verifica indipendente della prova di Cook: ogni lemma deve seguire
    per propagazione da cassetti + definizioni + lemmi precedenti."""
    c, d, lemmi = catena_cook(n)
    base = [list(k) for k in c + d]
    t0 = time.perf_counter()
    for i, lemma in enumerate(lemmi):
        assegnati = {abs(l): (l < 0) for l in lemma}
        if _propaga(base, assegnati):
            return dict(n=n, lemmi=len(lemmi), definizioni=len(d), ok=False, fallito=i,
                        secondi=round(time.perf_counter() - t0, 2))
        base.append(lemma)
    return dict(n=n, lemmi=len(lemmi), definizioni=len(d), ok=True, fallito=None,
                secondi=round(time.perf_counter() - t0, 2))


# --------------------------------------------------------------------------
# Misure
# --------------------------------------------------------------------------

def misura(caso, n, variabili, clausole, extra=""):
    esito, conflitti, tempo, prova = risolvi_con_prova(clausole)
    lunghezza = sum(1 for r in prova if not r.startswith("d"))
    verificata = controlla_prova(clausole, prova) if esito is False else None
    riga = dict(caso=caso, n=n, variabili=variabili, clausole=len(clausole),
                esito={True: "SAT", False: "UNSAT", None: "limite"}[esito],
                conflitti=conflitti, secondi=round(tempo, 2),
                prova_passi=lunghezza,
                prova_verificata={True: "si", False: "NO", None: "non controllata"}[verificata],
                note=extra)
    print(f"{caso:<28} n={n:<3} var={variabili:<5} cl={len(clausole):<6} "
          f"{riga['esito']:<6} confl={conflitti:<9} prova={lunghezza:<7} "
          f"verifica={riga['prova_verificata']} {extra}", flush=True)
    return riga


def casi_cook():
    for n in range(3, 11):
        v, c = cassetti(n)
        yield misura("a. nuda", n, v, c)
        v1, d1, _, _ = definizioni_cook(n, livelli=1)
        yield misura("b. definizioni 1 livello", n, v1, c + d1)
        vt, dt, rid, _ = definizioni_cook(n)
        yield misura("c. definizioni tutti livelli", n, vt, c + dt)
        yield misura("d. definizioni + prova scritta", n, vt, c + dt + rid)


def carica_proposta(percorso):
    """JSON: {"istanza": "file.cnf", "definizioni": [{"nuova": 101,
    "or_di_and": [[3], [-5, 7]]}, ...], "commento": "..."}"""
    with open(percorso, encoding="utf-8") as f:
        return json.load(f)


def leggi_cnf(percorso):
    from backdoor import leggi_cnf as _l
    return _l(percorso)


def casi_proposte(cartella):
    for percorso in sorted(glob.glob(os.path.join(cartella, "*.json"))):
        p = carica_proposta(percorso)
        v, c = leggi_cnf(os.path.join(cartella, p["istanza"]))
        n = p.get("n", 0)
        yield misura("e0. mascherata nuda", n, v, c, p["istanza"])
        nuove = []
        massimo = v
        valide = True
        for d in p["definizioni"]:
            q = d["nuova"]
            if q <= v or any(abs(l) > massimo or abs(l) == q for t in d["or_di_and"] for l in t):
                valide = False
                break
            massimo = max(massimo, q)
            nuove += clausole_definizione(q, d["or_di_and"])
        if not valide:
            print("proposta non valida (usa variabili non ancora definite):", percorso)
            continue
        yield misura("e1. mascherata + proposte LLM", n, massimo, c + nuove,
                     f"{p['istanza']} ({len(p['definizioni'])} definizioni)")


def disegna(righe):
    fig, ax = plt.subplots(figsize=(9, 6))
    try:
        with open("definizioni_certificati.csv", encoding="utf-8") as f:
            cert = list(csv.DictReader(f))
        ax.plot([int(r["n"]) for r in cert], [int(r["lemmi"]) + int(r["definizioni"]) for r in cert],
                "k--", label="prova di Cook scritta per esteso (righe, verificate)")
    except OSError:
        pass
    for caso in sorted({r["caso"] for r in righe if r["caso"][0] in "abcd"}):
        rs = [r for r in righe if r["caso"] == caso]
        ax.plot([r["n"] for r in rs], [max(1, r["conflitti"]) for r in rs], "o-", label=caso)
    ax.set_yscale("log")
    ax.set_xlabel("n (cassetti; piccioni = n + 1)")
    ax.set_ylabel("conflitti del CDCL")
    ax.set_title("Cassetti con e senza le definizioni nuove di Cook")
    ax.legend()
    fig.tight_layout()
    fig.savefig("definizioni.png", dpi=130)


def main():
    print("Certificato per il NO: la prova di Cook scritta per esteso, controllata riga per riga")
    certificati = []
    for n in range(3, 9):
        r = controlla_catena(n)
        certificati.append(r)
        print(f"  n={n}: {r['definizioni']} clausole di definizione + {r['lemmi']} lemmi, "
              f"verifica {'riuscita' if r['ok'] else 'FALLITA al lemma ' + str(r['fallito'])} "
              f"in {r['secondi']} s", flush=True)
    with open("definizioni_certificati.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(certificati[0].keys()))
        w.writeheader()
        w.writerows(certificati)
    righe = list(casi_cook())
    if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]):
        righe += list(casi_proposte(sys.argv[1]))
    with open("definizioni.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(righe[0].keys()))
        w.writeheader()
        w.writerows(righe)
    disegna(righe)
    print("scritti definizioni.csv e definizioni.png")


if __name__ == "__main__":
    main()
