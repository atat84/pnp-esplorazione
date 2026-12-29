"""
Laboratorio dell'ipotesi C: cambiare il motore del conteggio di massa.

Tre parti, che si leggono in ordine.

A. IL TRUCCO DI ACC FUNZIONA. Un circuito a due livelli: in basso tante porte
   E (ognuna guarda alcune variabili), in alto un contabile che guarda quante
   porte E sono accese. Per sapere il conteggio su TUTTI i 2^n ingressi:
   - motore ingenuo: per ogni ingresso, controlla ogni porta. Costo 2^n PER m.
   - motore di ACC (trasformata dei sottoinsiemi): costo circa 2^n PIU' m,
     qualunque sia il numero m di porte.

B. PERCHE' SULLE SOGLIE SI ROMPE. Il motore di ACC vuole che ogni porta in
   basso sia "pochi termini semplici". Si misura quanti termini servono per
   scrivere una porta come polinomio, nel mondo dei numeri modulo 3 (quello
   che usa il trucco di ACC): la porta modulo 3 ne vuole pochi, la soglia
   tantissimi.

C. I MOTORI ALTERNATIVI SULLE SOGLIE, dal piu' comune al piu' improbabile, sul
   circuito a soglie piu' semplice: "tutte le m soglie in basso devono
   scattare". Per ognuno si conta il lavoro esatto e si guarda come cresce
   con il numero m di soglie.

Uso (dalla cartella 04_storia_e_ipotesi):
  ..\\.venv\\Scripts\\python ..\\codice\\motori.py
Produce: motori.csv e motori.png
"""

import csv
import math
import random
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

RNG = np.random.default_rng(2029)


# ===========================================================================
# A. Il trucco di ACC: valutare un contabile-di-porte-E su tutti gli ingressi
# ===========================================================================

def monomi_casuali(n, m, grado):
    """m porte E casuali, ognuna su `grado` variabili, come maschere di bit."""
    maschere = []
    for _ in range(m):
        vs = RNG.choice(n, size=grado, replace=False)
        maschere.append(int(sum(1 << int(v) for v in vs)))
    return maschere


def conteggio_ingenuo(n, maschere):
    """Per ogni ingresso x, quante porte E sono accese. Costo 2^n per m."""
    X = np.arange(1 << n, dtype=np.int64)
    c = np.zeros(1 << n, dtype=np.int32)
    for s in maschere:
        c += ((X & s) == s)
    return c


def conteggio_trasformata(n, maschere):
    """Lo stesso conteggio con la trasformata dei sottoinsiemi: si mette un
    gettone nella casella di ogni porta, poi in n passate ogni casella somma
    i gettoni delle caselle "contenute". Costo n per 2^n, piu' m per piazzare
    i gettoni: non dipende dal prodotto 2^n per m."""
    f = np.zeros(1 << n, dtype=np.int32)
    for s in maschere:
        f[s] += 1
    for i in range(n):
        f = f.reshape(-1, 2, 1 << i)
        f[:, 1, :] += f[:, 0, :]
        f = f.reshape(-1)
    return f


def parte_a(n=18, grado=4):
    righe = []
    for m in (10, 100, 1000, 3000, 10000):
        maschere = monomi_casuali(n, m, grado)
        t0 = time.perf_counter(); a = conteggio_ingenuo(n, maschere); t1 = time.perf_counter()
        b = conteggio_trasformata(n, maschere); t2 = time.perf_counter()
        assert np.array_equal(a, b), "i due motori devono dare lo stesso conteggio"
        righe.append(dict(parte="A", m=m, ingenuo_s=round(t1 - t0, 4), trasformata_s=round(t2 - t1, 4)))
        print(f"  A  n={n} porte E={m:<6} ingenuo {t1 - t0:7.3f} s   trasformata {t2 - t1:7.3f} s   "
              f"(stessi conteggi su tutti i {1 << n} ingressi)", flush=True)
    return righe


# ===========================================================================
# B. Quanti termini servono per scrivere una porta come polinomio
# ===========================================================================

def tabella(k, f):
    X = np.arange(1 << k)
    bit = ((X[:, None] >> np.arange(k)) & 1)
    return np.array([f(r) for r in bit], dtype=np.int64)


def coefficienti(t, k, modulo=None):
    """Trasformata di Moebius: i coefficienti del polinomio multilineare che
    coincide con la tabella. Sui numeri interi o modulo un primo."""
    c = t.copy()
    for i in range(k):
        c = c.reshape(-1, 2, 1 << i)
        c[:, 1, :] -= c[:, 0, :]
        c = c.reshape(-1)
        if modulo:
            c %= modulo
    return c


def misura_porta(c):
    nz = np.nonzero(c)[0]
    termini = len(nz)
    grado = max((bin(int(x)).count("1") for x in nz), default=0)
    return termini, grado


def parte_b():
    righe = []
    pesi = {}
    for k in range(3, 15):
        if k not in pesi:
            pesi[k] = RNG.integers(1, 6, size=k)
        w = pesi[k]
        porte = {
            "E (tutti accesi)": lambda r: int(all(r)),
            "modulo 3": lambda r: int(sum(r) % 3 == 0),
            "maggioranza": lambda r: int(2 * sum(r) >= len(r)),
            "soglia con pesi": lambda r, w=w: int(int(np.dot(w, r)) * 2 >= int(w.sum())),
        }
        for nome, f in porte.items():
            t = tabella(k, f)
            termini, grado = misura_porta(coefficienti(t, k, modulo=3))
            righe.append(dict(parte="B", k=k, porta=nome, termini_mod3=termini, grado_mod3=grado))
        if k in (4, 8, 12, 14):
            riga = " | ".join(f"{r['porta']}: {r['termini_mod3']} termini, grado {r['grado_mod3']}"
                              for r in righe if r["k"] == k)
            print(f"  B  k={k:<3} {riga}", flush=True)
    # verifica della formula di Fermat per la porta modulo 3
    k = 10
    t = tabella(k, lambda r: int(sum(r) % 3 == 0))
    X = np.arange(1 << k)
    somma = ((X[:, None] >> np.arange(k)) & 1).sum(axis=1)
    fermat = (1 - somma * somma) % 3
    assert np.array_equal(fermat, t), "1 - (somma)^2 modulo 3 deve dare la porta modulo 3"
    print("  B  verificato: nel mondo modulo 3, 'la somma e' multipla di 3' = 1 - (somma)^2, grado 2", flush=True)
    return righe


# ===========================================================================
# C. Motori alternativi sul circuito "tutte le m soglie devono scattare"
# ===========================================================================

def istanza(n, m, probabilita=0.45, peso=3):
    """m soglie con pesi interi tra -peso e peso. Ogni soglia e' tarata per
    scattare su circa il 45% degli ingressi, cosi' l'istanza non e' banale.
    Con pesi piccoli le somme parziali hanno pochi valori diversi e ci sono
    molti pareggi: e' un caso facile. Con pesi grandi no."""
    W = RNG.integers(-peso, peso + 1, size=(m, n))
    campione = RNG.integers(0, 2, size=(4000, n))
    somme = campione @ W.T
    t = np.quantile(somme, 1 - probabilita, axis=0).astype(np.int64)
    return W, t


def motore_forza_bruta(n, W, t, blocco=1 << 18):
    """Riferimento: ogni soglia su ogni ingresso. Lavoro = 2^n per m."""
    m = len(t)
    trovato = False
    for inizio in range(0, 1 << n, blocco):
        X = np.arange(inizio, min(inizio + blocco, 1 << n))
        bit = ((X[:, None] >> np.arange(n)) & 1).astype(np.int8)
        ok = np.all(bit @ W.T >= t, axis=1)
        if ok.any():
            trovato = True
            break
    return trovato, (1 << n) * m


def frontiera(punti):
    """Punti non dominati (nessun altro e' maggiore o uguale in tutte le
    coordinate). Ordinati per la prima coordinata decrescente."""
    ordine = np.lexsort(tuple(-punti[:, j] for j in range(punti.shape[1] - 1, -1, -1)))
    F = []
    lavoro = 0
    for i in ordine:
        p = punti[i]
        dominato = False
        for q in F:
            lavoro += 1
            if np.all(q >= p):
                dominato = True
                break
        if not dominato:
            F.append(p)
    return np.array(F), lavoro


def motore_meta_strada(n, W, t):
    """Incontro a meta' strada: si dividono le variabili in due meta'. Per la
    prima meta' si tengono solo le combinazioni "non dominate" (la frontiera):
    tutto il resto non serve. Poi per ogni combinazione della seconda meta' si
    chiede se un punto della frontiera basta a far scattare tutte le soglie.
    Non serve appiattire niente: le soglie si usano cosi' come sono."""
    h = n // 2
    XA = np.arange(1 << h)
    XB = np.arange(1 << (n - h))
    bitA = ((XA[:, None] >> np.arange(h)) & 1)
    bitB = ((XB[:, None] >> np.arange(n - h)) & 1)
    pa = bitA @ W[:, :h].T
    pb = bitB @ W[:, h:].T
    F, lavoro_f = frontiera(pa)
    richiesta = t[None, :] - pb               # per ogni b, quanto deve portare la prima meta'
    # confronto equo: si conta il lavoro completo, come per la forza bruta,
    # senza fermarsi alla prima soluzione (che favorirebbe questo motore)
    trovato = False
    for q in richiesta:
        if np.any(np.all(F >= q, axis=1)):
            trovato = True
            break
    lavoro_q = len(richiesta) * len(F)
    return trovato, len(pa) + lavoro_f + lavoro_q, len(F)


def motore_stati(n, W, t, tetto=1_500_000):
    """Programmazione dinamica sugli stati: si fissano le variabili una alla
    volta e si ricorda solo il vettore delle somme parziali delle m soglie.
    Ingressi diversi che danno le stesse somme si fondono in uno stato solo.
    Con pesi piccoli gli stati sono pochi... finche' le soglie sono poche."""
    stati = {tuple([0] * len(t))}
    lavoro = 0
    for i in range(n):
        col = tuple(int(x) for x in W[:, i])
        nuovi = set()
        for s in stati:
            nuovi.add(s)
            nuovi.add(tuple(a + b for a, b in zip(s, col)))
        stati = nuovi
        lavoro += len(stati)
        if len(stati) > tetto:
            return None, lavoro, len(stati)
    trovato = any(all(a >= b for a, b in zip(s, t)) for s in stati)
    return trovato, lavoro, len(stati)


def termini_soglia(k):
    """Quanti termini servono per scrivere UNA soglia con pesi su k variabili
    come polinomio (per il motore di ACC) e quante frequenze come somma di
    parita' (per il motore di Fourier). Media su 3 soglie casuali."""
    t_mob, t_fou = [], []
    for _ in range(3):
        w = RNG.integers(-3, 4, size=k)
        soglia = int(np.quantile(RNG.integers(0, 2, size=(2000, k)) @ w, 0.55))
        t = tabella(k, lambda r: int(int(np.dot(w, r)) >= soglia))
        t_mob.append(misura_porta(coefficienti(t, k))[0])
        # trasformata di Walsh-Hadamard: quante frequenze non nulle
        f = (1 - 2 * t).astype(np.float64)
        for i in range(k):
            f = f.reshape(-1, 2, 1 << i)
            a, b = f[:, 0, :].copy(), f[:, 1, :].copy()
            f[:, 0, :], f[:, 1, :] = a + b, a - b
            f = f.reshape(-1)
        t_fou.append(int(np.sum(np.abs(f) > 1e-9)))
    return int(np.mean(t_mob)), int(np.mean(t_fou))


def parte_c(n=22):
    righe = []
    print(f"  C  quanti termini servono per scrivere UNA soglia (i motori che vogliono la forma appiattita):", flush=True)
    for k in (6, 10, 14, 18):
        mob, fou = termini_soglia(k)
        righe.append(dict(parte="C-forma", k=k, termini_polinomio=mob, frequenze_fourier=fou, massimo=1 << k))
        print(f"     soglia su {k:>2} variabili: {mob:>7} termini come polinomio, "
              f"{fou:>7} frequenze di Fourier, su {1 << k} possibili", flush=True)
    for peso, nome_peso in ((3, "pesi piccoli (tra -3 e 3)"), (1000, "pesi grandi (tra -1000 e 1000)")):
        print(f"  C  motori che usano le soglie cosi' come sono, n={n} variabili, {nome_peso}:", flush=True)
        for m in (1, 2, 3, 4, 6, 8, 12):
            prove = []
            for _ in range(3):
                W, t = istanza(n, m, peso=peso)
                r_fb, l_fb = motore_forza_bruta(n, W, t)
                r_ms, l_ms, fr = motore_meta_strada(n, W, t)
                r_st, l_st, ns = motore_stati(n, W, t) if peso == 3 else (None, -1, -1)
                assert r_fb == r_ms, "meta' strada deve dare la stessa risposta della forza bruta"
                if r_st is not None:
                    assert r_fb == r_st, "gli stati devono dare la stessa risposta della forza bruta"
                prove.append((l_fb, l_ms, fr, l_st if r_st is not None else -1))
            l_fb = int(np.mean([p[0] for p in prove]))
            l_ms = int(np.mean([p[1] for p in prove]))
            fr = int(np.mean([p[2] for p in prove]))
            st_val = [p[3] for p in prove]
            l_st = int(np.mean(st_val)) if all(v > 0 for v in st_val) else -1
            righe.append(dict(parte="C-motori", pesi=peso, m=m, forza_bruta=l_fb, meta_strada=l_ms,
                              frontiera=fr, mezza=1 << (n // 2), stati=l_st))
            st = f"{l_st:>11,}" if l_st > 0 else ("   esplosi" if peso == 3 else "       –")
            print(f"     m={m:<3} forza bruta {l_fb:>12,}   meta' strada {l_ms:>11,} "
                  f"(frontiera {fr:>5,} su {1 << (n // 2):,})   stati {st}".replace(",", "."), flush=True)
    return righe


# ===========================================================================
# D. Il cuore del trucco: somme casuali modulo 3
# ===========================================================================

def parte_d():
    """Il trucco che appiattisce i circuiti ACC usa un'idea sola: per sapere
    se ALMENO UNO di k interruttori e' acceso, basta fare una somma casuale
    modulo 3. Se tutti sono spenti la somma vale 0 sempre. Se anche uno solo
    e' acceso, la somma e' diversa da 0 due volte su tre. Ripetendo t volte,
    l'errore scende come (1/3)^t, QUALUNQUE sia k. Cosi' una porta O con
    mille ingressi diventa un polinomio di grado 2t, non di grado mille.

    La stessa somma casuale pero' non sa CONTARE: con un solo interruttore
    acceso o con meta' accesi, e' diversa da 0 con la stessa probabilita'.
    Quindi non vede le soglie. Per le soglie un teorema (Razborov e
    Smolensky, anni '80) dice che nessun polinomio di grado basso funziona."""
    righe = []
    print("  D1 la porta O vista con somme casuali modulo 3: l'errore non dipende da quanti ingressi ha", flush=True)
    for k in (8, 64, 512):
        for t in (1, 2, 4, 8):
            prove, errori = 4000, 0
            for _ in range(prove):
                x = np.zeros(k, dtype=np.int64)
                if RNG.random() < 0.5:                 # meta' delle volte almeno uno acceso
                    x[RNG.integers(0, k, size=RNG.integers(1, 4))] = 1
                vero = int(x.any())
                r = RNG.integers(0, 3, size=(t, k))
                somme = (r @ x) % 3
                stima = int(np.any(somme != 0))
                errori += (stima != vero)
            righe.append(dict(parte="D-O", k=k, t=t, errore=round(errori / prove, 4), teorico=round((1 / 3) ** t / 2, 4)))
        riga = "  ".join(f"t={r['t']}: {r['errore']:.3f}" for r in righe if r["parte"] == "D-O" and r["k"] == k)
        print(f"     O con {k:>3} ingressi   errore misurato  {riga}", flush=True)
    print("  D2 la stessa somma casuale non sa contare: probabilita' che sia diversa da 0", flush=True)
    k = 64
    for accesi in (1, 2, 8, 32, 64):
        prove, diversi = 6000, 0
        for _ in range(prove):
            x = np.zeros(k, dtype=np.int64)
            x[RNG.choice(k, size=accesi, replace=False)] = 1
            r = RNG.integers(0, 3, size=k)
            diversi += int((r @ x) % 3 != 0)
        p = diversi / prove
        righe.append(dict(parte="D-conta", accesi=accesi, k=k, diversa_da_zero=round(p, 4)))
        print(f"     {accesi:>2} accesi su {k}: somma diversa da 0 nel {100 * p:.1f}% dei casi", flush=True)
    print("     -> stessa probabilita' (circa 2/3) con 1 acceso o con 32: la somma non distingue 'pochi' da 'meta'',", flush=True)
    print("        quindi non puo' riconoscere una soglia. E' il motivo per cui il trucco si ferma.", flush=True)
    return righe


# ===========================================================================

def disegna(righe):
    fig, assi = plt.subplots(2, 2, figsize=(15, 11))
    assi = assi.flatten()
    a = [r for r in righe if r["parte"] == "A"]
    ax = assi[0]
    ax.plot([r["m"] for r in a], [r["ingenuo_s"] for r in a], "o-", label="motore ingenuo (2ⁿ per m)")
    ax.plot([r["m"] for r in a], [r["trasformata_s"] for r in a], "s-", label="trasformata dei sottoinsiemi (≈ 2ⁿ più m)")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("porte E nel livello basso"); ax.set_ylabel("secondi")
    ax.set_title("A. Il trucco di ACC: 'più' invece di 'per'")
    ax.legend(fontsize=8)

    b = [r for r in righe if r["parte"] == "B"]
    ax = assi[1]
    for porta, stile in (("E (tutti accesi)", "o-"), ("modulo 3", "s-"), ("maggioranza", "^-"), ("soglia con pesi", "v-")):
        rs = [r for r in b if r["porta"] == porta]
        ax.plot([r["k"] for r in rs], [max(1, r["termini_mod3"]) for r in rs], stile, label=porta)
    ax.plot([r["k"] for r in b if r["porta"] == "E (tutti accesi)"],
            [2 ** r["k"] for r in b if r["porta"] == "E (tutti accesi)"], "k:", label="tutti i termini possibili")
    ax.set_yscale("log")
    ax.set_xlabel("ingressi della porta"); ax.set_ylabel("termini nel mondo modulo 3")
    ax.set_title("B. Perché le soglie rompono il trucco")
    ax.legend(fontsize=8)

    c = [r for r in righe if r["parte"] == "C-motori"]
    ax = assi[2]
    piccoli = [r for r in c if r["pesi"] == 3]
    grandi = [r for r in c if r["pesi"] == 1000]
    ax.plot([r["m"] for r in piccoli], [r["forza_bruta"] for r in piccoli], "o-", color="black", label="forza bruta")
    ax.plot([r["m"] for r in piccoli], [r["meta_strada"] for r in piccoli], "s-", label="metà strada, pesi piccoli")
    ax.plot([r["m"] for r in grandi], [r["meta_strada"] for r in grandi], "s--", label="metà strada, pesi grandi")
    ax.plot([r["m"] for r in piccoli if r["stati"] > 0], [r["stati"] for r in piccoli if r["stati"] > 0], "^-",
            label="stati, pesi piccoli")
    ax.set_yscale("log")
    ax.set_xlabel("soglie nel livello basso (m)"); ax.set_ylabel("lavoro (operazioni contate)")
    ax.set_title("C. Motori che non appiattiscono: dipendono da m e dai pesi")
    ax.legend(fontsize=8)

    d = [r for r in righe if r["parte"] == "D-O"]
    ax = assi[3]
    for k in sorted({r["k"] for r in d}):
        rs = [r for r in d if r["k"] == k]
        ax.plot([r["t"] for r in rs], [max(r["errore"], 1e-4) for r in rs], "o-", label=f"porta O con {k} ingressi")
    ax.plot([1, 2, 4, 8], [(1 / 3) ** t / 2 for t in (1, 2, 4, 8)], "k:", label="teoria: (1/3)ᵗ / 2")
    ax.set_yscale("log")
    ax.set_xlabel("somme casuali ripetute (t)"); ax.set_ylabel("errore")
    ax.set_title("D. Il cuore del trucco: l'errore non dipende dagli ingressi")
    ax.legend(fontsize=8)
    fig.suptitle("Ipotesi C: cambiare il motore del conteggio di massa", fontsize=13)
    fig.tight_layout()
    fig.savefig("motori.png", dpi=130)


def main():
    righe = []
    print("PARTE A. Il trucco di ACC funziona", flush=True)
    righe += parte_a()
    print("\nPARTE B. Perche' le soglie rompono il trucco", flush=True)
    righe += parte_b()
    print("\nPARTE C. I motori alternativi sulle soglie", flush=True)
    righe += parte_c()
    print("\nPARTE D. Il cuore del trucco", flush=True)
    righe += parte_d()
    chiavi = []
    for r in righe:
        for k in r:
            if k not in chiavi:
                chiavi.append(k)
    with open("motori.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=chiavi)
        w.writeheader()
        w.writerows(righe)
    disegna(righe)
    print("\nscritti motori.csv e motori.png")


if __name__ == "__main__":
    main()
