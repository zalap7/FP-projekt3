"""Najmanjše število slabih zaprtih okolic pri treh barvah (točka 1).

Za graf, ki potrebuje 4 barve, izračuna, koliko vozlišč najmanj ostane brez
edinstvene barve v zaprti okolici, če uporabimo le 3 barve. Funkciji najvec_t
in min_slabe_okolice sta prenesena nespremenjena iz koda.ipynb (celica 7),
ostale funkcije pa uvozimo iz skripte krcenje.py.

Uporaba (v terminalu Ubuntu, v okolju sage, iz mape projekta):

    python skripte/slabe_okolice.py
"""

import time

from sage.all import Graph

from krcenje import (Glucose3, NAPAKA_SAT, _preberi_barvanje, cnf_barvanje,
                     preveri_barvanje, protiprimer_25, resi_cnf)

GRAFI = {
    "G25 (25, 55)": None,
    "G24 skrcen (24, 51)": "W~`EEQMg@?C?_CgFG?A??O?A??e?@q??@???K??B??BM??B",
    "G24 (24, 54)": "W~`EERMg@?C?_CgFW?A??o?A??e?@q??@???K??B??BM??B",
    "G24 (24, 55)": "W~`EERMg@?C?_CgFW?A??o?A??e?@q??@_??K??B_??k??L",
}


def najvec_t(spremenljivke, t, nvars):
    """S sekvenčnim števcem omeji število resničnih spremenljivk na največ t.

    Spremenljivke so pozitivni indeksi SAT, nvars pa največji že uporabljen
    indeks. Vrne par (dodatne klavzule, novi največji indeks).
    """
    spremenljivke = list(spremenljivke)
    if t < 0:
        return [()], nvars
    if t >= len(spremenljivke):
        return [], nvars
    if t == 0:
        return [(-x,) for x in spremenljivke], nvars
    C, s = [], {}
    for i, x in enumerate(spremenljivke, 1):
        for j in range(1, min(i, t) + 1):
            nvars += 1
            s[i, j] = nvars
        C.append((-x, s[i, 1]))
        for j in range(1, min(i - 1, t) + 1):
            C.append((-s[i - 1, j], s[i, j]))
        for j in range(2, min(i, t) + 1):
            C.append((-x, -s[i - 1, j - 1], s[i, j]))
        if i > t:
            C.append((-x, -s[i - 1, t]))
    return C, nvars


def min_slabe_okolice(G):
    """Poišče minimum slabih zaprtih okolic med polnimi 3-barvanji grafa G.

    Vrne slovar s ključi minimum,
    barvanje in slaba_vozlisca.
    """
    if Glucose3 is None:
        raise RuntimeError(NAPAKA_SAT)
    formula = cnf_barvanje(G, 3, dovoljene_slabe=True)
    slabe_spremenljivke = list(formula["slabe"].values())
    najboljsi = {v: 0 for v in G}
    najmanj, najvec = 0, len(preveri_barvanje(G, najboljsi, 3))
    while najmanj < najvec:
        t = (najmanj + najvec) // 2
        dodatne, nvars = najvec_t(slabe_spremenljivke, t, formula["nvars"])
        model = resi_cnf(formula["klavzule"] + dodatne, nvars)
        if model is None:
            najmanj = t + 1
        else:
            najboljsi = _preberi_barvanje(G, formula, model, 3)
            dejansko_slabe = preveri_barvanje(G, najboljsi, 3)
            if len(dejansko_slabe) > t:
                raise RuntimeError("Vrnjeno barvanje krši omejitev največ t slabih okolic.")
            najvec = len(dejansko_slabe)
    slaba_vozlisca = preveri_barvanje(G, najboljsi, 3)
    if len(slaba_vozlisca) != najmanj:
        raise RuntimeError("Optimalna vrednost in vrnjeno barvanje se ne ujemata.")
    return {"minimum": najmanj, "barvanje": najboljsi, "slaba_vozlisca": slaba_vozlisca}


if __name__ == "__main__":
    print("----- START -----", flush=True)
    for ime, zapis in GRAFI.items():
        G = protiprimer_25() if zapis is None else Graph(zapis, format="graph6")
        zacetek = time.time()
        rezultat = min_slabe_okolice(G)
        print(f"{ime}: n={G.order()}, m={G.size()}, minimum slabih okolic={rezultat['minimum']}, "
              f"slaba vozlisca={rezultat['slaba_vozlisca']}, cas={time.time() - zacetek:.3f} s", flush=True)
        print(f"  barvanje: {rezultat['barvanje']}", flush=True)
    print("----- END -----", flush=True)
