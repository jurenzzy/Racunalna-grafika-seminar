# Upute za snimanje parova slika s DLSS-om 5

Hvala što pomažeš! Trebamo **parove snimki zaslona iste scene** iz igre
**Hogwarts Legacy**: jednu s isključenim i jednu s uključenim DLSS-om 5. Sve skupa
traje oko sat vremena. Ništa ne treba instalirati osim igre i najnovijeg upravljačkog
programa.

# 1. Priprema (jednom)

1. **Upravljački program.** U aplikaciji NVIDIA App (ili na nvidia.com) instaliraj
   najnoviji Game Ready driver. Treba biti **621.14 ili noviji**.
2. **Igra.** Ažuriraj Hogwarts Legacy (Steam ili Epic) na najnoviju inačicu. DLSS 5
   dodan je u ažuriranju od 5. studenoga 2026. i radi samo na karticama RTX serije 50.
3. **Windows.** Isključi HDR (Postavke → Sustav → Zaslon → HDR: isključeno),
   jer se snimke s HDR-om ne spremaju kao obične PNG slike.

# 2. Postavke grafike u igri

Otvori **Esc → Postavke → Grafika** (Settings → Graphics) i postavi:

| Postavka | Vrijednost |
|---|---|
| Način prikaza | **Prozor bez okvira** (borderless) |
| Razlučivost | **1920 × 1080** |
| Kvaliteta | najviša koju kartica podnosi (High ili Ultra) |
| Ray tracing | uključeno, ako kartica podnosi |
| Upscale Type | **NVIDIA DLSS** (način **Quality** ili **DLAA**) |
| Generiranje slika (Frame Generation) | **isključeno** |
| **Neural Rendering** (to je DLSS 5) | za sada isključeno |

Ako igra uz Neural Rendering nudi i izbor načina (npr. Standard, Natural, Cinematic),
ostavi zadani i zapiši koji je. U postavkama sučelja (Interface ili HUD) isključi
prikaz sučelja na zaslonu ako se može. Zapiši koje si postavke odabrao (vidi točku 6).

**Provjera:** stani negdje u dvorcu, uključi **Neural Rendering**, zatvori izbornik
i pogledaj sliku. Moraju se vidljivo promijeniti svjetlo, sjene i površine (kamen,
drvo). Na likovima je promjena mala, jer je igra tako podešena, i to je u redu.
Ako igra nakon promjene traži **ponovno pokretanje** ili se ništa ne mijenja, javi
nam prije nego kreneš snimati.

# 3. Kako snimiti jedan par

Najvažnije je da se **između snimki ništa ne pomakne**: ni kamera, ni lik, ni
objekti. Zato biraj mirne scene bez ljudi koji hodaju, a dok snimaš scenu **ne diraj
miš ni tipke za kretanje**. Dok je izbornik otvoren, igra je pauzirana.

Za svaku scenu:

1. Namjesti kadar i pusti da lik stoji mirno. Neural Rendering je **isključen**.
2. Otvori i zatvori izbornik (Esc, Esc), pričekaj **3 sekunde** i snimi zaslon
   tipkama **Win + PrtScn** → to je slika **off**.
3. Ponovno otvori i zatvori izbornik **bez ikakve promjene**, pričekaj 3 sekunde i
   snimi → slika **off2** (kontrola: tako vidimo koliko se slika mijenja i kad se
   ništa ne mijenja).
4. Otvori **Postavke → Grafika**, uključi **Neural Rendering**, zatvori izbornik,
   pričekaj 3 sekunde i snimi → slika **on**.
5. Vrati Neural Rendering na isključeno prije sljedeće scene.

**Savjet:** igra ima **Photo Mode** (Esc → Enter Photo Mode), u kojem se scena
potpuno zaustavi i sučelje nestane. Ako se iz Photo Modea mogu otvoriti postavke
grafike, a kamera ostane na istom mjestu, snimaj tako jer je još bolje. Zapiši koji
si način koristio.

Windows sprema snimke u **Slike → Snimke zaslona** (Pictures\\Screenshots) kao PNG.
Nakon svake scene preimenuj tri nove datoteke ovako:

```
01_lik_izbliza_off.png
01_lik_izbliza_off2.png
01_lik_izbliza_on.png
```

**Ne pretvaraj slike u JPG** i ne šalji ih preko WhatsAppa ili Messengera, jer to
kvari kvalitetu.

# 4. Koje scene

Dovoljno je **8 do 10 scena**, što raznovrsnijih:

| Br. | Scena | Zašto |
|---|---|---|
| 01 | lik izbliza, lice u kadru | lica i koža |
| 02 | lik u okolišu, izdaleka | lik i okoliš u istom kadru |
| 03 | hodnik dvorca s bakljama ili svijećama | umjetno svjetlo i sjene |
| 04 | knjižnica ili Velika dvorana | puno sitnih detalja |
| 05 | kameni zid ili pod izbliza | materijali |
| 06 | dvorac izvana po danu | okoliš i nebo |
| 07 | jezero ili druga voda | odrazi |
| 08 | šuma ili trava | vegetacija i sjene |
| 09 | Hogsmeade u sumrak ili noću | promjena tona |

# 5. Performanse (5 minuta)

Uključi prikaz broja slika u sekundi (u NVIDIA App: **Alt + R**). Prošetaj istim
putem oko 30 sekundi s isključenim, pa s uključenim Neural Renderingom, i zapiši
**prosječan FPS** za oba slučaja (može i okvirno).

# 6. Što nam poslati

Jednu mapu (zipanu) preko Google Drivea, WeTransfera ili sličnog, u kojoj su:

- sve slike `*_off.png`, `*_off2.png`, `*_on.png`,
- datoteka `podaci.txt` u koju upišeš:
  - model grafičke kartice (RTX 5060 Ti, 8 ili 16 GB),
  - procesor i RAM,
  - inačicu upravljačkog programa (NVIDIA App → Upravljački programi),
  - razlučivost i postavke iz točke 2 (i način Neural Renderinga, ako postoji),
  - jesi li snimao preko izbornika ili u Photo Modeu,
  - FPS iz točke 5,
  - sve što je bilo čudno.

Hvala!
