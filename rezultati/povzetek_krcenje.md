# Točka 4: povzetek rezultatov krčenja

Surovi izpisi programa `skripte/krcenje.py` so v datotekah `krcenje_*.txt`.
Tu so zbrani rezultati in ugotovitve.

## Pregled zagonov

| Graf | Način | Meja | Popolno | Minimumov | Velikost minimumov (n, m) | Klicev SAT | Čas | Datoteka |
|---|---|---|---|---|---|---|---|---|
| G25 (25, 55) | pozresno | – | – | 1 | (25, 52) | 170 | 0,4 s | (preizkus, brez datoteke) |
| G25 (25, 55) | lokalni | brez | da | 1 | (25, 52) | 530 | 1,9 s | `krcenje_G25.txt` |

## Ugotovitve

### G25

- Graf G25 ima en sam lokalno minimalen protiprimer: graf s 25 vozlišči in 52 povezavami,
  ki ga dobimo z odstranitvijo povezav (0, 18), (0, 20) in (1, 8).
- Pregled vseh poti krčenja je popoln, zato ne glede na vrstni red brisanja vedno pridemo
  do istega grafa.
- Nobenega vozlišča ni mogoče odstraniti: brez katerega koli vozlišča graf postane
  brezkonfliktno 3-obarvljiv. Krčenje G25 zato ne da protiprimera z manj kot 25 vozlišči.
- Skrčeni graf (graph6): `` X~`EEQMg@?C?_CgFG?A??O?LO?q??A??@???_??e??FK???K??@ ``

## Preverjanje pravilnosti

- Požrešno krčenje v skripti da isti graf kot funkcija `skrci_protiprimer` v `koda.ipynb`.
- Algoritmi za lokalne in inkluzijske minimume so bili na majhnih grafih (do 6 vozlišč, z dvema
  barvama namesto treh) primerjani z izčrpnim pregledom vseh podgrafov; rezultati se ujemajo.
