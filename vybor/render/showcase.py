"""Демо «максимум графики» без нейросетей: персонаж со скелетом (ходьба, остановка, поворот головы, моргание),
закатный пустой город в 4 слоя параллакса, лучи солнца, пыль, вороны, цветокоррекция, зерно, звук.
python3 showcase.py <out.mp4>"""
import sys, os, math, random, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

OUT = sys.argv[1] if len(sys.argv) > 1 else "showcase.mp4"
W, H, FPS, SS = 720, 1280, 24, 2           # SS — суперсэмплинг
DUR = 6.5
INK = (22, 18, 20)
SUN = (590, 575)                            # солнце в мировых координатах дальнего плана


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


# ---------------- фон: слои параллакса ----------------
def sky_layer():
    img = Image.new("RGB", (W * SS * 2, H * SS))
    a = np.zeros((H * SS, W * SS * 2, 3), np.float32)
    y = np.linspace(0, 1, H * SS)[:, None]
    top, mid, low = np.array([46, 52, 96]), np.array([226, 120, 90]), np.array([255, 196, 120])
    col = np.where(y < .45, top + (mid - top) * (y / .45), mid + (low - mid) * ((y - .45) / .55))
    a[:] = col[:, None, :]
    yy, xx = np.mgrid[0:H * SS, 0:W * SS * 2].astype(np.float32)
    sx, sy = SUN[0] * SS, SUN[1] * SS
    dd = np.sqrt((xx - sx) ** 2 + (yy - sy) ** 2)
    a += (np.exp(-dd / (260 * SS)) * 90)[..., None] * np.array([1, .75, .45])
    a += (np.exp(-dd / (40 * SS)) * 255)[..., None] * np.array([1, .95, .8])
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    r = random.Random(3)
    for _ in range(9):   # перистые облака, подсвеченные снизу
        cx, cy, w = r.uniform(0, W * 2) * SS, r.uniform(120, 420) * SS, r.uniform(160, 380) * SS
        for k in range(6):
            d.ellipse([cx - w + k * w * .3, cy - 14 * SS + k * 3 * SS, cx - w * .2 + k * w * .3, cy + 10 * SS],
                      fill=(255, 170, 130, 70))
    return img.filter(ImageFilter.GaussianBlur(3 * SS))


def panel_block(d, x, base, w, floors, col, win_lit, r, s=1.0, balcony=True):
    fh = 34 * s
    top = base - floors * fh
    d.rectangle([x, top, x + w, base], fill=col)
    dark = tuple(int(c * .78) for c in col)
    d.rectangle([x + w - 10 * s, top, x + w, base], fill=dark)                     # теневая грань
    for f in range(floors):
        for c in range(int(w // (30 * s))):
            wx, wy = x + 10 * s + c * 30 * s, top + 8 * s + f * fh
            lit = r.random() < win_lit
            d.rectangle([wx, wy, wx + 16 * s, wy + 18 * s], fill=(255, 200, 120) if lit else tuple(int(v * .55) for v in col))
            if balcony and c % 3 == 1 and f > 0:
                d.rectangle([wx - 4 * s, wy + 18 * s, wx + 20 * s, wy + 26 * s], fill=dark)
    d.rectangle([x - 2 * s, top - 6 * s, x + w + 2 * s, top], fill=dark)
    for k in range(int(w // (60 * s))):   # антенны
        ax = x + 20 * s + k * 60 * s
        d.line([ax, top - 6 * s, ax, top - 30 * s], fill=dark, width=max(1, int(2 * s)))
        d.line([ax - 8 * s, top - 24 * s, ax + 8 * s, top - 24 * s], fill=dark, width=max(1, int(2 * s)))


def far_layer():
    img = Image.new("RGBA", (W * SS * 2, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = random.Random(5)
    x = 0
    while x < W * 2 * SS:
        w = r.uniform(120, 220) * SS
        panel_block(d, x, 760 * SS, w, r.randint(9, 16), (120, 96, 120), .04, r, SS * .6, False)
        x += w + r.uniform(10, 40) * SS
    return img.filter(ImageFilter.GaussianBlur(2.5 * SS))


def mid_layer():
    img = Image.new("RGBA", (W * SS * 2, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = random.Random(8)
    x = -40 * SS
    while x < W * 2 * SS:
        w = r.uniform(260, 380) * SS
        panel_block(d, x, 860 * SS, w, r.randint(9, 12), (150, 120, 118), .07, r, SS * .95)
        x += w + r.uniform(60, 140) * SS
    for k in range(14):   # провода и столбы
        px = k * 140 * SS
        d.line([px, 860 * SS, px, 600 * SS], fill=(60, 44, 50), width=5 * SS)
        d.line([px - 30 * SS, 610 * SS, px + 30 * SS, 610 * SS], fill=(60, 44, 50), width=4 * SS)
    for k in range(13):
        x0, x1 = k * 140 * SS, (k + 1) * 140 * SS
        pts = [(x0 + (x1 - x0) * u, 612 * SS + 26 * SS * math.sin(math.pi * u)) for u in np.linspace(0, 1, 12)]
        d.line(pts, fill=(50, 36, 42), width=2 * SS)
    return img.filter(ImageFilter.GaussianBlur(1.2 * SS))


def ground_layer():
    img = Image.new("RGBA", (W * SS * 2, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 860 * SS, W * 2 * SS, H * SS], fill=(84, 70, 74))                         # асфальт
    for k in range(40):
        d.rectangle([k * 120 * SS, 1010 * SS, k * 120 * SS + 70 * SS, 1018 * SS], fill=(210, 190, 160))   # разметка
    d.rectangle([0, 860 * SS, W * 2 * SS, 884 * SS], fill=(120, 104, 100))                    # бордюр
    r = random.Random(4)
    for _ in range(260):   # трещины, мусор
        x, y = r.uniform(0, W * 2) * SS, r.uniform(890, 1280) * SS
        d.line([x, y, x + r.uniform(-30, 30) * SS, y + r.uniform(-6, 6) * SS], fill=(66, 54, 58), width=SS)
    # брошенная машина
    cx, cy = 980 * SS, 960 * SS
    d.rounded_rectangle([cx - 150 * SS, cy - 60 * SS, cx + 150 * SS, cy + 10 * SS], radius=26 * SS, fill=(150, 56, 50))
    d.rounded_rectangle([cx - 90 * SS, cy - 110 * SS, cx + 70 * SS, cy - 50 * SS], radius=24 * SS, fill=(130, 46, 42))
    d.rectangle([cx - 76 * SS, cy - 100 * SS, cx - 10 * SS, cy - 60 * SS], fill=(60, 70, 90))
    d.rectangle([cx + 2 * SS, cy - 100 * SS, cx + 56 * SS, cy - 60 * SS], fill=(60, 70, 90))
    for wx in (cx - 95 * SS, cx + 95 * SS):
        d.ellipse([wx - 34 * SS, cy - 20 * SS, wx + 34 * SS, cy + 48 * SS], fill=(30, 26, 28))
    d.polygon([(cx + 150 * SS, cy - 60 * SS), (cx + 230 * SS, cy - 120 * SS), (cx + 236 * SS, cy - 50 * SS)], fill=(140, 50, 46))   # открытая дверь
    return img


SKY, FAR, MID, GRD = sky_layer(), far_layer(), mid_layer(), ground_layer()


# ---------------- персонаж со скелетом ----------------
SKIN, SKIN_D = (226, 178, 146), (196, 146, 116)
HOOD, HOOD_D = (64, 92, 70), (46, 66, 52)
JEANS, JEANS_D = (40, 44, 58), (28, 30, 42)
SHOE = (236, 234, 228)
HAIR = (34, 26, 24)
RIM = (255, 190, 120)


def capsule(d, a, b, w1, w2, col, rim=None, light=(-1, -.3)):
    ax, ay = a; bx, by = b
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    def poly(off, ww1, ww2):
        ox, oy = off
        return [(ax + nx * ww1 + ox, ay + ny * ww1 + oy), (bx + nx * ww2 + ox, by + ny * ww2 + oy),
                (bx - nx * ww2 + ox, by - ny * ww2 + oy), (ax - nx * ww1 + ox, ay - ny * ww1 + oy)]
    lx, ly = light
    # контур
    d.polygon(poly((0, 0), w1 + 3 * SS, w2 + 3 * SS), fill=INK)
    d.ellipse([ax - w1 - 3 * SS, ay - w1 - 3 * SS, ax + w1 + 3 * SS, ay + w1 + 3 * SS], fill=INK)
    d.ellipse([bx - w2 - 3 * SS, by - w2 - 3 * SS, bx + w2 + 3 * SS, by + w2 + 3 * SS], fill=INK)
    if rim:   # контровой свет от заката — тонкая полоса на стороне солнца
        d.polygon(poly((lx * 3 * SS, ly * 3 * SS), w1, w2), fill=rim)
    off = (-lx * 2 * SS, -ly * 2 * SS) if rim else (0, 0)
    d.polygon(poly(off, w1 - (1.5 * SS if rim else 0), w2 - (1.5 * SS if rim else 0)), fill=col)
    d.ellipse([ax - w1 + off[0], ay - w1 + off[1], ax + w1 + off[0], ay + w1 + off[1]], fill=col)
    d.ellipse([bx - w2 + off[0], by - w2 + off[1], bx + w2 + off[0], by + w2 + off[1]], fill=col)


def pt(o, ang, L):
    return (o[0] + L * math.sin(ang), o[1] + L * math.cos(ang))


def head_side(d, c, s, blink, t):
    x, y = c
    d.ellipse([x - 44 * s, y - 52 * s, x + 44 * s, y + 46 * s], fill=INK)
    d.ellipse([x - 41 * s, y - 49 * s, x + 41 * s, y + 43 * s], fill=SKIN)
    d.polygon([(x + 34 * s, y - 6 * s), (x + 52 * s, y + 10 * s), (x + 36 * s, y + 16 * s)], fill=SKIN, outline=INK)   # нос
    d.chord([x - 34 * s, y + 4 * s, x + 44 * s, y + 46 * s], 0, 180, fill=SKIN_D)                                     # щетина
    d.ellipse([x - 16 * s, y - 6 * s, x - 2 * s, y + 12 * s], fill=SKIN, outline=INK, width=int(2 * s))            # ухо
    d.arc([x - 13 * s, y - 2 * s, x - 5 * s, y + 8 * s], 90, 300, fill=SKIN_D, width=int(2 * s))
    ey = y - 6 * s
    if blink:
        d.line([x + 16 * s, ey, x + 30 * s, ey], fill=INK, width=int(3 * s))
    else:
        d.ellipse([x + 16 * s, ey - 7 * s, x + 30 * s, ey + 6 * s], fill=(245, 242, 236), outline=INK, width=int(2 * s))
        d.ellipse([x + 22 * s, ey - 4 * s, x + 29 * s, ey + 4 * s], fill=(60, 70, 80))
    d.line([x + 14 * s, ey - 14 * s, x + 34 * s, ey - 12 * s], fill=HAIR, width=int(4 * s))                       # бровь
    d.line([x + 26 * s, y + 26 * s, x + 38 * s, y + 25 * s], fill=INK, width=int(2 * s))                          # рот
    wind = 3 * s * math.sin(t * 9)
    hair = [(x - 46 * s, y - 4 * s), (x - 50 * s, y - 34 * s + wind), (x - 36 * s, y - 58 * s), (x - 10 * s, y - 64 * s + wind),
            (x + 14 * s, y - 62 * s), (x + 36 * s, y - 50 * s + wind), (x + 46 * s, y - 30 * s), (x + 30 * s, y - 30 * s),
            (x + 18 * s, y - 38 * s), (x - 4 * s, y - 32 * s), (x - 24 * s, y - 28 * s), (x - 30 * s, y - 8 * s)]
    d.polygon(hair, fill=HAIR, outline=INK)
    d.line([(x - 40 * s, y - 30 * s), (x - 14 * s, y - 56 * s)], fill=(90, 60, 50), width=int(2 * s))            # блик на волосах


def head_front(d, c, s, blink, t, look=0.0):
    x, y = c
    d.ellipse([x - 46 * s, y - 52 * s, x + 46 * s, y + 48 * s], fill=INK)
    d.ellipse([x - 43 * s, y - 49 * s, x + 43 * s, y + 45 * s], fill=SKIN)
    d.chord([x - 40 * s, y + 6 * s, x + 40 * s, y + 46 * s], 0, 180, fill=SKIN_D)
    for sx in (-1, 1):
        d.ellipse([x + sx * 44 * s - 8 * s, y - 8 * s, x + sx * 44 * s + 8 * s, y + 16 * s], fill=SKIN_D, outline=INK, width=int(2 * s))
        ex, ey = x + sx * 18 * s, y - 6 * s
        if blink:
            d.line([ex - 10 * s, ey, ex + 10 * s, ey], fill=INK, width=int(3 * s))
        else:
            d.ellipse([ex - 11 * s, ey - 7 * s, ex + 11 * s, ey + 7 * s], fill=(245, 242, 236), outline=INK, width=int(2 * s))
            d.ellipse([ex - 5 * s + look * 3 * s, ey - 5 * s, ex + 5 * s + look * 3 * s, ey + 5 * s], fill=(60, 70, 80))
            d.ellipse([ex - 2 * s + look * 3 * s, ey - 4 * s, ex + 1 * s + look * 3 * s, ey - 1 * s], fill=(255, 255, 255))
        d.line([ex - 12 * s, ey - 15 * s, ex + 12 * s, ey - 13 * s - sx * 2 * s], fill=HAIR, width=int(4 * s))
    d.line([x - 3 * s, y, x - 6 * s, y + 14 * s, x + 2 * s, y + 15 * s], fill=SKIN_D, width=int(3 * s))
    d.line([x - 10 * s, y + 28 * s, x + 10 * s, y + 27 * s], fill=INK, width=int(2 * s))
    wind = 3 * s * math.sin(t * 9)
    hair = [(x - 46 * s, y - 6 * s), (x - 48 * s, y - 36 * s), (x - 30 * s, y - 60 * s + wind), (x, y - 66 * s),
            (x + 30 * s, y - 60 * s + wind), (x + 48 * s, y - 36 * s), (x + 46 * s, y - 8 * s), (x + 34 * s, y - 30 * s),
            (x + 14 * s, y - 36 * s + wind), (x - 8 * s, y - 30 * s), (x - 26 * s, y - 36 * s), (x - 36 * s, y - 22 * s)]
    d.polygon(hair, fill=HAIR, outline=INK)


def hero(d, hx, hy, t, phase, walk, turn, blink, carry=None):
    """hx, hy — таз; phase — фаза шага; walk 0..1 — амплитуда шага; turn 0..1 — поворот к камере"""
    s = SS * 1.0
    amp = walk
    bob = 7 * s * abs(math.cos(phase)) * amp + 2 * s * math.sin(t * 2.2) * (1 - amp)   # походка / дыхание
    hip = (hx, hy - bob)
    lean = .06 * amp
    chest = pt(hip, math.pi + lean, 150 * s)
    neck = pt(chest, math.pi + lean, 22 * s)
    head_c = (neck[0] + 6 * s, neck[1] - 40 * s)
    sh = (chest[0], chest[1] + 18 * s)
    th, kn = .48 * amp, .7 * amp

    def leg(ph, col, dark=False):
        a_th = th * math.sin(ph)
        a_kn = kn * max(0, math.sin(ph + 1.4))
        knee = pt(hip, a_th, 118 * s)
        ankle = pt(knee, a_th - a_kn, 116 * s)
        toe = (ankle[0] + 40 * s, ankle[1] + 6 * s)
        capsule(d, hip, knee, 26 * s, 20 * s, col)
        capsule(d, knee, ankle, 20 * s, 15 * s, col)
        sc = (190, 188, 182) if dark else SHOE
        d.rounded_rectangle([ankle[0] - 18 * s, ankle[1] - 6 * s, ankle[0] + 46 * s, ankle[1] + 18 * s], radius=10 * s, fill=INK)
        d.rounded_rectangle([ankle[0] - 15 * s, ankle[1] - 3 * s, ankle[0] + 43 * s, ankle[1] + 10 * s], radius=8 * s, fill=(70, 74, 86) if not dark else (50, 52, 60))
        d.rectangle([ankle[0] - 15 * s, ankle[1] + 8 * s, ankle[0] + 43 * s, ankle[1] + 15 * s], fill=sc)

    def arm(ph, col, dark=False):
        a_sh = -.55 * amp * math.sin(ph) + .05
        a_el = .25 + .35 * amp * max(0, -math.sin(ph))
        if carry and not dark:   # несёт тяжёлое: рука прямо вниз, лёгкое покачивание
            a_sh, a_el = .06 * amp * math.sin(ph) + .02, .05
        el = pt(sh, a_sh, 92 * s)
        wr = pt(el, a_sh + a_el, 84 * s)
        capsule(d, sh, el, 18 * s, 14 * s, col)
        capsule(d, el, wr, 14 * s, 12 * s, col)
        if carry and not dark:
            carry(d, wr)
        d.ellipse([wr[0] - 13 * s, wr[1] - 10 * s, wr[0] + 13 * s, wr[1] + 16 * s], fill=SKIN if not dark else SKIN_D, outline=INK, width=int(2 * s))

    arm(phase + math.pi, HOOD_D, True)                 # дальние рука и нога
    leg(phase + math.pi, JEANS_D, True)
    # туловище-худи
    tw = 46 * s
    body = [(hip[0] - tw, hip[1] + 10 * s), (hip[0] + tw, hip[1] + 10 * s), (chest[0] + tw + 6 * s, chest[1] + 10 * s),
            (chest[0] + 20 * s, chest[1] - 8 * s), (chest[0] - 30 * s, chest[1] - 12 * s), (chest[0] - tw - 8 * s, chest[1] + 14 * s)]
    d.polygon([(px + (-3 * s if i in (0, 5) else 3 * s), py) for i, (px, py) in enumerate(body)], fill=INK)
    d.polygon(body, fill=HOOD)
    d.line([(chest[0] - tw - 4 * s, chest[1] + 18 * s), (hip[0] - tw + 2 * s, hip[1] + 4 * s)], fill=RIM, width=int(3 * s))   # тонкий контровой свет по спине
    d.rounded_rectangle([hip[0] - 18 * s, hip[1] - 50 * s, hip[0] + 34 * s, hip[1] - 14 * s], radius=8 * s, fill=HOOD_D)   # карман
    d.ellipse([chest[0] - 52 * s, chest[1] - 26 * s, chest[0] - 6 * s, chest[1] + 16 * s], fill=HOOD_D, outline=INK, width=int(2 * s))   # капюшон
    d.rectangle([hip[0] - tw, hip[1], hip[0] + tw, hip[1] + 14 * s], fill=JEANS)
    leg(phase, JEANS)
    hs = s * 1.15
    head_c = (head_c[0], head_c[1] - 6 * s)
    if turn < .5:
        head_side(d, head_c, hs, blink, t)
    else:
        head_front(d, head_c, hs, blink, t, look=(turn - .5) * 2)
    arm(phase, HOOD)


# ---------------- частицы ----------------
rnd = random.Random(1)
DUST = [(rnd.uniform(0, W), rnd.uniform(300, 1200), rnd.uniform(1, 3.2), rnd.uniform(0, 6)) for _ in range(90)]
CROWS = [(rnd.uniform(-200, 200), rnd.uniform(380, 560), rnd.uniform(.7, 1.2), rnd.uniform(0, 6)) for _ in range(7)]


def crow(d, x, y, s, t, ph):
    f = math.sin(t * 12 + ph)
    d.polygon([(x - 10 * s, y), (x + 10 * s, y), (x + 3 * s, y + 4 * s)], fill=(20, 16, 20))
    d.polygon([(x - 2 * s, y), (x - 22 * s, y - 14 * s * f), (x - 8 * s, y + 2 * s)], fill=(20, 16, 20))
    d.polygon([(x + 2 * s, y), (x + 22 * s, y - 14 * s * f), (x + 8 * s, y + 2 * s)], fill=(20, 16, 20))


def god_rays(img, sx, sy, strength=.55):
    small = img.resize((W // 4, H // 4))
    a = np.asarray(small).astype(np.float32)
    bright = np.clip((a.mean(axis=2) - 200) / 55, 0, 1)
    acc = np.zeros_like(bright)
    cx, cy = sx / 4, sy / 4
    yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
    for k in range(24):   # радиальное размытие яркого
        sc = 1 - k * .03
        xs = np.clip((cx + (xx - cx) * sc).astype(int), 0, W // 4 - 1)
        ys = np.clip((cy + (yy - cy) * sc).astype(int), 0, H // 4 - 1)
        acc += bright[ys, xs] * (1 - k / 24)
    acc /= 12
    rays = Image.fromarray((np.clip(acc, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(4))
    col = Image.new("RGB", (W, H), (255, 190, 120))
    lay = Image.composite(col, Image.new("RGB", (W, H)), rays.point(lambda v: int(v * strength)))
    return ImageChops.add(img, lay)


GRAIN = [np.random.default_rng(i).normal(0, 7, (H, W, 1)).astype(np.float32) for i in range(6)]
yy_, xx_ = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1.15 - .5 * (((xx_ - W / 2) / (W / 2)) ** 2 + ((yy_ - H / 2) / (H / 2)) ** 2), .5, 1)[..., None]


def grade(img, i):
    a = np.asarray(img).astype(np.float32)
    a = a * VIG
    a = (a - 128) * 1.06 + 128                                # контраст
    a[..., 0] *= 1.04; a[..., 2] *= .94                       # тёплый закат
    sh = (a.mean(axis=2, keepdims=True) < 90)
    a = np.where(sh, a * np.array([.95, 1.0, 1.08]), a)        # прохладные тени
    a += GRAIN[i % 6]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


# ---------------- кадр ----------------
WALK_END = 3.9


def frame(i):
    t = i / FPS
    walk = 1 - ease((t - WALK_END + .3) / .5)
    dist = 300 * min(t, WALK_END) / WALK_END                  # сколько прошёл
    cam = dist * .55                                          # камера сопровождает
    turn = ease((t - 4.4) / .45)
    blink = any(abs(t - b) < .07 for b in (1.6, 5.35))
    img = Image.new("RGB", (W * SS, H * SS))
    for lay, k in ((SKY, .05), (FAR, .18), (MID, .45), (GRD, 1.0)):
        ox = int(-cam * k * SS) - int(80 * SS * k)
        if lay.mode == "RGBA":
            img.paste(lay.crop((-ox, 0, -ox + W * SS, H * SS)), (0, 0), lay.crop((-ox, 0, -ox + W * SS, H * SS)))
        else:
            img.paste(lay.crop((-ox, 0, -ox + W * SS, H * SS)), (0, 0))
    d = ImageDraw.Draw(img)
    for x0, y0, s, ph in CROWS:   # вороны улетают
        x = (x0 + 80 + t * 90 * s) * SS
        y = (y0 - t * 30 * s + 10 * math.sin(t * 2 + ph)) * SS
        crow(d, x, y, s * SS, t, ph)
    hx = (180 + dist - cam) * SS
    hy = 846 * SS
    # длинная тень героя от заката
    sh_ = Image.new("L", (W * SS, H * SS), 0)
    ImageDraw.Draw(sh_).polygon([(hx - 30 * SS, hy + 240 * SS), (hx + 40 * SS, hy + 240 * SS), (hx - 260 * SS, hy + 330 * SS), (hx - 360 * SS, hy + 320 * SS)], fill=120)
    img.paste((40, 26, 34), (0, 0), sh_.filter(ImageFilter.GaussianBlur(10 * SS)))
    d = ImageDraw.Draw(img)
    hero(d, hx, hy, t, t * 7.2, walk, turn, blink)
    img = img.resize((W, H), Image.LANCZOS)
    sx = SUN[0] - cam * .05 - 80 * .05
    img = god_rays(img, sx, SUN[1])
    d = ImageDraw.Draw(img, "RGBA")
    for x0, y0, r, ph in DUST:   # пыль в лучах
        x = (x0 + t * 14 + 8 * math.sin(t * .7 + ph)) % W
        y = y0 - t * 6 + 6 * math.sin(t * 1.1 + ph)
        a = int(110 + 80 * math.sin(t * 2 + ph))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 220, 170, max(0, a)))
    # камера: лёгкий наезд в конце, когда герой смотрит в объектив
    z = 1 + .22 * ease((t - 4.4) / 1.6)
    if z > 1.001:
        cx, cy = (180 + dist - cam) + 10, 560
        w, h = W / z, H / z
        cx = min(W - w / 2, max(w / 2, cx)); cy = min(H - h / 2, max(h / 2, cy))
        img = img.resize((W, H), Image.LANCZOS, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
    return grade(img, i)


def sound(path):
    sr = 44100
    n = int(DUR * sr)
    g = np.random.default_rng(3)
    tt = np.arange(n) / sr
    wind = np.convolve(g.normal(0, 1, n), np.ones(600) / 600, "same") * 3 * (1 + .5 * np.sin(tt * .9))
    mix = wind
    for k in range(int(WALK_END * 7.2 / math.pi)):   # шаги в такт походке
        t0 = (k * math.pi + math.pi / 2) / 7.2
        if t0 > WALK_END:
            break
        i = int(t0 * sr); m = int(.12 * sr)
        tk = np.arange(m) / sr
        nz = g.normal(0, 1, m)
        mix[i:i + m] += (np.convolve(nz, np.ones(5) / 5, "same") * np.exp(-tk * 40) * .35)[: n - i]
    for c, t0 in enumerate((.4, 1.1, 2.3)):   # карканье
        i = int(t0 * sr); m = int(.35 * sr)
        tk = np.arange(m) / sr
        f = 520 + 120 * np.sin(2 * np.pi * 6 * tk)
        caw = np.sign(np.sin(2 * np.pi * np.cumsum(f) / sr)) * .05 * np.exp(-tk * 7) * (1 - np.exp(-tk * 80))
        mix[i:i + m] += np.convolve(caw, np.ones(8) / 8, "same")[: n - i]
    i = int(4.4 * sr)   # низкий удар на взгляде в камеру
    m = int(2 * sr); tk = np.arange(m) / sr
    mix[i:i + m] += (.5 * np.sin(2 * np.pi * (40 + 20 * np.exp(-tk * 4)) * tk) * np.exp(-tk * 1.5))[: n - i]
    mix[-int(.5 * sr):] *= np.linspace(1, 0, int(.5 * sr))
    (np.tanh(mix * 1.2) * .7).astype(np.float32).tofile(path)


if __name__ == "__main__":
    tmp = tempfile.mkdtemp()
    for i in range(int(DUR * FPS)):
        frame(i).save(os.path.join(tmp, f"{i:05d}.png"))
    sound(os.path.join(tmp, "a.f32"))
    subprocess.check_call(["ffmpeg", "-nostdin", "-y", "-v", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "%05d.png"),
                           "-f", "f32le", "-ar", "44100", "-ac", "1", "-i", os.path.join(tmp, "a.f32"),
                           "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT])
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)
    print("готово:", OUT)
