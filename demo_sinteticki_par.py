#!/usr/bin/env python3
"""
demo_sinteticki_par.py - izrađuje SINTETIČKI par slika za provjeru alata usporedi.py.

Ovo NIJE DLSS 5. Scena se renderira bacanjem zraka (ray casting) i Phongovim modelom
osvjetljenja, a druga slika istoj sceni dodaje ono što DLSS 5 prema opisu proizvođača
mijenja: zatamnjenja i mekše sjene, sitne detalje na jednoj kugli ("koža") te
topliji i kontrastniji ton. Geometrija je u obje slike ista.

  python demo_sinteticki_par.py --izlaz demo/
  python usporedi.py par --off demo/demo_off.png --on demo/demo_on.png --izlaz demo_rezultati/ \
      --podrucje "lik:255,170,190,195" --podrucje "pozadina:0,0,960,110"
"""
import argparse
import os

import cv2
import numpy as np

W, H = 960, 540
KUGLE = [  # središte (x, y, z), polumjer, boja (difuzna), sjajnost
    (np.array([-1.3, 0.0, 5.0]), 1.0, np.array([0.80, 0.55, 0.45]), 20),   # "lik" (koža)
    (np.array([1.2, -0.3, 4.2]), 0.7, np.array([0.25, 0.45, 0.85]), 80),
    (np.array([0.2, -0.6, 3.2]), 0.4, np.array([0.85, 0.80, 0.30]), 40),
]
POD_Y = -1.0
SVJETLO = np.array([-4.0, 6.0, 0.0])


def baci_zrake():
    """Kamera u ishodištu gleda prema +z; perspektivna projekcija."""
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    # subpikselni pomak 0.5: zraka kroz središte piksela
    u = (xs + 0.5 - W / 2) / (H / 2) * 0.6
    v = -(ys + 0.5 - H / 2) / (H / 2) * 0.6
    d = np.stack([u, v, np.ones_like(u)], axis=-1)
    return d / np.linalg.norm(d, axis=-1, keepdims=True)


def presjek_kugla(o, d, c, r):
    oc = o - c
    b = np.sum(d * oc, axis=-1)
    cc = np.sum(oc * oc, axis=-1) - r * r
    disk = b * b - cc
    t = -b - np.sqrt(np.maximum(disk, 0))
    return np.where((disk > 0) & (t > 1e-3), t, np.inf)


def renderiraj(dodaj_dlss_efekte):
    d = baci_zrake()
    o = np.zeros_like(d)
    t_min = np.full((H, W), np.inf, np.float32)
    idx = np.full((H, W), -1)
    for i, (c, r, _, _) in enumerate(KUGLE):          # z-spremnik u malom: najbliži presjek
        t = presjek_kugla(o, d, c, r)
        bolje = t < t_min
        t_min[bolje], idx[bolje] = t[bolje], i
    t_pod = np.where(d[..., 1] < 0, (POD_Y - o[..., 1]) / d[..., 1], np.inf)
    pod = t_pod < t_min
    t_min[pod], idx[pod] = t_pod[pod], 99

    p = o + d * t_min[..., None]
    n = np.zeros_like(p)
    kd = np.zeros_like(p)
    sj = np.ones((H, W), np.float32)
    for i, (c, r, boja, s) in enumerate(KUGLE):
        m = idx == i
        n[m] = (p[m] - c) / r
        kd[m] = boja
        sj[m] = s
    n[pod] = [0, 1, 0]
    sah = ((np.floor(p[..., 0] * 1.5) + np.floor(p[..., 2] * 1.5)) % 2)[pod]
    kd[pod] = np.where(sah[:, None] > 0, [0.75, 0.75, 0.72], [0.45, 0.45, 0.43])

    L = SVJETLO - p
    L /= np.linalg.norm(L, axis=-1, keepdims=True)
    V = -d
    R = 2 * np.sum(n * L, -1, keepdims=True) * n - L
    ndotl = np.clip(np.sum(n * L, -1), 0, 1)
    rdotv = np.clip(np.sum(R * V, -1), 0, 1)

    # sjena: zraka sjene prema izvoru (praćenje zraka)
    sjena = np.ones((H, W), np.float32)
    for c, r, _, _ in KUGLE:
        sjena[np.isfinite(presjek_kugla(p + n * 1e-3, L, c, r))] = 0.0

    ka, ks = 0.18, 0.5
    ambijent = np.ones((H, W), np.float32)
    if dodaj_dlss_efekte:
        # ambijentna okluzija: tamnije gdje je točka blizu drugih kugli
        for c, r, _, _ in KUGLE:
            udaljenost = np.linalg.norm(p - c, axis=-1) - r
            ambijent *= 1 - 0.8 * np.exp(-np.maximum(udaljenost, 0) * 3.0) * (udaljenost > 0.02)
        sjena = cv2.GaussianBlur(sjena, (0, 0), 3)    # mekši rub sjene
        # sitni detalji na "liku": pore/tekstura (visoke frekvencije)
        sum_ = cv2.GaussianBlur(np.random.default_rng(7).random((H, W)).astype(np.float32), (0, 0), 1.0)
        m = idx == 0
        kd[m] *= (0.9 + 0.25 * (sum_[m] - 0.5) * 4)[:, None]

    boja = (ka * ambijent[..., None] * kd
            + sjena[..., None] * (kd * ndotl[..., None] + ks * (rdotv ** sj)[..., None]))
    nebo = np.array([0.55, 0.70, 0.90]) * (0.6 + 0.4 * d[..., 1:2])
    boja = np.where(np.isfinite(t_min)[..., None], boja, nebo)

    if dodaj_dlss_efekte:  # topliji i kontrastniji ton (niske frekvencije)
        boja = boja * np.array([1.06, 1.0, 0.92])
        boja = 0.5 + (boja - 0.5) * 1.08
    return np.clip(boja, 0, 1) ** (1 / 2.2)            # gama ~ sRGB


def main():
    np.seterr(invalid="ignore", divide="ignore")   # nebo: zrake bez presjeka (t = inf)
    ap = argparse.ArgumentParser()
    ap.add_argument("--izlaz", default="demo")
    a = ap.parse_args()
    os.makedirs(a.izlaz, exist_ok=True)
    for ime, efekti in (("demo_off", False), ("demo_on", True)):
        img = (renderiraj(efekti) * 255 + 0.5).astype(np.uint8)
        cv2.imwrite(os.path.join(a.izlaz, ime + ".png"), cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
    print(f"Sintetički par spremljen u {a.izlaz}/demo_off.png i demo_on.png")


if __name__ == "__main__":
    main()
