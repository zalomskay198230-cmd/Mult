"""Холодный старт «Влад под водой»: шторм, море поднимается, Золотой мост и дома уходят под воду, остаются верхушки сопок.
python3 flood_open.py <out.mp4> [секунд]"""
import sys, math, random, os, subprocess, tempfile
sys.path.insert(0, "/home/user/Mult/den365/render")
import numpy as np
import flatworld as FW
from flatworld import SD, chibi, OUT
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

OUTP = sys.argv[1]
DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 4.5
W, H, K, FPS = 720, 1280, 2, 24
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FW.CHAR["hero"] = dict(skin=(232, 186, 150), hair=(52, 40, 34), top=(70, 74, 90), pants=(40, 46, 60), shoes=(60, 50, 44), style="short")


def ridge(x, base, amp, seed):
    return base - amp * (.5 + .3 * math.sin(x / 120 + seed) + .2 * math.sin(x / 47 + seed * 2))


def layer(lit):
    """сопки с домами и мост; lit — горят ли окна"""
    img = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0))
    d = SD(img, 0, 0, K)
    for li, (col, base, amp, seed) in enumerate((((60, 64, 84), 560, 260, 3), ((44, 48, 66), 700, 200, 7))):
        pts = [(x, ridge(x, base, amp, seed)) for x in range(-20, W + 40, 20)]
        d.polygon(pts + [(W + 40, H), (-20, H)], fill=col)
        r2 = random.Random(seed)
        for _ in range(110 + 60 * li):
            x = r2.uniform(0, W)
            top = ridge(x, base, amp, seed)
            y = r2.uniform(top + 12, 1000)
            w, h = r2.uniform(14, 34), r2.uniform(20, 70)
            d.rectangle([x, y - h, x + w, y], fill=tuple(int(c * 1.2) for c in col))
            for wy in range(int(y - h + 6), int(y - 6), 12):
                if r2.random() < .5:
                    d.rectangle([x + 4, wy, x + 9, wy + 6], fill=(255, 214, 130) if lit else (34, 36, 46))
    # Золотой мост
    deck = 800
    d.rectangle([-20, deck, W + 20, deck + 18], fill=(210, 208, 204), outline=OUT, width=3)
    for px in (190, 540):
        d.polygon([(px - 46, 400), (px - 30, 400), (px + 4, deck), (px - 12, deck)], fill=(226, 224, 220), outline=OUT)
        d.polygon([(px + 30, 400), (px + 46, 400), (px + 12, deck), (px - 4, deck)], fill=(226, 224, 220), outline=OUT)
        d.rectangle([px - 44, 420, px + 44, 432], fill=(226, 224, 220), outline=OUT, width=2)
        for k in range(10):
            for sg in (-1, 1):
                d.line([(px, 440 + k * 14), (px + sg * (40 + k * 34), deck)], fill=(236, 232, 226), width=2)
        d.rectangle([px - 18, deck + 18, px + 18, H], fill=(190, 186, 180), outline=OUT, width=3)
    if lit:
        for x in range(0, W, 30):
            d.ellipse([x - 3, deck - 4, x + 3, deck + 2], fill=(255, 220, 140))
    # своя сопка спереди справа: хрущёвка на вершине, герой у окна
    pts = [(x, 1040 - 380 * math.exp(-((x - 600) / 170) ** 2)) for x in range(300, W + 40, 10)]
    d.polygon(pts + [(W + 40, H), (300, H)], fill=(34, 36, 50))
    d.rectangle([520, 600, 690, 700], fill=(150, 140, 130), outline=OUT, width=4)
    for c in range(4):
        d.rectangle([536 + c * 40, 618, 560 + c * 40, 644], fill=(255, 214, 130) if (lit or c == 2) else (34, 36, 46), outline=OUT, width=2)
        d.rectangle([536 + c * 40, 656, 560 + c * 40, 682], fill=(255, 214, 130) if lit else (34, 36, 46), outline=OUT, width=2)
    chibi(d, "hero", 600, 700, .7, 0, "shock", -1)
    return img.resize((W, H), Image.LANCZOS)


rnd = random.Random(5)
sky = Image.new("RGB", (W, H))
sd = ImageDraw.Draw(sky)
for y in range(H):
    k = y / H
    sd.line([0, y, W, y], fill=(int(24 + 40 * k), int(28 + 40 * k), int(40 + 50 * k)))
for i in range(14):   # тяжёлые тучи
    x, y, r = rnd.uniform(-50, W + 50), rnd.uniform(-40, 260), rnd.uniform(90, 180)
    sd.ellipse([x - r, y - r * .5, x + r, y + r * .5], fill=(46 + i, 50 + i, 62 + i))
sky = sky.filter(ImageFilter.GaussianBlur(14))
LIT, DARK = layer(True), layer(False)
FT = ImageFont.truetype(FB, 70)
FS = ImageFont.truetype(FB, 34)
RAIN = [(rnd.uniform(-200, W), rnd.uniform(0, H), rnd.uniform(26, 50)) for _ in range(260)]
FLASH = (0.7, 2.9)
DEBRIS = [(rnd.uniform(0, W), rnd.uniform(860, 1200), j % 3) for j in range(9)]


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def frame(i):
    t = i / FPS
    k = ease((t - .4) / (DUR - 1.3))
    level = 1020 - 300 * k                         # уровень моря: от набережной до верхушек
    img = sky.copy()
    dark = min(1, max(0, (k - .35) / .4))           # свет гаснет, когда вода выше середины
    img.paste(Image.blend(LIT, DARK, dark).convert("RGB"), (0, 0), Image.blend(LIT, DARK, dark).split()[3])
    d = ImageDraw.Draw(img, "RGBA")
    # вода
    pts = [(x, level + 10 * math.sin(x / 40 + t * 6) + 6 * math.sin(x / 17 - t * 9)) for x in range(-10, W + 20, 8)]
    d.polygon(pts + [(W + 20, H), (-10, H)], fill=(26, 40, 70, 245))
    for j in range(16):
        y = level + 30 + j * 36
        xo = (t * 80 * (1 + j % 3) + j * 97) % (W + 200) - 100
        d.line([(xo, y), (xo + 120, y + 2)], fill=(90, 110, 160, 160), width=3)
    d.line(pts, fill=(220, 230, 240, 220), width=5)   # пена
    # мусор на волнах: крыши машин, двери, шины
    for j, (x0, y0, kind) in enumerate(DEBRIS):
        x = (x0 + t * (30 + 12 * j)) % (W + 160) - 80
        y = max(level + 40, y0) + 8 * math.sin(t * 3 + j)
        if kind == 0:
            d.rounded_rectangle([x - 40, y - 12, x + 40, y + 8], radius=8, fill=(150 + 20 * (j % 3), 40 + 30 * (j % 4), 40), outline=(10, 10, 12))
            d.rectangle([x - 24, y - 26, x + 22, y - 10], fill=(40, 50, 70), outline=(10, 10, 12))
        elif kind == 1:
            d.rectangle([x - 34, y - 6, x + 34, y + 6], fill=(140, 100, 70), outline=(10, 10, 12))
        else:
            d.ellipse([x - 16, y - 16, x + 16, y + 16], outline=(20, 20, 24), width=8)
    # плот с выжившими плывёт к сопке
    if k > .45:
        a = min(1, (k - .45) / .55)
        rx, ry = 120 + 300 * a, level + 140 - 40 * a + 6 * math.sin(t * 2.5)
        d.rectangle([rx - 60, ry, rx + 60, ry + 14], fill=(150, 110, 70), outline=(10, 10, 12), width=2)
        for m, dx in enumerate((-30, 0, 30)):
            d.ellipse([rx + dx - 9, ry - 44, rx + dx + 9, ry - 26], fill=(20, 22, 30))
            d.rounded_rectangle([rx + dx - 11, ry - 28, rx + dx + 11, ry + 2], radius=6, fill=(20, 22, 30))
    # дождь
    for x, y, l in RAIN:
        yy = (y + t * 1400) % (H + 60) - 60
        xx = x + (t * 1400) % (H + 60) * .35 % W
        d.line([(xx, yy), (xx + l * .35, yy + l)], fill=(190, 200, 220, 110), width=2)
    # молнии
    for f in FLASH:
        a = max(0, 1 - abs(t - f) / .12)
        if a > 0:
            img = Image.blend(img, Image.new("RGB", (W, H), (230, 236, 255)), .55 * a)
            dd = ImageDraw.Draw(img)
            x, y = 140 + 400 * (f > 1), 0
            r2 = random.Random(int(f * 10))
            while y < 420:
                nx, ny = x + r2.uniform(-40, 40), y + r2.uniform(40, 70)
                dd.line([(x, y), (nx, ny)], fill=(255, 255, 255), width=5)
                x, y = nx, ny
    d = ImageDraw.Draw(img)
    # титры
    if t > .3:
        txt = "ВЛАДИВОСТОК"
        d.text(((W - FT.getlength(txt)) / 2, 150), txt, font=FT, fill=(244, 238, 228), stroke_width=7, stroke_fill=(10, 10, 12))
    if k > .2:
        lab = f"МОРЕ +{int(round(k * 20))} М"
        w = FS.getlength(lab) + 50
        d.rounded_rectangle([W / 2 - w / 2, 250, W / 2 + w / 2, 306], radius=28, fill=(150, 30, 30), outline=(10, 10, 12), width=3)
        d.text((W / 2 - FS.getlength(lab) / 2, 258), lab, font=FS, fill=(255, 255, 255))
    if t > DUR - 1.6:
        lab2 = "КТО ЭТО?"
        rx = 120 + 300 * min(1, (k - .45) / .55)
        d.text((rx - FS.getlength(lab2) / 2, level + 30), lab2, font=FS, fill=(255, 90, 80), stroke_width=5, stroke_fill=(10, 10, 12))
    if t > DUR - 1.0:
        lab = "Я ЗДЕСЬ ↓"
        d.text((600 - FS.getlength(lab) / 2, 540), lab, font=FS, fill=(255, 220, 120), stroke_width=5, stroke_fill=(10, 10, 12))
    sh = 5 if any(0 < t - f < .25 for f in FLASH) else 2
    img = ImageChops.offset(img, int(sh * math.sin(t * 50)), int(sh * math.cos(t * 43)))
    return img


def audio(path):
    sr = 44100
    n = int(DUR * sr)
    g = np.random.default_rng(1)
    rain = np.convolve(g.normal(0, 1, n), np.ones(4) / 4, "same") * .08
    tt = np.arange(n) / sr
    wind = np.convolve(g.normal(0, 1, n), np.ones(400) / 400, "same") * 3 * (1 + .5 * np.sin(tt * 1.3))
    water = np.convolve(g.normal(0, 1, n), np.ones(60) / 60, "same") * 1.2 * np.clip((tt - .4) / (DUR - 1.3), 0, 1)
    mix = rain + wind + water
    for f in FLASH:   # гром
        i = int((f + .15) * sr)
        m = int(2.2 * sr)
        tk = np.arange(m) / sr
        th = np.convolve(g.normal(0, 1, m), np.ones(200) / 200, "same") * 6 * np.exp(-tk * 1.8) * (1 - np.exp(-tk * 30))
        mix[i:i + m] += th[: max(0, min(m, n - i))]
    mix[-int(.4 * sr):] *= np.linspace(1, .3, int(.4 * sr))
    mix = np.tanh(mix * 1.2) * .8
    mix.astype(np.float32).tofile(path)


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
