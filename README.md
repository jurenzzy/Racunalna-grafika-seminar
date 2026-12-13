# DLSS 5: usporedba slika

Python tool for comparing game screenshots with and without NVIDIA DLSS 5. Attachment to a
Computer Graphics seminar paper (FESB, University of Split).

Prilog seminarskom radu „DLSS 5: principi, primjena i ograničenja generativnog neuralnog
renderinga” (J. Martinić, L. Nedoklan), kolegij Računalna grafika, FESB, Sveučilište u
Splitu, 2026.

Alat uspoređuje dvije snimke iste scene, jednu s isključenim i jednu s uključenim
DLSS-om 5, i pokazuje koliko se i gdje slika promijenila.

## Sadržaj

| Datoteka | Opis |
|---|---|
| `usporedi.py` | alat za usporedbu parova slika |
| `demo_sinteticki_par.py` | umjetni par slika za provjeru alata (nije DLSS 5) |
| `requirements.txt` | potrebne Python knjižnice |
| `rezultati/javni_nba2k27/` | metrike za tri službena para iz igre NBA 2K27 i označena područja |
| `rezultati/hogwarts_legacy/` | metrike za vlastite snimke iz igre Hogwarts Legacy (nakon poravnanja) i označena područja |
| `upute_za_snimanje.md` | kako su snimljeni vlastiti parovi u igri Hogwarts Legacy |
| `primjer/demo_karte.png` | rezultat alata na umjetnom paru |

Izvorne slike iz NBA 2K27 nisu uključene jer pripadaju NVIDIA-i. Preuzete su iz
[NVIDIA-ina članka o DLSS-u 5](https://www.nvidia.com/en-us/geforce/news/dlss-5-3d-guided-neural-rendering/).

## Instalacija

```
pip install -r requirements.txt
```

## Upotreba

```
# jedan par, s označenim područjima (x,y,širina,visina)
python usporedi.py par --off 01_off.png --on 01_on.png --izlaz rezultati/ --podrucje lice:820,240,200,260

# svi parovi u mapi (ime_off.png, ime_on.png, po želji ime_off2.png i podrucja.csv)
python usporedi.py mapa --ulaz parovi/ --izlaz rezultati/

# ako se kamera između snimki pomaknula: druga slika se poravnava prema prvoj
python usporedi.py mapa --ulaz parovi/ --izlaz rezultati/ --poravnaj

# umjetni par za provjeru alata
python demo_sinteticki_par.py --izlaz demo/
```

## Što alat računa

Za cijelu sliku i za svako označeno područje tri metrike:

- **PSNR** (dB): koliko se slika ukupno promijenila; veća vrijednost znači sličnije slike.
- **SSIM**: jesu li se promijenili oblici i sitni detalji; 1 znači jednako.
- **ΔY** (%): je li slika postala svjetlija (+) ili tamnija (−).

Za svaki par sprema tablicu (CSV) i sliku s kartom razlike i kartom SSIM-a. Prije
mjerenja provjerava jesu li slike poravnate, odnosno nije li se kamera pomaknula.
Kontrolni par (`ime_off.png` i `ime_off2.png`, obje bez DLSS-a 5) pokazuje koliko se
slike razlikuju i bez DLSS-a 5.

Ako se kamera između snimki pomaknula (npr. kad se DLSS 5 uključuje kroz izbornik
igre), opcija `--poravnaj` drugu sliku poravnava prema prvoj: na objema slikama traži
iste točke i drugu sliku transformira tako da se poklope. Svako područje poravnava se
posebno. Područje nazvano `sucelje` (npr. HUD igre ili brojač FPS-a) izostavlja se iz
svih mjerenja. Pomaknuti likovi, lišće i voda i nakon poravnanja ostaju kao razlika.
