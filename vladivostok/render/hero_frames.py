"""Кадры героя «Влада под водой»: сопка-остров (Орлиное гнездо) с частным домиком и вышкой связи, герой на крыше, крупный план.
python3 hero_frames.py <out_dir>"""
import sys, math, random, os
sys.path.insert(0, "/home/user/Mult/den365/render")
import flatworld as FW
from flatworld import SD, chibi, OUT
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

OUTD = sys.argv[1] if len(sys.argv) > 1 else "."
W, H, K = 720, 1280, 2
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FW.CHAR["vlad"] = dict(skin=(234, 190, 156), hair=(36, 30, 28), top=(52, 70, 96), pants=(44, 46, 54), shoes=(230, 230, 232),
                       style="short", beard=(60, 48, 40))


def glow(img, xy, r, col, k=1.0):
    r = int(r); s = r * 4
    lay = Image.new("RGB", (s, s))
    ImageDraw.Draw(lay).ellipse([r, r, 3 * r, 3 * r], fill=tuple(int(c * k) for c in col))
    lay = lay.filter(ImageFilter.GaussianBlur(r * .6))
    bx, by = int(xy[0] - 2 * r), int(xy[1] - 2 * r)
    img.paste(ImageChops.add(img.crop((bx, by, bx + s, by + s)), lay), (bx, by))


def sky(d, top=(30, 34, 48), bot=(70, 80, 100), h=H):
    for y in range(0, h, 4):
        k = y / h
        d.rectangle([0, y, W, y + 4], fill=tuple(int(a + (b - a) * k) for a, b in zip(top, bot)))
    r = random.Random(3)
    for i in range(12):
        x, y, rr = r.uniform(-40, W + 40), r.uniform(-30, 300), r.uniform(80, 170)
        d.ellipse([x - rr, y - rr * .45, x + rr, y + rr * .45], fill=(44 + i, 48 + i, 62 + i))


def tower(d, x, base, h, s=1.0):
    """вышка связи: решётчатая, красно-белая, с антеннами"""
    top = base - h
    for k in range(10):
        y0 = base - h * k / 10
        y1 = base - h * (k + 1) / 10
        w0, w1 = 40 * s * (1 - k / 12), 40 * s * (1 - (k + 1) / 12)
        col = (210, 50, 44) if k % 2 == 0 else (236, 232, 226)
        d.polygon([(x - w0, y0), (x + w0, y0), (x + w1, y1), (x - w1, y1)], fill=col, outline=OUT)
        d.line([x - w0, y0, x + w1, y1], fill=OUT, width=1.5)
        d.line([x + w0, y0, x - w1, y1], fill=OUT, width=1.5)
    d.line([x, top, x, top - 60 * s], fill=OUT, width=4 * s)
    for k in range(3):
        y = top + 20 * s + k * 34 * s
        d.rectangle([x - 26 * s, y, x - 14 * s, y + 26 * s], fill=(236, 232, 226), outline=OUT, width=2)   # панели антенн
        d.rectangle([x + 14 * s, y, x + 26 * s, y + 26 * s], fill=(236, 232, 226), outline=OUT, width=2)
    return (x, top - 60 * s)


def khrush(d, x0, base, w=300, floors=5, lit=(1, 3, 7, 12)):
    fh = 46
    d.rectangle([x0, base - fh * floors, x0 + w, base], fill=(176, 170, 160), outline=OUT, width=4)
    d.rectangle([x0 - 6, base - fh * floors - 12, x0 + w + 6, base - fh * floors], fill=(110, 104, 100), outline=OUT, width=3)
    n = 0
    for f in range(floors):
        for c in range(6):
            wx, wy = x0 + 18 + c * (w - 30) / 6, base - fh * (f + 1) + 12
            on = n in lit
            d.rectangle([wx, wy, wx + 28, wy + 24], fill=(255, 214, 130) if on else (40, 46, 60), outline=OUT, width=2)
            n += 1
    d.rectangle([x0 + w / 2 - 18, base - 40, x0 + w / 2 + 18, base], fill=(70, 60, 54), outline=OUT, width=3)   # подъезд
    return base - fh * floors - 12


def domik(d, x0, base, s=1.0, lit=True):
    """частный домик: обшивка доской, двускатная жестяная крыша, труба, ставни, крыльцо, забор, бочка, поленница"""
    w, h = 220 * s, 120 * s
    d.rectangle([x0, base - h, x0 + w, base], fill=(150, 112, 78), outline=OUT, width=3)
    for k in range(1, 8):
        y = base - h + k * h / 8
        d.line([x0 + 3, y, x0 + w - 3, y], fill=(126, 92, 62), width=2)
    d.rectangle([x0 + w * .62, base - h - 92 * s, x0 + w * .62 + 22 * s, base - h - 30 * s], fill=(120, 70, 60), outline=OUT, width=2)   # труба
    d.polygon([(x0 - 18 * s, base - h), (x0 + w / 2, base - h - 86 * s), (x0 + w + 18 * s, base - h)], fill=(150, 46, 40), outline=OUT)
    for k in range(1, 6):
        d.line([x0 - 18 * s + k * (w + 36 * s) / 12, base - h - k * 86 * s / 6, x0 - 18 * s + k * (w + 36 * s) / 12, base - h], fill=(126, 36, 32), width=2)
    d.polygon([(x0 + w / 2 - 22 * s, base - h - 24 * s), (x0 + w / 2 + 22 * s, base - h - 24 * s), (x0 + w / 2, base - h - 60 * s)], fill=(40, 46, 60), outline=OUT)   # слуховое окно
    for i, wx in enumerate((x0 + 22 * s, x0 + 92 * s)):
        on = lit and i == 0
        d.rectangle([wx, base - h + 30 * s, wx + 44 * s, base - h + 76 * s], fill=(255, 214, 130) if on else (40, 46, 60), outline=OUT, width=3)
        d.line([wx + 22 * s, base - h + 30 * s, wx + 22 * s, base - h + 76 * s], fill=OUT, width=2)
        d.line([wx, base - h + 53 * s, wx + 44 * s, base - h + 53 * s], fill=OUT, width=2)
        for sx in (wx - 14 * s, wx + 44 * s):   # ставни
            d.rectangle([sx, base - h + 28 * s, sx + 14 * s, base - h + 78 * s], fill=(70, 110, 120), outline=OUT, width=2)
    d.rectangle([x0 + w - 56 * s, base - 84 * s, x0 + w - 16 * s, base], fill=(96, 66, 46), outline=OUT, width=3)   # дверь
    d.rectangle([x0 + w - 70 * s, base - 4 * s, x0 + w + 4 * s, base + 10 * s], fill=(120, 90, 64), outline=OUT, width=2)   # крыльцо
    d.rectangle([x0 + w + 20 * s, base - 46 * s, x0 + w + 54 * s, base], fill=(60, 90, 140), outline=OUT, width=3)   # бочка
    d.line([x0 + w + 20 * s, base - 30 * s, x0 + w + 54 * s, base - 30 * s], fill=OUT, width=2)
    for k in range(3):   # поленница
        for j in range(4 - k):
            cx = x0 - 50 * s + j * 14 * s + k * 7 * s
            cy = base - 8 * s - k * 13 * s
            d.ellipse([cx - 7 * s, cy - 7 * s, cx + 7 * s, cy + 7 * s], fill=(190, 150, 100), outline=OUT, width=1.5)
    for k in range(-2, 17):   # забор
        fx = x0 - 70 * s + k * 18 * s
        d.polygon([(fx, base + 4), (fx + 12 * s, base + 4), (fx + 12 * s, base - 40 * s), (fx + 6 * s, base - 48 * s), (fx, base - 40 * s)], fill=(170, 140, 100), outline=OUT)
    return base - h - 86 * s


def sea(d, level, t=0.0, col=(26, 40, 70)):
    pts = [(x, level + 8 * math.sin(x / 40 + t) + 5 * math.sin(x / 17 + t * 2)) for x in range(-10, W + 20, 8)]
    d.polygon(pts + [(W + 20, H), (-10, H)], fill=col)
    d.line(pts, fill=(220, 230, 240), width=4)
    r = random.Random(7)
    for j in range(22):
        y = level + 30 + j * 24
        x = r.uniform(-50, W)
        d.line([x, y, x + r.uniform(60, 140), y], fill=(70, 90, 140), width=2)


def rain(img, n=220, seed=1):
    d = ImageDraw.Draw(img, "RGBA")
    r = random.Random(seed)
    for _ in range(n):
        x, y, l = r.uniform(-100, W), r.uniform(0, H), r.uniform(22, 44)
        d.line([(x, y), (x + l * .35, y + l)], fill=(190, 200, 220, 100), width=2)


def caption(img, txt, y=150, size=58, col=(244, 238, 228)):
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FB, size)
    d.text(((W - f.getlength(txt)) / 2, y), txt, font=f, fill=col, stroke_width=6, stroke_fill=(10, 10, 12))


if __name__ == "__main__":
    # --- кадр 1: сопка-остров с домом и вышкой ---
    img = Image.new("RGB", (W * K, H * K))
    d = SD(img, 0, 0, K)
    sky(d)
    for x0, w_, h_ in ((40, 90, 40), (600, 120, 50)):   # далёкие острова-сопки
        d.ellipse([x0, 840 - h_, x0 + w_, 840 + h_], fill=(50, 56, 72))
    HILLY = lambda x: 900 - 236 * (1.0 if abs(x - 360) < 225 else math.exp(-((abs(x - 360) - 225) / 85) ** 2))
    hill = [(x, HILLY(x)) for x in range(-20, W + 40, 10)]
    d.polygon(hill + [(W + 40, H), (-20, H)], fill=(60, 74, 62))
    for x in (40, 70, 100, 620, 650, 680):   # кусты на склонах
        y = HILLY(x)
        d.ellipse([x - 22, y - 16, x + 22, y + 14], fill=(48, 64, 52))
    tip = tower(d, 545, 666, 320, .85)
    domik(d, 220, 664, .85)
    chibi(d, "vlad", 440, 666, .6, 0, "neutral", -1)   # герой во дворе
    sea(d, 840)
    img = img.resize((W, H), Image.LANCZOS)
    glow(img, (tip[0], tip[1]), 26, (255, 40, 30), 1.0)   # красный огонь на вышке
    glow(img, (258, 612), 30, (255, 200, 120), .5)
    rain(img)
    caption(img, "ОРЛИНОЕ ГНЕЗДО", y=110)
    d2 = ImageDraw.Draw(img)
    f = ImageFont.truetype(FB, 30)
    d2.rounded_rectangle([W / 2 - 150, 192, W / 2 + 150, 242], radius=25, fill=(150, 30, 30), outline=(10, 10, 12), width=3)
    d2.text((W / 2 - f.getlength("ТЕПЕРЬ ОСТРОВ") / 2, 200), "ТЕПЕРЬ ОСТРОВ", font=f, fill=(255, 255, 255))
    img.save(os.path.join(OUTD, "kadr1_ostrov.png"))

    # --- кадр 2: герой во дворе у дома, за забором — море, рядом вышка ---
    img = Image.new("RGB", (W * K, H * K))
    d = SD(img, 0, 0, K)
    sky(d, (24, 28, 40), (90, 96, 116))
    sea(d, 700, 1.0)
    for x0, y0 in ((60, 690), (420, 700), (600, 690)):   # торчащие из воды крыши
        d.rectangle([x0, y0 - 30, x0 + 90, y0 + 10], fill=(110, 100, 96), outline=OUT, width=3)
    d.polygon([(0, 1280), (0, 860), (W, 880), (W, 1280)], fill=(70, 90, 64))      # двор, трава
    tip = tower(d, 610, 880, 720, 1.3)
    top = domik(d, -60, 880, 1.7)
    d.rectangle([0, 1000, W, 1280], fill=(84, 76, 66))      # тропинка/земля у крыльца
    chibi(d, "vlad", 420, 1120, 2.6, .2, "neutral", -1)
    img = img.resize((W, H), Image.LANCZOS)
    glow(img, (tip[0], tip[1]), 30, (255, 40, 30), 1.0)
    rain(img, seed=2)
    img.save(os.path.join(OUTD, "kadr2_krysha.png"))

    # --- кадр 3: крупный план ---
    img = Image.new("RGB", (W * K, H * K))
    d = SD(img, 0, 0, K)
    sky(d, (30, 34, 48), (80, 88, 108))
    sea(d, 820, 2.0)
    tower(d, 560, 1280, 1300, 2.0)
    chibi(d, "vlad", 330, 1700, 7.0, .4, "angry", 1)
    img = img.resize((W, H), Image.LANCZOS)
    rain(img, seed=3)
    img.save(os.path.join(OUTD, "kadr3_krupno.png"))
    print("ok")
