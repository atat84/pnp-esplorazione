"""Laboratorio: strumenti per i sistemi SENZA struttura, sul percettrone binario.

Il problema "trovare interruttori che soddisfano tante soglie casuali" e' il PERCETTRONE
BINARIO della fisica statistica: z in {-1,+1}^n, m = alpha*n soglie casuali
w_g . z >= kappa*sqrt(n), con w_g a componenti +-1. Per kappa = 0 la capacita' (il
massimo alpha con soluzioni, per n grande) e' circa 0,833 (Krauth e Mezard, 1989).

Due domande:
  A. TROVARE soluzioni (kappa = 0). Fin dove arrivano la propagazione di messaggi
     (credenze con decimazione) e una ricerca locale, rispetto a dove le soluzioni
     esistono davvero (risolutore esatto CP-SAT)?
  B. DIMOSTRARE che non ce ne sono (kappa > 0). Da che alpha in poi ci riescono:
     - programmazione lineare (z tra -1 e 1);
     - refutazione SPETTRALE: se tutte le soglie valgono, sum_g (w_g.z)^2 >= m kappa^2 n,
       ma sum_g (w_g.z)^2 = z' (W'W) z <= lambda_max(W'W) * n: impossibile se
       m kappa^2 > lambda_max(W'W);
     - SOMME DI QUADRATI di grado 2 (programmazione semidefinita): matrice dei momenti
       [[1, z'], [z, Z]] semidefinita positiva, Z_ii = 1, le soglie lineari, e per ogni
       soglia il prodotto (w.z - c)(w.z + c) >= 0. Contiene la refutazione spettrale.
     rispetto a dove le soluzioni spariscono davvero?
Ogni misura si salva appena fatta (percettrone.csv); rilanciando si riprende.
"""
import csv
import math
import os
import sys
import time

import numpy as np
from scipy.optimize import linprog
from scipy.special import log_ndtr

sys.stdout.reconfigure(encoding="utf-8")
FILE = "percettrone.csv"
N = 40
LIMITE_CPSAT = 30.0


def istanza(n, alpha, kappa, seme):
    rng = np.random.default_rng(seme)
    m = max(1, int(round(alpha * n)))
    W = rng.choice(np.array([-1, 1]), size=(m, n))
    return W, kappa * math.sqrt(n)


def verita(W, c):
    """True = ha soluzione, False = non ne ha, None = il risolutore non decide in tempo."""
    from ortools.sat.python import cp_model
    m, n = W.shape
    mod = cp_model.CpModel()
    x = [mod.NewBoolVar(f"x{i}") for i in range(n)]
    for g in range(m):
        # z = 2x - 1:  W(2x - 1) >= c  <=>  sum W x >= (c + sum W) / 2
        mod.Add(sum(int(W[g, i]) * x[i] for i in range(n)) >= math.ceil((c + W[g].sum()) / 2 - 1e-9))
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = LIMITE_CPSAT
    s.parameters.num_workers = 8
    st = s.Solve(mod)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return True
    if st == cp_model.INFEASIBLE:
        return False
    return None


def credenze(W, c, rng, iter_per_passo=40, smorzamento=0.5):
    """Propagazione di credenze (approssimazione gaussiana dei campi) con decimazione:
    a ogni passo si fissa l'interruttore piu' polarizzato. True se trova una soluzione."""
    m, n = W.shape
    W = W.astype(float); W2 = W ** 2
    mag = 0.01 * rng.standard_normal(n)
    fisso = np.zeros(n, bool)
    for _ in range(n):
        for _ in range(iter_per_passo):
            H = W @ mag
            V = W2 @ (1 - mag ** 2)
            h = H[:, None] - W * mag[None, :]                         # campo della soglia senza l'interruttore i
            v = np.maximum(V[:, None] - W2 * (1 - mag[None, :] ** 2), 1e-6)
            s = np.sqrt(v)
            u = log_ndtr((h + W - c) / s) - log_ndtr((h - W - c) / s)   # quanto la soglia preferisce z_i = +1
            nuovo = np.tanh(np.clip(u.sum(axis=0) / 2, -30, 30))
            nuovo[fisso] = mag[fisso]
            mag = smorzamento * mag + (1 - smorzamento) * nuovo
        liberi = np.nonzero(~fisso)[0]
        i = liberi[np.argmax(np.abs(mag[liberi]))]
        mag[i] = 1.0 if mag[i] >= 0 else -1.0
        fisso[i] = True
    z = np.where(mag >= 0, 1, -1)
    return bool(np.all(W @ z >= c - 1e-9))


def ricerca_locale(W, c, rng, passi=None, rumore=0.2):
    """WalkSAT per soglie: si prende una soglia violata e si gira l'interruttore che la aiuta
    rompendo meno soglie (a volte uno a caso)."""
    m, n = W.shape
    passi = passi or 300 * n
    z = rng.choice(np.array([-1, 1]), size=n)
    campo = W @ z
    for _ in range(passi):
        viol = np.nonzero(campo < c)[0]
        if len(viol) == 0:
            return True
        g = rng.choice(viol)
        utili = np.nonzero(W[g] * z < 0)[0]                      # girarli alza il campo della soglia g di 2
        if len(utili) == 0:
            continue
        if rng.random() < rumore:
            i = rng.choice(utili)
        else:
            nuovi = campo[None, :] - 2 * (W[:, utili] * z[utili]).T     # campi dopo aver girato ciascun candidato
            rotte = np.sum((nuovi < c) & (campo[None, :] >= c), axis=1)
            i = utili[np.argmin(rotte)]
        campo -= 2 * W[:, i] * z[i]
        z[i] = -z[i]
    return False


def refuta_lp(W, c):
    m, n = W.shape
    r = linprog(np.zeros(n), A_ub=-W.astype(float), b_ub=-np.full(m, c), bounds=[(-1, 1)] * n, method="highs")
    return r.status == 2


def refuta_spettrale(W, c):
    """Se tutte le soglie valgono (c >= 0): sum_g (w_g.z)^2 >= m c^2. Ma la stessa somma e'
    z'(W'W)z <= lambda_max(W'W) * |z|^2 = lambda_max * n. Impossibile se m c^2 > lambda_max * n."""
    m, n = W.shape
    lam = np.linalg.eigvalsh((W.T @ W).astype(float))[-1]
    return bool(c >= 0 and m * c * c > lam * n)


def refuta_sos2(W, c):
    import cvxpy as cp
    m, n = W.shape
    Y = cp.Variable((n + 1, n + 1), symmetric=True)
    z = Y[0, 1:]
    Z = Y[1:, 1:]
    Wf = W.astype(float)
    vincoli = [Y >> 0, Y[0, 0] == 1, cp.diag(Z) == 1, Wf @ z >= c]
    vincoli += [cp.sum(cp.multiply(Z, np.outer(Wf[g], Wf[g]))) >= c * c for g in range(m)]
    prob = cp.Problem(cp.Minimize(0), vincoli)
    try:
        prob.solve(solver=cp.CLARABEL)
    except Exception:
        return None
    return prob.status in ("infeasible", "infeasible_inaccurate")


def carica():
    if not os.path.exists(FILE) or "--daccapo" in sys.argv:
        return []
    with open(FILE, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def salva(righe):
    chiavi = sorted({k for r in righe for k in r})
    with open(FILE + ".tmp", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=chiavi); w.writeheader(); w.writerows(righe)
    os.replace(FILE + ".tmp", FILE)


def main():
    righe = carica()
    fatte = {(r["parte"], r["kappa"], r["alpha"], r["seme"]) for r in righe}
    rng = np.random.default_rng(0)

    print(f"A. TROVARE soluzioni, kappa = 0, n = {N} (capacita' teorica per n grande: alpha circa 0,833)", flush=True)
    print("   alpha   esistono (CP-SAT)   credenze   ricerca locale", flush=True)
    for alpha in (0.2, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.2):
        for seme in range(10):
            k = ("A", "0", str(alpha), str(seme))
            if k in fatte:
                continue
            W, c = istanza(N, alpha, 0.0, 1000 * int(alpha * 100) + seme)
            ver = verita(W, c)
            righe.append(dict(parte="A", kappa="0", alpha=str(alpha), seme=str(seme), esiste=str(ver),
                              credenze=str(credenze(W, c, rng)), locale=str(ricerca_locale(W, c, rng))))
            fatte.add(k); salva(righe)
        rr = [r for r in righe if r["parte"] == "A" and r["alpha"] == str(alpha)]
        es = sum(r["esiste"] == "True" for r in rr); ignoto = sum(r["esiste"] == "None" for r in rr)
        print(f"   {alpha:>4}       {es:>2} su {len(rr)}{' (' + str(ignoto) + ' ignoti)' if ignoto else ''}         "
              f"{sum(r['credenze'] == 'True' for r in rr):>2}          {sum(r['locale'] == 'True' for r in rr):>2}", flush=True)

    print(f"\nB. DIMOSTRARE che non ci sono soluzioni, n = {N}", flush=True)
    print("   kappa   alpha   senza soluzione (CP-SAT)   lineare   spettrale   somme di quadrati gr.2", flush=True)
    for kappa in (0.5, 1.0, 1.5, 2.0):
        for alpha in (0.05, 0.1, 0.2, 0.4, 0.8, 1.6, 3.2, 6.4):
            for seme in range(5):
                k = ("B", str(kappa), str(alpha), str(seme))
                if k in fatte:
                    continue
                W, c = istanza(N, alpha, kappa, 7 + 1000 * int(alpha * 100) + 100000 * int(kappa * 10) + seme)
                ver = verita(W, c)
                righe.append(dict(parte="B", kappa=str(kappa), alpha=str(alpha), seme=str(seme), esiste=str(ver),
                                  lineare=str(refuta_lp(W, c)), spettrale=str(refuta_spettrale(W, c)),
                                  sos2=str(refuta_sos2(W, c))))
                fatte.add(k); salva(righe)
            rr = [r for r in righe if r["parte"] == "B" and r["kappa"] == str(kappa) and r["alpha"] == str(alpha)]
            no = sum(r["esiste"] == "False" for r in rr); ignoto = sum(r["esiste"] == "None" for r in rr)
            print(f"   {kappa:>4}   {alpha:>5}        {no:>2} su {len(rr)}{' (' + str(ignoto) + ' ignoti)' if ignoto else '':<12}"
                  f"      {sum(r['lineare'] == 'True' for r in rr):>2}        {sum(r['spettrale'] == 'True' for r in rr):>2}"
                  f"              {sum(r['sos2'] == 'True' for r in rr):>2}", flush=True)
    print("\nscritto percettrone.csv")


if __name__ == "__main__":
    main()
