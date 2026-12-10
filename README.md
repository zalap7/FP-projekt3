# Projekt 3: Barvanja brez konfliktov – A: eksaktne metode in gradniki

Projekt pri predmetu Finančni praktikum (FMF, UL), 2026/27.
Avtorji: Zala Perpar, Manca Zupančič, Gašper Počivavšek.

## Opis problema

Barvanje vozlišč grafa je brez konfliktov (glede na zaprte okolice), če ima vsako vozlišče v svoji zaprti okolici N[v] vsaj eno barvo, ki se tam pojavi natanko enkrat. Iščemo najmanjši ravninski graf, ki za tako barvanje potrebuje 4 barve. Znano je, da ima tak graf med 13 in 25 vozlišči.

Glavni rezultati:
- vsi 3-povezani ravninski grafi s 13 vozlišči so 3-obarvljivi brez konfliktov (točka 2);
- najmanjši prisilni gradnik ima 8 notranjih vozlišč (točka 3);
- našli smo nov protiprimer s **24 vozlišči** in 51 povezavami (točki 3 in 4);
- G25 in G24 sta lokalno minimalna (točka 4).

Najmanjši najdeni protiprimer G24 (24 vozlišč, 51 povezav) v zapisu graph6:

```
W~`EEQMg@?C?_CgFG?A??O?A??e?@q??@???K??B??BM??B
```

Podrobnosti so v poročilu [`porocilo/porocilo.pdf`](porocilo/porocilo.pdf).

## Struktura repozitorija

| Mapa ali datoteka | Vsebina |
|---|---|
| `koda.ipynb` | skupni zvezek: osnovne funkcije in točke 1–4 |
| `skripte/` | skripte za dolge zagone (točki 3 in 4) |
| `rezultati/` | izpisi vseh zagonov in povzetki |
| `porocilo/` | poročilo (LaTeX in PDF) |
| `opis_projekta.pdf` | opis projekta |

Skripte:

| Skripta | Točka | Kaj naredi |
|---|---|---|
| `gadgeti_g25.py` | 3 | razstavi G25 na K4 in gradnike, izračuna profile |
| `gadgeti_profili.py` | 3 | vsi majhni gradniki, profili in dominacija |
| `prisilni_gadgeti.py` | 3 | iskanje prisilnih gradnikov z danim številom notranjih vozlišč |
| `zamenjave_g25.py` | 3 | zamenjava gradnikov v G25 z manjšimi (nov protiprimer s 24 vozlišči) |
| `krcenje.py` | 4 | krčenje protiprimerov (požrešno, naključno, lokalni in inkluzijski minimumi) |
| `slabe_okolice.py` | 1 | najmanjše število slabih okolic pri treh barvah |

Celice 3a–3c v `koda.ipynb` so prvi osnutek točke 3; končna verzija so skripte v `skripte/`.

Povzetka rezultatov: `rezultati/povzetek_gadgeti.md` (točka 3) in `rezultati/povzetek_krcenje.md` (točka 4).

## Namestitev

Uporabljamo SageMath v okolju conda (na Windows v WSL/Ubuntu):

```bash
conda create -n sage -c conda-forge sage
conda activate sage
pip install python-sat
```

Za točko 2 potrebujemo še generator `plantri` (prevedemo iz izvorne kode, https://users.cecs.anu.edu.au/~bdm/plantri/):

```bash
make plantri
cp plantri $CONDA_PREFIX/bin/
```

Generator `geng` (nauty) je že vključen v Sage.

## Zagon

Točki 1 in 2 poganjamo v zvezku `koda.ipynb` (jedro Sage). Skripte poganjamo iz mape projekta v okolju `sage`:

```bash
python skripte/krcenje.py G25 --nacin lokalni          # točka 4
python skripte/gadgeti_profili.py 2 6                  # točka 3
python skripte/zamenjave_g25.py                        # točka 3
python skripte/slabe_okolice.py
```

Vse možnosti so opisane na začetku vsake skripte. Nekateri zagoni trajajo več ur (točka 2 skupaj okoli 33 ur, zato smo jo razdelili na 5 delov), zato jih poženemo v ozadju z `nohup`.

## Uporaba umetne inteligence

Pri delu smo uporabljali AI asistenta Claude in ChatGPT (podrobneje v poročilu).
