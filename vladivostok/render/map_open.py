"""Холодный старт «Влад под водой» в виде карты сверху (как карта в GTA): полуостров, Золотой Рог, Эгершельд, Чуркин,
Русский остров, мосты, дороги. Море поднимается по высотам — низины синеют, остаются сопки-островки, метка «ТЫ ЗДЕСЬ».
python3 map_open.py <out.mp4> [секунд]"""
import sys, math, random, os, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

OUTP = sys.argv[1]
DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0
W, H, FPS = 720, 1280, 24
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FX = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
rnd = random.Random(3)

# ---------- суша (стилизованная география) ----------
MAIN = [(150, -20), (640, -20), (650, 300), (630, 520), (600, 640), (540, 668), (470, 690), (400, 712), (350, 740), (320, 770),
        (290, 800), (240, 830), (200, 880), (170, 900), (150, 860), (175, 800), (160, 720), (140, 600), (120, 450), (140, 250), (130, 100)]
CHURKIN = [(372, 800), (440, 760), (520, 730), (600, 712), (660, 700), (690, 760), (660, 830), (580, 860), (500, 880), (430, 890), (385, 860)]
RUSSKY = [(110, 1010), (200, 960), (320, 955), (430, 975), (560, 960), (660, 1000), (690, 1100), (640, 1210), (520, 1260),
          (380, 1250), (250, 1230), (150, 1170), (100, 1090)]
def rough(poly, seed, step=12, amp=9):
    r = random.Random(seed)
    out = []
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        for j in range(n):
            a = j / n
            out.append((x0 + (x1 - x0) * a + r.uniform(-amp, amp), y0 + (y1 - y0) * a + r.uniform(-amp, amp)))
    return out


mask_img = Image.new("L", (W, H), 0)
md = ImageDraw.Draw(mask_img)
for j, poly in enumerate((MAIN, CHURKIN, RUSSKY)):
    md.polygon(rough(poly, j), fill=255)
mask_img = mask_img.filter(ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 127 else 0)
LAND = np.asarray(mask_img) > 0

# высоты: расстояние от берега + сопки
dist = np.asarray(mask_img.filter(ImageFilter.GaussianBlur(40))).astype(np.float32) / 255
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
HILLS = [(330, 600, 55, 1.0), (420, 470, 60, .85), (200, 380, 50, .7), (520, 300, 70, .8), (330, 230, 60, .7), (560, 560, 45, .65),
         (560, 790, 40, .75), (450, 840, 35, .55), (230, 780, 35, .5), (420, 1100, 80, .8), (600, 1080, 50, .6), (220, 1110, 50, .55),
         (470, 120, 60, .75), (220, 120, 50, .6), (600, 160, 50, .6), (380, 360, 40, .55)]
hgt = dist * .18
for hx, hy, r, a in HILLS:
    hgt += a * .75 * np.exp(-((xx - hx) ** 2 + (yy - hy) ** 2) / (2 * r * r))
noise = np.asarray(Image.fromarray((np.random.default_rng(4).random((H // 16, W // 16)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
hgt = (hgt + .10 * noise) * LAND
hgt /= hgt.max()
QS = np.quantile(hgt[LAND], np.linspace(0, 1, 101))
# отмывка рельефа
gy, gx = np.gradient(hgt)
shade = np.clip(1 + (-gx * 1 + -gy * 1) * 35, .82, 1.18)

# ---------- дороги ----------
roads = Image.new("L", (W, H), 0)
rd = ImageDraw.Draw(roads)
rd.line([(300, -10), (290, 200), (250, 400), (240, 560), (260, 680), (300, 740), (330, 770)], fill=255, width=7)   # Партизанский/Светланская
rd.line([(560, -10), (540, 200), (470, 420), (420, 560), (400, 700)], fill=255, width=6)
rd.line([(170, 820), (260, 760), (380, 720), (520, 680), (620, 620)], fill=255, width=6)                          # Светланская вдоль Рога
rd.line([(160, 200), (240, 300), (420, 360), (620, 400)], fill=255, width=5)
for y in range(80, 700, 70):
    rd.line([(130, y + rnd.uniform(-10, 10)), (640, y + rnd.uniform(-30, 30))], fill=180, width=2)
for x in range(170, 640, 60):
    rd.line([(x + rnd.uniform(-10, 10), 0), (x + rnd.uniform(-40, 40), 720)], fill=180, width=2)
rd.line([(420, 860), (520, 820), (640, 780)], fill=180, width=3)
rd.line([(200, 1060), (420, 1120), (620, 1080)], fill=180, width=3)
ROADS = np.asarray(roads).astype(np.float32) / 255 * LAND
main_r = np.asarray(roads.point(lambda v: 255 if v > 200 else 0).filter(ImageFilter.GaussianBlur(22))).astype(np.float32) / 255
hgt = np.clip(hgt - .55 * main_r / max(1e-3, main_r.max()) * hgt, 0, None) * LAND
hgt /= hgt.max()
QS = np.quantile(hgt[LAND], np.linspace(0, 1, 101))

# мосты (рисуются поверх, тонут по высоте настила)
BRIDGES = [((470, 690), (500, 745), "ЗОЛОТОЙ МОСТ"), ((190, 880), (240, 975), "РУССКИЙ МОСТ")]
LABELS = [("ЦЕНТР", 300, 700), ("ПЕРВАЯ РЕЧКА", 260, 460), ("ЭГЕРШЕЛЬД", 175, 850), ("ЧУРКИН", 560, 800),
          ("ВТОРАЯ РЕЧКА", 420, 200), ("РУССКИЙ", 420, 1150), ("ЗОЛОТОЙ РОГ", 470, 745)]
ME = (330, 600)   # Орлиное гнездо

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
    lvl = np.interp(84 * k, np.arange(101), QS) if k > 0 else 0.0   # к концу под водой 84% суши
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
