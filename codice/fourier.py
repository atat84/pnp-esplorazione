"""La trasformata di Fourier (Walsh-Hadamard) come appiattimento delle soglie.

Una funzione sugli interruttori si scrive come somma di "onde" chi_S(x) = (-1)^(somma
degli x_i con i in S). Il peso di Fourier al livello d e' la somma dei quadrati dei
coefficienti con |S| = d. Se il peso sta quasi tutto ai livelli bassi, la funzione si
appiattisce bene IN MEDIA (errore quadratico piccolo).

Tre misure:
  1. una soglia (maggioranza e soglia con pesi): quanto peso sta ai livelli bassi;
  2. il circuito "tutte le m soglie devono scattare" in zona critica: quanto peso sta
     ai livelli bassi, e quanti coefficienti servono per il 99% del peso;
  3. l'ago nel pagliaio: con una sola combinazione buona, l'approssimazione "sempre 0"
     ha errore quadratico minuscolo ma sbaglia proprio l'unica risposta che conta.
"""
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from cascata import RNG, istanza  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")


def walsh(f):
    """Coefficienti di Fourier di f: {0,1}^n -> {0,1} (in forma +-1: F = 1 - 2f)."""
    F = 1.0 - 2.0 * f.astype(float)
    h = 1
    a = F.copy()
    while h < len(a):
        a = a.reshape(-1, 2 * h)
        x, y = a[:, :h].copy(), a[:, h:].copy()
        a[:, :h], a[:, h:] = x + y, x - y
        a = a.reshape(-1)
        h *= 2
    return a / len(a)


def per_livello(coef, n):
    livelli = np.array([bin(i).count("1") for i in range(1 << n)])
    return np.array([np.sum(coef[livelli == d] ** 2) for d in range(n + 1)])


def main():
    n = 16
    X = ((np.arange(1 << n)[:, None] >> np.arange(n)) & 1).astype(np.int64)
    print(f"1. UNA SOGLIA su {n} interruttori: peso di Fourier cumulato fino al livello d")
    print("                       d=1     d=3     d=5     d=9    coefficienti per il 99% del peso")
    casi = [("maggioranza", np.ones(n, np.int64), n // 2),
            ("soglia con pesi", RNG.integers(-1000, 1001, size=n), 0)]
    for nome, w, tt in casi:
        f = (X @ w >= tt)
        c = walsh(f); pl = np.cumsum(per_livello(c, n))
        ordinati = np.sort(c ** 2)[::-1]
        k99 = int(np.searchsorted(np.cumsum(ordinati), 0.99 * ordinati.sum()) + 1)
        print(f"   {nome:<18} " + "  ".join(f"{100 * pl[d]:5.1f}%" for d in (1, 3, 5, 9)) + f"     {k99:>6} su {1 << n}")

    print(f"\n2. IL CIRCUITO 'tutte le soglie scattano' (zona critica, {n} interruttori)")
    print("   soglie   combinazioni buone   peso fino a d=3   fino a d=5   coefficienti per il 99% del peso")
    for m in (n // 2, n, int(n ** 1.5)):
        W, t = istanza(n, m, n, 1000, critica=True)
        f = np.all(X @ W.T >= t[None, :], axis=1)
        c = walsh(f)
        # il peso del coefficiente vuoto (la costante) si toglie: conta come varia la funzione
        c2 = c.copy(); c2[0] = 0
        tot = np.sum(c2 ** 2)
        pl = np.cumsum(per_livello(c2, n)) / max(tot, 1e-300)
        ordinati = np.sort(c2 ** 2)[::-1]
        k99 = int(np.searchsorted(np.cumsum(ordinati), 0.99 * tot) + 1) if tot > 0 else 0
        print(f"   {m:>6}   {int(f.sum()):>18}   {100 * pl[3]:>14.1f}%   {100 * pl[5]:>9.1f}%   {k99:>10} su {1 << n}")

    print("\n3. L'AGO NEL PAGLIAIO: una sola combinazione buona")
    f = np.zeros(1 << n, bool); f[RNG.integers(1 << n)] = True
    c = walsh(f)
    print(f"   tutti i {1 << n} coefficienti hanno lo stesso valore assoluto: {np.unique(np.round(np.abs(c[1:]), 12))}")
    print(f"   l'approssimazione 'sempre spenta' sbaglia su 1 ingresso su {1 << n}: errore medio {1 / (1 << n):.1e}")
    print("   -> in media e' perfetta, ma sbaglia proprio l'unica risposta che il metodo deve trovare")


if __name__ == "__main__":
    main()
