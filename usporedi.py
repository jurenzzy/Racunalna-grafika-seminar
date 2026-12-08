#!/usr/bin/env python3
"""
usporedi.py - alat za usporedbu parova slika s isključenim i uključenim DLSS-om 5.

Seminarski rad "DLSS 5: principi, primjena i ograničenja generativnog neuralnog
renderinga" (J. Martinić, L. Nedoklan, FESB, 2026.)

Alat ne ocjenjuje koja je slika "bolja" (za DLSS 5 ne postoji referentna slika),
nego mjeri KOLIKO se i GDJE slika promijenila. Računa tri metrike:
  PSNR      - koliko se slika ukupno promijenila (veći = sličnije),
  SSIM      - koliko su se promijenili oblici i sitni detalji (1 = isto),
  delta_Y   - je li slika postala svjetlija (+) ili tamnija (-), u postocima.

Primjeri:
  # jedan par
  python usporedi.py par --off off.png --on on.png --izlaz rezultati/

  # jedan par s označenim područjima (x,y,širina,visina u pikselima)
  python usporedi.py par --off off.png --on on.png --izlaz rezultati/ \
      --podrucje lik:820,240,200,260 --podrucje okolis:0,0,1920,300

  # svi parovi u mapi: ime_off.png i ime_on.png (+ ime_off2.png za kontrolu),
  # opcionalno podrucja.csv sa stupcima par,podrucje,x,y,w,h
  python usporedi.py mapa --ulaz parovi/ --izlaz rezultati/
"""

import argparse
import csv
import glob
import os
import sys

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from skimage.metrics import structural_similarity

PRAG_POMAKA_PX = 0.5  # veći pomak između slika znači da se kamera pomaknula


# ----------------------------------------------------------------------------
# Učitavanje i priprema para
# ----------------------------------------------------------------------------
def ucitaj(putanja):
    """Učitava sliku kao RGB float32 u rasponu [0, 1]."""
    img = cv2.imread(putanja, cv2.IMREAD_COLOR)
    if img is None:
        sys.exit(f"Ne mogu učitati sliku: {putanja}")
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0


def svjetlina(rgb):
    """Svjetlina piksela (standardni težinski zbroj R, G i B)."""
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)


def izjednaci_velicinu(a, b):
    """Ako slike nisu iste veličine, obje se svode na manju."""
    if a.shape == b.shape:
        return a, b
    h, w = min(a.shape[0], b.shape[0]), min(a.shape[1], b.shape[1])
    return (cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA),
            cv2.resize(b, (w, h), interpolation=cv2.INTER_AREA))


def provjeri_poravnanje(a, b):
    """Procjena pomaka između slika u pikselima (je li se kamera pomaknula)."""
    ya, yb = svjetlina(a), svjetlina(b)
    prozor = cv2.createHanningWindow(ya.shape[::-1], cv2.CV_32F)
    (dx, dy), _ = cv2.phaseCorrelate(ya, yb, prozor)
    return float(dx), float(dy)


# ----------------------------------------------------------------------------
# Tri metrike
# ----------------------------------------------------------------------------
def metrike(a, b, karta_ssim, maska):
    """PSNR, SSIM i promjena svjetline između a (DLSS 5 isklj.) i b (uklj.)."""
    mse = float(np.mean(((a - b) ** 2)[maska]))
    psnr = float("inf") if mse == 0 else 10.0 * np.log10(1.0 / mse)
    ssim = float(karta_ssim[maska].mean())
    delta_y = 100.0 * float(svjetlina(b)[maska].mean() - svjetlina(a)[maska].mean())
    return {"PSNR_dB": round(psnr, 2), "SSIM": round(ssim, 3), "delta_Y_posto": round(delta_y, 2)}


def karta_ssim_za(a, b):
    """SSIM se računa u malim prozorima, pa daje i kartu: gdje se slika promijenila."""
    _, karta = structural_similarity(a, b, channel_axis=2, data_range=1.0,
                                     gaussian_weights=True, sigma=1.5,
                                     use_sample_covariance=False, full=True)
    return karta.mean(axis=2)


# ----------------------------------------------------------------------------
# Slika s kartama za rad
# ----------------------------------------------------------------------------
def spremi_karte(ime, a, b, karta_ssim, izlaz, podrucja, oznake):
    razlika = np.abs(a - b).mean(axis=2)
    fig, osi = plt.subplots(2, 2, figsize=(11, 6.6))
    prikazi = [
        (a, oznake[0], None),
        (b, oznake[1], None),
        (razlika, "Razlika slika (svjetlije = veća promjena)", max(1e-6, np.percentile(razlika, 99.5))),
        (1 - karta_ssim, "1 − SSIM (gdje su se promijenili detalji)", 1.0),
    ]
    for os_, (slika, naslov, vmax) in zip(osi.flat, prikazi):
        if vmax is None:
            os_.imshow(np.clip(slika, 0, 1))
        else:
            h = os_.imshow(slika, cmap="inferno", vmin=0, vmax=vmax)
            fig.colorbar(h, ax=os_, fraction=0.035)
        for naziv, (x, y, w, hh) in podrucja:
            os_.add_patch(plt.Rectangle((x, y), w, hh, fill=False, ec="lime", lw=1.2))
            os_.text(x + 3, y + 3, naziv, color="lime", fontsize=9, va="top")
        os_.set_title(naslov, fontsize=11)
        os_.axis("off")
    fig.tight_layout()
    putanja = os.path.join(izlaz, f"{ime}_karte.png")
    fig.savefig(putanja, dpi=150)
    plt.close(fig)
    return putanja


# ----------------------------------------------------------------------------
# Obrada para i naredbe
# ----------------------------------------------------------------------------
def obradi_par(ime, put_off, put_on, izlaz, podrucja,
               oznake=("DLSS 5 isključen", "DLSS 5 uključen")):
    a, b = izjednaci_velicinu(ucitaj(put_off), ucitaj(put_on))
    dx, dy = provjeri_poravnanje(a, b)
    napomena = ""
    if max(abs(dx), abs(dy)) > PRAG_POMAKA_PX:
        napomena = f"slike pomaknute za ({dx:.1f}, {dy:.1f}) px"
        print(f"UPOZORENJE [{ime}]: {napomena}; rezultati nisu pouzdani.")

    karta = karta_ssim_za(a, b)
    redovi = []
    for naziv, rect in [("cijela_slika", None)] + list(podrucja):
        maska = np.ones(a.shape[:2], dtype=bool)
        if rect is not None:
            x, y, w, h = rect
            maska[:] = False
            maska[y:y + h, x:x + w] = True
        redovi.append({"par": ime, "podrucje": naziv, **metrike(a, b, karta, maska),
                       "napomena": napomena})
    spremi_karte(ime, a, b, karta, izlaz, podrucja, oznake)
    return redovi


def zapisi_csv(redovi, putanja):
    with open(putanja, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(redovi[0].keys()))
        w.writeheader()
        w.writerows(redovi)
    print(f"Rezultati zapisani u {putanja}")


def parsiraj_podrucja(lista):
    rez = []
    for p in lista or []:
        naziv, vrijednosti = p.split(":")
        rez.append((naziv, tuple(int(v) for v in vrijednosti.split(","))))
    return rez


def ispisi(redovi):
    for r in redovi:
        print(f"{r['par']:>18} {r['podrucje']:>14}: PSNR {r['PSNR_dB']} dB, "
              f"SSIM {r['SSIM']}, ΔY {r['delta_Y_posto']} %")


def naredba_par(args):
    os.makedirs(args.izlaz, exist_ok=True)
    ime = args.ime or os.path.splitext(os.path.basename(args.off))[0].replace("_off", "")
    redovi = obradi_par(ime, args.off, args.on, args.izlaz,
                        parsiraj_podrucja(args.podrucje), tuple(args.oznake.split(",")))
    zapisi_csv(redovi, os.path.join(args.izlaz, f"{ime}_metrike.csv"))
    ispisi(redovi)


def naredba_mapa(args):
    os.makedirs(args.izlaz, exist_ok=True)
    podrucja_po_paru = {}
    csv_podrucja = os.path.join(args.ulaz, "podrucja.csv")
    if os.path.exists(csv_podrucja):  # stupci: par,podrucje,x,y,w,h
        with open(csv_podrucja, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                podrucja_po_paru.setdefault(r["par"], []).append(
                    (r["podrucje"], (int(r["x"]), int(r["y"]), int(r["w"]), int(r["h"]))))
    svi = []
    for put_off in sorted(glob.glob(os.path.join(args.ulaz, "*_off.*"))):  # ne hvata *_off2
        osnova, ext = os.path.splitext(put_off)
        put_on = osnova[:-4] + "_on" + ext
        if not os.path.exists(put_on):
            print(f"Preskačem {put_off}: nema para {put_on}")
            continue
        ime = os.path.basename(osnova[:-4])
        podrucja = podrucja_po_paru.get(ime, [])
        svi += obradi_par(ime, put_off, put_on, args.izlaz, podrucja)
        # kontrolni par: dvije snimke s isključenim DLSS-om 5 (koliko se slika mijenja sama od sebe)
        put_off2 = osnova[:-4] + "_off2" + ext
        if os.path.exists(put_off2):
            svi += obradi_par(ime + "_kontrola", put_off, put_off2, args.izlaz, podrucja)
    if not svi:
        sys.exit("Nije pronađen nijedan par (očekuju se datoteke ime_off.png i ime_on.png).")
    zapisi_csv(svi, os.path.join(args.izlaz, "metrike_svi_parovi.csv"))
    ispisi(svi)


def main():
    p = argparse.ArgumentParser(description="Usporedba parova slika DLSS 5 isključen/uključen")
    sub = p.add_subparsers(dest="naredba", required=True)

    a = sub.add_parser("par", help="jedan par slika")
    a.add_argument("--off", required=True, help="slika s isključenim DLSS-om 5")
    a.add_argument("--on", required=True, help="slika s uključenim DLSS-om 5")
    a.add_argument("--izlaz", default="rezultati")
    a.add_argument("--ime", help="naziv para u rezultatima")
    a.add_argument("--podrucje", action="append", help="naziv:x,y,w,h (može više puta)")
    a.add_argument("--oznake", default="DLSS 5 isključen,DLSS 5 uključen",
                   help="naslovi prve i druge slike na kartama, odvojeni zarezom")
    a.set_defaults(fn=naredba_par)

    m = sub.add_parser("mapa", help="svi parovi ime_off/ime_on u mapi")
    m.add_argument("--ulaz", required=True)
    m.add_argument("--izlaz", default="rezultati")
    m.set_defaults(fn=naredba_mapa)

    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
