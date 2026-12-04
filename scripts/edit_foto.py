"""Edit foto roti arab gaya fotografi makanan profesional.

Langkah: crop/komposisi -> imbangan putih hangat -> lengkung tona (S-curve)
-> angkat bayang -> vibrance warna emas/oren -> kejelasan (clarity)
-> tajamkan tekstur -> vinyet lembut -> eksport 4:5 (1080x1350) & resolusi penuh.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "foto-asal", ROOT / "foto-edit"

# nama: (crop kotak (l,t,r,b) atau None, kekuatan, upscale untuk foto kecil)
FOTO = {
    "01-kari-kambing": dict(crop=(30, 145, 1095, 1476), ratio=(4, 5), warm=0.10, vib=0.30, clar=0.35),
    "02-roti-rempah":  dict(crop=(100, 200, 1060, 1400), ratio=(4, 5), warm=0.10, vib=0.28, clar=0.35),
    "03-roti-closeup": dict(crop=(0, 60, 1080, 943),     ratio=(5, 4), warm=0.06, vib=0.25, clar=0.30),
    "04-goreng-kuali": dict(crop=(40, 225, 570, 570),    ratio=(3, 2), warm=0.03, vib=0.22, clar=0.25),
    "05-roti-bakul":   dict(crop=(0, 240, 470, 570),     ratio=(3, 2), warm=0.03, vib=0.22, clar=0.25),
}


def to_f(im):
    return np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0


def to_im(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))


def white_balance(a, warm):
    # neutralkan dulu (grey-world separa), kemudian tambah kehangatan
    mean = a.reshape(-1, 3).mean(0)
    gain = (mean.mean() / mean) ** 0.3
    a = a * gain
    a[..., 0] *= 1 + warm
    a[..., 1] *= 1 + warm * 0.35
    a[..., 2] *= 1 - warm * 0.8
    return a


def tone_curve(a):
    # angkat bayang sedikit, S-curve lembut, lindungi highlight roti
    lum = a.mean(-1, keepdims=True)
    shadow_lift = 0.06 * (1 - lum) ** 3
    a = a + shadow_lift
    s = a - 0.5
    a = 0.5 + s * 1.12 - 0.18 * s ** 3 * 4  # S-curve dengan roll-off
    # highlight roll-off supaya roti tak "burn"
    a = np.where(a > 0.88, 0.88 + (a - 0.88) * 0.55, a)
    return a


def vibrance(a, amt):
    mx, mn = a.max(-1, keepdims=True), a.min(-1, keepdims=True)
    sat = mx - mn
    lum = a.mean(-1, keepdims=True)
    # lebih kuat pada warna kurang tepu, fokus rona hangat (R>B)
    warmness = np.clip((a[..., :1] - a[..., 2:3]) * 3, 0.3, 1.0)
    k = 1 + amt * (1 - sat) * warmness
    return lum + (a - lum) * k


def clarity(im, amt):
    big = im.filter(ImageFilter.UnsharpMask(radius=40, percent=int(amt * 100), threshold=2))
    return big


def sharpen(im, scale):
    return im.filter(ImageFilter.UnsharpMask(radius=1.2 * scale, percent=90, threshold=2))


def vignette(a, strength=0.28):
    h, w = a.shape[:2]
    y, x = np.ogrid[-1:1:h * 1j, -1:1:w * 1j]
    r = np.sqrt((x * 0.9) ** 2 + (y * 0.9) ** 2)
    v = 1 - strength * np.clip(r - 0.45, 0, None) ** 1.6
    return a * v[..., None]


def edit(name, crop, ratio, warm, vib, clar):
    im = Image.open(SRC / f"{name}.jpg").convert("RGB")
    if crop:
        im = im.crop(crop)
    rw, rh = ratio
    w, h = im.size
    tw = min(w, int(h * rw / rh))
    th = int(tw * rh / rw)
    l, t = (w - tw) // 2, (h - th) // 2
    im = im.crop((l, t, l + tw, t + th))
    long_edge = 1350 if rh >= rw else 1620
    out_size = (round(long_edge * rw / max(rw, rh)), round(long_edge * rh / max(rw, rh)))
    if rh > rw:
        out_size = (1080, 1350)
    small = im.width < out_size[0]
    if small:  # foto dari tangkapan skrin: besarkan dengan Lanczos + denoise ringan
        im = im.filter(ImageFilter.MedianFilter(3)).resize(out_size, Image.LANCZOS)

    a = to_f(im)
    a = white_balance(a, warm)
    a = tone_curve(a)
    a = vibrance(a, vib)
    im = to_im(a)
    im = clarity(im, clar)
    im = sharpen(im, 1.4 if small else 1.0)
    im = to_im(vignette(to_f(im)))

    im.save(OUT / f"{name}-penuh.jpg", quality=95, subsampling=0)
    sm = im.resize(out_size, Image.LANCZOS)
    sm.save(OUT / f"{name}-{out_size[0]}x{out_size[1]}.jpg", quality=92, subsampling=0)

    # perbandingan sebelum/selepas
    before = Image.open(SRC / f"{name}.jpg").convert("RGB")
    if crop:
        before = before.crop(crop)
    pw = 540; ph = round(pw * rh / rw)
    before = before.crop((l, t, l + tw, t + th)).resize((pw, ph), Image.LANCZOS)
    after = im.resize((pw, ph), Image.LANCZOS)
    cmp_ = Image.new("RGB", (pw * 2 + 10, ph), "white")
    cmp_.paste(before, (0, 0))
    cmp_.paste(after, (pw + 10, 0))
    cmp_.save(OUT / "banding" / f"{name}-sebelum-selepas.jpg", quality=88)


if __name__ == "__main__":
    (OUT / "banding").mkdir(parents=True, exist_ok=True)
    for n, p in FOTO.items():
        edit(n, **p)
        print("siap", n)
