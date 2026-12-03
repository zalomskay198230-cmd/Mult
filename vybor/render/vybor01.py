"""«ВЫ РЕШАЕТЕ». Серия 1: «каждое моё решение принимаете вы»; пустой город на закате; рация — «час до заката»;
вода или обрез. Стиль — showcase.py (персонаж со скелетом, параллакс, лучи, пыль, грейдинг).
Запуск: python3 vybor01.py ../tts/v01 ../vybor01.mp4"""
import os, sys, math, random, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "krepost", "render"))
_argv = sys.argv[:]
sys.argv[1:3] = [os.path.join(ROOT, "krepost", "tts", "s01"), "x.mp4"]
import seriya01 as K           # субтитры с цензурой, плашки, крупный текст
sys.argv[:] = [_argv[0]]
import showcase as S           # персонаж, слои города, лучи, пыль, грейдинг
sys.argv[:] = _argv
import toonlib
toonlib.TTS = sys.argv[1] if len(sys.argv) > 1 else "../tts/v01"
toonlib.OUT = sys.argv[2] if len(sys.argv) > 2 else "../vybor01.mp4"
from toonlib import setup, run, dur, shake, glow, FONT_SUB
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import numpy as np

W, H, SS, F = S.W, S.H, S.SS, K.F
YEL, RED, WHITE, GREEN = K.YEL, K.RED, K.WHITE, K.GREEN
pill, big = K.pill, K.B.M.big
INK = S.INK
WATERC, GUNC = (70, 150, 230), (220, 80, 60)

LINES = {
    "01": "С сегодняшнего дня каждое моё решение принимаете *вы*. Если я умру — это будет ^ваша вина^.",
    "02": "Я проснулся, а город ^пустой^. Ни людей. Ни машин. Только тишина.",
    "03": "И голос из *рации*:",
    "04": "«Если ты слышишь — у тебя ^час до заката^».",
    "05": "Передо мной две вещи. Канистра *воды* на три дня. И *обрез* с двумя патронами.",
    "06": "Унести могу только ^одно^.",
    "07": "*Вода*… или *оружие*? От вашего ответа зависит, доживу ли я до ^второй серии^.",
}
PLAN = [(f"k{k}", [(k, 0.05)], 0.12) for k in LINES]
PLAN[0] = ("k01", [("01", 0.4)], 0.2)
PLAN[3] = ("k04", [("04", 0.2)], 0.3)
PLAN[-1] = ("k07", [("07", 0.05)], 1.6)
setup(LINES, PLAN)
toonlib.draw_subs = K.draw_caps
FRAME_I = [0]


def P(cue, key, t):
    return max(0.0, (t - cue[key]) / dur(key + ".mp3"))


def ease(x):
    return S.ease(x)


def hud(img, timer=None):
    d = ImageDraw.Draw(img)
    for i, (lab, val, c) in enumerate((("ДЕНЬ", "1", YEL), ("ДО ЗАКАТА", timer or "—", RED if timer else (200, 200, 210)))):
        x0 = 40 + i * 340
        lay = img.crop((x0, 40, x0 + 300, 124)).point(lambda v: v * .4)
        img.paste(lay, (x0, 40))
        d.rounded_rectangle([x0, 40, x0 + 300, 124], radius=14, outline=(255, 190, 120), width=3)
        d.text((x0 + 150 - F(20).getlength(lab) / 2, 48), lab, font=F(20), fill=(250, 226, 200))
        fv = F(38, FONT_SUB)
        d.text((x0 + 150 - fv.getlength(val) / 2, 72), val, font=fv, fill=c)


# ---------------- реквизит ----------------
def radio(d, x, y, s, led=True):
    d.rounded_rectangle([x - 34 * s, y - 120 * s, x + 34 * s, y], radius=12 * s, fill=INK)
    d.rounded_rectangle([x - 30 * s, y - 116 * s, x + 30 * s, y - 4 * s], radius=10 * s, fill=(46, 48, 52))
    d.rectangle([x + 14 * s, y - 170 * s, x + 22 * s, y - 116 * s], fill=INK)                 # антенна
    for k in range(5):
        d.line([x - 20 * s, y - 96 * s + k * 10 * s, x + 20 * s, y - 96 * s + k * 10 * s], fill=(26, 26, 30), width=max(1, int(3 * s)))
    d.rounded_rectangle([x - 22 * s, y - 40 * s, x + 22 * s, y - 16 * s], radius=4 * s, fill=(70, 150, 90) if led else (40, 50, 44))
    d.ellipse([x - 26 * s, y - 112 * s, x - 14 * s, y - 100 * s], fill=(90, 255, 120) if led else (40, 60, 44))


def canister(d, x, y, s):
    d.rounded_rectangle([x - 64 * s, y - 130 * s, x + 64 * s, y], radius=16 * s, fill=INK)
    d.rounded_rectangle([x - 60 * s, y - 126 * s, x + 60 * s, y - 4 * s], radius=14 * s, fill=(60, 130, 210))
    d.rounded_rectangle([x - 50 * s, y - 112 * s, x - 30 * s, y - 20 * s], radius=8 * s, fill=(120, 190, 250))     # блик
    d.rounded_rectangle([x + 10 * s, y - 160 * s, x + 40 * s, y - 126 * s], radius=6 * s, fill=(240, 240, 240), outline=INK, width=max(1, int(3 * s)))
    d.arc([x - 40 * s, y - 170 * s, x + 6 * s, y - 116 * s], 180, 360, fill=INK, width=max(2, int(8 * s)))        # ручка
    d.rectangle([x - 60 * s, y - 70 * s, x + 60 * s, y - 50 * s], fill=(40, 100, 170))                             # уровень воды


def shotgun(d, x, y, s, shells=True):
    d.polygon([(x - 150 * s, y - 20 * s), (x - 60 * s, y - 34 * s), (x - 50 * s, y - 6 * s), (x - 140 * s, y + 18 * s)], fill=INK)
    d.polygon([(x - 146 * s, y - 16 * s), (x - 62 * s, y - 30 * s), (x - 54 * s, y - 8 * s), (x - 138 * s, y + 13 * s)], fill=(120, 78, 48))   # приклад
    for k in (-8, 8):   # два ствола
        d.rectangle([x - 60 * s, y - 22 * s + k * s, x + 140 * s, y - 10 * s + k * s], fill=INK)
        d.rectangle([x - 58 * s, y - 20 * s + k * s, x + 138 * s, y - 12 * s + k * s], fill=(120, 124, 132))
    d.ellipse([x - 40 * s, y - 2 * s, x - 10 * s, y + 24 * s], outline=INK, width=max(2, int(5 * s)))              # скоба
    if shells:
        for k in range(2):
            sx = x + 40 * s + k * 34 * s
            d.rounded_rectangle([sx - 10 * s, y + 30 * s, sx + 10 * s, y + 80 * s], radius=4 * s, fill=INK)
            d.rounded_rectangle([sx - 8 * s, y + 32 * s, sx + 8 * s, y + 64 * s], radius=3 * s, fill=(200, 40, 40))
            d.rectangle([sx - 8 * s, y + 64 * s, sx + 8 * s, y + 78 * s], fill=(214, 176, 70))


# ---------------- улица (как в демо, но управляемая) ----------------
def street(t, cam, hero_x, walk=0.0, phase=0.0, turn=0.0, blink=False, zoom=1.0, zc=None, props=None, hero_on=True, carry=None, front=None):
    img = Image.new("RGB", (W * SS, H * SS))
    for lay, k in ((S.SKY, .05), (S.FAR, .18), (S.MID, .45), (S.GRD, 1.0)):
        ox = int(-cam * k * SS) - int(80 * SS * k)
        box = (-ox, 0, -ox + W * SS, H * SS)
        if lay.mode == "RGBA":
            c = lay.crop(box); img.paste(c, (0, 0), c)
        else:
            img.paste(lay.crop(box), (0, 0))
    d = ImageDraw.Draw(img)
    for x0, y0, s, ph in S.CROWS:
        S.crow(d, (x0 + 80 + t * 90 * s) * SS, (y0 - t * 30 * s + 10 * math.sin(t * 2 + ph)) * SS, s * SS, t, ph)
    hx, hy = (hero_x - cam) * SS, 846 * SS
    if props:
        props(d, hx, hy)
    if hero_on:
        sh_ = Image.new("L", (W * SS, H * SS), 0)
        ImageDraw.Draw(sh_).polygon([(hx - 30 * SS, hy + 240 * SS), (hx + 40 * SS, hy + 240 * SS), (hx - 260 * SS, hy + 330 * SS), (hx - 360 * SS, hy + 320 * SS)], fill=120)
        img.paste((40, 26, 34), (0, 0), sh_.filter(ImageFilter.GaussianBlur(10 * SS)))
        d = ImageDraw.Draw(img)
        S.hero(d, hx, hy, t, phase, walk, turn, blink, carry=carry)
    if front:
        front(d, hx, hy)
    img = img.resize((W, H), Image.LANCZOS)
    img = S.god_rays(img, S.SUN[0] - cam * .05 - 4, S.SUN[1])
    d = ImageDraw.Draw(img, "RGBA")
    for x0, y0, r, ph in S.DUST:
        x = (x0 + t * 14 + 8 * math.sin(t * .7 + ph)) % W
        y = y0 - t * 6 + 6 * math.sin(t * 1.1 + ph)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 220, 170, max(0, int(110 + 80 * math.sin(t * 2 + ph)))))
    if zoom > 1.001:
        cx, cy = zc if zc else (hero_x - cam, 560)
        w, h = W / zoom, H / zoom
        cx = min(W - w / 2, max(w / 2, cx)); cy = min(H - h / 2, max(h / 2, cy))
        img = img.resize((W, H), Image.LANCZOS, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
    return img


def finish(img):
    FRAME_I[0] += 1
    return S.grade(img, FRAME_I[0])


def blink_at(t, marks):
    return any(abs(t - b) < .07 for b in marks)


# ---------------- сцены ----------------
def k01(t, L, cue):   # смотрит в камеру: «каждое решение принимаете вы»
    p = P(cue, "01", t)
    img = street(t, 120, 380, turn=1.0, blink=blink_at(t, (1.3, 4.8)), zoom=1.9 + .25 * t / L, zc=(260, 670))
    if p < .55:
        big(img, "ВЫ РЕШАЕТЕ", 210, YEL, 104)
    else:
        big(img, "ВАША ВИНА", 210, RED, 104)
    return finish(img)


def k02(t, L, cue):   # идёт по пустому городу
    p = P(cue, "02", t)
    dist = 260 * min(1, t / L)
    img = street(t, dist * .55, 180 + dist, walk=1.0, phase=t * 7.2, blink=blink_at(t, (2.2,)))
    lab = "ГОРОД ПУСТОЙ" if p < .45 else ("НИ ЛЮДЕЙ" if p < .65 else ("НИ МАШИН" if p < .82 else "ТИШИНА"))
    pill(img, lab, W / 2, 190, (20, 22, 30), WHITE, 34)
    hud(img)
    return finish(img)


RX = 600   # рация на асфальте (мировая x)


def k03(t, L, cue):   # останавливается — у ног рация
    k = ease(t / (L * .6))
    hx = 440 + 40 * k
    def props(d, hx_, hy_):
        radio(d, (RX - 143) * SS, 1000 * SS, .55 * SS, led=int(t * 4) % 2 == 0)
    img = street(t, 143, hx, walk=1 - k, phase=t * 7.2, props=props)
    glow(img, (RX - 143 - 6, 1000 - 60), 30, (90, 255, 120), .6 + .4 * (int(t * 4) % 2))
    pill(img, "РАЦИЯ", W / 2, 190, (20, 22, 30), GREEN, 36)
    hud(img)
    return finish(img)


def radio_close(t, timer_k=0.0):
    img = Image.new("RGB", (W * SS, H * SS), (70, 58, 62))
    d = ImageDraw.Draw(img)
    r = random.Random(4)
    for _ in range(900):   # асфальт крупно
        x, y = r.uniform(0, W) * SS, r.uniform(0, H) * SS
        rr = r.uniform(2, 7) * SS
        c = r.randint(46, 96)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(c, c - 8, c - 4))
    radio(d, 360 * SS, 980 * SS, 3.6 * SS, led=int(t * 5) % 2 == 0)
    img = img.resize((W, H), Image.LANCZOS)
    glow(img, (360 - 72, 980 - 382), 70, (90, 255, 120), .8 if int(t * 5) % 2 == 0 else .3)
    sun = Image.new("RGB", (W, H))
    ImageDraw.Draw(sun).ellipse([-300, -300, 500, 500], fill=(255, 150, 80))
    img = ImageChops.add(img, sun.filter(ImageFilter.GaussianBlur(120)).point(lambda v: int(v * .5)))
    return img


def k04(t, L, cue):   # голос рации — час до заката
    p = P(cue, "04", t)
    img = radio_close(t)
    arr = np.asarray(img).astype(np.int16)
    arr += np.random.default_rng(int(t * 24)).integers(-20, 20, (H, W, 1))      # помехи
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    img = shake(img, t, 2)
    if p > .45:
        big(img, "60:00", 260, RED, 150)
    hud(img, "60:00" if p > .45 else None)
    return finish(img)


def items_top(t, labels=0.0, zoom=1.0, only=None):
    img = Image.new("RGB", (W * SS, H * SS), (84, 70, 74))
    d = ImageDraw.Draw(img)
    r = random.Random(9)
    for _ in range(700):
        x, y = r.uniform(0, W) * SS, r.uniform(0, H) * SS
        rr = r.uniform(2, 6) * SS
        c = r.randint(60, 104)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(c, c - 10, c - 6))
    d.rectangle([0, 600 * SS, W * SS, 620 * SS], fill=(210, 190, 160))   # разметка
    if only in (None, "w"):
        canister(d, (170 if only is None else 360) * SS, (740 if only is None else 900) * SS, (1.5 if only is None else 2.2) * SS)
    if only in (None, "g"):
        shotgun(d, (470 if only is None else 380) * SS, (830 if only is None else 760) * SS, (1.05 if only is None else 1.5) * SS)
    img = img.resize((W, H), Image.LANCZOS)
    shade = Image.new("L", (W, H), 0)   # длинная тень героя от заката
    ImageDraw.Draw(shade).polygon([(W, 380), (W, 560), (300, 1280), (120, 1280)], fill=110)
    img.paste((30, 20, 26), (0, 0), shade.filter(ImageFilter.GaussianBlur(30)))
    sun = Image.new("RGB", (W, H))
    ImageDraw.Draw(sun).ellipse([300, -400, 1100, 400], fill=(255, 150, 80))
    img = ImageChops.add(img, sun.filter(ImageFilter.GaussianBlur(140)).point(lambda v: int(v * .45)))
    if zoom > 1.001:
        w, h = W / zoom, H / zoom
        img = img.resize((W, H), Image.LANCZOS, box=(W / 2 - w / 2, H / 2 - h / 2, W / 2 + w / 2, H / 2 + h / 2))
    if labels > 0:
        if labels > .3:
            pill(img, "ВОДА · 3 ДНЯ", 180, 420, (20, 40, 70), (150, 210, 255), 28)
        if labels > .7:
            pill(img, "ОБРЕЗ · 2 ПАТРОНА", 470, 720, (70, 20, 20), (255, 170, 150), 28)
    return img


def timer_at(t_abs):
    sec = max(0, 3600 - int((t_abs - toonlib.span("k04")[0]) * 37))   # ускоренный отсчёт
    return f"{sec // 60:02d}:{sec % 60:02d}"


def k05(t, L, cue):   # две вещи
    p = P(cue, "05", t)
    img = items_top(t, labels=p, zoom=1.0 + .08 * t / L)
    hud(img, timer_at(toonlib.span("k05")[0] + t))
    return finish(img)


def k06(t, L, cue):   # стоит между ними: унести могу одно
    def props(d, hx_, hy_):
        canister(d, hx_ - 150 * SS, hy_ + 250 * SS, .55 * SS)
        shotgun(d, hx_ + 170 * SS, hy_ + 232 * SS, .45 * SS, shells=True)
    img = street(t, 160, 520, blink=blink_at(t, (.9,)), props=props)
    big(img, "ТОЛЬКО ОДНО", 300, RED, 96)
    hud(img, timer_at(toonlib.span("k06")[0] + t))
    return finish(img)


def card(img, x0, y0, w, h, art, num, title, col, a, pulse):
    art = art.resize((w, int(w * H / W)), Image.LANCZOS)
    top = max(0, int(art.height * .5 - h * .45))
    art = art.crop((0, top, w, top + h))
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=28, fill=255)
    lay = img.copy()
    gl = Image.new("RGB", (W, H))
    ImageDraw.Draw(gl).rounded_rectangle([x0 - 8, y0 - 8, x0 + w + 8, y0 + h + 8], radius=36, fill=tuple(int(c * (.5 + .5 * pulse)) for c in col))
    lay = ImageChops.add(lay, gl.filter(ImageFilter.GaussianBlur(20)))
    lay.paste(art, (x0, y0), m)
    sh = Image.new("L", (w, h), 0)
    sd = ImageDraw.Draw(sh)
    for yy in range(h // 2, h):
        sd.line([0, yy, w, yy], fill=int(230 * (yy - h / 2) / (h / 2)))
    lay.paste((6, 6, 10), (x0, y0), ImageChops.multiply(sh, m))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=28, outline=col, width=5)
    d.ellipse([x0 + w / 2 - 34, y0 - 34, x0 + w / 2 + 34, y0 + 34], fill=col, outline=(10, 10, 14), width=5)
    fn = F(40, FONT_SUB)
    d.text((x0 + w / 2 - fn.getlength(num) / 2, y0 - 26), num, font=fn, fill=WHITE)
    f = F(36, FONT_SUB)
    for i, ln in enumerate(title.split("\n")):
        d.text((x0 + w / 2 - f.getlength(ln) / 2, y0 + h - 100 + i * 42), ln, font=f, fill=WHITE)
    return Image.blend(img, lay, a)


_ART = {}


def k07(t, L, cue):   # поворачивается к камере → вода или оружие
    p = P(cue, "07", t)
    if p < .25:
        turn = ease(p / .2)
        img = street(t, 160, 520, turn=turn, zoom=1 + .9 * ease(p / .25), zc=(360, 520), blink=False)
        hud(img, timer_at(toonlib.span("k07")[0] + t))
        return finish(img)
    if not _ART:
        _ART["w"] = items_top(0, only="w")
        _ART["g"] = items_top(0, only="g")
    bg = street(t, 160, 520, turn=1.0, zoom=1.9, zc=(360, 520), blink=blink_at(t, (3.0,))).filter(ImageFilter.GaussianBlur(9))
    img = Image.blend(bg, Image.new("RGB", (W, H)), .5)
    d = ImageDraw.Draw(img)
    f = F(46, FONT_SUB)
    d.text(((W - f.getlength("ЧТО Я БЕРУ?")) / 2, 170), "ЧТО Я БЕРУ?", font=f, fill=WHITE, stroke_width=5, stroke_fill=(8, 8, 10))
    pulse = .5 + .5 * math.sin(t * 4)
    k = t - L * .25
    img = card(img, 36, 300, 310, 480, _ART["w"], "1", "ВОДА", WATERC, min(1, k / .3), pulse)
    img = card(img, 374, 300, 310, 480, _ART["g"], "2", "ОРУЖИЕ", GUNC, min(1, max(0, k - .25) / .3), 1 - pulse)
    d = ImageDraw.Draw(img)
    d.ellipse([W / 2 - 40, 500, W / 2 + 40, 580], fill=YEL, outline=(10, 10, 14), width=5)
    fi = F(24, FONT_SUB)
    d.text((W / 2 - fi.getlength("ИЛИ") / 2, 525), "ИЛИ", font=fi, fill=(20, 20, 24))
    hud(img, timer_at(toonlib.span("k07")[0] + t))
    return finish(img)


def bed(path, total, radio_at, choice_at):
    sr = 44100
    n = int(total * sr)
    g = np.random.default_rng(3)
    tt = np.arange(n) / sr
    mix = np.convolve(g.normal(0, 1, n), np.ones(600) / 600, "same") * 3 * (1 + .5 * np.sin(tt * .9))   # ветер
    s2, l2 = toonlib.span("k02")
    for k in range(int(l2 * 7.2 / math.pi)):   # шаги во второй сцене
        t0 = s2 + (k * math.pi + math.pi / 2) / 7.2
        i = int(t0 * sr); m = int(.12 * sr)
        tk = np.arange(m) / sr
        mix[i:i + m] += (np.convolve(g.normal(0, 1, m), np.ones(5) / 5, "same") * np.exp(-tk * 40) * .35)[: max(0, n - i)]
    for t0 in (s2 + .4, s2 + 1.6):   # вороны
        i = int(t0 * sr); m = int(.35 * sr)
        tk = np.arange(m) / sr
        f = 520 + 120 * np.sin(2 * np.pi * 6 * tk)
        caw = np.sign(np.sin(2 * np.pi * np.cumsum(f) / sr)) * .05 * np.exp(-tk * 7) * (1 - np.exp(-tk * 80))
        mix[i:i + m] += np.convolve(caw, np.ones(8) / 8, "same")[: max(0, n - i)]
    a = int(radio_at * sr)   # шипение рации
    mix[a:a + int(.6 * sr)] += g.normal(0, .25, min(int(.6 * sr), n - a)) * np.linspace(1, .2, min(int(.6 * sr), n - a))
    for t0 in (0.4, choice_at):   # низкие удары
        i = int(t0 * sr); m = int(2 * sr); tk = np.arange(m) / sr
        mix[i:i + m] += (.5 * np.sin(2 * np.pi * (40 + 20 * np.exp(-tk * 4)) * tk) * np.exp(-tk * 1.5))[: max(0, n - i)]
    c0 = int(toonlib.span("k05")[0] * sr)   # пульс-тикание таймера с момента рации
    k = 0
    while c0 + k * sr // 2 < n:
        i = c0 + k * sr // 2; m = int(.03 * sr)
        mix[i:i + m] += (np.sin(2 * np.pi * 1200 * np.arange(m) / sr) * .06)[: max(0, n - i)]
        k += 1
    mix[-int(.8 * sr):] *= np.linspace(1, 0, int(.8 * sr))
    (np.tanh(mix * 1.1) * .45).astype(np.float32).tofile(path)


if __name__ == "__main__":
    out = toonlib.OUT
    if os.environ.get("PREVIEW"):
        run({n: globals()[n] for n, *_ in PLAN})
        sys.exit()
    toonlib.OUT = out + ".voice.mp4"
    run({n: globals()[n] for n, *_ in PLAN})
    b = out + ".bed.f32"
    bed(b, toonlib.TOTAL, toonlib.span("k04")[0], toonlib.span("k07")[0] + toonlib.span("k07")[1] * .25)
    subprocess.check_call(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", toonlib.OUT, "-f", "f32le", "-ar", "44100", "-ac", "1", "-i", b,
                           "-filter_complex", "[0:a]volume=1.3[v];[1:a]volume=0.8[b];[v][b]amix=inputs=2:duration=first:normalize=0[a]",
                           "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out])
    os.remove(b); os.remove(toonlib.OUT)
    print("готово:", out)
