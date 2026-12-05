"""Točka 3, korak 3: manjši protiprimeri z zamenjavo gadgetov v G25.

Iz G25 odstranimo neprazno množico R njegovih gadgetov in namesto njih
dodamo EN gadget iz seznamov nedominiranih gadgetov (koraka 2), ki ima
manj notranjih vozlišč kot gadgeti iz R skupaj. Novi gadget lahko
postavimo na katerokoli povezavo (2 priključka) ali lice (3 priključki)
K4, v katerikoli orientaciji. Za vsako postavitev s profili natančno
preverimo, ali nobeno barvanje K4 ne preživi; vsakega kandidata nato
preverimo še s testom ravninskosti in s SAT na celem grafu.

Uporaba (v okolju sage, iz mape projekta, po koraku 2):

    python skripte/zamenjave_g25.py > rezultati/zamenjave_G25.txt

Z argumentom --enake dovolimo tudi enako velike nadomestke (za test:
takrat mora skripta najti vsaj G25 samega). Namesto G25 lahko podamo
poljuben graf (K4 z gadgeti) v zapisu graph6, npr. najdeni graf s 24
vozlišči:

    python skripte/zamenjave_g25.py "<graph6>" > rezultati/zamenjave_G24.txt
"""

import sys
import time
from collections import defaultdict
from itertools import combinations, permutations

from sage.all import Graph

from gadgeti_g25 import G25_GRAPH6, K, barvanja_K4, cf_barvanje, razstavi
from gadgeti_profili import profil, razpakiraj


def nalozi_gadgete(t):
    """Prebere nedominirane gadgete s t priključki iz koraka 2."""
    with open(f"rezultati/gadgeti_t{t}.txt") as f:
        for vrstica in f:
            notranjih, g6 = vrstica.split()
            yield int(notranjih), Graph(g6)


def moznosti(prof, t):
    """Profil kot slovar: barve priključkov -> seznam prispevkov."""
    slovar = defaultdict(list)
    for koda in prof:
        barve, prispevki = razpakiraj(koda, t)
        slovar[barve].append(prispevki)
    return slovar


def dodaj(stanja, postavitev, barve_K4, moz):
    """Stanja po dodajanju gadgeta na dano postavitev.

    Stanje je terica štirih teric: za vsako vozlišče K4 število pojavitev
    vsake barve v zaprti okolici (omejeno z 2). postavitev je terica
    vozlišč K4 (indeksi 0-3), na katera gredo priključki gadgeta.
    """
    prispevki = moz.get(tuple(barve_K4[v] for v in postavitev), [])
    nova = set()
    for stanje in stanja:
        for pr in prispevki:
            st = list(stanje)
            for v, vektor in zip(postavitev, pr):
                st[v] = tuple(min(2, a + b) for a, b in zip(st[v], vektor))
            nova.add(tuple(st))
    return nova


def zacetna_stanja(barve_K4):
    """Stanje samega K4: ves K4 je v zaprti okolici vsakega vozlišča."""
    stevila = tuple(min(2, barve_K4.count(c)) for c in range(K))
    return {(stevila,) * 4}


def je_dobro(stanje):
    return all(1 in s for s in stanje)


def ubije(stanja, postavitev, barve_K4, moz):
    """Ali dodani gadget prepreči razširitev barvanja K4?

    Isto kot not any(je_dobro(s) for s in dodaj(...)), a se ustavi pri
    prvem dobrem stanju, kar je pri večini kandidatov zelo hitro.
    """
    for stanje in stanja:
        for pr in moz.get(tuple(barve_K4[v] for v in postavitev), []):
            st = list(stanje)
            for v, vektor in zip(postavitev, pr):
                st[v] = tuple(min(2, a + b) for a, b in zip(st[v], vektor))
            if je_dobro(st):
                return False
    return True


def sestavi(G, K4, odstrani, H, postavitev):
    """Graf G brez notranjih vozlišč iz odstrani in z gadgetom H na K4."""
    G2 = G.copy()
    G2.delete_vertices(odstrani)
    preslikava = {i: K4[v] for i, v in enumerate(postavitev)}
    novo = max(G2) + 1
    for u in H:
        if u not in preslikava:
            preslikava[u] = novo
            novo += 1
    G2.add_edges((preslikava[u], preslikava[v]) for u, v in H.edges(labels=False))
    return G2


def main():
    dovoli_enake = "--enake" in sys.argv
    zacetek = time.perf_counter()
    print("----- START -----", flush=True)
    g6 = next((a for a in sys.argv[1:] if not a.startswith("--")), G25_GRAPH6)
    G = Graph(g6)
    print(f"graf: n={G.order()}, m={G.size()}, graph6={g6}")
    K4, gadgeti = razstavi(G)
    print(f"K4={K4}, gadgeti (notranjih, prikljucki): "
          f"{[(len(n), p) for n, p in gadgeti]}", flush=True)
    indeks = {v: i for i, v in enumerate(K4)}
    barvanja = [tuple(b[v] for v in K4) for b in barvanja_K4(K4)]

    # gadgeti iz G25 v enakem zapisu kot kandidati (priključki kot indeksi 0-3)
    g25 = []
    for notranja, prikljucki in gadgeti:
        H = G.subgraph(prikljucki + notranja)
        H.delete_edges([e for e in H.edges(labels=False) if e[0] in K4 and e[1] in K4])
        H.relabel({v: j for j, v in enumerate(prikljucki + notranja)})
        t = len(prikljucki)
        g25.append((len(notranja), tuple(indeks[v] for v in prikljucki), moznosti(profil(H, t), t)))

    kandidati = []
    for t in (2, 3):
        for notranjih, H in nalozi_gadgete(t):
            kandidati.append((notranjih, t, H, moznosti(profil(H, t), t)))
    print(f"kandidatov: {len(kandidati)}, cas={time.perf_counter() - zacetek:.1f} s", flush=True)

    najdeni = set()
    for r in range(1, len(gadgeti) + 1):
        for R in combinations(range(len(gadgeti)), r):
            # novi gadget mora imeti manj notranjih vozlišč, kot jih odstranimo
            meja = sum(g25[i][0] for i in R)
            # stanja preostalih gadgetov G25 za vsako barvanje K4
            stanja = {}
            for barve in barvanja:
                st = zacetna_stanja(barve)
                for i, (_, post, moz) in enumerate(g25):
                    if i not in R:
                        st = dodaj(st, post, barve, moz)
                stanja[barve] = st
            preizkusov = 0
            for notranjih, t, H, moz in kandidati:
                if notranjih > meja or (notranjih == meja and not dovoli_enake):
                    continue
                # vse postavitve priključkov na vozlišča K4 (povezave oz. lica, v vseh orientacijah)
                for postavitev in permutations(range(4), t):
                    preizkusov += 1
                    # kandidat je le, če ne preživi nobeno barvanje K4
                    if not all(ubije(stanja[b], postavitev, b, moz) for b in barvanja):
                        continue
                    odstrani = [v for i in R for v in gadgeti[i][0]]
                    G2 = sestavi(G, K4, odstrani, H, postavitev)
                    if not G2.is_planar():
                        continue
                    assert cf_barvanje(G2) is None, "profili in SAT se ne ujemata!"
                    kljuc = G2.canonical_label().graph6_string()
                    if kljuc not in najdeni:
                        najdeni.add(kljuc)
                        print(f"NAJDEN: n={G2.order()}, m={G2.size()}, odstranjeni gadgeti "
                              f"{[i + 1 for i in R]}, nov gadget notranjih={notranjih} na "
                              f"{[K4[v] for v in postavitev]}, graph6={G2.graph6_string()}",
                              flush=True)
            print(f"R={[i + 1 for i in R]}: meja={meja}, preizkusov={preizkusov}, "
                  f"najdenih skupaj={len(najdeni)}, cas={time.perf_counter() - zacetek:.1f} s",
                  flush=True)

    print(f"\nRazlicnih najdenih grafov: {len(najdeni)}")
    print(f"Cas: {time.perf_counter() - zacetek:.1f} s")
    print("----- END -----", flush=True)


if __name__ == "__main__":
    main()
