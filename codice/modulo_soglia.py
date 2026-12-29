"""Verifica delle formule della pagina scenario_soglie.html.

Domanda: invece di contare "modulo 3", si puo' contare "modulo soglia"?
Ogni formula mostrata nella pagina e' controllata qui su tutti gli ingressi.
"""
import itertools
import math
import sys

sys.stdout.reconfigure(encoding="utf-8")


def tutti(k):
    return list(itertools.product((0, 1), repeat=k))


def termini_multilineari(f, k, p):
    """Numero di termini del polinomio multilineare mod p che coincide con f
    (trasformata di Moebius: coefficiente di ogni insieme di variabili)."""
    val = {x: f(x) % p for x in tutti(k)}
    conta = 0
    for S in tutti(k):
        c = 0
        for T in tutti(k):
            if all(t <= s for t, s in zip(T, S)):
                segno = (-1) ** (sum(S) - sum(T))
                c += segno * val[T]
        if c % p:
            conta += 1
    return conta


def grado_multilineare(f, k, p):
    val = {x: f(x) % p for x in tutti(k)}
    g = 0
    for S in tutti(k):
        c = sum((-1) ** (sum(S) - sum(T)) * val[T] for T in tutti(k) if all(t <= s for t, s in zip(T, S)))
        if c % p:
            g = max(g, sum(S))
    return g


k = 6
print("SCENARIO: 6 interruttori, 64 combinazioni\n")

# 1. successo: modulo 3
ok = all((1 - sum(x) ** 2) % 3 == (1 if sum(x) % 3 == 0 else 0) for x in tutti(k))
print(f"1. [somma multipla di 3] = 1 - (somma)^2 mod 3          verificata su 64 ingressi: {ok}")
print(f"   termini {termini_multilineari(lambda x: 1 if sum(x) % 3 == 0 else 0, k, 3)}, "
      f"grado {grado_multilineare(lambda x: 1 if sum(x) % 3 == 0 else 0, k, 3)}")
for x in ((1, 1, 0, 1, 0, 0), (1, 1, 0, 0, 0, 0)):
    s = sum(x)
    print(f"   esempio {''.join(map(str, x))}: somma {s}, 1 - {s}^2 = {1 - s * s}, modulo 3 = {(1 - s * s) % 3}")

# 2. insuccesso: la soglia vista modulo 3
soglia = lambda x: 1 if sum(x) >= 4 else 0
print("\n2. [almeno 4 accesi] nel mondo modulo 3")
print("   somma:         " + "  ".join(str(s) for s in range(7)))
print("   somma mod 3:   " + "  ".join(str(s % 3) for s in range(7)))
print("   soglia:        " + "  ".join(str(int(s >= 4)) for s in range(7)))
print("   -> 1 acceso e 4 accesi hanno lo stesso resto (1) ma soglia diversa: nessuna formula del solo resto funziona")
lucas = all(math.comb(s, 3) % 3 == (s // 3) % 3 for s in range(9))
print(f"   serve la seconda cifra in base 3, cioe' C(somma,3) mod 3 (Lucas, verificato per somma 0..8: {lucas}), grado 3")
print(f"   polinomio esatto della soglia mod 3: termini {termini_multilineari(soglia, k, 3)}, grado {grado_multilineare(soglia, k, 3)}")

# 3. modulo grande: 7 > 6
f7 = lambda x: sum(1 - (sum(x) - a) ** 6 for a in (4, 5, 6)) % 7
ok = all(f7(x) == soglia(x) for x in tutti(k))
print(f"\n3. modulo 7 (piu' grande di 6): [almeno 4] = somma su a=4,5,6 di 1 - (somma - a)^6  mod 7   verificata: {ok}")
print(f"   termini {termini_multilineari(soglia, k, 7)}, grado {grado_multilineare(soglia, k, 7)}: giusto, ma grado pieno")
print("   tabella: termini del polinomio esatto di [almeno meta' accesi] con un primo maggiore di k")
for kk in (4, 6, 8, 10):
    p = next(q for q in range(kk + 1, 100) if all(q % r for r in range(2, q)))
    print(f"     k={kk:>2} primo {p:>2}: termini {termini_multilineari(lambda x: 1 if sum(x) * 2 >= kk else 0, kk, p):>5} su {2 ** kk}")

# 4. resti cinesi: 2 e 3
k5 = 5
ind = lambda s, a, p: 1 if s % p == a else 0
crt = lambda x: ind(sum(x), 0, 2) * ind(sum(x), 1, 3) + ind(sum(x), 1, 2) * ind(sum(x), 2, 3)
ok = all(crt(x) == (1 if sum(x) >= 4 else 0) for x in tutti(k5))
print(f"\n4. resti cinesi con 5 interruttori: [almeno 4] = [s pari][s resto 1 mod 3] + [s dispari][s resto 2 mod 3]   verificata: {ok}")
print("   s pari: grado 1 nel mondo mod 2.  s resto 1 mod 3: grado 2 nel mondo mod 3.  Ma il prodotto mescola due mondi.")
primi = [2, 3, 5, 7, 11, 13, 17, 19, 23]
print("   quanti primi servono per distinguere tutte le somme da 0 a k:")
for kk in (5, 29, 209, 2309, 30029, 510509, 9699689):
    r, prod = 0, 1
    while prod <= kk:
        prod *= primi[r]; r += 1
    print(f"     k={kk:>9,}: {r} primi (fino a {primi[r - 1]}), prodotto {prod:,}".replace(",", "."))
