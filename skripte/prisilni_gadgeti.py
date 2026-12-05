"""Točka 3, korak 4: najmanjši prisilni gadgeti po definiciji iz navodil.

Korak 2 je pokazal, da dvopriključnih prisilnih gadgetov z največ 6
notranjimi vozlišči ni, znani dvojni gadget iz članka pa jih ima 8. Ta
skripta pregleda vse gadgete z danim številom notranjih vozlišč (npr. 7)
in izpiše prisilne. Profilov in dominacije ne računa, zato je hitrejša.

Gadget je graf H s priključkoma x = 0 in y = 1, ki nista sosednja (povezavo
xy prištejemo sami, ker je del H v navodilih), H - {x, y} je povezan, K4 s
pripetim H pa ravninski. Prisilnost preverimo za vsa barvanja H naenkrat
z numpy, vsakega najdenega pa še neodvisno s SAT (je_prisilen_sat) in s
SAT na konstrukciji, ki gadget pripne na vseh 6 povezav K4.

Uporaba (v okolju sage, iz mape projekta):

    python skripte/prisilni_gadgeti.py 7 > rezultati/prisilni_7.txt

Delo lahko razdelimo na dele (geng res/mod) in jih poženemo vzporedno:

    python skripte/prisilni_gadgeti.py 7 0 4 > rezultati/prisilni_7_0.txt
    ...
    python skripte/prisilni_gadgeti.py 7 3 4 > rezultati/prisilni_7_3.txt
"""

import sys
import time
from itertools import combinations, product

import numpy as np
from sage.all import Graph, graphs

from gadgeti_g25 import K, cf_barvanje
from gadgeti_profili import je_prisilen_sat, je_ravninski_s_K4


def prisilni_pari(H, C):
    """Vrne pare (x, y) nesosednjih vozlišč H, za katere je H prisilen.

    C je tabela vseh barvanj (vrstica = barvanje). Za vsako barvanje
    izračunamo število pojavitev vsake barve v N[v]. Par (x, y) ni prisilen,
    če obstaja barvanje s c(x) = c(y), pri katerem je vsako drugo vozlišče
    dobro (neka barva natanko enkrat), x in y pa imata v N[x] + y oziroma
    N[y] + x barvo z največ eno pojavitvijo.
    """
    n = H.order()
    O = (C[:, :, None] == np.arange(K)).astype(np.int16)
    A = H.adjacency_matrix(vertices=list(range(n))).numpy().astype(np.int16)
    # counts[k, v, c] = število vozlišč barve c v N[v] pri k-tem barvanju (kot v profil)
    counts = np.einsum("vu,kuc->kvc", A + np.eye(n, dtype=np.int16), O)
    slabo = ~(counts == 1).any(axis=2)          # slabo[k, v]: v nima edinstvene barve
    st_slabih = slabo.sum(axis=1)               # število slabih vozlišč pri k-tem barvanju
    # sproščen pogoj, če v N[v] dodamo še eno vozlišče barve c(v)
    sprosceno = ((counts + O) <= 1).any(axis=2)
    pari = []
    for x, y in combinations(range(n), 2):
        if A[x, y]:
            continue
        # vsa vozlišča razen x in y so dobra
        ostali_dobri = st_slabih - slabo[:, x] - slabo[:, y] == 0
        if not (ostali_dobri & (C[:, x] == C[:, y]) & sprosceno[:, x] & sprosceno[:, y]).any():
            pari.append((x, y))
    return pari


def dvojni_gadget():
    """Gadget iz članka: dva 4-cikla, vsak z x povezan 4-krat, z y enkrat."""
    H = Graph([(0, v) for v in range(2, 10)])
    for z in (2, 6):
        H.add_edges([(z, z + 1), (z + 1, z + 2), (z + 2, z + 3), (z + 3, z), (1, z + 3)])
    return H


def konstrukcija_K4(H):
    """Na vsako povezavo K4 pripne kopijo gadgeta H (x = 0, y = 1)."""
    G = Graph([(a, b) for a, b in combinations(range(4), 2)])
    novo = 4
    for a, b in combinations(range(4), 2):
        preslikava = {0: a, 1: b}
        for v in range(2, H.order()):
            preslikava[v] = novo
            novo += 1
        G.add_edges((preslikava[u], preslikava[v]) for u, v in H.edges(labels=False))
    return G


def main():
    notranjih = int(sys.argv[1])
    res, mod = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1)
    zacetek = time.perf_counter()
    print("----- START -----", flush=True)
    print(f"notranjih={notranjih}, del {res}/{mod}")

    # test: dvojni gadget mora biti prisilen po obeh metodah
    D = dvojni_gadget()
    C10 = np.array(list(product(range(K), repeat=D.order())), dtype=np.int8)
    assert (0, 1) in prisilni_pari(D, C10) and je_prisilen_sat(D), "test dvojnega gadgeta ni uspel"
    print("test: dvojni gadget (8 notranjih) je prisilen po obeh metodah", flush=True)

    n = notranjih + 2
    C = np.array(list(product(range(K), repeat=n)), dtype=np.int8)
    videni, grafov, parov = set(), 0, 0
    for H in graphs.nauty_geng(f"-c {n} 0:{3 * n - 6} {res}/{mod}"):
        grafov += 1
        if grafov % 20000 == 0:
            print(f"  pregledanih grafov: {grafov}, cas={time.perf_counter() - zacetek:.0f} s",
                  flush=True)
        if not H.is_planar():
            continue
        for x, y in prisilni_pari(H, C):
            R = H.copy()
            R.delete_vertices([x, y])
            if not R.is_connected() or not je_ravninski_s_K4(H, [x, y]):
                continue
            parov += 1
            notranja = [v for v in H if v not in (x, y)]
            P = H.relabel({v: i for i, v in enumerate([x, y] + notranja)}, inplace=False)
            kljuc = P.canonical_label(partition=[[0, 1], list(range(2, n))]).graph6_string()
            if kljuc in videni:
                continue
            videni.add(kljuc)
            assert je_prisilen_sat(P), f"numpy in SAT se ne ujemata: {P.graph6_string()}"
            G = konstrukcija_K4(P)
            ok = G.is_planar() and cf_barvanje(G) is None
            print(f"PRISILEN: graph6={P.graph6_string()}, kljuc={kljuc}, "
                  f"povezave={sorted(P.edges(labels=False))}, "
                  f"konstrukcija na K4: n={G.order()}, ravninska in 4 barve={ok}", flush=True)

    print(f"\nPregledanih grafov: {grafov}, prisilnih (x, y): {parov}, "
          f"razlicnih prisilnih gadgetov: {len(videni)}")
    print(f"Cas: {time.perf_counter() - zacetek:.1f} s")
    print("----- END -----", flush=True)


if __name__ == "__main__":
    main()
