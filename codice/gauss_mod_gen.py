"""
Generatore di prove per il CONTEGGIO MODULO q (q >= 3): la versione "orologio a
q ore" del generatore di Gauss, che lavora solo modulo 2.

Formula riconosciuta. Gruppi di variabili ("oggetti"): per ogni oggetto una
clausola positiva (almeno una variabile vera) e tutte le coppie negative (al
massimo una). Ogni variabile ("blocco") compare in un numero di oggetti
multiplo di q, e il numero di oggetti n NON e' multiplo di q. Esempio: Count_q,
n oggetti da dividere in blocchi da q.

Argomento. Sia T la somma, su tutti gli oggetti, del numero di blocchi scelti
che lo contengono.
  - contando per oggetti: ogni oggetto e' in esattamente un blocco, T = n;
  - contando per blocchi: ogni blocco scelto conta |blocco| volte, multiplo di q,
    quindi T = 0 modulo q.
Contraddizione, perche' n non e' multiplo di q.

Prova in risoluzione estesa. Gli orologi a q ore sono codificati "uno su q"
(q variabili, esattamente una vera).
  - Per ogni oggetto v, un orologio c_v che avanza di x_e quando si aggiunge un
    blocco e che contiene v. I blocchi si aggiungono uno alla volta.
  - Dopo ogni blocco j, una catena P^(j)_k = c_1 + ... + c_k (modulo q).
    Si dimostra P^(j)_n = 0 per induzione: aggiungendo il blocco e, la catena
    nuova e' quella vecchia piu' delta_k * x_e, dove delta_k = quanti oggetti di e
    stanno tra i primi k. In fondo delta_n = |e|, multiplo di q: il totale non cambia.
  - Gli orologi finali valgono 1 (ogni oggetto in esattamente un blocco), quindi la
    catena finale vale n modulo q, diverso da 0: clausola vuota.
Ogni lemma si ottiene con la sola propagazione unitaria, a volte dopo una
"scala" di casi sul valore di un orologio (q+1 lemmi invece di 2^q).

Uso:  python gauss_mod_gen.py <istanza.cnf> <prova.json>
"""

import json
import sys
from math import gcd

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from gauss_gen import leggi_cnf  # noqa: E402


def riconosci(clausole):
    negative = {frozenset((-c[0], -c[1])) for c in clausole if len(c) == 2 and c[0] < 0 and c[1] < 0}
    oggetti = []
    for c in clausole:
        if len(c) >= 2 and all(l > 0 for l in c):
            g = sorted(set(c))
            if all(frozenset((a, b)) in negative for i, a in enumerate(g) for b in g[i + 1:]):
                oggetti.append(g)
    if not oggetti:
        raise SystemExit("nessun gruppo 'esattamente uno' riconosciuto")
    appartiene = {}
    for i, g in enumerate(oggetti):
        for x in g:
            appartiene.setdefault(x, []).append(i)
    q = 0
    for lista in appartiene.values():
        q = gcd(q, len(lista))
    if q < 3:
        raise SystemExit(f"modulo {q}: serve q >= 3 (per q = 2 c'e' gauss_gen)")
    if len(oggetti) % q == 0:
        raise SystemExit(f"{len(oggetti)} oggetti, multiplo di {q}: l'argomento non da' contraddizione")
    return oggetti, appartiene, q


class Prova:
    def __init__(self, variabili):
        self.prossima = variabili + 1
        self.definizioni, self.lemmi = [], []
        self.F = self.nuova({"or_di_and": [[1, -1]]})       # sempre falsa
        self.T = self.nuova({"or_di_and": [[1], [-1]]})     # sempre vera
        self.lemmi += [[-self.F], [self.T]]

    def nuova(self, corpo):
        v = self.prossima
        self.prossima += 1
        self.definizioni.append(dict(nuova=v, **corpo))
        return v

    def zero(self, q):
        return [self.T] + [self.F] * (q - 1)

    def avanza(self, c, x):
        """c' = c + x (modulo q)."""
        q = len(c)
        return [self.nuova({"or_di_and": [[c[a], -x], [c[(a - 1) % q], x]]}) for a in range(q)]

    def somma(self, p, c):
        """p' = p + c (modulo q)."""
        q = len(c)
        return [self.nuova({"or_di_and": [[p[b], c[(s - b) % q]] for b in range(q)]}) for s in range(q)]

    def scala(self, clausola, c):
        """Deriva `clausola` dividendo i casi sul valore dell'orologio c."""
        for d in range(len(c)):
            self.lemmi.append(clausola + [-c[d]])
        self.lemmi.append(clausola)


def genera(variabili, clausole):
    oggetti, appartiene, q = riconosci(clausole)
    n = len(oggetti)
    blocchi = sorted(appartiene)
    # manopola per lo scopritore: GMOD_ORDINE = dato | piccole (blocchi che toccano oggetti alti prima:
    # ricostruiscono meno catena) | grandi | caso, con GMOD_SEME
    import os
    import random
    ordine = os.environ.get("GMOD_ORDINE", "dato")
    if ordine == "piccole":
        blocchi.sort(key=lambda x: -min(appartiene[x]))
    elif ordine == "grandi":
        blocchi.sort(key=lambda x: min(appartiene[x]))
    elif ordine == "caso":
        random.Random(int(os.environ.get("GMOD_SEME", "0"))).shuffle(blocchi)
    prova = Prova(variabili)
    zero = prova.zero(q)

    orologio = [zero] * n                 # c_v corrente
    visti = [[] for _ in range(n)]        # blocchi gia' aggiunti che contengono v
    catena = [zero] * (n + 1)             # P_0 .. P_n correnti (all'inizio tutti zero)

    for x in blocchi:
        E = set(appartiene[x])
        k0 = min(E) + 1                   # prima posizione della catena che cambia
        vecchi = list(orologio)
        # 1. orologi degli oggetti del blocco, con i loro lemmi
        for v in sorted(E):
            c = vecchi[v]
            c2 = prova.avanza(c, x)
            prima = visti[v]
            # al massimo una tra x e i blocchi precedenti di v e' vera: l'orologio vale 0 o 1
            for a in range(2, q):
                prova.lemmi.append([-c2[a]])
            prova.lemmi.append([-c2[1], x] + prima)
            prova.lemmi.append([-c2[0], -x])
            for y in prima:
                prova.lemmi.append([-c2[0], -y])
            # esattamente un valore
            for a in range(q):
                for b in range(a + 1, q):
                    prova.lemmi.append([-c2[a], -c2[b], x])
                    prova.lemmi.append([-c2[a], -c2[b], -x])
                    prova.lemmi.append([-c2[a], -c2[b]])
            prova.lemmi.append(c2 + [-x])
            prova.lemmi.append(c2 + [x])
            prova.lemmi.append(list(c2))
            orologio[v] = c2
            visti[v] = prima + [x]
        # 2. catena nuova dalla posizione k0, e relazione con la vecchia
        nuova = catena[:k0]
        delta = 0
        for k in range(k0, n + 1):
            v = k - 1
            if v in E:
                delta += 1
            nuova.append(prova.somma(nuova[k - 1], orologio[v]))
            P, P2, c = catena[k], nuova[k], vecchi[v]
            for a in range(q):
                prova.scala([x, -P[a], P2[a]], c)
                prova.scala([-x, -P[a], P2[(a + delta) % q]], c)
        assert delta % q == 0
        prova.lemmi.append([nuova[n][0]])          # il totale resta 0
        catena = nuova

    # 3. orologi finali: valgono tutti 1
    for v in range(n):
        prova.lemmi.append([-orologio[v][0]])
    # 4. la catena finale vale k modulo q in posizione k
    for k in range(1, n + 1):
        for a in range(q):
            if a != k % q:
                prova.lemmi.append([-catena[k][a]])
    prova.lemmi.append([])
    return {"commento": f"conteggio modulo {q}: {n} oggetti, {len(blocchi)} blocchi; n = {n} non e' multiplo di {q}",
            "definizioni": prova.definizioni, "lemmi": prova.lemmi}


if __name__ == "__main__":
    v, c = leggi_cnf(sys.argv[1])
    risultato = genera(v, c)
    with open(sys.argv[2], "w") as f:
        json.dump(risultato, f)
    print(risultato["commento"], "|", len(risultato["definizioni"]), "definizioni,", len(risultato["lemmi"]), "lemmi")
