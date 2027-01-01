"""
Il layer spinto al limite: normalizzatori + tutti i generatori di prove su
tutto il catalogo delle famiglie note, in chiaro e mascherate.

Per ogni istanza:
  - il layer produce un certificato? con quale combinazione e quale generatore?
  - se no, perche' (ultimo motivo del regista);
  - in ogni caso si misurano le caratteristiche che useremo per capire che
    cosa hanno in comune le non risolte: conflitti del solver, backdoor,
    treewidth, disomogeneita' del grado, larghezza delle clausole imparate,
    resistenza al pre-processamento.

Uso (dalla cartella 04_storia_e_ipotesi):
  ..\\.venv\\Scripts\\python ..\\codice\\banco_generale.py [--rapido]
Produce: banco_generale.csv, banco_generale.png e le prove in generale/
"""

import contextlib
import json
import csv
import io
import math
import os
import random
import subprocess
import sys
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import normalizzatori                                       # noqa: E402
from normalizzatori import esegui_con_limite                # noqa: E402
from catalogo import CATALOGO                               # noqa: E402
from catena_parita import controlla_file                    # noqa: E402
from instradatore import inverti, maschera_xor, mescola     # noqa: E402
from predittore import (backdoor_su_n, bersaglio, disomogeneita_grado,  # noqa: E402
                        larghezza_clausole_imparate, resistenza_pre_elaborazione,
                        treewidth_su_n)
from rosso2 import amo_binario, catena_tseitin, xor_sovrapposto  # noqa: E402

def controlla_certificato(cnf, prova):
    """Ricontrollo indipendente: prove a lemmi con il verificatore di sempre; certificati
    algebrici (invarianti modulo p, Farkas su cricche) con i loro verificatori."""
    with open(prova, encoding="utf-8") as f:
        p = json.load(f)
    if "definizioni" in p:
        return controlla_file(cnf, prova)
    from gauss_gen import leggi_cnf
    _, clausole = leggi_cnf(cnf)
    if p.get("tipo") == "invariante lineare":
        import invarianti
        return invarianti.verifica(clausole, p)
    if p.get("tipo") == "Farkas su cricche":
        import farkas_cricche
        return farkas_cricche.verifica(clausole, p)
    return False


CARTELLA = "generale"
GENERATORI = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "invarianti.py"),   # per primo: invarianti lineari
              os.path.join("proposte_llm", "famiglie_sconosciute", "B_gen.py"),
              os.path.join("proposte_llm", "famiglie_sconosciute", "A_gen.py"),
              os.path.join(os.path.dirname(os.path.abspath(__file__)), "gauss_gen.py"),
              os.path.join(os.path.dirname(os.path.abspath(__file__)), "gauss_mod_gen.py"),
              os.path.join(os.path.dirname(os.path.abspath(__file__)), "strutturati_gen.py"),
              # ultima risorsa: usata solo se nessun generatore strutturato funziona
              os.path.join(os.path.dirname(os.path.abspath(__file__)), "rete_sicurezza.py")]

LIMITE_CLAUSOLE = 120_000
LIMITE_SECONDI = 420        # per istanza: oltre, si passa avanti
# (le istanze buone piu' lente osservate finora stavano sotto i 4 minuti)

MASCHERE = [("in chiaro", lambda v, c: (v, c)),
            ("negate", inverti),
            ("XOR", maschera_xor),
            ("catena di Tseitin", catena_tseitin),
            ("XOR sovrapposto", xor_sovrapposto),
            ("al massimo uno binario", amo_binario)]


def scrivi(percorso, v, c):
    with open(percorso, "w") as f:
        f.write(f"p cnf {v} {len(c)}\n" + "".join(" ".join(map(str, x)) + " 0\n" for x in c))


def misura_struttura(v, c):
    """Le misure costose si saltano sulle formule enormi: la larghezza d'albero
    e il pre-processamento sono quadratici o peggio, e su clausole lunghe
    costerebbero ore senza aggiungere niente."""
    grande = len(c) > 4000 or max(len(x) for x in c) > 20
    y, conflitti, esito, _ = bersaglio(c)
    return dict(conflitti=conflitti, esito_solver=esito,
                backdoor=backdoor_su_n(v, c),
                treewidth=None if grande else treewidth_su_n(v, c),
                disomogeneita=round(disomogeneita_grado(v, c), 4),
                larghezza_imparata=round(larghezza_clausole_imparate(v, c), 2),
                resistenza=None if grande else round(resistenza_pre_elaborazione(v, c), 3))


def salva(righe):
    with open("banco_generale.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(righe[0].keys()))
        w.writeheader()
        w.writerows(righe)


def gia_fatte():
    """Riprende da dove si era fermato: legge le istanze gia' nel csv."""
    if not os.path.exists("banco_generale.csv"):
        return [], set()
    with open("banco_generale.csv", encoding="utf-8") as f:
        righe = list(csv.DictReader(f))
    return righe, {(r["famiglia"], r["maschera"]) for r in righe}


def main():
    rapido = "--rapido" in sys.argv
    os.makedirs(CARTELLA, exist_ok=True)
    maschere = MASCHERE[:3] if rapido else MASCHERE
    righe, fatte = ([], set()) if "--daccapo" in sys.argv else gia_fatte()
    if fatte:
        print(f"riprendo: {len(fatte)} istanze gia' fatte", flush=True)
    for nome, gruppo, crea in CATALOGO:
        if all((nome, m) in fatte for m, _ in maschere):
            continue
        v0, c0 = crea()
        base = misura_struttura(v0, c0)
        for mnome, mf in maschere:
            if (nome, mnome) in fatte:
                continue
            random.seed(hash((nome, mnome)) & 0xFFFF)
            # alcune riscritture espandono ogni clausola in 2^lunghezza:
            # sulle famiglie con clausole lunghe la formula esplode e non ha
            # senso provarla. Si salta, dicendolo.
            lunga = max(len(x) for x in c0)
            if mnome in ("XOR", "XOR sovrapposto") and len(c0) * 2 ** lunga > LIMITE_CLAUSOLE:
                print(f"{nome:<28} {mnome:<22} saltata: la riscrittura la farebbe esplodere "
                      f"(clausole lunghe fino a {lunga})", flush=True)
                righe.append(dict(famiglia=nome, gruppo=gruppo, maschera=mnome, variabili=v0,
                                  clausole=len(c0), esito="non applicabile", come="-", lemmi=0,
                                  secondi=0, motivo=f"riscrittura esplosiva su clausole da {lunga} letterali",
                                  **base))
                continue
            v, c = mescola(*mf(v0, c0))
            etichetta = (nome + " | " + mnome).replace(" ", "_").replace("'", "").replace("|", "-")
            cnf = os.path.join(CARTELLA, etichetta + ".cnf")
            prova = os.path.join(CARTELLA, etichetta + ".json")
            scrivi(cnf, v, c)
            # Il layer gira in un processo a parte, con un limite di tempo: una
            # sola famiglia patologica non deve bloccare tutte le altre.
            t0 = time.perf_counter()
            esito = come = motivo = ""
            lemmi = 0
            codice, testo, errori = esegui_con_limite(
                [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                              "normalizzatori.py"),
                 ",".join(GENERATORI), cnf, prova], LIMITE_SECONDI)
            uscita = [r for r in testo.splitlines() if r.startswith(("ESITO|", "FALLITO|"))]
            if codice is None:
                esito, come = "oltre il tempo", "-"
                motivo = f"nessuna combinazione completata entro {LIMITE_SECONDI} s"
            elif not uscita:
                esito, come = "non risolta", "-"
                motivo = ("errore: " + (errori.strip().splitlines() or ["?"])[-1])[:70]
            elif uscita[-1].startswith("ESITO|"):
                _, combinazione, generatore, quanti = uscita[-1].split("|")
                with contextlib.redirect_stdout(io.StringIO()):
                    ok = controlla_certificato(cnf, prova)
                esito = "certificato" if ok else "RIFIUTATO"
                come = combinazione + " / " + generatore
                lemmi = int(quanti)
            else:
                esito, come = "non risolta", "-"
                motivo = uscita[-1].split("|", 1)[1][:70]
            tempo = time.perf_counter() - t0
            if esito != "certificato" and os.path.exists(prova):
                os.remove(prova)
            riga = dict(famiglia=nome, gruppo=gruppo, maschera=mnome, variabili=v, clausole=len(c),
                        esito=esito, come=come, lemmi=lemmi, secondi=round(tempo, 1), motivo=motivo, **base)
            righe.append(riga)
            print(f"{nome:<28} {mnome:<22} {esito:<12} [{come}] {lemmi} lemmi  {riga['secondi']}s  {motivo}", flush=True)
            salva(righe)          # dopo ogni istanza, cosi' niente va perso
    riassunto(righe)
    disegna(righe)


def riassunto(righe):
    risolte = [r for r in righe if r["esito"] == "certificato"]
    no = [r for r in righe if r["esito"] in ("non risolta", "oltre il tempo")]
    saltate = [r for r in righe if r["esito"] == "non applicabile"]
    print(f"\nrisolte {len(risolte)} su {len(righe) - len(saltate)} provate "
          f"({len(saltate)} saltate perche' la riscrittura esplodeva)")
    print("\nPer gruppo teorico:")
    for g in sorted({r["gruppo"] for r in righe}):
        rs = [r for r in righe if r["gruppo"] == g]
        provate = [r for r in rs if r["esito"] != "non applicabile"]
        print(f"  {g:<14} {sum(r['esito'] == 'certificato' for r in provate)}/{len(provate)}")
    print("\nCaratteristiche medie (risolte contro non risolte):")
    for campo in ("backdoor", "treewidth", "disomogeneita", "larghezza_imparata", "resistenza"):
        def media(gruppo):
            valori = [float(r[campo]) for r in gruppo if r[campo] not in (None, "", "None")]
            return sum(valori) / len(valori) if valori else float("nan")
        print(f"  {campo:<20} risolte {media(risolte):.3f}   non risolte {media(no):.3f}")
    print("\nFamiglie mai risolte, in nessuna scrittura:")
    for nome in sorted({r["famiglia"] for r in righe}):
        rs = [r for r in righe if r["famiglia"] == nome]
        if not any(r["esito"] == "certificato" for r in rs) and any(r["esito"] == "non risolta" for r in rs):
            print(f"  {nome} ({rs[0]['gruppo']}) - {rs[0]['motivo']}")


def disegna(righe):
    fig, (a, b) = plt.subplots(1, 2, figsize=(14, 6))
    gruppi = sorted({r["gruppo"] for r in righe})
    x = range(len(gruppi))
    ok = [sum(r["esito"] == "certificato" for r in righe if r["gruppo"] == g) for g in gruppi]
    tot = [sum(r["esito"] != "non applicabile" for r in righe if r["gruppo"] == g) for g in gruppi]
    a.bar(x, tot, color="#d9d9d9", label="istanze provate")
    a.bar(x, ok, color="#0b6e4f", label="certificato prodotto")
    a.set_xticks(list(x))
    a.set_xticklabels(gruppi, rotation=30, ha="right")
    a.set_ylabel("istanze")
    a.set_title("A. Che cosa copre il layer, per gruppo teorico")
    a.legend(fontsize=8)
    for r in righe:
        if r["treewidth"] in (None, "", "None"):
            continue
        if r["esito"] == "non applicabile":
            continue
        colore = "#0b6e4f" if r["esito"] == "certificato" else "#b3261e"
        b.plot(float(r["disomogeneita"]), math.log2(1 + float(r["conflitti"])), "o", ms=5, color=colore, alpha=.8)
    b.plot([], [], "o", color="#0b6e4f", label="risolte dal layer")
    b.plot([], [], "o", color="#b3261e", label="non risolte")
    b.set_xlabel("disomogeneità del grado (0 = grafo regolare)")
    b.set_ylabel("log2(conflitti del solver)")
    b.set_title("B. Dove stanno le non risolte")
    b.legend(fontsize=8)
    fig.suptitle("Il layer di riduzione su tutto il catalogo delle famiglie note", fontsize=13)
    fig.tight_layout()
    fig.savefig("banco_generale.png", dpi=130)
    print("scritti banco_generale.csv e banco_generale.png")


if __name__ == "__main__":
    main()
