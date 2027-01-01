"""La potatura lineare contro l'avversario.

Motore: la cascata del motore veloce (codice/motore_veloce.py) con limiti lineari che ripartono
dal ramo padre. Costo realistico; riferimento: forza bruta furba. Risparmio = log2(forza bruta /
lavoro), in interruttori.

Tre famiglie di istanze:
  1. casuali critiche (riferimento): n^1,5 soglie dense con pesi +-3, circa una soluzione attesa;
  2. AVVERSARIO CHE IMPARA: parte da una casuale e cambia un peso alla volta (ricalibrando le soglie
     in zona critica); tiene la modifica solo se il risparmio della potatura lineare scende;
  3. MARKET SPLIT (Cornuejols e Dawande, 1998): m uguaglianze w.x = b con pesi interi in [0, 99],
     b = floor(somma dei pesi / 2), n = 10 (m - 1): costruite apposta per mettere in difficolta' il
     branch and bound con programmazione lineare. Ogni uguaglianza diventa due soglie.

Ogni misura si salva appena fatta (avversario_lp.csv); rilanciando si riprende.
"""
import csv
import math
import os
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
import cascata as C  # noqa: E402
from motore_veloce import Albero, forza_bruta, stima  # noqa: E402
from cascata import frequenza_scatto, istanza  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
FILE = "avversario_lp.csv"


def risparmi(n, W, t, discese):
    q = frequenza_scatto(n, W, t)
    base = forza_bruta(n, W, t, q)
    out = {}
    for nome, livello in (("singoli", None), ("lineare", "lineare")):
        if discese == 0:
            lav, _ = Albero(n, W, t, livello).esatto()
            lav = lav[1]
        else:
            media, _, _ = stima(n, W, t, livello, discese)
            lav = media[1]
        out[nome] = math.log2(base / max(lav, 1.0))
    return out


def ricalibra(W, rng):
    n = W.shape[1]
    q = 2.0 ** (-n / W.shape[0])
    prova = rng.integers(0, 2, size=(20000, n))
    t = np.quantile(prova @ W.T, 1 - q, axis=0, method="higher").astype(np.int64)
    return np.minimum(t, np.clip(W, 0, None).sum(axis=1))


def market_split(n, rng):
    m = n // 10 + 1
    A = rng.integers(0, 100, size=(m, n))
    b = A.sum(axis=1) // 2
    W = np.vstack([A, -A])                      # A x >= b  e  -A x >= -b
    t = np.concatenate([b, -b])
    return W.astype(np.int64), t.astype(np.int64)


def main():
    righe = []
    if os.path.exists(FILE) and "--daccapo" not in sys.argv:
        with open(FILE, encoding="utf-8") as fh:
            righe = list(csv.DictReader(fh))
    fatte = {(r["famiglia"], r["n"], r["istanza"], r["passo"]) for r in righe}

    def registra(fam, n, ist, passo, r, nota=""):
        righe.append(dict(famiglia=fam, n=str(n), istanza=str(ist), passo=str(passo),
                          singoli=round(r["singoli"], 2), lineare=round(r["lineare"], 2), nota=nota))
        with open(FILE + ".tmp", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(righe[0].keys())); w.writeheader(); w.writerows(righe)
        os.replace(FILE + ".tmp", FILE)
        print(f"  {fam:<22} n={n:>2} istanza {ist} passo {passo:>2}:  singoli {r['singoli']:6.2f}   lineare {r['lineare']:6.2f}  {nota}", flush=True)

    # --- 1 e 2: casuali e avversario che impara
    for n, discese, passi in ((20, 0, 15), (24, 80, 8)):
        for ist in range(2):
            rng = np.random.default_rng(700 + 10 * n + ist)
            C.RNG = rng
            W, t = istanza(n, int(n ** 1.5), n, 3, critica=True)
            k = ("casuale", str(n), str(ist), "0")
            if k not in fatte:
                registra("casuale", n, ist, 0, risparmi(n, W, t, discese))
            attuale = risparmi(n, W, t, discese)["lineare"] if discese == 0 else float(
                next(r for r in righe if (r["famiglia"], r["n"], r["istanza"], r["passo"]) == k)["lineare"])
            for passo in range(1, passi + 1):
                k2 = ("avversario", str(n), str(ist), str(passo))
                if k2 in fatte:
                    continue
                migliore = None
                for _ in range(4):                      # quattro tentativi per passo: tiene il piu' dannoso
                    W2 = W.copy()
                    i, j = rng.integers(W.shape[0]), rng.integers(n)
                    W2[i, j] = rng.choice([-3, -2, -1, 1, 2, 3])
                    t2 = ricalibra(W2, rng)
                    r2 = risparmi(n, W2, t2, discese)
                    if migliore is None or r2["lineare"] < migliore[2]["lineare"]:
                        migliore = (W2, t2, r2)
                if migliore[2]["lineare"] < attuale:
                    W, t, attuale = migliore[0], migliore[1], migliore[2]["lineare"]
                    registra("avversario", n, ist, passo, migliore[2], "modifica tenuta")
                else:
                    registra("avversario", n, ist, passo, risparmi(n, W, t, discese), "nessuna modifica peggiora")

    # --- 3: market split (Cornuejols e Dawande)
    for n in (20, 24, 28):
        for ist in range(3):
            k = ("market split", str(n), str(ist), "0")
            if k in fatte:
                continue
            W, t = market_split(n, np.random.default_rng(900 + 10 * n + ist))
            registra("market split", n, ist, 0, risparmi(n, W, t, 0 if n <= 20 else 80), f"{W.shape[0] // 2} uguaglianze")
    print("\nscritto " + FILE)


if __name__ == "__main__":
    main()
