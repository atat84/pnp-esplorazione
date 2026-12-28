"""
Uno strato di NORMALIZZAZIONE davanti a un generatore di prove.

Il generatore dei cassetti scritto da Opus (B_gen.py) riconosce la famiglia
solo nella sua forma naturale: clausole lunghe tutte positive (i piccioni) e
clausole a due letterali tutte negative (i cassetti). Se si negano meta'
delle variabili, o si sostituisce ogni variabile con lo XOR di due nuove, la
formula e' la stessa ma il generatore la rifiuta.

Questo strato prova a riportare la formula alla forma naturale con due
trasformazioni note, e poi a tradurre la prova all'indietro, in modo che il
certificato finale valga sulla formula ORIGINALE (mascherata):

  1. smascheramento: i gruppi di 2-3 variabili usati come una sola vengono
     fusi (la funzione `smaschera` dell'instradatore). Ogni fusione diventa
     una DEFINIZIONE della risoluzione estesa, q := (combinazioni del gruppo
     che la rendono vera), e ogni clausola della formula fusa viene derivata
     con lemmi che dividono i casi sulle variabili del gruppo;
  2. polarita': si negano le variabili che compaiono negate nelle clausole
     lunghe. Negare una variabile e' solo un cambio di nome (x <-> non x),
     quindi la prova si traduce all'indietro cambiando segno ai letterali.

Uso (dalla cartella del tema):
  ..\\.venv\\Scripts\\python ..\\codice\\normalizza.py <generatore.py> <istanza.cnf> <prova.json>
Stampa che cosa ha fatto ogni passo; la prova si controlla poi con
catena_parita.py controlla.
"""

import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backdoor import leggi_cnf                      # noqa: E402
from catena_parita import Controllore               # noqa: E402
from definizioni import clausole_definizione        # noqa: E402
from instradatore import smaschera                  # noqa: E402


def scrivi_cnf(percorso, variabili, clausole):
    with open(percorso, "w") as f:
        f.write(f"p cnf {variabili} {len(clausole)}\n")
        for c in clausole:
            f.write(" ".join(map(str, c)) + " 0\n")


# --------------------------------------------------------------------------
# 1. Smascheramento con traduzione all'indietro
# --------------------------------------------------------------------------

def smaschera_con_prova(variabili, clausole):
    """Restituisce (clausole normalizzate, ultima variabile usata,
    definizioni, lemmi, numero di fusioni) oppure None se fallisce."""
    fuse, fusioni, _ = smaschera(clausole)
    if not fusioni:
        return clausole, variabili, [], [], 0
    prossima = variabili + 1
    nome = {}                 # variabile del momento della fusione -> nome nuovo
    base = {}                 # nome nuovo -> variabili originali sotto di lui (gruppi interni)
    definizioni, clausole_def = [], []
    for rappresentante, gruppo, _, _, p in fusioni:
        membri = [nome.get(x, x) for x in gruppo]
        termini = []
        for combinazione in range(1 << len(membri)):
            if p >> combinazione & 1:
                termini.append([m if combinazione >> i & 1 else -m for i, m in enumerate(membri)])
        q = prossima
        prossima += 1
        definizioni.append({"nuova": q, "or_di_and": termini})
        clausole_def += clausole_definizione(q, termini)
        base[q] = membri
        nome[rappresentante] = q

    def rinomina(c):
        return [(nome[abs(l)] if l > 0 else -nome[abs(l)]) if abs(l) in nome else l for l in c]

    normalizzate = [rinomina(c) for c in fuse]
    controllo = Controllore(clausole + clausole_def)
    lemmi = []

    def variabili_di_scissione(c, tutte):
        scelte = []
        coda = [abs(l) for l in c if abs(l) in base]
        while coda:
            q = coda.pop()
            membri = base[q]
            interni = [m for m in membri if m in base]
            semplici = [m for m in membri if m not in base]
            coda += interni
            scelte += semplici if tutte else semplici[:-1] if len(semplici) == len(membri) else semplici
        return list(dict.fromkeys(scelte))

    def deriva(c, scissione):
        """Albero di lemmi: c O (combinazione delle variabili di scissione)."""
        def ricorri(prefisso, resto):
            lemma = c + prefisso
            if not resto:
                if not controllo.segue(lemma):
                    return False
                lemmi.append(lemma)
                controllo.aggiungi(lemma)
                return True
            v = resto[0]
            if not ricorri(prefisso + [v], resto[1:]):
                return False
            if not ricorri(prefisso + [-v], resto[1:]):
                return False
            lemmi.append(lemma)
            controllo.aggiungi(lemma)
            return True
        return ricorri([], scissione)

    for c in normalizzate:
        if controllo.segue(c):
            lemmi.append(c)
            controllo.aggiungi(c)
            continue
        inizio = len(lemmi)
        if not deriva(c, variabili_di_scissione(c, tutte=False)):
            del lemmi[inizio:]
            if not deriva(c, variabili_di_scissione(c, tutte=True)):
                return None
    return normalizzate, prossima - 1, definizioni, lemmi, len(fusioni)


# --------------------------------------------------------------------------
# 2. Polarita'
# --------------------------------------------------------------------------

def orienta(clausole):
    """Nega le variabili che compaiono negate nelle clausole lunghe.
    Restituisce (clausole orientate, insieme delle variabili negate) o None
    se una variabile compare con entrambi i segni nelle clausole lunghe."""
    segno = {}
    for c in clausole:
        if len(c) >= 3:
            for l in c:
                if segno.setdefault(abs(l), l > 0) != (l > 0):
                    return None
    negate = {v for v, positivo in segno.items() if not positivo}
    return [[-l if abs(l) in negate else l for l in c] for c in clausole], negate


def ritraduci(oggetto, negate):
    if isinstance(oggetto, int):
        return -oggetto if abs(oggetto) in negate else oggetto
    if isinstance(oggetto, list):
        return [ritraduci(x, negate) for x in oggetto]
    return oggetto


# --------------------------------------------------------------------------
# Pipeline
# --------------------------------------------------------------------------

def normalizza_e_prova(generatore, cnf, uscita):
    variabili, clausole = leggi_cnf(cnf)
    passo1 = smaschera_con_prova(variabili, clausole)
    if passo1 is None:
        print("smascheramento: non riesco a tradurre la prova all'indietro")
        return False
    normalizzate, massimo, definizioni, lemmi, fusioni = passo1
    print(f"smascheramento: {fusioni} gruppi fusi, {len(lemmi)} lemmi di traduzione")
    passo2 = orienta(normalizzate)
    if passo2 is None:
        print("polarita': una variabile compare con entrambi i segni nelle clausole lunghe")
        return False
    orientate, negate = passo2
    print(f"polarita': {len(negate)} variabili negate per riportarle alla forma naturale")
    with tempfile.TemporaryDirectory() as d:
        intermedio = os.path.join(d, "normalizzata.cnf")
        prova = os.path.join(d, "prova.json")
        scrivi_cnf(intermedio, massimo, orientate)
        esito = subprocess.run([sys.executable, "-I", generatore, intermedio, prova],
                               capture_output=True, text=True)
        if esito.returncode != 0:
            ultima = (esito.stderr.strip().splitlines() or ["?"])[-1]
            print(f"generatore: rifiuta anche la forma normalizzata ({ultima})")
            return False
        with open(prova, encoding="utf-8") as f:
            p = json.load(f)
    p_def = [{k: (ritraduci(v, negate) if k != "nuova" else v) for k, v in d.items()} for d in p["definizioni"]]
    p_lem = ritraduci(p["lemmi"], negate)
    risultato = {"commento": "normalizzazione (smascheramento + polarita') + generatore, tradotta sulla formula originale",
                 "definizioni": definizioni + p_def, "lemmi": lemmi + p_lem}
    with open(uscita, "w", encoding="utf-8") as f:
        json.dump(risultato, f)
    print(f"generatore: accetta la forma normalizzata; prova totale {len(risultato['definizioni'])} "
          f"definizioni e {len(risultato['lemmi'])} lemmi, scritta in {uscita}")
    return True


if __name__ == "__main__":
    normalizza_e_prova(sys.argv[1], sys.argv[2], sys.argv[3])
