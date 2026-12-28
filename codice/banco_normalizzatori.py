"""
Banco di prova della libreria di normalizzatori.

Tre famiglie (cassetti densi, cassetti su grafo sparso, parita' di Tseitin su
grafo 4-regolare) incrociate con tutte le riscritture note nel progetto e
con le codifiche standard di "al massimo uno" della letteratura. Per ogni
istanza:
  1. il generatore di Opus sulla formula riscritta, senza normalizzazione;
  2. la libreria di normalizzatori + generatore;
  3. il controllo del certificato sulla formula ORIGINALE riscritta.

Uso (dalla cartella 04_storia_e_ipotesi):
  ..\\.venv\\Scripts\\python ..\\codice\\banco_normalizzatori.py
Produce: normalizzazione/banco/*.cnf, *.json e normalizzazione/banco_normalizzatori.csv
"""

import contextlib
import csv
import io
import itertools
import os
import random
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import normalizzatori                                                        # noqa: E402
from catena_parita import controlla_file                                     # noqa: E402
from esperimento_sat import cassetti                                         # noqa: E402
from instradatore import (cassetti_binari, inverti, maschera_e,              # noqa: E402
                          maschera_maggioranza, maschera_xor, mescola)
from proposte5 import tseitin_grado4                                         # noqa: E402
from rosso2 import (_pulisci, _ricodifica_amo, amo_binario, amo_sequenziale,  # noqa: E402
                    catena_tseitin, indebolimento, interruttore, xor_sovrapposto)

CARTELLA = os.path.join("normalizzazione", "banco")
GEN_CASSETTI = os.path.join("proposte_llm", "famiglie_sconosciute", "B_gen.py")
GEN_PARITA = [os.path.join("proposte_llm", "famiglie_sconosciute", "A_gen.py"),
              os.path.join(os.path.dirname(os.path.abspath(__file__)), "gauss_gen.py")]


# --------------------------------------------------------------------------
# Codifiche di "al massimo uno" che mancavano
# --------------------------------------------------------------------------

def amo_comandante(variabili, clausole, seme=19):
    """Codifica a comandanti (Klieber e Kwon 2007): il gruppo e' diviso in
    sottogruppi da 3, ognuno con un comandante c: (non x O c) per ogni x del
    sottogruppo, (non c O x1 O x2 O x3), al massimo uno dentro il sottogruppo
    e al massimo uno tra i comandanti (a coppie)."""
    caso = random.Random(seme)

    def codifica(gruppo, prossima):
        gruppo = gruppo[:]
        caso.shuffle(gruppo)
        cl, comandanti = [], []
        for i in range(0, len(gruppo), 3):
            sotto = gruppo[i:i + 3]
            prossima += 1
            c = prossima
            comandanti.append(c)
            cl += [[-x, c] for x in sotto]
            cl.append([-c] + sotto)
            cl += [[-a, -b] for a, b in itertools.combinations(sotto, 2)]
        cl += [[-a, -b] for a, b in itertools.combinations(comandanti, 2)]
        return prossima, cl

    v, c = _ricodifica_amo(variabili, clausole, codifica)
    return v, _pulisci(c)


def amo_prodotto(variabili, clausole, seme=23):
    """Codifica prodotto (Chen 2010): i k letterali in una griglia p x q, una
    variabile per riga e una per colonna; (non x O r_i), (non x O c_j), al
    massimo uno tra le righe e tra le colonne (a coppie)."""
    caso = random.Random(seme)

    def codifica(gruppo, prossima):
        gruppo = gruppo[:]
        caso.shuffle(gruppo)
        k = len(gruppo)
        p = int(k ** 0.5)
        while p * p < k:
            p += 1
        q = -(-k // p)
        righe = list(range(prossima + 1, prossima + p + 1))
        colonne = list(range(prossima + p + 1, prossima + p + q + 1))
        cl = []
        for idx, x in enumerate(gruppo):
            cl += [[-x, righe[idx // q]], [-x, colonne[idx % q]]]
        cl += [[-a, -b] for a, b in itertools.combinations(righe, 2)]
        cl += [[-a, -b] for a, b in itertools.combinations(colonne, 2)]
        return prossima + p + q, cl

    return _ricodifica_amo(variabili, clausole, codifica)


def amo_scala(variabili, clausole, seme=29):
    """Codifica a scala (ordine, Gent e Nightingale 2004), versione "al
    massimo uno": y_i = "l'indice scelto e' maggiore di i";
    (non y_{i+1} O y_i), (non x_i O y_{i-1}), (non x_i O non y_i)."""
    caso = random.Random(seme)

    def codifica(gruppo, prossima):
        gruppo = gruppo[:]
        caso.shuffle(gruppo)
        k = len(gruppo)
        y = list(range(prossima + 1, prossima + k))       # y_1..y_{k-1}
        cl = [[-y[i + 1], y[i]] for i in range(k - 2)]
        for i, x in enumerate(gruppo):                     # x_{i+1}
            if i >= 1:
                cl.append([-x, y[i - 1]])
            if i <= k - 2:
                cl.append([-x, -y[i]])
        return prossima + k - 1, cl

    return _ricodifica_amo(variabili, clausole, codifica)


# --------------------------------------------------------------------------
# Famiglie e riscritture
# --------------------------------------------------------------------------

def cassetti_sparsi(n, seme=77, grado=4):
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


RISCRITTURE_COMUNI = [
    ("nessuna", lambda v, c: (v, c)),
    ("variabili negate", inverti),
    ("maschera XOR", maschera_xor),
    ("maschera E", maschera_e),
    ("negate + XOR", lambda v, c: maschera_xor(*inverti(v, c))),
    ("catena di Tseitin", catena_tseitin),
    ("indebolimento", indebolimento),
    ("interruttore", interruttore),
    ("XOR sovrapposto", xor_sovrapposto),
]
RISCRITTURE_AMO = [
    ("al massimo uno sequenziale", amo_sequenziale),
    ("al massimo uno binario", amo_binario),
    ("al massimo uno a comandanti", amo_comandante),
    ("al massimo uno prodotto", amo_prodotto),
    ("al massimo uno a scala", amo_scala),
]


def istanze():
    random.seed(2028)
    famiglie = [
        ("Cassetti densi n=7", lambda: cassetti(7), GEN_CASSETTI, RISCRITTURE_COMUNI + RISCRITTURE_AMO),
        ("Cassetti sparsi n=20", lambda: cassetti_sparsi(20), GEN_CASSETTI, RISCRITTURE_COMUNI + RISCRITTURE_AMO),
        ("Parita' grado 4 n=16", lambda: tseitin_grado4(16), GEN_PARITA, RISCRITTURE_COMUNI),
    ]
    for famiglia, crea, gen, riscritture in famiglie:
        for nome, f in riscritture:
            v, c = f(*crea())
            yield famiglia, nome, gen, mescola(v, c)
    yield "Cassetti densi n=5", "maschera maggioranza", GEN_CASSETTI, mescola(*maschera_maggioranza(*cassetti(5)))
    yield "Cassetti 8 in binario", "codifica binaria dei valori", GEN_CASSETTI, mescola(*cassetti_binari(3))


def scrivi(percorso, v, c):
    with open(percorso, "w") as f:
        f.write(f"p cnf {v} {len(c)}\n" + "".join(" ".join(map(str, x)) + " 0\n" for x in c))


def main():
    os.makedirs(CARTELLA, exist_ok=True)
    righe = []
    for famiglia, nome, gen, (v, c) in istanze():
        base = (famiglia + "_" + nome).replace(" ", "_").replace("'", "").replace("=", "").replace("+", "e")
        cnf = os.path.join(CARTELLA, base + ".cnf")
        prova = os.path.join(CARTELLA, base + ".json")
        scrivi(cnf, v, c)
        primo = gen if isinstance(gen, str) else gen[0]      # "da solo" = il generatore di Opus
        nudo = subprocess.run([sys.executable, "-I", primo, cnf, prova + ".nudo"], capture_output=True).returncode == 0
        if os.path.exists(prova + ".nudo"):
            os.remove(prova + ".nudo")
        t0 = time.perf_counter()
        try:
            r = normalizzatori.normalizza(gen, cnf, prova, verboso=False)
        except Exception as e:                     # un errore del codice va visto, non nascosto
            r = {"tentativi": [([], f"ERRORE {type(e).__name__}: {e}")]}
        tempo = time.perf_counter() - t0
        if "definizioni" in r:
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                ok = controlla_file(cnf, prova)
            esito = "certificato corretto" if ok else "CERTIFICATO RIFIUTATO"
            combinazione = (" + ".join(r["normalizzazione"]) or "nessuno") + " / " + r.get("generatore", "")
            lemmi = len(r["lemmi"])
        else:
            esito, combinazione, lemmi = "non coperta", "-", 0
            motivo = r["tentativi"][-1][1] if r["tentativi"] else ""
        riga = dict(famiglia=famiglia, riscrittura=nome, variabili=v, clausole=len(c),
                    generatore_da_solo="accetta" if nudo else "rifiuta",
                    normalizzatori=combinazione, esito=esito, lemmi=lemmi, secondi=round(tempo, 1),
                    motivo="" if "definizioni" in r else motivo)
        righe.append(riga)
        print(f"{famiglia:<24} {nome:<30} da solo: {riga['generatore_da_solo']:<8} "
              f"-> {esito:<22} [{combinazione}] {lemmi} lemmi {riga['secondi']} s {riga['motivo'][:70]}", flush=True)
    with open(os.path.join("normalizzazione", "banco_normalizzatori.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(righe[0].keys()))
        w.writeheader()
        w.writerows(righe)
    coperte = sum(r["esito"] == "certificato corretto" for r in righe)
    da_sole = sum(r["generatore_da_solo"] == "accetta" for r in righe)
    print(f"\ncoperte: {coperte} su {len(righe)} (il generatore da solo: {da_sole})")


if __name__ == "__main__":
    main()
