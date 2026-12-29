"""Il motore veloce: la cascata con limiti lineari e non lineari, misurata fino in fondo.

Tre accorgimenti rispetto ai laboratori H2 e costo_sa:

1. UN SOLO SISTEMA, RIPARTENZA DAL PADRE. Il rilassamento (lineare, oppure livello 1
   di Sherali e Adams con tutti i prodotti x_i x_j) si costruisce una volta per tutto
   il problema con il risolutore HiGHS. Fissare un interruttore = bloccare la sua
   variabile a 0 o a 1; il risolutore riparte dalla base del passo precedente (simplesso
   duale). Con x_i fissato, i vincoli di coerenza y_ij <= x_i, y_ij <= x_j,
   y_ij >= x_i + x_j - 1 fanno valere da soli y_ij = x_i x_j: il sistema globale con le
   variabili bloccate e' esattamente il livello 1 del sottoproblema.

2. STESSE UNITA' PER TUTTI (operazioni elementari):
   - forza bruta: per ogni ingresso, il meno caro tra controllare le soglie da zero
     fermandosi alla prima che non scatta (n operazioni per soglia) e aggiornare tutte
     le somme passando da un ingresso al vicino (2 operazioni per soglia);
   - albero: aggiornare la somma di una soglia viva quando si fissa un interruttore = 1;
   - risolutore: stima PESSIMISTA, (passi del simplesso + 1) x elementi non nulli.

3. STIMATORE DI KNUTH (1975). Discese casuali dalla radice: a ogni nodo si valutano i
   due figli, se ne sceglie uno a caso tra i vivi e si moltiplica il peso per il numero
   dei vivi. La media dei costi pesati e' una stima senza distorsione del lavoro
   dell'albero intero. Cosi' si misurano alberi troppo grandi per essere esplorati.

Politica: il rilassamento si usa su un nodo solo se il lavoro che puo' salvare
(2^liberi x costo per ingresso) supera il suo prezzo, misurato una volta all'inizio;
con pochi interruttori liberi (<= FOGLIA) si chiude con la forza bruta.

Ripresa: ogni istanza nasce da un seme fisso (n, pesi, numero) e ogni misura si salva
in motore_veloce.csv appena finita. Rilanciando, le misure gia' presenti si saltano.
Per ricominciare da zero: --daccapo.

Comando (dalla cartella 04_storia_e_ipotesi):  ../.venv/Scripts/python ../codice/motore_veloce.py
Interromperlo in qualsiasi momento e' sicuro: si riprende rilanciando lo stesso comando.
"""
import csv
import math
import sys
import time

import highspy
import numpy as np
from scipy.sparse import coo_matrix

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from cascata import RNG, controlli_medi, forza_bruta_conta, frequenza_scatto, istanza  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
FOGLIA = 8
INF = highspy.kHighsInf


def per_ingresso(v, q, n):
    """Operazioni per ingresso della forza bruta su v soglie."""
    if v == 0:
        return 0.0
    return float(min(controlli_medi(v, q) * n, 2.0 * v))


class Rilassamento:
    def __init__(self, W, t, livello):
        m, n = W.shape
        self.n = n
        if livello == "lineare":
            M = coo_matrix(W.astype(float))
            rhs = t.astype(float)
            nv = n
        else:
            iu = np.triu_indices(n, 1)
            idx = n + np.arange(len(iu[0]))
            P = np.zeros((n, n), dtype=np.int64)
            P[iu] = idx; P[(iu[1], iu[0])] = idx; P[np.arange(n), np.arange(n)] = np.arange(n)
            nv = n + len(iu[0])
            G, J, I = np.meshgrid(np.arange(m), np.arange(n), np.arange(n), indexing="ij")
            r1 = (G * n + J).ravel()
            righe = [r1, (G * n + J)[:, :, 0].ravel()]
            colonne = [P[I, J].ravel(), np.tile(np.arange(n), m)]
            valori = [W[G, I].ravel().astype(float), -np.repeat(t, n).astype(float)]
            off = m * n
            righe += [r1 + off, r1 + off, (G * n + J)[:, :, 0].ravel() + off]
            colonne += [I.ravel(), P[I, J].ravel(), np.tile(np.arange(n), m)]
            valori += [W[G, I].ravel().astype(float), -W[G, I].ravel().astype(float), np.repeat(t, n).astype(float)]
            rhs = [np.zeros(m * n), np.repeat(t, n).astype(float)]
            off2 = 2 * m * n
            q_ = len(iu[0]); rr = np.arange(q_)
            righe += [off2 + rr, off2 + rr, off2 + q_ + rr, off2 + q_ + rr, off2 + 2 * q_ + rr, off2 + 2 * q_ + rr, off2 + 2 * q_ + rr]
            colonne += [iu[0], idx, iu[1], idx, idx, iu[0], iu[1]]
            valori += [np.ones(q_), -np.ones(q_), np.ones(q_), -np.ones(q_), np.ones(q_), -np.ones(q_), -np.ones(q_)]
            rhs += [np.zeros(q_), np.zeros(q_), -np.ones(q_)]
            M = coo_matrix((np.concatenate(valori), (np.concatenate(righe), np.concatenate(colonne))), shape=(off2 + 3 * q_, nv))
            rhs = np.concatenate(rhs)
        C = M.tocsc()
        C.sum_duplicates()
        C.eliminate_zeros()
        self.nnz = int(C.nnz)
        self.dimensione = int(C.shape[0] + C.shape[1])        # righe + colonne: costo realistico di un passo
        lp = highspy.HighsLp()
        lp.num_col_ = nv
        lp.num_row_ = C.shape[0]
        lp.col_cost_ = np.zeros(nv)
        lp.col_lower_ = np.zeros(nv)
        lp.col_upper_ = np.ones(nv)
        lp.row_lower_ = rhs
        lp.row_upper_ = np.full(C.shape[0], INF)
        lp.a_matrix_.format_ = highspy.MatrixFormat.kColwise
        lp.a_matrix_.start_ = C.indptr
        lp.a_matrix_.index_ = C.indices
        lp.a_matrix_.value_ = C.data
        self.h = highspy.Highs()
        self.h.setOptionValue("output_flag", False)
        self.h.setOptionValue("solver", "simplex")
        self.h.setOptionValue("simplex_strategy", 1)      # simplesso duale: riparte bene dopo un cambio di limiti
        self.h.passModel(lp)
        self.iter = 0

    def fissa(self, j, v):
        self.h.changeColBounds(int(j), float(v), float(v))

    def libera(self, j):
        self.h.changeColBounds(int(j), 0.0, 1.0)

    def fattibile(self):
        """(fattibile, costo [pessimista, realistico] in operazioni, passi del simplesso)."""
        self.h.run()
        it = self.h.getInfo().simplex_iteration_count
        passi = max(it - self.iter, 0)
        self.iter = it
        stato = self.h.getModelStatus()
        costo = np.array([(passi + 1) * self.nnz, (passi + 1) * self.dimensione], dtype=float)
        return stato != highspy.HighsModelStatus.kInfeasible, costo, passi


class Albero:
    def __init__(self, n, W, t, livello):
        self.n, self.q = n, frequenza_scatto(n, W, t)
        self.ordine = np.argsort(-np.abs(W).sum(axis=0))
        self.W = W[:, self.ordine]
        self.t = t
        m = W.shape[0]
        pos, neg = np.clip(self.W, 0, None), np.clip(self.W, None, 0)
        self.rmax = np.concatenate([np.cumsum(pos[:, ::-1], axis=1)[:, ::-1], np.zeros((m, 1), np.int64)], axis=1)
        self.rmin = np.concatenate([np.cumsum(neg[:, ::-1], axis=1)[:, ::-1], np.zeros((m, 1), np.int64)], axis=1)
        self.ril = Rilassamento(self.W, t, livello) if livello else None
        self.controlli = 0
        self.prezzo = 0.0
        if self.ril is not None:
            # prezzo della regola, misurato UNA volta e poi fisso: cosi' l'albero intero e le
            # discese di Knuth prendono le stesse decisioni (altrimenti lo stimatore misura un
            # algoritmo diverso)
            self.ril.fattibile()                                  # prima soluzione, a freddo
            costi = []
            for val in (0, 1):
                self.ril.fissa(0, val)
                costi.append(self.ril.fattibile()[1][0])
                self.ril.libera(0)
                self.ril.fattibile()
            self.prezzo = float(np.mean(costi))                   # regola prudente: prezzo pessimista
        self.passi = 0

    def figlio(self, l, S, vive, val):
        """Valuta il figlio con x_l = val. Restituisce (vivo, S', vive', costo)."""
        S2 = S + val * self.W[:, l]
        costo = np.full(2, float(vive.sum()))
        if np.any(vive & (S2 + self.rmax[:, l + 1] < self.t)):
            return False, None, None, costo
        vive2 = vive & ~(S2 + self.rmin[:, l + 1] >= self.t)
        liberi = self.n - (l + 1)
        if self.ril is not None and vive2.sum() >= 2 and liberi > FOGLIA:
            valore = (2.0 ** liberi) * per_ingresso(int(vive2.sum()), self.q, self.n)
            if valore > self.prezzo:
                self.ril.fissa(l, val)
                ok, c, passi = self.ril.fattibile()
                self.controlli += 1
                self.passi += passi
                costo = costo + c
                if not ok:
                    return False, None, None, costo
        return True, S2, vive2, costo

    def foglia(self, l, vive):
        liberi = self.n - l
        v = int(vive.sum())
        return np.full(2, 1.0 if v == 0 else (2.0 ** liberi) * per_ingresso(v, self.q, self.n))

    def discesa(self):
        """Una discesa di Knuth: stima senza distorsione del lavoro dell'albero."""
        m = self.W.shape[0]
        S, vive, w, totale, l = np.zeros(m, np.int64), np.ones(m, bool), 1.0, np.zeros(2), 0
        fissati = []
        while True:
            if self.n - l <= FOGLIA or not vive.any():
                totale += w * self.foglia(l, vive)
                break
            vivi = []
            for val in (0, 1):
                ok, S2, v2, c = self.figlio(l, S, vive, val)
                totale += w * c
                if ok:
                    vivi.append((val, S2, v2))
            if not vivi:
                break
            val, S, vive = vivi[RNG.integers(len(vivi))]
            w *= len(vivi)
            if self.ril is not None:
                self.ril.fissa(l, val)
            fissati.append(l)
            l += 1
        if self.ril is not None:
            for j in fissati:
                self.ril.libera(j)
            self.ril.libera(l) if l < self.n else None
        return totale

    def esatto(self, l=0, S=None, vive=None):
        """Albero intero (per controllare lo stimatore). Restituisce (lavoro, soluzioni)."""
        m = self.W.shape[0]
        if S is None:
            S, vive = np.zeros(m, np.int64), np.ones(m, bool)
        if self.n - l <= FOGLIA or not vive.any():
            liberi = self.n - l
            X = ((np.arange(1 << liberi)[:, None] >> np.arange(liberi)) & 1).astype(np.int64)
            sol = int(np.all(S[vive][None, :] + X @ self.W[vive][:, l:].T >= self.t[vive][None, :], axis=1).sum()) if vive.any() else (1 << liberi)
            return self.foglia(l, vive), sol
        lavoro, sol = np.zeros(2), 0
        for val in (0, 1):
            ok, S2, v2, c = self.figlio(l, S, vive, val)
            lavoro += c
            if ok:
                if self.ril is not None:
                    self.ril.fissa(l, val)
                a, b = self.esatto(l + 1, S2, v2)
                lavoro += a; sol += b
                if self.ril is not None:
                    self.ril.libera(l)
        if self.ril is not None:
            # il controllo dell'ultimo figlio puo' aver lasciato bloccata x_l: si sblocca prima di
            # tornare al padre (altrimenti i rami successivi vedrebbero un vincolo che non c'e')
            self.ril.libera(l)
        return lavoro, sol


def forza_bruta(n, W, t, q):
    return (2.0 ** n) * per_ingresso(W.shape[0], q, n)


def stima(n, W, t, livello, discese):
    """Media e errore standard delle discese, per il costo pessimista (colonna 0) e realistico (1)."""
    a = Albero(n, W, t, livello)
    valori = np.array([a.discesa() for _ in range(discese)])
    return valori.mean(axis=0), valori.std(axis=0, ddof=1) / math.sqrt(discese), a


def main():
    if __import__("os").path.exists("motore_veloce.csv") and "--daccapo" not in sys.argv:
        return misure()
    controlli_iniziali()
    misure()


def controlli_iniziali():
    print("Controllo 1: l'albero intero conta le stesse soluzioni della forza bruta (n=16)", flush=True)
    for peso in (1, 1000):
        W, t = istanza(16, 64, 16, peso, critica=True)
        for livello in (None, "lineare", "sa1"):
            a = Albero(16, W, t, livello)
            _, sol = a.esatto()
            assert sol == forza_bruta_conta(16, W, t)
        print(f"  pesi {peso:>4}: {sol} soluzioni con tutti e tre i motori, uguali alla forza bruta", flush=True)

    print("\nControllo 2: lo stimatore di Knuth contro il lavoro vero dell'albero intero (n=16, 64 soglie)", flush=True)
    W, t = istanza(16, 64, 16, 1000, critica=True)
    for livello in (None, "lineare", "sa1"):
        vero, _ = Albero(16, W, t, livello).esatto()
        media, err, _ = stima(16, W, t, livello, 400)
        vero, media, err = vero[0], media[0], err[0]
        print(f"  {str(livello):>8}: vero {vero:>12,.0f}   stimato {media:>12,.0f} +- {err:,.0f}".replace(",", "."), flush=True)


def misure():

    import os
    import cascata
    FILE = "motore_veloce.csv"
    righe = []
    if os.path.exists(FILE) and "--daccapo" not in sys.argv:
        with open(FILE, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                for k in ("n", "m", "pesi", "istanza", "controlli", "passi"):
                    r[k] = int(r[k])
                for k in ("risparmio", "risparmio_realistico", "frazione", "frazione_realistica", "errore_relativo"):
                    r[k] = float(r[k])
                righe.append(r)
        print(f"\nripresa: {len(righe)} misure gia' fatte, si saltano", flush=True)
    fatte = {(r["n"], r["pesi"], r["istanza"], r["motore"]) for r in righe}

    def salva():
        with open(FILE + ".tmp", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(righe[0].keys())); w.writeheader(); w.writerows(righe)
        os.replace(FILE + ".tmp", FILE)               # scrittura atomica: un'interruzione non rovina il file

    print("\nInterruttori risparmiati con il PREZZO VERO (log2 forza bruta / lavoro stimato), n^1,5 soglie dense", flush=True)
    print("  (costo del risolutore pessimista | realistico)", flush=True)
    print("    n  soglie  pesi    solo singoli      lineare (pess | real)      livello 1 (pess | real)    secondi", flush=True)
    for n in (16, 20, 24, 28, 32, 36, 40):
        m = int(n ** 1.5)
        for peso in (1, 1000):
            for rip in range(2):
                cascata.RNG = np.random.default_rng(1000 * n + 10 * (peso > 1) + rip)   # istanza riproducibile
                W, t = istanza(n, m, n, peso, critica=True)
                q = frequenza_scatto(n, W, t)
                base = forza_bruta(n, W, t, q)
                celle, t0, ncontrolli = [], time.time(), 0
                for livello in (None, "lineare", "sa1"):
                    chiave = (n, peso, rip, str(livello))
                    if chiave in fatte:
                        r_ = next(r for r in righe if (r["n"], r["pesi"], r["istanza"], r["motore"]) == chiave)
                        celle.append((r_["risparmio"], r_["risparmio_realistico"]))
                        continue
                    media, err, a = stima(n, W, t, livello, 80 if livello == "sa1" else 150)
                    r = math.log2(base / max(media[0], 1.0))
                    rr_ = math.log2(base / max(media[1], 1.0))
                    celle.append((r, rr_))
                    ncontrolli += a.controlli
                    righe.append(dict(n=n, m=m, pesi=peso, istanza=rip, motore=str(livello), risparmio=round(r, 2),
                                      risparmio_realistico=round(rr_, 2), frazione=round(r / n, 3),
                                      frazione_realistica=round(rr_ / n, 3), errore_relativo=round(err[0] / max(media[0], 1.0), 3),
                                      controlli=a.controlli, passi=a.passi))
                    fatte.add(chiave)
                    salva()
                testo = "   ".join(f"{a_:5.1f} | {b_:5.1f}" for a_, b_ in celle)
                print(f"   {n:>2}  {m:>5}  {peso:>5}  {testo}   {ncontrolli:>8}   {time.time() - t0:6.0f}", flush=True)
    disegna(righe)
    print("\nscritti motore_veloce.csv e motore_veloce.png")


def disegna(righe):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, assi = plt.subplots(1, 2, figsize=(14, 5.2), sharey=True)
    for ax, peso in zip(assi, (1, 1000)):
        for motore, colore, nome in (("None", "tab:gray", "solo controlli singoli"), ("lineare", "tab:blue", "limiti lineari"), ("sa1", "tab:red", "livello 1 (Sherali-Adams)")):
            rr = [r for r in righe if r["pesi"] == peso and r["motore"] == motore]
            ns = sorted({r["n"] for r in rr})
            ax.plot(ns, [100 * np.mean([r["frazione"] for r in rr if r["n"] == n]) for n in ns], "o-", color=colore, label=f"{nome}, costo pessimista")
            if motore != "None":
                ax.plot(ns, [100 * np.mean([r["frazione_realistica"] for r in rr if r["n"] == n]) for n in ns], "s--", color=colore, label=f"{nome}, costo realistico")
        ax.axhline(0, color="black", lw=0.6)
        ax.set_xlabel("interruttori (n)"); ax.set_title(f"n^1,5 soglie dense, pesi fino a {peso}")
        ax.legend(fontsize=8)
    assi[0].set_ylabel("interruttori risparmiati, prezzo vero (% di n)")
    fig.suptitle("Il motore veloce: un solo sistema, ripartenza dal padre, stimatore di Knuth")
    fig.tight_layout()
    fig.savefig("motore_veloce.png", dpi=110)


if __name__ == "__main__":
    main()
