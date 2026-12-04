"""Točka 4: krčenje protiprimerov za brezkonfliktno barvanje.

Iz grafa, ki potrebuje 4 barve, brišemo vozlišča in povezave, dokler graf
še vedno potrebuje 4 barve, in iščemo minimalne grafe.

Vse funkcije za preverjanje barvanja in krčenje so prenesene NESPREMENJENE
iz skupnega zvezka koda.ipynb (oznaka celice je pri vsakem delu). Na koncu
je dodan le ovoj za zagon iz terminala: izbira grafa in načina, sprotni
izpis napredka in izpis rezultatov.

Uporaba (v terminalu Ubuntu, v okolju sage, iz mape projekta):

    conda activate sage
    python skripte/krcenje.py G25 --nacin pozresno
    python skripte/krcenje.py G25
    python skripte/krcenje.py G52 --nacin nakljucno --ponovitev 50
    python skripte/krcenje.py G52 --nacin lokalni --meja 2000
    python skripte/krcenje.py "<graph6>"

Dolg zagon v ozadju z izpisom v datoteko:

    nohup python skripte/krcenje.py G25 > rezultati/krcenje_G25.txt 2>&1 &

Načini (--nacin):
    pozresno     en lokalni minimum (skrci_protiprimer)
    nakljucno    večkrat skrci_protiprimer z naključnim vrstnim redom izbrisov
    lokalni      vsi lokalni minimumi (vsi_lokalno_minimalni), privzeto
    inkluzijski  vsi inkluzijski minimumi (vsi_inkluzijsko_minimalni);
                 pregleda vse podgrafe, zato je izvedljiv le z omejitvijo --meja

Izpis sledi priporočilom iz dokumenta Computational tools: START, sprotni
napredek, vsak najden graf v zapisu graph6 in na koncu END.
"""

import argparse
import random                           
import time
from collections import Counter
from itertools import combinations

from sage.all import Graph, graphs


# ===========================================================================
# Iz koda.ipynb, celica 3 (1a: neodvisno preverjanje barvanja in ključ grafa)
# ===========================================================================

def preveri_barvanje(G, barvanje, k=3):
    """Preveri obstoj edinstvene barve v vsaki zaprti okolici.

    G je graf, barvanje je slovar vozlišče → barva, k pa število dovoljenih barv.
    Vrne seznam vozlišč brez edinstvene barve v njihovi zaprti okolici.
    """
    if set(barvanje) != set(G) or any(c not in range(k) for c in barvanje.values()):   # ali so pobarvana vsa vozlišča in ali so vse barve med 0 in k-1
        raise ValueError("Barvanje mora zajeti vsa vozlišča z dovoljenimi barvami.")
    slabe = []
    for v in G:
        pojavitve = Counter(barvanje[u] for u in set(G.neighbors(v)) | {v})            # kolikokrat se vsaka barva pojavi v zaprti okolici N[v]
        if 1 not in pojavitve.values():                                                # če se nobena barva ne pojavi natanko enkrat 
            slabe.append(v)                                                            # potem je v 'slabo'
    return slabe


def _kljuc_grafa(G):
    """Vrne kanonični zapis graph6 grafa G za primerjavo po izomorfnosti."""           # da izomorfnih grafov ne preverjamo 2x
    return G.canonical_label(algorithm="sage").graph6_string()


# ===========================================================================
# Iz koda.ipynb, celica 5 (1a: SAT (resi_cnf, cnf_barvanje, je_brezkonfliktno_k_obarvljiv))
# ===========================================================================

try:
    from pysat.solvers import Glucose3
except ImportError:
    Glucose3 = None


NAPAKA_SAT = "V okolje trenutnega jedra namesti paket python-sat za reševalnik Glucose3."


def resi_cnf(klavzule, nvars):
    """Reši formulo CNF z reševalnikom Glucose3.

    Klavzule vsebujejo predznačene indekse od 1 do nvars. Vrne slovar
    indeks → bool ali None pri dokazanem UNSAT.
    """
    if Glucose3 is None:
        raise RuntimeError(NAPAKA_SAT)                                                      # če SAT solver ni nameščen
    nvars = int(nvars)                                                                      # pretvorba števil 
    klavzule = [tuple(map(int, C)) for C in klavzule]                                       
    if any(not C for C in klavzule):                                                        # če obstaja prazna klavzula --> vrne None
        return None
    if not klavzule:                                                                        # če klavzul ni --> vrne, da so vse spremenljivke neresnične
        return {i: False for i in range(1, nvars + 1)}
    with Glucose3(bootstrap_with=klavzule) as S:                                            # reševalnik s klavzulami
        odgovor = S.solve()
        if odgovor is None:
            raise RuntimeError("PySAT ni odločil o formuli.")                               # napaka
        if odgovor is False:
            return None                                                                     # rešitve ni --> graf potrebuje 4 barve
        if odgovor is not True:
            raise RuntimeError("PySAT je vrnil neznan odgovor.")                            # napaka
        pozitivni = {lit for lit in S.get_model() if lit > 0}                               # get_model() vrne rešitev --> obdržimo pozitivne spremenljivke 
    model = {i: i in pozitivni for i in range(1, nvars + 1)}                                # slovar: spremenljivka --> True/False
    if not all(any(model[abs(lit)] == (lit > 0) for lit in C) for C in klavzule):           # kontrola --> ali rešitev res izpolni vsako klavzulo
        raise RuntimeError("Reševalnik je vrnil model, ki ne izpolni CNF.")
    return model


def cnf_barvanje(G, k=3, dovoljene_slabe=False):                                            # pri mojem delu dovoljene_slabe vedno False
                                                                                            # dve vrsti trditev: 
                                                                                            # x[v, c] --> vozlišče v ima barvo c
                                                                                            # y[v, c] --> barva c je v okolici N[v] unikatna
    """Sestavi CNF za brezkonfliktno barvanje grafa G z največ k barvami.                   

    Z dovoljene_slabe=True doda zastavice za sprostitev posameznih okolic.
    Vrne slovar s klavzulami, nvars in preslikavami x, y ter slabe.
    """
    vozlisca, klavzule = list(G), []                                                        # seznam vozlišč, prazen seznam klavzul
    x, y, slabe = {}, {}, {}
    stevec = 0                                                                              # števec za oštevilčenje trditev
    for v in vozlisca:
        for c in range(k):                                                                  # vsaki trditvi da svojo številko 
            stevec += 1
            x[v, c] = stevec
            stevec += 1
            y[v, c] = stevec
        if dovoljene_slabe:
            stevec += 1
            slabe[v] = stevec
        klavzule.append(tuple(x[v, c] for c in range(k)))                                   # 1. pravilo --> v ima vsaj eno barvo: (x[v,0], x[v,1], x[v,2])
        for c, d in combinations(range(k), 2):
            klavzule.append((-x[v, c], -x[v, d]))                                           # 2. pravilo --> v nima dveh barv hkrati --> za vsak par barv c, d: ni c ali ni d
    if vozlisca:
        klavzule.append((x[vozlisca[0], 0],))                                               # prvo vozlišče dobi barvo 0
    for v in vozlisca:
        N = list(set(G.neighbors(v)) | {v})                                                 # zaprta okolica vozlišča v 
        prica = tuple(y[v, c] for c in range(k))                                            # 3. pravilo --> v N[v] je vsaj ena barva unikatna
        klavzule.append(prica + ((slabe[v],) if dovoljene_slabe else ()))
        for c in range(k):
            klavzule.append((-y[v, c],) + tuple(x[u, c] for u in N))                        # 4. pravilo --> če je c unikatna v N[v], ima barvo c vsaj eno vozlišče v N[v]
            for u, w in combinations(N, 2):
                klavzule.append((-y[v, c], -x[u, c], -x[w, c]))                             # 5. pravilo --> če je c unikatna v N[v], barve c nimata dve vozlišči iz N[v]
    return {"klavzule": klavzule, "nvars": stevec, "x": x, "y": y, "slabe": slabe}          


def _preberi_barvanje(G, formula, model, k):                                                # formula = slovar iz cnf_barvanje
    """Prebere barvanje grafa G z največ k barvami iz modela SAT in slovarja formula.

    Vrne slovar vozlišče → barva. Vsako vozlišče mora imeti eno izbrano barvo.
    """
    barvanje = {}
    for v in G:
        izbrane = [c for c in range(k) if model[formula["x"][v, c]]]                       # za vozlišče v pogleda vse barve c in obdrži tiste, pri katerih je trditev x[v, c] v rešitvi resnična
        if len(izbrane) != 1:                                                              # izbrana barva mora biti natanko ena
            raise RuntimeError("Model ne določa natanko ene barve na vozlišče.")
        barvanje[v] = izbrane[0]                                                           # vozlišču dodali barvo 
    return barvanje


def je_brezkonfliktno_k_obarvljiv(G, k=3):                                                 # združi vse zgornje funkcije
    """Preveri, ali ima graf G brezkonfliktno barvanje z največ k barvami.

    Vrne True za preverjeno pričo
    in False za dokazano neizpolnljivost formule.
    """
    formula = cnf_barvanje(G, k)                                                           # graf prevede v klavzule
    model = resi_cnf(formula["klavzule"], formula["nvars"])                                # klavzule reši s SAT reševalnikom
    if model is None:                                                                      # če rešitve ni, graf potrebuje več kot k barv --> vrne False
        return False
    barvanje = _preberi_barvanje(G, formula, model, k)                                     # če rešitev obstaja, iz nje prebere barvanje
    if preveri_barvanje(G, barvanje, k):
        raise RuntimeError("Reševalnik je vrnil barvanje s slabo zaprto okolico.")
    return True


# ===========================================================================
# Iz koda.ipynb, celica 9 (1c: graf G25)
# ===========================================================================

G25_GRAPH6 = "X~`EERMg@?C?_CgFG?A??O?LO?u??A??B???_??e??FK???K??@"


def protiprimer_25():                                                                      # iz niza sestavi graf primeren za Sage
    """Brez argumentov vrne preverjen ravninski graf G25 iz G25_GRAPH6."""
    G = Graph(G25_GRAPH6, format="graph6")
    if G.order() != 25 or G.size() != 55 or not G.is_connected() or not G.is_planar():     # kontrola da ni napake v nizu (25 vozlišč, 55 povezav, povezan, ravninski)
        raise RuntimeError("Zapis G25 ni ustrezen.")
    return G


# ===========================================================================
# Iz koda.ipynb, celica 19 (3a: preverjanje prisilnega gadgeta (potrebno za G52))         
# ===========================================================================
                                                                                           # te funkcije so del 3. točke
                                                                                           # z njimi sestavimo G52 kot vhod za krčenje
                                                                                           # G52 = K4, kjer je na vsako povezavo pripet dvojni gadget

def je_prisilni_gadget(H, x, y):
    """Preveri prisilnost ravninskega gadgeta H s priključnim robom xy.

    Vrne True, če je sproščeni
    3-barvni model z enakima barvama na x in y neizpolnljiv.
    """
    if x == y or x not in H or y not in H or not H.has_edge(x, y):
        raise ValueError("Priključka morata tvoriti povezavo xy v H.")
    if H.is_directed() or H.has_loops() or H.has_multiple_edges() or not H.is_planar():
        raise ValueError("H mora biti enostaven neusmerjen ravninski graf.")
    vozlisca = list(H)
    spremenljivke = {}
    klavzule = []

    def var(*kljuc):
        """Vrne pozitivni indeks SAT za terico kljuc in ga po potrebi dodeli."""
        if kljuc not in spremenljivke:
            spremenljivke[kljuc] = len(spremenljivke) + 1
        return spremenljivke[kljuc]

    for v in vozlisca:
        klavzule.append(tuple(var("x", v, c) for c in range(3)))
        for c, d in combinations(range(3), 2):
            klavzule.append((-var("x", v, c), -var("x", v, d)))
    klavzule.append((var("x", x, 0),))
    for c in range(3):
        klavzule.append((-var("x", x, c), var("x", y, c)))
        klavzule.append((-var("x", y, c), var("x", x, c)))
    for v in vozlisca:
        okolica = list(set(H.neighbors(v)) | {v})
        klavzule.append(tuple(var("p", v, c) for c in range(3)))
        for c in range(3):
            prica = var("p", v, c)
            if v not in (x, y):
                klavzule.append((-prica,) + tuple(var("x", u, c) for u in okolica))
            for u, w in combinations(okolica, 2):
                klavzule.append((-prica, -var("x", u, c), -var("x", w, c)))
    return resi_cnf(klavzule, len(spremenljivke)) is None


# ===========================================================================
# Iz koda.ipynb, celica 21 (3b: dvojni gadget in pritrjevanje (graf G52))
# ===========================================================================

def dvojni_gadget():
    """Brez argumentov vrne (H, x, y) za standardni gadget z osmimi notranjimi vozlišči."""
    H = Graph([(0, 1)])
    for zacetek in (2, 6):
        obod = list(range(zacetek, zacetek+4))
        H.add_cycle(obod)
        H.add_edges((0, v) for v in obod)
        H.add_edge(1, obod[-1])
    return H, 0, 1


def pripni_del(G, H, prikljucki):
    """Graf H pritrdi na kopijo grafa G.

    Slovar prikljucki injektivno preslika vozlišča H v vozlišča G.
    Vrne nov ravninski graf z identificiranimi priključki.
    """
    if not set(prikljucki).issubset(set(H)) or not set(prikljucki.values()).issubset(set(G)):
        raise ValueError("Neveljavna priključna preslikava.")
    if len(set(prikljucki.values())) != len(prikljucki):
        raise ValueError("Priključna preslikava mora biti injektivna.")
    rezultat, preslikava = G.copy(immutable=False), dict(prikljucki)
    novo = 0
    for v in H:
        if v not in preslikava:
            while novo in rezultat:
                novo += 1
            rezultat.add_vertex(novo)
            preslikava[v] = novo
    rezultat.add_edges((preslikava[u], preslikava[v]) for u, v in H.edges(labels=False, sort=False))
    if not rezultat.is_planar():
        raise ValueError("Ta pritrditev ni ravninska.")
    return rezultat


def pripni_na_vse_povezave(G0, H, x, y):
    """Na vsak izvorni rob ravninske 4-kromatične osnove G0 pritrdi kopijo H.

    Argumenta x in y označujeta priključka H.
    Vrne nov ravninski graf z vsemi kopijami.
    """
    if not G0.is_planar() or G0.chromatic_number() != 4:
        raise ValueError("Osnova mora biti ravninska in pravilno 4-kromatična.")
    if not je_prisilni_gadget(H, x, y):
        raise ValueError("Podani gadget ni prisilni.")
    G = G0.copy(immutable=False)
    for u, v in G0.edges(labels=False, sort=False):
        G = pripni_del(G, H, {x: u, y: v})
    return G


# ===========================================================================
# Iz koda.ipynb, celica 25 (4: krčenje)
# ===========================================================================
                                                                                             # 4. KRČENJE
                                                                                             # Iz znanih protiprimerov (G25 in G52) postopoma brišemo vozlišča in povezave,
                                                                                             # dokler graf še potrebuje 4 barve. Tako dobimo minimalne protiprimere.
                                                                                             # Minimalen protiprimer = vsak nadaljnji izbris vozlišča ali povezave da graf, 
                                                                                             # ki ga lahko pobarvamo s 3 barvami.
def _zacetni_protiprimer(G):
    """Preveri, ali je G ravninski protiprimer za tri barve.

    Vrne spremenljivo kopijo grafa G. Neustrezen graf sproži ValueError.
    """
    if not G.is_planar():
        raise ValueError("Krčenje je namenjeno ravninskemu protiprimeru.")                  # preverimo, da je graf ravninski        
    if je_brezkonfliktno_k_obarvljiv(G, 3):
        raise ValueError("Začetni graf je brezkonfliktno 3-obarvljiv.")                     # če graf lahko pobarvamo s 3 barvami, ni protiprimer in krčenje nima smisla
    return G.copy(immutable=False)


def _en_izbris(H):
    """Za graf H oddaja kopije po izbrisu enega vozlišča ali ene povezave."""
    for v in list(H):
        kandidat = H.copy(immutable=False)                                                 # kopija grafa H
        kandidat.delete_vertex(v)                                                          # iz kopije izbriše vozlišče v in vse povezave iz tega vozlišča
        yield kandidat                                                                     # "odda" graf tistemu, ki funkcijo kliče, nato nadaljuje
    for u, v in H.edges(labels=False, sort=False):
        kandidat = H.copy(immutable=False)
        kandidat.delete_edge(u, v)                                                        # iz kopije izbriše eno povezavo u-v
        yield kandidat


def skrci_protiprimer(G):
    """Požrešno krči ravninski protiprimer G za tri barve.

    Vrne graf, pri katerem noben enojni izbris ne ohrani protiprimera.
    """
    H = _zacetni_protiprimer(G)                                                           # preveri ustreznost z zgornjo funkcijo
    znani = {_kljuc_grafa(H): False}                                                      # za začetni graf vpiše False, ker vemo da je protiprimer (potrebuje 4 barve)
    while True:
        for kandidat in _en_izbris(H):                                                    # gre čez vse grafe, ki jih dobimo iz H z enim izbrisom (kandidati)
            kljuc = _kljuc_grafa(kandidat)
            if kljuc not in znani:
                znani[kljuc] = je_brezkonfliktno_k_obarvljiv(kandidat, 3)                 # graf preverimo s SAT
            if not znani[kljuc]:                                                          # če kandidata ni mogoče pobarvati s 3 barvami, je še vedno protiprimer
                H = kandidat                                                              # zato ga vzamemo za nov H
                break
        else:
            return H                                                                      # če noben kandidat ni protiprimer, H ne more več zmanjšati in ga vrne kot lokalni minimum


def vsi_lokalno_minimalni(G, meja_stanj=None):                                            # meja_stanj = največ koliko različnih grafov sme preveriti
                                                                                          # None = brez meje
    """Poišče lokalne minimume iz G po izbrisih, ki ohranjajo protiprimer.

    Argument meja_stanj omeji število stanj (None je
    brez omejitve). Vrne slovar s ključi grafi, popolno in obiskanih.
    """
    zacetni = _zacetni_protiprimer(G)
    kljuc_zacetnega = _kljuc_grafa(zacetni)
    sklad = [zacetni]                                                                     # seznam grafov, ki jih mora še obdelati (na začetku le zacetni)
    znani = {kljuc_zacetnega: False}
    razsirjeni = set()                                                                    # grafi, pri katerih smo že pregledali vse izbrise
    minimalni = {}                                                                      
    popolno = True                                                                        # popolno postane False, če dosežemo mejo
    while sklad and popolno:                                                              # ponavlja dokler sklad ni prazen in dokler meja ni dosežena
        H = sklad.pop()                                                                   # zadnji graf iz sklada
        kljuc_H = _kljuc_grafa(H)           
        if kljuc_H in razsirjeni:                                                         # če smo graf že obdelali, ga preskočimo
            continue
        ima_manjsega = False                                                              # predpostavimo, da H nima manjšega protiprimera
        for kandidat in _en_izbris(H):                                                    # gremo čez vse kandidate
            kljuc = _kljuc_grafa(kandidat)
            if kljuc not in znani:                                                        # če grafa še nismo preverili
                if meja_stanj is not None and len(znani) >= meja_stanj:                   # če smo dosegli mejo, prekinemo
                    popolno = False
                    break
                znani[kljuc] = je_brezkonfliktno_k_obarvljiv(kandidat, 3)                 # sicer graf preverimo s SAT
            if not znani[kljuc]:                                                          # če je kandidat še vedno protiprimer, H ni minimalen
                ima_manjsega = True
                if kljuc not in razsirjeni:
                    sklad.append(kandidat)                                                # kandidata damo na sklad --> na sklad grejo vsi kandidati, ki so protiprimeri
        if popolno:
            razsirjeni.add(kljuc_H)                                                       # ko so vsi kandidati obdelani, H označimo kot obdelan
            if not ima_manjsega:                                                          # če noben kandidat ni bil protiprimer, je H lokalni minimum
                minimalni[kljuc_H] = H
    return {"grafi": list(minimalni.values()), "popolno": popolno, "obiskanih": len(znani)}


def vsi_inkluzijsko_minimalni(G, meja_stanj=None):
    """Poišče inkluzijsko minimalne protiprimere med podgrafi grafa G.

    Argument meja_stanj omeji število stanj (None je
    brez omejitve). Vrne slovar s ključi grafi, popolno in obiskanih.
    """
    zacetni = _zacetni_protiprimer(G)
    dokoncan = {}
    zaceti = set()
    minimalni = {}

    class MejaDosezena(Exception):
        pass

    def obisci(H):                                                                        # za graf H vrne True, če je H ali kateri njegov podgraf protiprimer
        """Pregleda podgrafe H in posodobi zbrane rezultate.

        Vrne True, če je vsaj en podgraf, vključno s H, protiprimer za tri barve.
        """
        kljuc_H = _kljuc_grafa(H)
        if kljuc_H in dokoncan:                                                           # če smo H že pregledali, takoj vrnemo shranjen odgovor   
            return dokoncan[kljuc_H]
        if meja_stanj is not None and len(zaceti) >= meja_stanj:                          # če smo dosegli mejo, se ustavimo
            raise MejaDosezena()
        zaceti.add(kljuc_H)                                                               # začnemo s H
        manjsi_protiprimer = False                                                        # predpostavimo, da pod H ni protiprimera
        otroci = set()
        for kandidat in _en_izbris(H):                                                    # gremo čez vse grafe z enim izbrisom manj + preskočimo izomorfne ponovitve
            kljuc = _kljuc_grafa(kandidat)
            if kljuc in otroci:
                continue
            otroci.add(kljuc)
            ima = obisci(kandidat)                                                       # KLJUČNA RAZLIKA Z LOKALNIM: obisci pokličemo za vsakega kandidata,
                                                                                         # tudi če se ga da pobarvati s 3 barvami. Torej gremo tudi skozi grafe, 
                                                                                         # ki niso protiprimeri, ker se pod njimi lahko spet skriva protiprimer.
            manjsi_protiprimer = manjsi_protiprimer or ima                               # Če ima katerikoli kandidat pod sabo protiprimer, ga ima tudi H.
        je_protiprimer = False
        if not manjsi_protiprimer:
            je_protiprimer = not je_brezkonfliktno_k_obarvljiv(H, 3)
            if je_protiprimer:                                                           # Če je H protiprimer, noben njegov podgraf pa ne, je H inkluzijsko minimalen.
                minimalni[kljuc_H] = H
        dokoncan[kljuc_H] = manjsi_protiprimer or je_protiprimer
        return dokoncan[kljuc_H]

    popolno = True
    try:
        obisci(zacetni)
    except MejaDosezena:
        popolno = False
    return {"grafi": list(minimalni.values()), "popolno": popolno, "obiskanih": len(zaceti)}    # vrne minimume, ali je bil pregled popoln in število pregledanih grafov


# ===========================================================================
# Ovoj za zagon iz terminala (dodano za točko 4).
# ===========================================================================

# Namen ovoja: Funkcije zgoraj so napisane za Jupyter.
# Ovoj omogoča, da jih poženemo iz terminala v ozadju (za dolge izračune):
#   - graf in način izberemo v ukazu (npr. G25 --nacin lokalni),
#   - števec klicev SAT sproti izpisuje napredek,
#   - rezultati se izpišejo urejeno: START/END, graph6,
#     odstranjena vozlišča in povezave, tabela velikosti,
#   - način "nakljucno" večkrat požene požrešno krčenje
#     z naključnim vrstnim redom brisanja (za G52).
# Algoritmov ne spreminja, samo kliče funkcije zgoraj.

_je_obarvljiv_brez_stetja = je_brezkonfliktno_k_obarvljiv
_stevec = {"sat": 0, "izpis_vsakih": 1000, "zacetek": time.time()}


def je_brezkonfliktno_k_obarvljiv(G, k=3):
    """Enako kot izvirna funkcija, le da šteje klice SAT in občasno izpiše napredek.

    Funkcije za krčenje zgoraj pokličejo to različico, ker Python ime
    poišče šele ob klicu.
    """
    _stevec["sat"] += 1
    if _stevec["sat"] % _stevec["izpis_vsakih"] == 0:
        print(f"... klicev SAT: {_stevec['sat']}, čas: {_cas()} s", flush=True)
    return _je_obarvljiv_brez_stetja(G, k)


def _cas():
    return round(time.time() - _stevec["zacetek"], 1)


def preberi_graf(niz):
    """Vrne graf iz imena G25 ali G52 ali iz zapisa graph6."""
    if niz.upper() == "G25":
        return protiprimer_25()
    if niz.upper() == "G52":
        H, x, y = dvojni_gadget()
        return pripni_na_vse_povezave(graphs.CompleteGraph(4), H, x, y)
    return Graph(niz, format="graph6")


def nakljucno_skrci(G, nakljucje):
    """skrci_protiprimer na naključno preoznačeni kopiji G.

    Preoznačitev spremeni vrstni red izbrisov. Rezultat preoznačimo nazaj,
    da so oznake vozlišč enake kot v G.
    """
    vozlisca = list(G)
    premesana = vozlisca[:]
    nakljucje.shuffle(premesana)
    naprej = dict(zip(vozlisca, premesana))
    nazaj = {b: a for a, b in naprej.items()}
    H = skrci_protiprimer(G.relabel(naprej, inplace=False))
    return H.relabel(nazaj, inplace=False)


def izpisi_minimum(H, G, zaporedna):
    """Izpiše minimum H in kaj je bilo odstranjeno iz začetnega grafa G."""
    odstranjena = sorted(set(G) - set(H))
    povezave_H = {frozenset(e) for e in H.edges(labels=False, sort=False)}
    odstranjene = sorted(
        tuple(sorted(e)) for e in G.edges(labels=False, sort=False)
        if set(e) <= set(H) and frozenset(e) not in povezave_H
    )
    print(f"MINIMUM {zaporedna}: n={H.order()}, m={H.size()}, graph6={H.graph6_string()}", flush=True)
    print(f"  odstranjena vozlišča: {odstranjena}", flush=True)
    print(f"  odstranjene povezave (med preostalimi vozlišči): {odstranjene}", flush=True)
    print(f"  sosednosti: {H.to_dictionary()}", flush=True)


def main():
    parser = argparse.ArgumentParser(description="Krčenje protiprimerov (točka 4).")
    parser.add_argument("graf", help="G25, G52 ali zapis graph6")
    parser.add_argument("--nacin", default="lokalni",
                        choices=["pozresno", "nakljucno", "lokalni", "inkluzijski"])
    parser.add_argument("--meja", type=int, default=None,
                        help="največ toliko različnih grafov; brez meje je pregled popoln")
    parser.add_argument("--ponovitev", type=int, default=20,
                        help="število naključnih krčenj (način nakljucno)")
    parser.add_argument("--seme", type=int, default=1, help="seme za način nakljucno")
    parser.add_argument("--izpis-vsakih", type=int, default=1000,
                        help="napredek izpišemo po toliko klicih SAT")
    args = parser.parse_args()
    _stevec["izpis_vsakih"] = args.izpis_vsakih

    G = preberi_graf(args.graf)
    print("----- START -----", flush=True)
    print(f"graf={args.graf}, n={G.order()}, m={G.size()}, nacin={args.nacin}, meja={args.meja}", flush=True)
    print(f"začetni graph6={G.graph6_string()}", flush=True)

    popolno = True
    if args.nacin == "pozresno":
        minimumi = [skrci_protiprimer(G)]
    elif args.nacin == "nakljucno":
        nakljucje = random.Random(args.seme)
        najdeni = {}
        for i in range(args.ponovitev):
            H = nakljucno_skrci(G, nakljucje)
            kljuc = _kljuc_grafa(H)
            print(f"ponovitev {i + 1}: n={H.order()}, m={H.size()}, "
                  f"{'že najden' if kljuc in najdeni else 'nov'}", flush=True)
            najdeni.setdefault(kljuc, H)
        minimumi = list(najdeni.values())
        popolno = False   # naključni način ne najde nujno vseh minimumov
    elif args.nacin == "lokalni":
        rezultat = vsi_lokalno_minimalni(G, meja_stanj=args.meja)
        minimumi, popolno = rezultat["grafi"], rezultat["popolno"]
    else:
        rezultat = vsi_inkluzijsko_minimalni(G, meja_stanj=args.meja)
        minimumi, popolno = rezultat["grafi"], rezultat["popolno"]

    for i, H in enumerate(minimumi, 1):
        izpisi_minimum(H, G, i)
    print(f"KONEC: najdenih minimumov={len(minimumi)}, popolno={popolno}, "
          f"klicev SAT={_stevec['sat']}, čas={_cas()} s", flush=True)
    print("Velikosti minimumov (n, m): število", flush=True)
    for (n, m), s in sorted(Counter((H.order(), H.size()) for H in minimumi).items()):
        print(f"  n={n}, m={m}: {s}", flush=True)
    if not popolno:
        print("Pregled NI popoln: seznam minimumov morda ni popoln.", flush=True)
    print("----- END -----", flush=True)


if __name__ == "__main__":
    main()
