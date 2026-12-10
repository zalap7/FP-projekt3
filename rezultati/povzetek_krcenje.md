# Točka 4: povzetek rezultatov krčenja

Surovi izpisi programa `skripte/krcenje.py` so v datotekah `krcenje_*.txt`.
Tu so zbrani rezultati in ugotovitve.

## Pregled zagonov

| Graf | Način | Meja | Popolno | Minimumov | Velikost minimumov (n, m) | Klicev SAT | Čas | Datoteka |
|---|---|---|---|---|---|---|---|---|
| G25 (25, 55) | pozresno | – | – | 1 | (25, 52) | 170 | 0,4 s | (preizkus, brez datoteke) |
| G25 (25, 55) | lokalni | brez | da | 1 | (25, 52) | 530 | 1,9 s | `krcenje_G25.txt` |
| G52 (52, 114) | nakljucno, 50 ponovitev | – | ne | 8 | vsi (40, 87) | 9775 | 90,5 s | `krcenje_G52_nakljucno.txt` |
| G52 (52, 114) | nakljucno, 500 ponovitev (seme 2) | – | ne | 8 | vsi (40, 87) | 98180 | 1356 s | `krcenje_G52_nakljucno_500.txt` |
| G52 (52, 114) | lokalni | 200000 | ne | 1 | (40, 87) | 200000 | 2821 s | `krcenje_G52_lokalni_200k.txt` |
| G25 (25, 55) | inkluzijski | 10000 | ne | 0 | – | 9985 | 84,5 s | `krcenje_G25_inkluzijski.txt` |
| G52 (52, 114) | nakljucno, 5000 ponovitev (seme 3) | – | ne | 8 | vsi (40, 87) | 971770 | 3,6 h | `krcenje_G52_nakljucno_5000.txt` |
| G52 (52, 114) | lokalni | 1500000 | ne | 1 | (40, 87) | 1500000 | 5,6 h | `krcenje_G52_lokalni_1500k.txt` |
| G24 (24, 54), iz točke 3 | lokalni | brez | da | 1 | (24, 51) | 522 | 1,5 s | `krcenje_G24_m54.txt` |
| G24 (24, 55), iz točke 3 | lokalni | brez | da | 1 | (24, 51) | 1052 | 2,9 s | `krcenje_G24_m55.txt` |

## Ugotovitve

### G25

- Graf G25 ima en sam lokalno minimalen protiprimer: graf s 25 vozlišči in 52 povezavami,
  ki ga dobimo z odstranitvijo povezav (0, 18), (0, 20) in (1, 8).
- Pregled vseh poti krčenja je popoln, zato ne glede na vrstni red brisanja vedno pridemo
  do istega grafa.
- Nobenega vozlišča ni mogoče odstraniti: brez katerega koli vozlišča graf postane
  brezkonfliktno 3-obarvljiv. Krčenje G25 zato ne da protiprimera z manj kot 25 vozlišči.
- Skrčeni graf (graph6): `` X~`EEQMg@?C?_CgFG?A??O?LO?q??A??@???_??e??FK???K??@ ``

### Grafa s 24 vozlišči iz točke 3

- Oba nova protiprimera s 24 vozlišči (54 in 55 povezav), ki ju je našla točka 3, smo skrčili s
  to skripto (pognala Manca). Pregled je bil v obeh primerih popoln in vsak ima en sam lokalni
  minimum s 24 vozlišči in 51 povezavami.
- Oba minimuma sta izomorfna, torej je to en sam graf G24: najmanjši znani protiprimer
  (24 vozlišč, 51 povezav), ki je lokalno minimalen.

### G52 (naključno krčenje, 50 ponovitev)

G52 je K4, na čigar vsako povezavo je pripet dvojni gadget (dva 4-cikla). Oznake vozlišč:
0–3 so vozlišča K4, nato si sledijo 4-cikli po štiri vozlišča (4–7, 8–11, ..., 48–51),
po dva za vsako povezavo K4 v vrstnem redu (0,1), (0,2), (0,3), (1,2), (1,3), (2,3).

- Vseh 50 ponovitev se je končalo pri grafu s 40 vozlišči in 87 povezavami; našli smo
  8 neizomorfnih takih grafov. Pod 25 vozlišč nobeden ne pride.
- V vsakem minimumu so odstranjeni natanko trije celi 4-cikli (12 vozlišč in 27 povezav),
  in sicer v treh različnih gadgetih. Odstranjenih povezav med preostalimi vozlišči ni.
- Tri povezave K4, na katerih je gadget skrčen na en sam 4-cikel, tvorijo v vseh osmih
  primerih bodisi trikotnik bodisi zvezdo v K4, nikoli pa poti. Na ostalih treh povezavah
  ostane cel dvojni gadget.
- Pregled ni popoln (naključni način), zato to ne dokazuje, da manjših minimumov ni.

### G52 (500 dodatnih naključnih ponovitev in omejen lokalni pregled)

- Vseh 500 dodatnih ponovitev se je spet končalo pri (40, 87). Vseh 550 naključnih krčenj
  in minimum iz omejenega lokalnega pregleda pripadajo istim 8 razredom izomorfnosti
  (preverjeno z izomorfizmom grafov).
- Vzorec je enak: odstranjeni so trije 4-cikli v treh gadgetih, skrčene povezave K4 tvorijo
  trikotnik ali zvezdo. 4 trikotniki in 4 zvezde dajo ravno 8 razredov; ali je odstranjen
  prvi ali drugi 4-cikel gadgeta, ne vpliva na izomorfni razred.
- Omejen lokalni pregled (200000 grafov, 47 minut) je našel le en minimum in ni bil popoln.
  Pregled poteka v globino in prostor vmesnih grafov je zelo velik, zato popoln pregled
  vseh lokalnih minimumov G52 v razumnem času ni izvedljiv.
- Sklep: z veliko verjetnostjo so vsi lokalni minimumi G52 velikosti (40, 87), kar je daleč
  nad 25 vozlišči. Krčenje G52 ne da manjšega protiprimera od G25. To ni dokaz, ampak
  empirična ugotovitev na podlagi 550 naključnih krčenj.

### G52 (nočna zagona)

- 5000 naključnih krčenj (seme 3, 3,6 ure): vseh 5000 se je končalo pri (40, 87), spet natanko
  istih 8 razredov izomorfnosti. Skupaj je bilo izvedenih 5550 naključnih krčenj in vsa so dala
  enega od teh 8 grafov.
- Lokalni pregled z mejo 1500000 (5,6 ure): našel je en sam minimum (40, 87), enak kot pri meji
  200000, in ni bil popoln. Pregled v globino se zadrži v enem delu prostora, ki ima več kot
  1,5 milijona različnih protiprimerov, zato popoln pregled lokalnih minimumov G52 v razumnem
  času ni izvedljiv.
- Sklep ostaja: vsi najdeni lokalni minimumi G52 imajo 40 vozlišč in 87 povezav. Empirično (5550
  naključnih krčenj) je zelo verjetno, da so to vsi, a dokaza nimamo.

### G25 (inkluzijski pregled z mejo 10000)

- V 10000 pregledanih podgrafih ni bilo najdenega nobenega inkluzijsko minimalnega
  protiprimera, pregled pa ni popoln.
- Pregled gre najprej v globino, do zelo majhnih podgrafov, ki so vsi 3-obarvljivi, zato z mejo
  pregleda le majhen del prostora. Vseh podgrafov G25 (do izomorfizma) je astronomsko veliko,
  zato popoln inkluzijski pregled za G25 ni izvedljiv. Ali je skrčeni graf (25, 52) tudi
  inkluzijsko minimalen, s tem pristopom ne moremo potrditi.

## Preverjanje pravilnosti

- Požrešno krčenje v skripti da isti graf kot funkcija `skrci_protiprimer` v `koda.ipynb`.
- Algoritmi za lokalne in inkluzijske minimume so bili na majhnih grafih (do 6 vozlišč, z dvema
  barvama namesto treh) primerjani z izčrpnim pregledom vseh podgrafov; rezultati se ujemajo.
