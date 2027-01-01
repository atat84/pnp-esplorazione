"""Lo scopritore: una pipeline che esplora da sola.

  strade vive --(varianti mai provate)--> nuove strade --(giudice automatico)--> punteggi
        ^                                                                          |
        +----------- selezione: le migliori restano vive, le ferme muoiono <-------+

- REGISTRO: ogni strada ha una ricetta, i genitori, i risultati, lo stato, la generazione.
  Si salva dopo ogni valutazione (scrittura atomica): si puo' fermare e riprendere.
- NOVITA': una ricetta gia' provata non si riprova mai.
- MORTE: una strada viva che per PAZIENZA generazioni non genera figli migliori muore.

Due terreni di prova (si sceglie dalla riga di comando):

  certificati   VALUTATORE ESATTO. Ricetta = normalizzatori (quali e in che ordine) +
                generatore di prove. Punteggio = lunghezza del certificato verificato
                (lemmi + definizioni, o equazioni), sommata in log2 sulle famiglie di prova.
                Un certificato piu' corto e' un fatto, non una stima.

  algoritmi     CON AVVERSARIO. Ricetta = preparazione del circuito + tipo di potatura.
                Punteggio = risparmio medio (interruttori) e sua crescita con n, misurati
                su istanze che un AVVERSARIO modifica per renderle piu' difficili per la
                ricetta migliore del momento. Avverte quando un risparmio sparisce sulle
                istanze dell'avversario (segno di adattamento al caso facile).

Uso (dalla cartella 04_storia_e_ipotesi):
  ../.venv/Scripts/python ../codice/scopritore.py certificati --generazioni 4 --popolazione 6
  ../.venv/Scripts/python ../codice/scopritore.py algoritmi   --generazioni 4 --popolazione 6
"""
import argparse
import json
import math
import os
import random
import sys
import time

import numpy as np

CARTELLA_CODICE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, CARTELLA_CODICE)
sys.stdout.reconfigure(encoding="utf-8")
PAZIENZA = 2


# ---------------------------------------------------------------------------
# Registro
# ---------------------------------------------------------------------------

class Registro:
    def __init__(self, percorso):
        self.percorso = percorso
        self.dati = {"strade": [], "generazione": 0, "avversario": []}
        if os.path.exists(percorso):
            with open(percorso, encoding="utf-8") as f:
                self.dati = json.load(f)

    def salva(self):
        with open(self.percorso + ".tmp", "w", encoding="utf-8") as f:
            json.dump(self.dati, f, indent=1, ensure_ascii=False)
        os.replace(self.percorso + ".tmp", self.percorso)

    def chiave(self, ricetta):
        return json.dumps(ricetta, sort_keys=True, ensure_ascii=False)

    def provata(self, ricetta):
        k = self.chiave(ricetta)
        return any(self.chiave(s["ricetta"]) == k for s in self.dati["strade"])

    def aggiungi(self, ricetta, genitori, nota):
        s = dict(id=len(self.dati["strade"]), ricetta=ricetta, genitori=genitori, nota=nota,
                 stato="da valutare", punteggio=None, esiti={}, generazione=self.dati["generazione"], ferma_da=0)
        self.dati["strade"].append(s)
        self.salva()
        return s

    def vive(self):
        return [s for s in self.dati["strade"] if s["stato"] == "viva"]


# ---------------------------------------------------------------------------
# Terreno 1: certificati del layer (valutatore esatto)
# ---------------------------------------------------------------------------

class Certificati:
    """Ricerca del certificato piu' corto per UNA famiglia. Ricetta = normalizzatori (quali e in che
    ordine) + generatore + manopole interne (ordine delle equazioni/fusioni/blocchi, seme)."""
    nome = "certificati"
    NORMALIZZATORI = ["passaggio prudente", "passaggio", "al massimo uno", "logaritmica", "lineare",
                      "accoppiamento", "fusione a coppie", "fusione E", "fusione"]
    ORDINI = ["dato", "piccole", "grandi", "caso"]
    PENALITA = 30.0                                   # log2 del costo di un fallimento

    def __init__(self, rng, famiglia):
        import catalogo
        self.rng = rng
        fam = {n: f for n, _, f in catalogo.CATALOGO}
        self.famiglia = famiglia
        self.v, self.c = fam[famiglia]()
        base = os.path.join(os.path.dirname(CARTELLA_CODICE), "04_storia_e_ipotesi", "proposte_llm", "famiglie_sconosciute")
        self.generatori = {"A_gen": os.path.join(base, "A_gen.py"), "B_gen": os.path.join(base, "B_gen.py"),
                           "gauss_gen": os.path.join(CARTELLA_CODICE, "gauss_gen.py"),
                           "gauss_mod_gen": os.path.join(CARTELLA_CODICE, "gauss_mod_gen.py"),
                           "invarianti": "invarianti", "farkas_cricche": "farkas_cricche"}

    def semi(self):
        s = [{"normalizzatori": [], "generatore": g, "ordine": "dato", "seme": 0} for g in self.generatori]
        s += [{"normalizzatori": ["accoppiamento"], "generatore": "B_gen", "ordine": "dato", "seme": 0},
              {"normalizzatori": ["passaggio"], "generatore": "A_gen", "ordine": "dato", "seme": 0}]
        return s

    def varianti(self, r):
        r = json.loads(json.dumps(r))
        mossa = self.rng.choice(["aggiungi", "togli", "scambia", "generatore", "ordine", "seme", "seme"])
        N = r["normalizzatori"]
        if mossa == "aggiungi" and len(N) < 4:
            N.insert(self.rng.randrange(len(N) + 1), self.rng.choice(self.NORMALIZZATORI))
        elif mossa == "togli" and N:
            N.pop(self.rng.randrange(len(N)))
        elif mossa == "scambia" and len(N) >= 2:
            i, j = self.rng.sample(range(len(N)), 2); N[i], N[j] = N[j], N[i]
        elif mossa == "generatore":
            r["generatore"] = self.rng.choice(list(self.generatori))
        elif mossa == "ordine":
            r["ordine"] = self.rng.choice(self.ORDINI)
        else:
            r["ordine"] = "caso"; r["seme"] = self.rng.randrange(1000)
        r["normalizzatori"] = list(dict.fromkeys(N))
        return r, f"mossa: {mossa}"

    def incrocia(self, a, b):
        N = list(dict.fromkeys(a["normalizzatori"][: len(a["normalizzatori"]) // 2 + 1] + b["normalizzatori"]))[:4]
        return {"normalizzatori": N, "generatore": self.rng.choice([a["generatore"], b["generatore"]]),
                "ordine": self.rng.choice([a["ordine"], b["ordine"]]), "seme": self.rng.choice([a["seme"], b["seme"]])}

    def valuta(self, r):
        import invarianti
        from normalizzatori import Fallito, prova_combinazione
        os.environ["GAUSS_ORDINE"] = os.environ["GMOD_ORDINE"] = r["ordine"]
        os.environ["GAUSS_SEME"] = os.environ["GMOD_SEME"] = str(r["seme"])
        try:
            if r["generatore"] == "farkas_cricche":
                import farkas_cricche
                if r["normalizzatori"]:
                    raise Fallito("il certificato di Farkas lavora sulla formula originale")
                cert = farkas_cricche.cerca(self.v, self.c)
                if cert is None:
                    raise Fallito("nessun certificato di Farkas")
                dim = sum(len(v["coefficienti"]) for v in cert["vincoli"])
                tipo = "termini nei vincoli"
                return -math.log2(max(dim, 2)), {"dimensione": dim, "tipo": tipo}
            if r["generatore"] == "invarianti":
                if r["normalizzatori"]:
                    raise Fallito("il cercatore di invarianti lavora sulla formula originale")
                cert = invarianti.cerca(self.v, self.c, ordine=r["ordine"], seme=r["seme"])
                if cert is None or not invarianti.verifica(self.c, cert):
                    raise Fallito("nessun invariante")
                dim = sum(len(e["coefficienti"]) for e in cert["equazioni"])
                tipo = "termini nelle equazioni"
            else:
                ris = prova_combinazione(self.generatori[r["generatore"]], self.v, self.c, r["normalizzatori"])
                dim = len(ris["lemmi"]) + len(ris["definizioni"])
                tipo = "lemmi + definizioni"
            return -math.log2(max(dim, 2)), {"dimensione": dim, "tipo": tipo}
        except Fallito as e:
            return -self.PENALITA, {"fallita": str(e)[:80]}
        except Exception as e:
            return -self.PENALITA, {"errore": str(e)[:80]}


# ---------------------------------------------------------------------------
# Terreno 2: algoritmi del filone 2 (con avversario)
# ---------------------------------------------------------------------------

class Algoritmi:
    nome = "algoritmi"
    TAGLIE = (14, 16, 18)

    def __init__(self, rng):
        self.rng = rng
        self.avversario = {}                            # n -> lista di istanze (W, t) difficili

    def semi(self):
        return [{"prepara": p, "potatura": k} for p in ([], ["aggrega soglie"], ["polarita'", "riordina"])
                for k in ("singoli", "lineare")]

    def varianti(self, r):
        r = json.loads(json.dumps(r))
        mosse = ["potatura", "aggiungi", "togli"]
        mossa = self.rng.choice(mosse)
        scelte = ["polarita'", "normalizza righe", "aggrega soglie", "riordina"]
        if mossa == "potatura":
            r["potatura"] = self.rng.choice(["singoli", "lineare", "mirato"])
        elif mossa == "aggiungi" and len(r["prepara"]) < 3:
            r["prepara"].append(self.rng.choice(scelte))
        elif r["prepara"]:
            r["prepara"].pop(self.rng.randrange(len(r["prepara"])))
        r["prepara"] = list(dict.fromkeys(r["prepara"]))
        return r, f"mossa: {mossa}"

    def incrocia(self, a, b):
        return {"prepara": list(dict.fromkeys(a["prepara"] + b["prepara"]))[:3],
                "potatura": self.rng.choice([a["potatura"], b["potatura"]])}

    def istanze(self, n):
        from cascata import istanza
        import cascata as C
        base = []
        for s in range(3):
            C.RNG = np.random.default_rng(9000 + 100 * n + s)
            base.append(istanza(n, int(n ** 1.5), n, 3, critica=True))
        return base + self.avversario.get(n, [])

    def risparmio(self, r, n, W, t):
        import pipeline_soglie as P
        from cascata import forza_bruta_equa, frequenza_scatto
        from cascata_lp import cascata_combinata
        base = forza_bruta_equa(n, W, t)
        molt = np.ones(W.shape[1], np.int64)
        for passo in r["prepara"]:
            W, t, molt = P.TRASFORMAZIONI[passo](W, t, molt)
        q = frequenza_scatto(W.shape[1], W, t)
        comb = {"singoli": False, "lineare": True, "mirato": "mirato"}[r["potatura"]]
        ris, _, _ = cascata_combinata(W.shape[1], W, t, q, comb)
        return math.log2(base / max(min(ris.values()), 1))

    def valuta(self, r):
        esiti, medie = {}, []
        for n in self.TAGLIE:
            vals = [self.risparmio(r, n, W, t) for W, t in self.istanze(n)]
            esiti[str(n)] = round(float(np.mean(vals)), 2)
            esiti[f"{n}_peggiore"] = round(float(np.min(vals)), 2)
            medie.append(float(np.min(vals)))            # conta il caso PEGGIORE, non la media
        crescita = np.polyfit(self.TAGLIE, medie, 1)[0]
        esiti["crescita_per_interruttore"] = round(float(crescita), 3)
        return float(np.mean(medie)) + 5.0 * float(crescita), esiti

    def turno_avversario(self, migliore, registro):
        """L'avversario modifica le istanze per abbassare il risparmio della ricetta migliore."""
        from cascata import istanza
        for n in self.TAGLIE:
            W, t = istanza(n, int(n ** 1.5), n, 3, critica=True)
            attuale = self.risparmio(migliore, n, W, t)
            for _ in range(6):
                W2 = W.copy()
                i, j = self.rng.randrange(W.shape[0]), self.rng.randrange(n)
                W2[i, j] = self.rng.choice([-3, -2, -1, 1, 2, 3])
                prova = np.random.default_rng(self.rng.randrange(10 ** 6)).integers(0, 2, size=(20000, n))
                q = 2.0 ** (-n / W2.shape[0])
                t2 = np.minimum(np.quantile(prova @ W2.T, 1 - q, axis=0, method="higher").astype(np.int64),
                                np.clip(W2, 0, None).sum(axis=1))
                r2 = self.risparmio(migliore, n, W2, t2)
                if r2 < attuale:
                    W, t, attuale = W2, t2, r2
            self.avversario.setdefault(n, []).append((W, t))
            registro.dati["avversario"].append(dict(n=n, risparmio_della_migliore=round(attuale, 2)))


# ---------------------------------------------------------------------------
# Il ciclo
# ---------------------------------------------------------------------------

def ciclo(terreno, registro, generazioni, popolazione):
    # i semi mai provati entrano sempre: e' cosi' che un ingrediente nuovo, aggiunto tra una corsa
    # e l'altra, viene provato subito invece di aspettare che una mutazione lo peschi a caso
    for r in terreno.semi():
        if not registro.provata(r):
            registro.aggiungi(r, [], "seme")
    for _ in range(generazioni):
        g = registro.dati["generazione"]
        da_valutare = [s for s in registro.dati["strade"] if s["stato"] == "da valutare"]
        print(f"\n--- generazione {g}: {len(da_valutare)} strade da valutare", flush=True)
        for s in da_valutare:
            t0 = time.time()
            s["punteggio"], s["esiti"] = terreno.valuta(s["ricetta"])
            s["stato"] = "viva"
            registro.salva()
            print(f"  strada {s['id']:>3} punteggio {s['punteggio']:8.2f}  ({time.time() - t0:5.1f} s)  {json.dumps(s['ricetta'], ensure_ascii=False)}", flush=True)
        vive = sorted(registro.vive(), key=lambda s: -s["punteggio"])
        migliori = vive[: max(2, popolazione // 2)]
        # morte: chi non e' tra le migliori e non genera miglioramenti da PAZIENZA generazioni
        for s in vive[len(migliori):]:
            s["ferma_da"] += 1
            if s["ferma_da"] >= PAZIENZA:
                s["stato"] = "morta"
        if hasattr(terreno, "turno_avversario") and migliori:
            terreno.turno_avversario(migliori[0]["ricetta"], registro)
            # le strade vive vanno rivalutate sulle nuove istanze dell'avversario
            for s in registro.vive():
                s["stato"] = "da valutare"
        # nuove strade: varianti e incroci MAI provati
        nate, tentativi = 0, 0
        while nate < popolazione and tentativi < 50 * popolazione:
            tentativi += 1
            if len(migliori) >= 2 and terreno.rng.random() < 0.3:
                a, b = terreno.rng.sample(migliori, 2)
                r, nota, genitori = terreno.incrocia(a["ricetta"], b["ricetta"]), "incrocio", [a["id"], b["id"]]
            else:
                a = terreno.rng.choice(migliori)
                (r, nota), genitori = terreno.varianti(a["ricetta"]), [a["id"]]
            if not registro.provata(r):
                registro.aggiungi(r, genitori, nota)
                nate += 1
        registro.dati["generazione"] = g + 1
        registro.salva()
        migliore = max(registro.dati["strade"], key=lambda s: s["punteggio"] if s["punteggio"] is not None else -1e9)
        print(f"  migliore finora: strada {migliore['id']} (punteggio {migliore['punteggio']:.2f}): {json.dumps(migliore['ricetta'], ensure_ascii=False)}", flush=True)
        print(f"  esiti: {migliore['esiti']}", flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("terreno", choices=["certificati", "algoritmi"])
    p.add_argument("--generazioni", type=int, default=3)
    p.add_argument("--popolazione", type=int, default=6)
    p.add_argument("--seme", type=int, default=7)
    p.add_argument("--famiglia", default="Cassetti densi 7", help="per il terreno certificati")
    a = p.parse_args()
    rng = random.Random(a.seme)
    if a.terreno == "certificati":
        terreno = Certificati(rng, a.famiglia)
        nome = "scopritore_certificati_" + "".join(ch if ch.isalnum() else "_" for ch in a.famiglia) + ".json"
    else:
        terreno = Algoritmi(rng)
        nome = f"scopritore_{a.terreno}.json"
    registro = Registro(nome)
    ciclo(terreno, registro, a.generazioni, a.popolazione)
    print(f"\nregistro: {nome}")


if __name__ == "__main__":
    main()
