# Upute za snimanje parova slika s DLSS-om 5

Hvala što pomažeš! Trebamo **parove snimki zaslona iste scene**: jednu s
isključenim i jednu s uključenim DLSS-om 5. Sve skupa traje oko sat vremena.
Ništa ne treba instalirati osim igre i najnovijeg upravljačkog programa.

# 1. Priprema (jednom)

1. **Upravljački program.** U aplikaciji NVIDIA App (ili na nvidia.com) instaliraj
   najnoviji Game Ready driver. Treba biti **621.14 ili noviji**.
2. **Igra.** DLSS 5 trenutno (prosinac 2026.) postoji samo u ovim igrama:

   | Igra | Cijena |
   |---|---|
   | **War Thunder** (preporuka) | besplatna |
   | Where Winds Meet | besplatna |
   | Hogwarts Legacy | plaća se |
   | NBA 2K27 | plaća se |

   Igre poput Valoranta, CS2 ili Fortnitea **nemaju** DLSS 5. Instaliraj **War
   Thunder** (Steam ili službeni launcher). Ako launcher nudi izbor, odaberi **puni
   klijent s teksturama visoke kvalitete**. Upute ispod pisane su za War Thunder; u
   drugoj igri opcija se zove slično (*DLSS Neural Rendering*), a DLSS 5 se
   obično uključuje i isključuje tipkom F9.
3. **Windows.** Isključi HDR (Postavke → Sustav → Zaslon → HDR: isključeno),
   jer se snimke s HDR-om ne spremaju kao obične PNG slike.

# 2. Postavke grafike u igri

U hangaru otvori **Postavke → Grafika** i postavi:

| Postavka | Vrijednost |
|---|---|
| Način prikaza | **Prozor bez okvira** (borderless) |
| Razlučivost | **1920 × 1080** |
| Kvaliteta | najviša koju kartica podnosi (Movie/Max) |
| Ray tracing | uključeno, ako postoji |
| Kartica **DLSS**: antialiasing | DLSS (način **Quality** ili **DLAA**) |
| Generiranje slika (Frame Generation) | **isključeno** |
| **Neural Rendering** (to je DLSS 5) | uključeno |

Zapiši točno koje si postavke odabrao (vidi točku 6).

**Provjera:** u probnoj vožnji pritisni **F9**. Slika se mora vidljivo promijeniti
(svjetlo, sjene, boje). Ako se ništa ne mijenja, provjeri je li opcija *Neural
Rendering* uključena i može li se tipka F9 postaviti u *Postavke → Kontrole*.
Ako se i dalje ništa ne mijenja, javi nam prije nego kreneš snimati.

# 3. Kako snimiti jedan par

Najvažnije je da se **između dvije snimke ništa ne pomakne**: ni kamera, ni objekti.
Zato snimamo u **pauziranoj snimci bitke (replay) sa slobodnom kamerom**. Ako to ne
ide, može i u probnoj vožnji (*Test drive*) dok tenk miruje i ne diraš miš.

Za svaku scenu:

1. Namjesti kadar i **pauziraj**.
2. Provjeri da je DLSS 5 **isključen** (F9). Pričekaj 3 sekunde.
3. Snimi zaslon tipkama **Win + PrtScn** → to je slika **off**.
4. Ne diraj ništa, pričekaj 3 sekunde i snimi **još jednom** → slika **off2**
   (kontrola: tako vidimo koliko se slika mijenja i kad se ništa ne mijenja).
5. Pritisni **F9** (DLSS 5 uključen), pričekaj **3 sekunde**, snimi → slika **on**.
6. Pritisni F9 da opet isključiš DLSS 5.

Windows sprema snimke u **Slike → Snimke zaslona** (Pictures\\Screenshots) kao PNG.
Nakon svake scene preimenuj tri nove datoteke ovako:

```
01_tenk_izbliza_off.png
01_tenk_izbliza_off2.png
01_tenk_izbliza_on.png
```

**Ne pretvaraj slike u JPG** i ne šalji ih preko WhatsAppa ili Messengera, jer to
kvari kvalitetu.

# 4. Koje scene

Dovoljno je **8 do 10 scena**, što raznovrsnijih:

| Br. | Scena | Zašto |
|---|---|---|
| 01 | tenk izbliza, po danu | materijali, metal, blato |
| 02 | tenk izdaleka s okolišem | trava, drveće, teren |
| 03 | posada ili lik izbliza, ako se može vidjeti | lica i koža |
| 04 | voda ili brod | odrazi |
| 05 | avion na nebu | nebo, oblaci |
| 06 | sjena pod drvećem ili uz zgradu | sjene i okluzija |
| 07 | sumrak, kiša ili magla (ako postoji takva mapa) | promjena tona |
| 08 | unutrašnjost grada ili ruševine | puno sitnih detalja |

# 5. Performanse (5 minuta)

U probnoj vožnji uključi prikaz broja slika u sekundi (u NVIDIA App: **Alt + R**,
ili brojač FPS-a u postavkama igre). Vozi istim putem oko 30 sekundi s isključenim, pa
s uključenim DLSS-om 5, i zapiši **prosječan FPS** za oba slučaja (može i okvirno).

# 6. Što nam poslati

Jednu mapu (zipanu) preko Google Drivea, WeTransfera ili sličnog, u kojoj su:

- sve slike `*_off.png`, `*_off2.png`, `*_on.png`,
- datoteka `podaci.txt` u koju upišeš:
  - model grafičke kartice (RTX 5060 Ti, 8 ili 16 GB),
  - procesor i RAM,
  - inačicu upravljačkog programa (NVIDIA App → Upravljački programi),
  - razlučivost i postavke iz točke 2,
  - FPS iz točke 5,
  - sve što je bilo čudno (npr. F9 nije radio u nekoj sceni).

Hvala!
