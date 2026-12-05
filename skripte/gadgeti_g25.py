"""Točka 3, korak 1: razstavitev grafa G25 na K4 in gadgete.

Skripta poišče K4 v G25, odstrani njegova vozlišča in vsako preostalo
komponento obravnava kot gadget. Za vsak gadget izračuna profil (glej
funkcijo profil) in z njim natančno odloči, katera 3-barvanja K4 se
razširijo na cel graf. Rezultat preveri še neodvisno s SAT na celem grafu.

Uporaba (v okolju sage, iz mape projekta):

    python skripte/gadgeti_g25.py > rezultati/gadgeti_G25_razstavitev.txt
"""

import time
from collections import Counter
from itertools import combinations, product

from pysat.solvers import Glucose3
from sage.all import Graph

G25_GRAPH6 = "X~`EERMg@?C?_CgFG?A??O?LO?u??A??B???_??e??FK???K??@"
K = 3  # število barv


def cf_barvanje(G, k=K):
    """Poišče brezkonfliktno k-barvanje grafa G s SAT.

    Kodiranje je isto kot v dokumentu Computational tools (razdelek 5.3):
    x[v, c] pomeni, da ima v barvo c, y[v, c] pa, da se barva c v N[v]
    pojavi natanko enkrat. Vrne slovar vozlišče -> barva ali None.
    """
    var = {}

    def x(*kljuc):
        # vsak ključ, npr. ("x", v, c), dobi svojo zaporedno številko za SAT
        if kljuc not in var:
            var[kljuc] = len(var) + 1
        return var[kljuc]

    klavzule = []
    for v in G:
        # v ima vsaj eno in največ eno barvo
        klavzule.append([x("x", v, c) for c in range(k)])
        for c, d in combinations(range(k), 2):
            klavzule.append([-x("x", v, c), -x("x", v, d)])
    for v in G:
        N = [v] + G.neighbors(v)
        # v ima vsaj eno pričo c ...
        klavzule.append([x("y", v, c) for c in range(k)])
        for c in range(k):
            # ... barva c se v N[v] pojavi vsaj enkrat ...
            klavzule.append([-x("y", v, c)] + [x("x", u, c) for u in N])
            # ... in nobeni dve vozlišči v N[v] je nimata hkrati
            for u, w in combinations(N, 2):
                klavzule.append([-x("y", v, c), -x("x", u, c), -x("x", w, c)])
    with Glucose3(bootstrap_with=klavzule) as S:
        if not S.solve():
            return None
        resnicne = {lit for lit in S.get_model() if lit > 0}
    return {v: c for v in G for c in range(k) if x("x", v, c) in resnicne}


def je_cf(G, barvanje):
    """Neodvisno preveri, ali ima vsako vozlišče edinstveno barvo v N[v]."""
    for v in G:
        pojavitve = Counter(barvanje[u] for u in [v] + G.neighbors(v))
        if 1 not in pojavitve.values():
            return False
    return True


def razstavi(G):
    """Razstavi G na K4 in gadgete.

    G lahko vsebuje več K4 (G25 ima {0, 1, 2, 3} in {0, 1, 20, 22}), zato
    za osnovo izberemo tisti K4, pri katerem je največja komponenta grafa
    G - K4 najmanjša. Vrne par (K4, gadgeti), kjer je K4 seznam štirih
    vozlišč, gadgeti pa seznam parov (notranja, prikljucki): notranja so
    vozlišča komponente grafa G - K4, prikljucki pa njeni sosedje v K4.
    """
    def komponente(K4):
        # komponente grafa G - K4, to so kandidati za gadgete
        R = G.copy()
        R.delete_vertices(K4)
        return R.connected_components(sort=True)

    vsi_K4 = [sorted(C) for C in G.cliques_maximal() if len(C) == 4]
    K4 = min(vsi_K4, key=lambda K4: max(len(c) for c in komponente(K4)))
    gadgeti = []
    for notranja in komponente(K4):
        prikljucki = sorted({u for v in notranja for u in G.neighbors(v) if u in K4})
        gadgeti.append((sorted(notranja), prikljucki))
    return K4, gadgeti


def profil(G, notranja, prikljucki, k=K):
    """Izračuna profil gadgeta.

    Profil je množica parov (barve_prikljuckov, prispevki). barve_prikljuckov
    je terica barv priključkov, prispevki pa za vsak priključek t terica,
    ki za vsako barvo c pove, koliko notranjih sosedov t ima barvo c
    (2 pomeni "2 ali več", ker se razlika ne pozna). Par je v profilu,
    če obstaja barvanje notranjih vozlišč, pri katerem ima vsako notranje
    vozlišče edinstveno barvo v N[v]. Notranja vozlišča imajo sosede le v
    gadgetu in med priključki, zato je profil vse, kar gadget "pove"
    preostanku grafa. Barvanja preiščemo izčrpno (k^n možnosti).
    """
    vozlisca = prikljucki + notranja
    rezultat = set()
    for barve in product(range(k), repeat=len(vozlisca)):
        col = dict(zip(vozlisca, barve))
        # barvanje upoštevamo le, če so vsa notranja vozlišča dobra
        if not all(1 in Counter(col[u] for u in [v] + G.neighbors(v)).values()
                   for v in notranja):
            continue
        prispevki = tuple(
            tuple(min(2, sum(1 for u in G.neighbors(t) if u in notranja and col[u] == c))
                  for c in range(k))
            for t in prikljucki)
        rezultat.add((barve[:len(prikljucki)], prispevki))
    return rezultat


def razsiri_barvanje_K4(K4, barve_K4, gadgeti, profili, k=K):
    """Ali se barvanje K4 razširi na brezkonfliktno barvanje celega grafa?

    barve_K4 je slovar vozlišče K4 -> barva. Za vsak priključek hranimo
    število pojavitev vsake barve v njegovi zaprti okolici (omejeno z 2):
    začnemo s štetjem barv K4 (ves K4 je v N[v]), nato pa gadget za
    gadgetom prištejemo vse možne prispevke iz profila. Na koncu mora imeti
    vsako vozlišče K4 neko barvo natanko enkrat.
    """
    # stanje: za vsako vozlišče K4 terica (število barve 0, 1, 2 v N[v]), omejeno z 2
    zacetek = tuple(
        tuple(min(2, sum(1 for u in K4 if barve_K4[u] == c)) for c in range(k))
        for v in K4)
    stanja = {zacetek}
    indeks = {v: i for i, v in enumerate(K4)}
    for (notranja, prikljucki), prof in zip(gadgeti, profili):
        barve_t = tuple(barve_K4[t] for t in prikljucki)
        # prispevki gadgeta, ki se ujemajo z barvami njegovih priključkov
        moznosti = {p for b, p in prof if b == barve_t}
        nova = set()
        for stanje in stanja:
            for prispevki in moznosti:
                st = [list(s) for s in stanje]
                for t, vektor in zip(prikljucki, prispevki):
                    for c in range(k):
                        st[indeks[t]][c] = min(2, st[indeks[t]][c] + vektor[c])
                nova.add(tuple(tuple(s) for s in st))
        stanja = nova
    # razširitev obstaja, če ima v nekem stanju vsako vozlišče K4 barvo natanko enkrat
    return any(all(1 in s for s in stanje) for stanje in stanja)


def barvanja_K4(K4, k=K):
    """Vsa barvanja K4 do preimenovanja barv (barve po vrsti prve pojavitve)."""
    for barve in product(range(k), repeat=len(K4)):
        # vsaka nova barva je za ena večja od največje doslej, npr. (0, 1, 1, 2), ne pa (1, 0, 0, 2)
        if all(barve[i] <= max(barve[:i], default=-1) + 1 for i in range(len(barve))):
            yield dict(zip(K4, barve))


def preziveta_barvanja(K4, gadgeti, profili):
    """Seznam barvanj K4 (kot terice), ki se razširijo na cel graf."""
    return [tuple(b[v] for v in K4) for b in barvanja_K4(K4)
            if razsiri_barvanje_K4(K4, b, gadgeti, profili)]


def je_prisilen_po_navodilih(prof):
    """Preizkus prisilnosti iz navodil za gadget s priključkoma x, y.

    Gadget ni prisilen, če obstaja vnos profila s c(x) = c(y), pri katerem
    se v N_H[x] (in enako v N_H[y]) neka barva pojavi največ enkrat.
    N_H[x] vsebuje x, y in notranje sosede x.
    """
    for (cx, cy), prispevki in prof:
        if cx != cy:
            continue
        ok = []
        for vektor in prispevki:
            stevila = list(vektor)
            stevila[cx] += 2  # x in y sta v N_H[x] (in v N_H[y]) in imata barvo cx
            ok.append(min(stevila) <= 1)
        if all(ok):
            return False
    return True


def main():
    zacetek = time.perf_counter()
    print("----- START -----", flush=True)
    G = Graph(G25_GRAPH6)
    print(f"G25: n={G.order()}, m={G.size()}, ravninski={G.is_planar()}")
    K4, gadgeti = razstavi(G)
    print(f"K4 = {K4}")

    profili = []
    for i, (notranja, prikljucki) in enumerate(gadgeti, 1):
        prof = profil(G, notranja, prikljucki)
        profili.append(prof)
        H = G.subgraph(notranja + prikljucki)
        H.delete_edges([e for e in H.edges(labels=False) if e[0] in K4 and e[1] in K4])
        print(f"\nGadget {i}: notranjih={len(notranja)}, prikljucki={prikljucki}, "
              f"povezav={H.size()}, velikost profila={len(prof)}")
        print(f"  notranja vozlisca: {notranja}")
        print(f"  povezave: {sorted(H.edges(labels=False))}")
        if len(prikljucki) == 2:
            print(f"  prisilen po definiciji iz navodil: {je_prisilen_po_navodilih(prof)}")

    print("\n--- Natancna sestava profilov na K4 ---")
    preziveta = preziveta_barvanja(K4, gadgeti, profili)
    print(f"barvanja K4, ki se razsirijo na G25: {preziveta}")
    sat = cf_barvanje(G)
    print(f"SAT na celem G25: {'3-barvanje obstaja' if sat else 'ni 3-barvanja'}")
    assert (not preziveta) == (sat is None), "profili in SAT se ne ujemata!"

    print("\n--- Ali je vsak gadget potreben? ---")
    print("(barvanja K4 so do preimenovanja barv, vrstni red vozlisc je K4)")
    for i, (notranja, prikljucki) in enumerate(gadgeti):
        ostali = gadgeti[:i] + gadgeti[i + 1:]
        ostali_profili = profili[:i] + profili[i + 1:]
        preziveta = preziveta_barvanja(K4, ostali, ostali_profili)
        G_brez = G.copy()
        G_brez.delete_vertices(notranja)
        barvanje = cf_barvanje(G_brez)
        if barvanje is not None:
            assert je_cf(G_brez, barvanje), "SAT je vrnil napacno barvanje!"
        assert bool(preziveta) == (barvanje is not None), "profili in SAT se ne ujemata!"
        print(f"brez gadgeta {i + 1} {prikljucki}: potreben={bool(preziveta)}, "
              f"barvanja K4, ki jih unici le ta gadget: {preziveta}")

    print(f"\nCas: {time.perf_counter() - zacetek:.1f} s")
    print("----- END -----", flush=True)


if __name__ == "__main__":
    main()
