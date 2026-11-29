"""Холодный старт «Влад под водой» на реальной карте (снята с Яндекс-скриншота): вид сверху (как карта в GTA): полуостров, Золотой Рог, Эгершельд, Чуркин,
Русский остров, мосты, дороги. Море поднимается по высотам — низины синеют, остаются сопки-островки, метка «ТЫ ЗДЕСЬ».
python3 map_open.py <out.mp4> [секунд]"""
import sys, math, random, os, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

OUTP = sys.argv[1] if len(sys.argv) > 1 else "x.mp4"
DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0
W, H, FPS = 720, 1280, 24
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FX = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
rnd = random.Random(3)

# ---------- суша и рельеф: сняты с карты-скриншота (map_extract.py) ----------
Z = np.load("../ref/terrain.npz", allow_pickle=True)
LAND, hgt, ROADS = Z["land"], Z["hgt"], Z["road"].astype(np.float32)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
gy, gx = np.gradient(hgt)
shade = np.clip(1 + (-gx * 1 + -gy * 1) * 35, .82, 1.18)
QS = np.quantile(hgt[LAND], np.linspace(0, 1, 101))


def D(x, y):
    return x * .7818, (y * 1.433 - 229) * .5454


BRIDGES = [(D(270, 1062), D(283, 1152), "ЗОЛОТОЙ МОСТ"), (D(472, 1392), D(410, 1532), "РУССКИЙ МОСТ")]
LABELS = [(n, *map(int, D(x, y))) for n, x, y in (("СЕДАНКА", 392, 440), ("ПЕРВАЯ РЕЧКА", 440, 760), ("ЦЕНТР", 200, 1125),
          ("ЭГЕРШЕЛЬД", 120, 1290), ("ЧУРКИН", 560, 1230), ("РУССКИЙ", 300, 1620), ("ЗОЛОТОЙ РОГ", 400, 1093),
          ("ВАРГИНА", 805, 580), ("СУВОРОВА", 703, 885), ("СОПКА ПОПОВА", 717, 670))]
ME = tuple(map(int, D(243, 1040)))   # Орлиное гнездо
hgt = hgt + .45 * np.exp(-((xx - ME[0]) ** 2 + (yy - ME[1]) ** 2) / (2 * 34 ** 2)) * LAND
hgt = hgt / hgt.max()
gy, gx = np.gradient(hgt)
shade = np.clip(1 + (-gx * 1 + -gy * 1) * 35, .82, 1.18)
QS = np.quantile(hgt[LAND], np.linspace(0, 1, 101))
ME_H = hgt[ME[1], ME[0]]
LVL_MAX = min(np.interp(72, np.arange(101), QS), ME_H - .3)

FT = ImageFont.truetype(FB, 62)
FS = ImageFont.truetype(FB, 32)
FL = ImageFont.truetype(FX, 20)
FLASH = (0.5, 3.2)


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


LAND_C = np.array([86, 94, 84], np.float32)
HIGH_C = np.array([128, 132, 112], np.float32)
WATER_C = np.array([34, 64, 96], np.float32)
NEW_W = np.array([44, 84, 122], np.float32)


def frame(i):
    t = i / FPS
    k = ease((t - .5) / (DUR - 1.6))
    lvl = min(LVL_MAX, np.interp(72 * k, np.arange(101), QS)) if k > 0 else 0.0
    land = (hgt > lvl) & LAND
    flooded = LAND & ~land
    col = LAND_C + (HIGH_C - LAND_C) * hgt[..., None]
    col = col * shade[..., None]
    col = np.where(land[..., None], col, WATER_C)
    # свежезатопленное — светлее, с рябью
    rip = .06 * np.sin(xx / 9 + t * 5 + yy / 13)
    col = np.where(flooded[..., None], NEW_W * (1 + rip[..., None]), col)
    # дороги на суше
    rmask = (ROADS * land)[..., None]
    col = col * (1 - rmask) + np.array([214, 210, 196], np.float32) * rmask
    # береговая линия
    edge = land & ~np.roll(land, 2, 0) | land & ~np.roll(land, 2, 1) | land & ~np.roll(land, -2, 0) | land & ~np.roll(land, -2, 1)
    col = np.where(edge[..., None], np.array([200, 220, 230], np.float32), col)
    img = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    for (a, b, name) in BRIDGES:
        under = k > .35
        c = (220, 200, 120, 255) if not under else (220, 200, 120, 70)
        d.line([a, b], fill=c, width=9)
    for name, x, y in LABELS:
        alive = hgt[min(H - 1, y), min(W - 1, x)] > lvl or name == "ЗОЛОТОЙ РОГ"
        if name == "ЗОЛОТОЙ РОГ" and k > .2:
            continue
        a = 255 if alive else 60
        d.text((x - FL.getlength(name) / 2, y - 12), name, font=FL, fill=(240, 240, 236, a), stroke_width=3, stroke_fill=(10, 12, 16, a))
    # метка «ты здесь» (как в GTA)
    mx, my = ME
    p = .5 + .5 * math.sin(t * 6)
    d.ellipse([mx - 18 - 8 * p, my - 18 - 8 * p, mx + 18 + 8 * p, my + 18 + 8 * p], outline=(255, 210, 60, int(200 - 120 * p)), width=4)
    d.polygon([(mx, my - 16), (mx + 13, my + 12), (mx, my + 5), (mx - 13, my + 12)], fill=(255, 210, 60), outline=(10, 10, 12))
    if t > DUR - 1.4:
        d.text((mx + 26, my - 20), "ТЫ ЗДЕСЬ", font=FS, fill=(255, 220, 90), stroke_width=5, stroke_fill=(10, 10, 12))
    # дождь
    for j in range(140):
        x0 = (j * 53 + t * 500) % (W + 100) - 50
        y0 = (j * 97 + t * 1600) % (H + 80) - 80
        d.line([(x0, y0), (x0 + 10, y0 + 30)], fill=(200, 210, 230, 80), width=2)
    # камера: лёгкий наезд на метку в конце
    z = 1 + .35 * ease((t - (DUR - 1.6)) / 1.4)
    if z > 1.001:
        cw, ch = W / z, H / z
        cx = W / 2 + (mx - W / 2) * (z - 1) / .35 * .6
        cy = H / 2 + (my - H / 2) * (z - 1) / .35 * .6
        cx = min(W - cw / 2, max(cw / 2, cx)); cy = min(H - ch / 2, max(ch / 2, cy))
        img = img.resize((W, H), Image.LANCZOS, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    # рамка карты и титры
    d.rectangle([0, 0, W, 330], fill=(0, 0, 0, 0))
    lay = Image.new("L", (W, H), 0)
    ld = ImageDraw.Draw(lay)
    for y in range(330):
        ld.line([0, y, W, y], fill=int(200 * (1 - y / 330)))
    img.paste((6, 8, 12), (0, 0), lay)
    d = ImageDraw.Draw(img)
    txt = "ВЛАДИВОСТОК"
    d.text(((W - FT.getlength(txt)) / 2, 120), txt, font=FT, fill=(244, 238, 228), stroke_width=7, stroke_fill=(10, 10, 12))
    if k > .05:
        lab = f"МОРЕ +{int(round(k * 20))} М"
        w = FS.getlength(lab) + 50
        d.rounded_rectangle([W / 2 - w / 2, 214, W / 2 + w / 2, 268], radius=27, fill=(150, 30, 30), outline=(10, 10, 12), width=3)
        d.text((W / 2 - FS.getlength(lab) / 2, 222), lab, font=FS, fill=(255, 255, 255))
    for f in FLASH:
        a = max(0, 1 - abs(t - f) / .12)
        if a > 0:
            img = Image.blend(img, Image.new("RGB", (W, H), (230, 236, 255)), .5 * a)
    sh = 5 if any(0 < t - f < .25 for f in FLASH) else 0
    if sh:
        img = ImageChops.offset(img, int(sh * math.sin(t * 50)), int(sh * math.cos(t * 43)))
    return img


def audio(path):
    sr = 44100
    n = int(DUR * sr)
    g = np.random.default_rng(1)
    tt = np.arange(n) / sr
    rain = np.convolve(g.normal(0, 1, n), np.ones(4) / 4, "same") * .07
    wind = np.convolve(g.normal(0, 1, n), np.ones(400) / 400, "same") * 3 * (1 + .5 * np.sin(tt * 1.3))
    water = np.convolve(g.normal(0, 1, n), np.ones(60) / 60, "same") * 1.3 * np.clip((tt - .5) / (DUR - 1.6), 0, 1)
    mix = rain + wind + water
    for f in FLASH:
        i = int((f + .15) * sr)
        m = int(2.2 * sr)
        tk = np.arange(m) / sr
        th = np.convolve(g.normal(0, 1, m), np.ones(200) / 200, "same") * 6 * np.exp(-tk * 1.8) * (1 - np.exp(-tk * 30))
        mix[i:i + m] += th[: max(0, min(m, n - i))]
    mix[-int(.4 * sr):] *= np.linspace(1, .3, int(.4 * sr))
    (np.tanh(mix * 1.2) * .8).astype(np.float32).tofile(path)


if __name__ == "__main__":
    tmp = tempfile.mkdtemp()
    for i in range(int(DUR * FPS)):
        frame(i).save(os.path.join(tmp, f"{i:05d}.png"))
    audio(os.path.join(tmp, "a.f32"))
    subprocess.check_call(["ffmpeg", "-nostdin", "-y", "-v", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "%05d.png"),
                           "-f", "f32le", "-ar", "44100", "-ac", "1", "-i", os.path.join(tmp, "a.f32"),
                           "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", OUTP])
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)
    print("готово:", OUTP)
