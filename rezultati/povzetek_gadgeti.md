# Točka 3: prisilni gadgeti — povzetek rezultatov za poročilo

Skripte so v mapi `skripte/`, surovi izpisi v `rezultati/`. Vse skripte se poganjajo
iz mape projekta v okolju `sage` (npr. `python skripte/gadgeti_g25.py`).

| Korak | Skripta | Izpis |
|---|---|---|
| 1. Razstavitev G25 | `gadgeti_g25.py` | `gadgeti_G25_razstavitev.txt` |
| 2. Vsi majhni gadgeti in profili | `gadgeti_profili.py` | `gadgeti_profili_t2.txt`, `gadgeti_profili_t3.txt`, `gadgeti_t2.txt`, `gadgeti_t3.txt` |
| 3. Zamenjave gadgetov v G25 in G24 | `zamenjave_g25.py` | `zamenjave_G25.txt`, `zamenjave_G24.txt` |
| 3b. Krčenje grafov s 24 vozlišči | `krcenje.py` (točka 4) | `krcenje_G24_m54.txt`, `krcenje_G24_m55.txt` |
| 4. Najmanjši prisilni gadget | `prisilni_gadgeti.py` | `prisilni_7_0.txt`, `prisilni_7_1.txt`, `prisilni_7_2.txt` |

## Pojmi (potrebni za razumevanje rezultatov)

- **Gadget**: graf H s priključki T (2 ali 3 vozlišča), ki ga pripnemo na povezavo
  (|T| = 2) ali na trikotno lice (|T| = 3) osnove K4. Notranja vozlišča gadgeta so
  sosednja le med seboj in s priključki.
- **Prisilni gadget po navodilih** (definicija iz opisa projekta): ne obstaja 3-barvanje
  H s c(x) = c(y), pri katerem ima vsako notranje vozlišče edinstveno barvo v N[v],
  v N_H[x] in v N_H[y] pa se neka barva pojavi največ enkrat.
- **Profil gadgeta** (naša ideja): množica vseh parov (barve priključkov, prispevki),
  ki jih dopušča kako barvanje notranjih vozlišč, pri katerem so vsa notranja vozlišča
  dobra. Prispevek pove, koliko notranjih sosedov vsakega priključka ima posamezno
  barvo (štejemo do 2, ker za pogoj "natanko enkrat" 2 in več pomenita isto).
  Profil je vse, kar gadget "sporoči" preostanku grafa.
- **Sestava na K4**: iz profilov vseh gadgetov za vsako od 14 barvanj K4 (do
  preimenovanja barv) natančno izračunamo, ali se razširi na brezkonfliktno
  3-barvanje celega grafa (dinamično programiranje po gadgetih). To je veliko hitreje
  kot SAT na celem grafu in hkrati pove, *zakaj* graf potrebuje 4 barve.
- **Dominacija**: gadget A dominira gadget B, če A nima več notranjih vozlišč in je
  profil A (v neki postavitvi priključkov) podmnožica profila B. Potem je A v vsakem
  grafu vsaj tako "močan" kot B, zato B pri iskanju ne potrebujemo.

## Rezultati

### 1. Zgradba G25 in zakaj potrebuje 4 barve (NUJNO v poročilo)

G25 = K4 na vozliščih {0, 1, 2, 3} in pet gadgetov:

| Gadget | Notranjih | Priključki | Prisilen po navodilih | Potreben |
|---|---|---|---|---|
| 1 | 5 | 0, 1 | ne | da |
| 2 | 5 | 0, 2 | ne | da |
| 3 | 5 | 0, 1 | ne | da |
| 4 | 4 | 1, 3 (4-cikel iz članka) | ne | da |
| 5 | 2 | 1, 2, 3 | – | da |

Na povezave 0–3, 1–2 in 2–3 ni pripet noben gadget. G25 vsebuje pet podgrafov K4;
za osnovo je izbran tisti, pri katerem so preostale komponente najmanjše.

**Ugotovitve:**
- **Noben gadget v G25 ni prisilen po definiciji iz navodil**, tudi par gadgetov 1 in 3
  na povezavi 0–1 skupaj ne. G25 torej ni zgrajen po konstrukciji s prisilnimi gadgeti.
- G25 potrebuje 4 barve, ker gadgeti delujejo **skupaj z barvami osnove K4** (ves K4
  je v zaprti okolici vsakega svojega vozlišča in vedno doda vsaj eno ponovljeno barvo).
  Nekateri gadgeti uničijo celo barvanja, pri katerih je njihova lastna povezava
  pravilno pobarvana (npr. gadget 2 uniči barvanje K4 (0, 1, 1, 0), kjer imata
  vozlišči 0 in 2 različni barvi).
- **Vsak od petih gadgetov je potreben**: brez kateregakoli graf postane brezkonfliktno
  3-obarvljiv. Skripta za vsak gadget izpiše barvanja K4, ki jih uniči le on.
- Definicija prisilnega gadgeta je torej zadosten, ne pa nujen pogoj za χ_iCFc = 4.

### 2. Vsi majhni gadgeti (NUJNO: tabela)

Pregledani so vsi gadgeti (do izomorfizma, ki ohrani priključke), pri katerih je K4 s
pripetim gadgetom ravninski. Generator: `geng -c n 0:3n-6` (vsi povezani grafi z največ
3n − 6 povezavami), nato test ravninskosti in vse izbire priključkov.

Dvopriključni gadgeti:

| Notranjih | Gadgetov | Različnih profilov | Nedominiranih (skupaj) | Prisilnih po navodilih |
|---|---|---|---|---|
| 1 | 1 | 1 | 1 | 0 |
| 2 | 4 | 4 | 4 | 0 |
| 3 | 26 | 22 | 17 | 0 |
| 4 | 238 | 157 | 95 | 0 |
| 5 | 2833 | 1514 | 744 | 0 |
| 6 | 41709 | 18240 | 7008 | 0 |

Tripriključni gadgeti:

| Notranjih | Gadgetov | Različnih profilov | Nedominiranih (skupaj) |
|---|---|---|---|
| 1 | 1 | 1 | 1 |
| 2 | 5 | 5 | 5 |
| 3 | 51 | 48 | 42 |
| 4 | 646 | 561 | 437 |
| 5 | 10077 | 8163 | 5719 |

- Čas: dvopriključni do 6 notranjih 485 s, tripriključni do 5 notranjih 331 s.
- Gadgeti 1, 2 in 5 iz G25 so sami med nedominiranimi (do izomorfizma). Gadgeta 3 in 4
  pa dominira drug gadget enake velikosti (graph6 zapisi so v izpisih), torej bi ju
  lahko zamenjali z vsaj tako močnima gadgetoma.

### 3. Zamenjave gadgetov v G25: NOV PROTIPRIMER S 24 VOZLIŠČI (NUJNO, glavni rezultat)

Iz G25 smo odstranili vsako neprazno podmnožico R njegovih petih gadgetov (31 možnosti)
in namesto njih dodali en nedominiran gadget (dvopriključni do 6, tripriključni do 5
notranjih vozlišč) z manj notranjimi vozlišči, kot jih imajo gadgeti iz R skupaj, na
katerokoli povezavo ali lice K4 v vsaki orientaciji (221 352 postavitev za vsak R).
Čas: 6312 s (računalnik je vmes zaspal, zato je čas le približen).

- Zamenjava enega samega gadgeta z manjšim ne da protiprimera.
- **Gadgeta 4 (4 notranja, na 1–3) in 5 (2 notranji, na licu 1, 2, 3) skupaj lahko
  zamenjamo z enim tripriključnim gadgetom s 5 notranjimi vozlišči na licu {1, 2, 3}.**
  Tako dobimo **ravninska grafa s 24 vozlišči, ki potrebujeta 4 barve**, torej
  protiprimera, manjša od G25 iz navodil. Najdena sta dva (različna nova gadgeta):

| n | m | graph6 |
|---|---|---|
| 24 | 54 | `W~`EERMg@?C?_CgFW?A??o?A??e?@q??@???K??B??BM??B` |
| 24 | 55 | `W~`EERMg@?C?_CgFW?A??o?A??e?@q??@_??K??B_??k??L` |

Zgradba (K4 = {0, 1, 2, 3}): gadgeti 1, 2, 3 iz G25 (vozlišča 4–18) in nov gadget
(vozlišča 19–23) na licu {1, 2, 3}:
- graf z m = 54: povezave gadgeta (1,19), (1,20), (1,22), (1,23), (2,21), (2,22),
  (2,23), (3,21), (3,23), (19,22), (20,22), (21,23), (22,23);
- graf z m = 55: (1,19), (1,20), (1,22), (1,23), (2,20), (2,21), (2,22), (2,23),
  (3,21), (3,22), (19,23), (20,23), (21,22), (22,23).

Preverjanje: (1) sestava profilov, (2) SAT (Glucose) na celem grafu in test
ravninskosti v Sage, (3) neodvisno še z drugim SAT reševalnikom (lasten DPLL) in testom
ravninskosti iz knjižnice networkx. Vse tri metode se ujemajo.

**Krčenje (skripta `krcenje.py` iz točke 4, način lokalni)** na obeh grafih s 24
vozlišči (izpisa `krcenje_G24_m54.txt`, `krcenje_G24_m55.txt`): oba se skrčita na
minimalna grafa s **24 vozlišči in 51 povezavami** (popolno=True; nobenega vozlišča ali
povezave ni mogoče več odstraniti, ne da bi graf postal brezkonfliktno 3-obarvljiv).
Za primerjavo: G25 se skrči na 25 vozlišč in 52 povezav.

Natančna graph6 zapisa skrčenih grafov sta v vrsticah `MINIMUM 1` obeh izpisov.
**Skrčena grafa sta izomorfna** (preverjeno s Sage `is_isomorphic`): obe poti vodita do
istega minimalnega protiprimera s 24 vozlišči in 51 povezavami.

**Ponovitev zamenjav na grafu s 24 vozlišči** (m = 54; izpis `zamenjave_G24.txt`,
čas 2885 s): ne najde ničesar. Z zamenjavo katerihkoli gadgetov tega grafa z enim manjšim
nedominiranim gadgetom (do 6 oz. 5 notranjih vozlišč) grafa s 23 vozlišči ne dobimo.

**Povzetek glavnega rezultata:** najmanjši znani protiprimer smo zmanjšali s 25 na
**24 vozlišč (51 povezav)**. Graf je minimalen glede na odstranjevanje vozlišč in povezav.

### 4. Najmanjši prisilni gadget po navodilih (NUJNO)

| Notranjih | Pregledano | Prisilnih |
|---|---|---|
| ≤ 6 | vsi gadgeti iz koraka 2 | 0 |
| 7 | 223 190 grafov z 9 vozlišči (vsi pari priključkov), 3 vzporedni deli | 0 |
| 8 | – | dvojni gadget iz [4] je prisilen |

**Sklep: najmanjši dvopriključni prisilni gadget ima natanko 8 notranjih vozlišč**
(dvojni gadget iz članka je eden od najmanjših). Konstrukcija, ki pripne prisilni
gadget na vseh 6 povezav K4, zato ne more imeti manj kot 4 + 6 · 8 = 52 vozlišč.

**Liha kolesa in druge osnove.** Navodila predlagajo tudi pripenjanje na liha kolesa.
Konstrukcija iz članka dokaže χ_iCFc = 4 tako, da prisilni gadgeti vsilijo pravilno
barvanje povezav, na katere so pripeti; te povezave morajo zato tvoriti graf s
kromatičnim številom 4. Tak graf
ima vsaj 4 vozlišča in vsaj 6 povezav, zato ima vsaka taka konstrukcija vsaj
4 + 6 · 8 = 52 vozlišč, in K4 je najboljša osnova. Liho kolo W5 (6 vozlišč, 10 povezav)
bi dalo 6 + 10 · 8 = 86 vozlišč, večja kolesa še več. Gadgeti s 4 ali več priključki
na K4 ne pridejo v poštev, ker so vsa lica K4 trikotniki.

Protiprimeri z manj kot 52 vozlišči (G25 in naš graf s 24 vozlišči) torej nujno
uporabljajo gadgete, ki sami po sebi niso prisilni in delujejo le skupaj.

Gadgetov z 8 notranjimi vozlišči nismo pregledali v celoti (11,7 milijona grafov z
10 vozlišči, ocena okoli 100 ur procesorskega časa).

## Preverjanje pravilnosti (NUJNO, navodila to zahtevajo)

- Sestava profilov in SAT na celem grafu se ujemata za G25 in za vseh 5 grafov
  G25 brez enega gadgeta; barvanja iz SAT so preverjena še z neodvisno preprosto
  funkcijo `je_cf`.
- Hitri (numpy) izračun profila se ujema z izčrpnim izračunom iz koraka 1 na vseh
  petih gadgetih G25.
- Prisilnost po navodilih: profil in SAT (isto kodiranje kot `je_prisilni_gadget` v
  `koda.ipynb`) se ujemata na vseh 44 811 dvopriključnih gadgetih do 6 notranjih
  vozlišč.
- `prisilni_gadgeti.py`: ob vsakem zagonu preveri, da je dvojni gadget prisilen po
  obeh metodah; numpy in SAT se ujemata na vseh 8920 parih priključkov v grafih s 6
  in 7 vozlišči; en sam 4-cikel iz članka ni prisilen.
- Vsak kandidat v koraku 3 se preveri s testom ravninskosti in s SAT na celem grafu.

## Uporaba AI

Pri točki 3 je bil uporabljen AI asistent Claude (Anthropic) za načrtovanje pristopa
(ideja profilov in dominacije), pisanje in testiranje skript ter pripravo tega
povzetka. Vse skripte smo pognali sami lokalno, rezultate pa preverili z več
neodvisnimi metodami (zgoraj).
