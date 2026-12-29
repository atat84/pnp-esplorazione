"""
Rete di sicurezza del layer: la dimostrazione del risolutore stesso.

Quando nessun generatore strutturato riconosce la formula, si lancia un
risolutore CDCL (Glucose, tramite pysat) che registra la sua dimostrazione:
la sequenza delle clausole imparate, ognuna ottenibile con la sola
propagazione unitaria dalle precedenti (formato DRUP). Sono esattamente i
"lemmi" che il layer sa verificare. Le cancellazioni si ignorano: un lemma che
segue da meno clausole segue anche da piu' clausole.

Non e' una prova corta in teoria (su cassetti e parita' e' esponenziale), ma
chiude le formule facili prive di struttura riconosciuta, e viene comunque
verificata lemma per lemma dal layer.

Uso:  python rete_sicurezza.py <istanza.cnf> <prova.json>
"""
import json
import sys

from pysat.solvers import Glucose4

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from gauss_gen import leggi_cnf  # noqa: E402

LIMITE_CONFLITTI = 200_000
LIMITE_LEMMI = 150_000


def genera(variabili, clausole):
    with Glucose4(bootstrap_with=clausole, with_proof=True) as s:
        s.conf_budget(LIMITE_CONFLITTI)
        esito = s.solve_limited()
        if esito is None:
            raise SystemExit(f"il risolutore non chiude entro {LIMITE_CONFLITTI} conflitti")
        if esito:
            raise SystemExit("la formula ha soluzione: niente da dimostrare")
        righe = s.get_proof()
    lemmi = []
    for r in righe:
        r = r.strip()
        if not r or r.startswith("d"):
            continue
        lemmi.append([int(x) for x in r.split()[:-1]])
    if not lemmi or lemmi[-1]:
        lemmi.append([])
    if len(lemmi) > LIMITE_LEMMI:
        raise SystemExit(f"dimostrazione del risolutore troppo lunga: {len(lemmi)} lemmi")
    return {"commento": f"rete di sicurezza: dimostrazione di Glucose, {len(lemmi)} lemmi",
            "definizioni": [], "lemmi": lemmi}


if __name__ == "__main__":
    v, c = leggi_cnf(sys.argv[1])
    risultato = genera(v, c)
    with open(sys.argv[2], "w") as f:
        json.dump(risultato, f)
    print(risultato["commento"])
