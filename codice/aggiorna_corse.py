"""Dai registri dello scopritore alle corse delle schede.

Legge i registri `04_storia_e_ipotesi/scopritore_*.json` e scrive `scopritore_dati.js`, che la
pagina di ogni scheda (problema.html) aggiunge alla sua corsa: una strada per ogni registro,
con la ricetta migliore trovata e lo stato.

  - certificati di una famiglia  -> scheda "catalogo" (il nostro layer)
  - algoritmi con avversario     -> scheda "algoritmi" (filone 2)

Uso (dalla cartella principale):  .venv/Scripts/python codice/aggiorna_corse.py
"""
import glob
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def riassunto_certificati(d, nome_file):
    S = [s for s in d["strade"] if s.get("esiti") and "dimensione" in s["esiti"]]
    famiglia = nome_file.replace("scopritore_certificati_", "").replace(".json", "").replace("_", " ").strip()
    if not S:
        return None
    # riferimento: le ricette della prima corsa (generazione 0), cioe' cio' che il layer sapeva gia'
    semi = [s for s in S if s["nota"] == "seme" and s["generazione"] == 0]
    b = min(S, key=lambda s: s["esiti"]["dimensione"])
    b0 = min(semi, key=lambda s: s["esiti"]["dimensione"]) if semi else b
    migliorato = b["esiti"]["dimensione"] < b0["esiti"]["dimensione"]
    r = b["ricetta"]
    testo = (f"{len(d['strade'])} strade. Migliore: {b['esiti']['dimensione']} {b['esiti']['tipo']} "
             f"({r['generatore']}{', ' + ' + '.join(r['normalizzatori']) if r['normalizzatori'] else ''})"
             + (f"; migliorato rispetto alla prima corsa ({b0['esiti']['dimensione']} {b0['esiti']['tipo']})." if migliorato
                else "; nessun miglioramento sulla prima corsa."))
    return {"titolo": f"Scopritore: {famiglia}", "testo": testo, "stato": "fatto" if migliorato else "chiuso"}


def riassunto_algoritmi(d):
    S = [s for s in d["strade"] if s.get("punteggio") is not None]
    if not S:
        return None
    b = max(S, key=lambda s: s["punteggio"])
    e = b["esiti"]
    testo = (f"{len(d['strade'])} strade contro l'avversario. Migliore: {json.dumps(b['ricetta'], ensure_ascii=False)}; "
             f"crescita del risparmio nel caso peggiore {e.get('crescita_per_interruttore', '?')} per interruttore.")
    return {"titolo": "Scopritore: algoritmi con avversario", "testo": testo, "stato": "corso"}


def main():
    cartella = os.path.join(RADICE, "04_storia_e_ipotesi")
    per_scheda = {"catalogo": [], "algoritmi": []}
    for f in sorted(glob.glob(os.path.join(cartella, "scopritore_*.json"))):
        nome = os.path.basename(f)
        with open(f, encoding="utf-8") as fh:
            d = json.load(fh)
        if nome.startswith("scopritore_certificati_"):
            r = riassunto_certificati(d, nome)
            if r:
                per_scheda["catalogo"].append(r)
        elif nome == "scopritore_algoritmi.json":
            r = riassunto_algoritmi(d)
            if r:
                per_scheda["algoritmi"].append(r)
    with open(os.path.join(RADICE, "scopritore_dati.js"), "w", encoding="utf-8") as fh:
        fh.write("// Generato da codice/aggiorna_corse.py: non modificare a mano.\n")
        fh.write("const STRADE_SCOPRITORE = " + json.dumps(per_scheda, ensure_ascii=False, indent=1) + ";\n")
    for k, v in per_scheda.items():
        print(f"{k}: {len(v)} strade dello scopritore")


if __name__ == "__main__":
    main()
