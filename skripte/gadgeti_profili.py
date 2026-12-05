"""Točka 3, korak 2: vsi majhni gadgeti in njihovi profili.

Gadget je graf H z izbranimi priključki T (2 ali 3 vozlišča), ki ga
pripnemo na povezavo (|T| = 2) ali na trikotno lice (|T| = 3) grafa K4.
Za vse gadgete do dane velikosti izračunamo profil (definicija je v
skripti gadgeti_g25.py), gadgete z enakim profilom združimo in odstranimo
dominirane. Za dvopriključne gadgete preverimo še definicijo prisilnosti
iz navodil, in sicer na dva neodvisna načina (s profilom in s SAT).

Uporaba (v okolju sage, iz mape projekta):

    python skripte/gadgeti_profili.py 2 6 > rezultati/gadgeti_profili_t2.txt
    python skripte/gadgeti_profili.py 3 5 > rezultati/gadgeti_profili_t3.txt

Argumenta sta število priključkov in največje število notranjih vozlišč.
Nedominirani gadgeti se zapišejo še v rezultati/gadgeti_t{t}.txt
(vrstica: število notranjih vozlišč in graph6; priključki so vozlišča
0, ..., t-1), ki ga uporabi naslednji korak.
"""

import sys
import time
from itertools import combinations, permutations, product

import numpy as np
from pysat.solvers import Glucose3
from sage.all import Graph, graphs

from gadgeti_g25 import G25_GRAPH6, razstavi

K = 3  # število barv


def je_ravninski_s_K4(H, T):
    """Ali je graf, ki ga dobimo s pripetjem H na K4 (priključki T so
    vozlišča K4), ravninski? Manjkajoča vozlišča K4 dodamo na novo."""
    G = H.copy()
    K4 = list(T) + [("k4", i) for i in range(4 - len(T))]
    G.add_edges(combinations(K4, 2))
    return G.is_planar()


def gadgeti(t, notranjih):
    """Generira vse gadgete s t priključki in danim številom notranjih vozlišč.

    Gadget je par (H, T): H je povezan ravninski graf na t + notranjih
    vozliščih, T pa neodvisna množica t vozlišč, pri kateri je H - T
    povezan in je K4 s pripetim H ravninski. Vsak gadget (do izomorfizma,
    ki ohrani množico T) vrnemo enkrat, preoznačen tako, da je T = [0, ..., t-1].
    """
    n = t + notranjih
    videni = set()
    # ravninski graf na n vozliščih ima največ 3n - 6 povezav
    for H in graphs.nauty_geng(f"-c {n} 0:{3 * n - 6}"):
        if not H.is_planar():
            continue
        for T in combinations(range(n), t):
            if any(H.has_edge(u, v) for u, v in combinations(T, 2)):
                continue
            R = H.copy()
            R.delete_vertices(T)
            if not R.is_connected():
                continue
            notranja = [v for v in H if v not in T]
            # kanonična oznaka, ki ohrani množico priključkov: izomorfni gadgeti dobijo isti ključ
            C = H.canonical_label(partition=[list(T), notranja])
            kljuc = C.graph6_string()
            if kljuc in videni or not je_ravninski_s_K4(H, T):
                continue
            videni.add(kljuc)
            yield H.relabel({v: i for i, v in enumerate(list(T) + notranja)}, inplace=False)


_BARVANJA = {}


def profil(H, t):
    """Profil gadgeta H s priključki 0, ..., t-1 kot množica celih števil.

    Vnos profila (barve priključkov, prispevki) zakodiramo s števko v
    bazi 3 za vsako barvo priključka in vsak prispevek (omejen z 2).
    Vsa barvanja pregledamo naenkrat z numpy: counts[k, v, c] je število
    vozlišč barve c v N[v] pri k-tem barvanju.
    """
    n = H.order()
    if n not in _BARVANJA:
        _BARVANJA[n] = np.array(list(product(range(K), repeat=n)), dtype=np.int8)
    C = _BARVANJA[n]  # C[k] je k-to barvanje (vrstica barv vozlišč)
    O = (C[:, :, None] == np.arange(K)).astype(np.int16)  # O[k, u, c] = [u ima barvo c]
    A = H.adjacency_matrix(vertices=list(range(n))).numpy().astype(np.int16)
    # counts[k, v, c] = število vozlišč barve c v N[v]; A + I je matrika zaprtih okolic
    counts = np.einsum("vu,kuc->kvc", A + np.eye(n, dtype=np.int16), O)
    # dobro[k]: pri k-tem barvanju ima vsako notranje vozlišče (indeksi t, t+1, ...) neko barvo natanko enkrat
    dobro = (counts[:, t:, :] == 1).any(axis=2).all(axis=1)
    # prispevki[k, i, c] = število notranjih sosedov priključka i z barvo c, omejeno z 2
    prispevki = np.minimum(2, np.einsum("iu,kuc->kic", A[:t, t:], O[:, t:, :]))
    # vnos profila zapišemo kot število v bazi 3: najprej barve priključkov, nato prispevki
    stevke = np.concatenate([C[:, :t], prispevki.reshape(len(C), t * K)], axis=1)
    kode = stevke[dobro].astype(np.int64) @ (3 ** np.arange(t + t * K, dtype=np.int64))
    return frozenset(np.unique(kode).tolist())


def razpakiraj(koda, t):
    """Iz kode vnosa profila vrne (barve priključkov, prispevki)."""
    stevke = [(koda // 3 ** i) % 3 for i in range(t + t * K)]
    barve = tuple(stevke[:t])
    prispevki = tuple(tuple(stevke[t + i * K: t + (i + 1) * K]) for i in range(t))
    return barve, prispevki


def zapakiraj(barve, prispevki):
    """Obratno od razpakiraj."""
    stevke = list(barve) + [s for p in prispevki for s in p]
    return sum(s * 3 ** i for i, s in enumerate(stevke))


def orientacije(prof, t):
    """Profili istega gadgeta pri vseh preštevilčenjih priključkov."""
    vnosi = [razpakiraj(k, t) for k in prof]
    return [frozenset(zapakiraj([b[i] for i in p], [pr[i] for i in p]) for b, pr in vnosi)
            for p in permutations(range(t))]


def je_prisilen_profil(prof):
    """Definicija iz navodil (t = 2) s profilom; glej gadgeti_g25.py."""
    for koda in prof:
        (cx, cy), prispevki = razpakiraj(koda, 2)
        # 2 * (c == cx): x in y sama sta v obeh okolicah in imata barvo cx
        if cx == cy and all(min(p[c] + 2 * (c == cx) for c in range(K)) <= 1 for p in prispevki):
            return False
    return True


def je_prisilen_sat(H):
    """Definicija iz navodil (t = 2) s SAT, neodvisno od profila.

    Kodiranje je enako kot v funkciji je_prisilni_gadget v koda.ipynb
    (celica 3a): x in y imata isto barvo, notranja vozlišča imajo
    edinstveno barvo v N[v], x in y pa barvo z največ eno pojavitvijo
    v N_H[x] oziroma N_H[y]. Povezavo xy dodamo, ker je del H v navodilih.
    """
    H = H.copy()
    H.add_edge(0, 1)
    var = {}

    def x(*kljuc):
        if kljuc not in var:
            var[kljuc] = len(var) + 1
        return var[kljuc]

    klavzule = [[x("x", 0, 0)]]  # x ima barvo 0 (simetrija barv)
    for c in range(K):
        # y ima isto barvo kot x
        klavzule += [[-x("x", 0, c), x("x", 1, c)], [-x("x", 1, c), x("x", 0, c)]]
    for v in H:
        klavzule.append([x("x", v, c) for c in range(K)])
        klavzule += [[-x("x", v, c), -x("x", v, d)] for c, d in combinations(range(K), 2)]
        N = [v] + H.neighbors(v)
        klavzule.append([x("p", v, c) for c in range(K)])
        for c in range(K):
            # pri notranjih vozliščih se priča pojavi natanko enkrat, pri x in y največ enkrat
            if v not in (0, 1):
                klavzule.append([-x("p", v, c)] + [x("x", u, c) for u in N])
            klavzule += [[-x("p", v, c), -x("x", u, c), -x("x", w, c)] for u, w in combinations(N, 2)]
    with Glucose3(bootstrap_with=klavzule) as S:
        return not S.solve()


def main():
    t, najvec = int(sys.argv[1]), int(sys.argv[2])
    zacetek = time.perf_counter()
    print("----- START -----", flush=True)
    print(f"prikljuckov={t}, notranjih do {najvec}")

    ohranjeni = []  # (notranjih, H, profil, vse orientacije profila)
    for notranjih in range(1, najvec + 1):
        stevec, razlicni, prisilni = 0, set(), []
        for H in gadgeti(t, notranjih):
            stevec += 1
            prof = profil(H, t)
            orient = orientacije(prof, t)
            razlicni.add(min(tuple(sorted(o)) for o in orient))
            if t == 2:
                prisilen = je_prisilen_profil(prof)
                assert prisilen == je_prisilen_sat(H), f"profil in SAT se ne ujemata: {H.graph6_string()}"
                if prisilen:
                    prisilni.append(H)
            # H zavrzemo, če ga dominira že ohranjen gadget (ki ni večji);
            # sicer zavrzemo enako velike ohranjene, ki jih dominira H.
            if not any(o <= prof for _, _, _, oh in ohranjeni for o in oh):
                ohranjeni = [g for g in ohranjeni
                             if g[0] < notranjih or not any(o <= g[2] for o in orient)]
                ohranjeni.append((notranjih, H, prof, orient))
        print(f"\nnotranjih={notranjih}: gadgetov={stevec}, razlicnih profilov={len(razlicni)}, "
              f"nedominiranih do zdaj={len(ohranjeni)}, cas={time.perf_counter() - zacetek:.1f} s",
              flush=True)
        if t == 2:
            print(f"  prisilnih po navodilih: {len(prisilni)}")
            for H in prisilni:
                print(f"    graph6={H.graph6_string()}, povezave={sorted(H.edges(labels=False))}")

    print(f"\n--- Nedominirani gadgeti ({len(ohranjeni)}) ---")
    print("(priključki so vozlišča 0, ..., t-1)")
    with open(f"rezultati/gadgeti_t{t}.txt", "w") as f:
        for notranjih, H, prof, _ in ohranjeni:
            print(f"notranjih={notranjih}, |profil|={len(prof)}, graph6={H.graph6_string()}, "
                  f"povezave={sorted(H.edges(labels=False))}")
            f.write(f"{notranjih} {H.graph6_string()}\n")

    print("\n--- Gadgeti iz G25 ---")
    G = Graph(G25_GRAPH6)
    K4, gadgeti_g25 = razstavi(G)
    for i, (notranja, prikljucki) in enumerate(gadgeti_g25, 1):
        if len(prikljucki) != t:
            continue
        H = G.subgraph(prikljucki + notranja)
        H.delete_edges([e for e in H.edges(labels=False) if e[0] in K4 and e[1] in K4])
        H.relabel({v: j for j, v in enumerate(prikljucki + notranja)})
        prof = profil(H, t)
        boljsi = [(n, D.graph6_string()) for n, D, _, oh in ohranjeni if any(o <= prof for o in oh)]
        print(f"gadget {i} (notranjih={len(notranja)}): dominirajo ga {boljsi}")

    print(f"\nCas: {time.perf_counter() - zacetek:.1f} s")
    print("----- END -----", flush=True)


if __name__ == "__main__":
    main()
