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

  # ako se kamera između snimki pomaknula: druga slika se prije mjerenja poravnava
  # prema prvoj; područje nazvano "sucelje" (npr. HUD igre) izostavlja se iz mjerenja
  python usporedi.py mapa --ulaz parovi/ --izlaz rezultati/ --poravnaj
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


def poravnaj(a, b, maska_a, maska_b):
    """Poravnava sliku b prema slici a kad se kamera između snimki pomaknula.

    Na objema slikama traže se iste karakteristične točke (SIFT), a zatim se
    računa projektivna transformacija (homografija) koja točke iz b preslikava
    u točke iz a. Ako ona nije pouzdana, koristi se jednostavnija transformacija
    (pomak, zakret i povećanje). Točke se traže samo unutar maski (npr. samo na liku ili samo na
    okolišu), jer se lik i okoliš mogu pomaknuti različito.
    Vraća poravnatu sliku b, masku piksela koji postoje na objema slikama i
    broj točaka koje se slažu s transformacijom.
    """
    ga = (svjetlina(a) * 255).astype(np.uint8)
    gb = (svjetlina(b) * 255).astype(np.uint8)
    sift = cv2.SIFT_create(4000)
    ka, da = sift.detectAndCompute(ga, maska_a.astype(np.uint8))
    kb, db = sift.detectAndCompute(gb, maska_b.astype(np.uint8))
    if da is None or db is None or len(ka) < 10 or len(kb) < 10:
        return None, None, 0
    parovi = cv2.BFMatcher().knnMatch(db, da, k=2)
    dobri = [m for m, n in (p for p in parovi if len(p) == 2) if m.distance < 0.75 * n.distance]
    if len(dobri) < 10:
        return None, None, 0
    izvor = np.float32([kb[m.queryIdx].pt for m in dobri])
    cilj = np.float32([ka[m.trainIdx].pt for m in dobri])
    h, w = a.shape[:2]
    # 1) projektivna transformacija (homografija): opisuje i zakret kamere
    H, dobre = cv2.findHomography(izvor, cilj, cv2.RANSAC, 3.0)
    if H is not None:
        H = H / H[2, 2]
        mjerilo = np.linalg.det(H[:2, :2])
        if 0.8 < mjerilo < 1.25 and np.abs(H[2, :2]).max() < 5e-4:
            b_por = cv2.warpPerspective(b, H, (w, h), flags=cv2.INTER_LINEAR)
            vrijedi = cv2.warpPerspective(maska_b.astype(np.uint8), H, (w, h),
                                          flags=cv2.INTER_NEAREST)
            vrijedi = cv2.erode(vrijedi, np.ones((9, 9), np.uint8)) > 0
            return b_por, vrijedi, int(dobre.sum())
    # 2) ako homografija nije pouzdana (premalo točaka na malom području):
    #    samo pomak, zakret i povećanje
    T, dobre = cv2.estimateAffinePartial2D(izvor, cilj, method=cv2.RANSAC,
                                           ransacReprojThreshold=3.0)
    if T is None or not 0.8 < np.hypot(T[0, 0], T[1, 0]) < 1.25:
        return None, None, 0
    b_por = cv2.warpAffine(b, T, (w, h), flags=cv2.INTER_LINEAR)
    vrijedi = cv2.warpAffine(maska_b.astype(np.uint8), T, (w, h), flags=cv2.INTER_NEAREST)
    vrijedi = cv2.erode(vrijedi, np.ones((9, 9), np.uint8)) > 0
    return b_por, vrijedi, int(dobre.sum())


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
def spremi_karte(ime, a, b, karta_ssim, izlaz, podrucja, oznake, maska=None):
    razlika = np.abs(a - b).mean(axis=2)
    karta_ssim = karta_ssim.copy()
    if maska is not None:  # izostavljeni dijelovi (sučelje, rub nakon poravnanja) sivi su
        razlika[~maska] = np.nan
        karta_ssim[~maska] = np.nan
    fig, osi = plt.subplots(2, 2, figsize=(11, 6.6))
    prikazi = [
        (a, oznake[0], None),
        (b, oznake[1], None),
        (razlika, "Razlika slika (svjetlije = veća promjena)",
         max(1e-6, np.nanpercentile(razlika, 99.5))),
        (1 - karta_ssim, "1 − SSIM (gdje su se promijenili detalji)", 1.0),
    ]
    for os_, (slika, naslov, vmax) in zip(osi.flat, prikazi):
        if vmax is None:
            os_.imshow(np.clip(slika, 0, 1))
        else:
            boje = plt.get_cmap("inferno").copy()
            boje.set_bad("0.6")
            h = os_.imshow(slika, cmap=boje, vmin=0, vmax=vmax)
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
def pravokutnik(oblik, rect):
    maska = np.zeros(oblik, dtype=bool)
    if rect is None:
        maska[:] = True
    else:
        x, y, w, h = rect
        maska[y:y + h, x:x + w] = True
    return maska


def obradi_par(ime, put_off, put_on, izlaz, podrucja,
               oznake=("DLSS 5 isključen", "DLSS 5 uključen"), poravnanje=False):
    a, b = izjednaci_velicinu(ucitaj(put_off), ucitaj(put_on))
    oblik = a.shape[:2]
    # područje "sucelje" (HUD, FPS brojač) izostavlja se iz svih mjerenja
    sucelje = np.zeros(oblik, dtype=bool)
    for naziv, rect in podrucja:
        if naziv == "sucelje":
            sucelje |= pravokutnik(oblik, rect)
    mjerena = [p for p in podrucja if p[0] != "sucelje"]

    dx, dy = provjeri_poravnanje(a, b)
    pomak = max(abs(dx), abs(dy)) > PRAG_POMAKA_PX
    if pomak and not poravnanje:
        print(f"UPOZORENJE [{ime}]: slike pomaknute za ({dx:.1f}, {dy:.1f}) px; "
              "rezultati nisu pouzdani (probaj --poravnaj).")

    redovi = []
    b_karte, karta_karte, maska_karte = b, None, None
    cijela = None  # poravnanje cijele slike, rezerva za područja
    for naziv, rect in [("cijela_slika", None)] + mjerena:
        maska = pravokutnik(oblik, rect) & ~sucelje
        b_mj, napomena = b, ""
        if poravnanje:
            # svako područje poravnava se posebno, jer se lik i okoliš mogu
            # pomaknuti različito; točke se na slici b traže izvan sučelja
            b_por, vrijedi, n = poravnaj(a, b, maska, ~sucelje)
            uspjelo = (b_por is not None and n >= 15
                       and (maska & vrijedi).sum() >= 0.6 * maska.sum())
            if uspjelo:
                napomena = f"poravnano ({n} točaka)"
            elif cijela is not None:
                b_por, vrijedi, n = cijela
                napomena = "poravnano prema cijeloj slici"
                uspjelo = True
            if rect is None and uspjelo:
                cijela = (b_por, vrijedi, n)
            if uspjelo:
                b_mj, maska = b_por, maska & vrijedi
            else:
                napomena = "poravnanje nije uspjelo"
                print(f"UPOZORENJE [{ime} / {naziv}]: {napomena}.")
        elif pomak:
            napomena = f"slike pomaknute za ({dx:.1f}, {dy:.1f}) px"
        karta = karta_ssim_za(a, b_mj)
        if rect is None:
            b_karte, karta_karte, maska_karte = b_mj, karta, maska
        redovi.append({"par": ime, "podrucje": naziv, **metrike(a, b_mj, karta, maska),
                       "napomena": napomena})
    spremi_karte(ime, a, b_karte, karta_karte, izlaz, mjerena, oznake, maska_karte)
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
                        parsiraj_podrucja(args.podrucje), tuple(args.oznake.split(",")),
                        poravnanje=args.poravnaj)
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
        svi += obradi_par(ime, put_off, put_on, args.izlaz, podrucja,
                          poravnanje=args.poravnaj)
        # kontrolni par: dvije snimke s isključenim DLSS-om 5 (koliko se slika mijenja sama od sebe)
        put_off2 = osnova[:-4] + "_off2" + ext
        if os.path.exists(put_off2):
            svi += obradi_par(ime + "_kontrola", put_off, put_off2, args.izlaz, podrucja,
                              poravnanje=args.poravnaj)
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
    a.add_argument("--poravnaj", action="store_true",
                   help="poravnaj drugu sliku prema prvoj ako se kamera pomaknula")
    a.set_defaults(fn=naredba_par)

    m = sub.add_parser("mapa", help="svi parovi ime_off/ime_on u mapi")
    m.add_argument("--ulaz", required=True)
    m.add_argument("--izlaz", default="rezultati")
    m.add_argument("--poravnaj", action="store_true",
                   help="poravnaj drugu sliku prema prvoj ako se kamera pomaknula")
    m.set_defaults(fn=naredba_mapa)

    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
