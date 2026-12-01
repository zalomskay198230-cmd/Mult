"""«ПОД ВОДОЙ». Финал (зрители выбрали «нырять в Пятёрочку», 92%): под водой полные полки; за стеллажом аквалангист
с топором пишет на витрине «ХОЛОДИЛЬНИК. ТЫ?» и показывает наверх; над сопкой героя дым из его трубы, у берега
десятки лодок — обманутые рассылкой приплыли к нему. «Обманул город, чтобы спасти дом — теперь в доме живёт город».
Без мата. Запуск: python3 potop04.py ../tts/p04 ../potop04.mp4"""
import os, sys, math, random, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_argv = sys.argv[:]
sys.argv[1:3] = [os.path.join(HERE, "..", "tts", "p03_golos"), "x.mp4"]
import potop03 as P3           # акваланг, «Пятёрочка», лежачий герой (= плывущий), чайки; тянет P2/P1/K/HF/MR
sys.argv[:] = _argv
import toonlib
toonlib.TTS = sys.argv[1] if len(sys.argv) > 1 else "../tts/p04"
toonlib.OUT = sys.argv[2] if len(sys.argv) > 2 else "../potop04.mp4"
from toonlib import setup, run, dur, shake, glow, FONT_SUB
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import numpy as np
from flatworld import SD, chibi, OUT

P2, P1 = P3.P2, P3.P2.P1
K, HF, B, MR = P1.K, P1.HF, P1.B, P1.MR
W, H, F = P1.W, P1.H, P1.F
YEL, RED, WHITE, GREEN = P1.YEL, P1.RED, P1.WHITE, P1.GREEN
pill, big, push, SK = P1.pill, P1.big, P1.push, P1.SK
WATER = (20, 70, 110)

# разношёрстная толпа выживших: разные причёски, бороды, очки, одежда, возраст
import flatworld as FW
_SK = [(236, 196, 172), (226, 180, 146), (206, 160, 124), (180, 130, 96), (240, 206, 182)]
_HAIR = [(40, 32, 28), (120, 80, 44), (210, 180, 120), (160, 60, 40), (200, 200, 206), (70, 50, 40)]
_TOP = [(60, 110, 170), (190, 70, 60), (90, 140, 80), (230, 190, 70), (130, 90, 160), (80, 80, 90), (220, 120, 50), (60, 150, 150)]
_PANTS = [(46, 48, 60), (70, 60, 50), (40, 60, 90), (90, 90, 96)]
_STY = ["short", "long", "spiky", "bun", "bald", "short", "long", "bun"]
CROWD = []
_r = random.Random(11)
for i in range(18):
    sty = _STY[i % len(_STY)]
    old = i % 7 == 3
    c = dict(skin=_r.choice(_SK), hair=(200, 200, 206) if old else _r.choice(_HAIR), top=_TOP[i % len(_TOP)],
             pants=_r.choice(_PANTS), shoes=_r.choice([(40, 36, 34), (230, 230, 232), (120, 60, 40)]), style=sty)
    if sty in ("short", "spiky", "bald") and i % 3 == 0:
        c["beard"] = (200, 200, 206) if old else c["hair"]
    if i % 5 == 2:
        c["glasses"] = True
    FW.CHAR[f"c{i}"] = c
    CROWD.append((f"c{i}", .3 if i % 6 == 5 else (.4 if old else _r.uniform(.42, .5))))   # дети ниже, старики чуть ниже

LINES = {
    "01": "Три дня назад я ^обманул^ весь затопленный город. Сегодня он пришёл *за мной*.",
    "02": "Вы выбрали — *нырять* в Пятёрочку.",
    "03": "Восемь метров. Темно. А внутри — *полные полки*. Тушёнка, сгущёнка, консервы. Набиваю сетку.",
    "04": "И тут за стеллажом — луч фонаря. Аквалангист. На поясе — ^топор^.",
    "05": "Он не нападает. Он пишет пальцем на мутной витрине: «*Холодильник. Ты?*»",
    "06": "Я киваю… А он показывает ^наверх^.",
    "07": "Всплываю. Над моей сопкой — ^дым^. Из моей трубы.",
    "08": "У берега — *десятки лодок*. Все, кого я отправил в тёплый лагерь, которого ^нет^.",
    "09": "Короче. Я обманул весь город, чтобы спасти свой *дом*. А теперь в моём доме живёт ^весь город^.",
    "10": "Подпишись. Завтра — *новая* история.",
}
PLAN = [(f"k{k}", [(k, 0.04)], 0.1) for k in LINES]
PLAN[0] = ("k01", [("01", 0.0)], 0.1)
PLAN[8] = ("k09", [("09", 0.05)], 0.4)
PLAN[-1] = ("k10", [("10", 0.05)], 0.9)
setup(LINES, PLAN)
toonlib.draw_subs = K.draw_caps


def P(cue, key, t):
    return max(0.0, (t - cue[key]) / dur(key + ".mp3"))


def hud(img, air="20 мин", depth="—", ac=(120, 210, 250)):
    d = ImageDraw.Draw(img)
    for i, (lab, val, c) in enumerate((("ВОЗДУХ", air, ac), ("ГЛУБИНА", depth, YEL))):
        x0 = 40 + i * 340
        lay = img.crop((x0, 40, x0 + 300, 124)).point(lambda v: v * .4)
        img.paste(lay, (x0, 40))
        d.rounded_rectangle([x0, 40, x0 + 300, 124], radius=14, outline=(110, 150, 210), width=3)
        d.text((x0 + 150 - F(20).getlength(lab) / 2, 48), lab, font=F(20), fill=(200, 216, 240))
        fv = F(38, FONT_SUB)
        d.text((x0 + 150 - fv.getlength(val) / 2, 72), val, font=fv, fill=c)


def bubbles(img, t, x, y, n=10, spread=40):
    d = ImageDraw.Draw(img, "RGBA")
    r = random.Random(int(x))
    for i in range(n):
        ph = (t * .6 + i / n) % 1
        bx = x + r.uniform(-spread, spread) + 6 * math.sin(t * 3 + i)
        by = y - ph * 500
        rr = 3 + 6 * r.random()
        d.ellipse([bx - rr, by - rr, bx + rr, by + rr], outline=(210, 235, 250, int(220 * (1 - ph))), width=2)
    return img


def under(img, k=.55):
    """толща воды: синий тон + затемнение к низу"""
    img = Image.blend(img, Image.new("RGB", (W, H), WATER), k * .5)
    m = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(m)
    for y in range(H):
        md.line([0, y, W, y], fill=int(150 * k * y / H))
    img.paste((4, 14, 30), (0, 0), m)
    return img


# ---------- сцены ----------
HOLOD = tuple(map(int, MR.D(425, 935)))   # сопка Холодильник на карте


def k01(t, L, cue):   # карта ночью: огни тянутся от Холодильника к Орлиному гнезду
    MR.DUR = 4.6
    img = MR.frame(int(3.0 * MR.FPS))
    img = Image.blend(img, Image.new("RGB", (W, H), (4, 8, 22)), .45)
    d = ImageDraw.Draw(img)
    (hx, hy), (mx, my) = HOLOD, MR.ME
    k = t / L
    for i in range(14):
        a = ((k * 1.2 + i / 14) % 1)
        x, y = hx + (mx - hx) * a + 6 * math.sin(i * 3), hy + (my - hy) * a + 6 * math.cos(i * 2)
        glow(img, (x, y), 12, (255, 220, 140), .9)
        d = ImageDraw.Draw(img)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 240, 190))
    f = F(26, FONT_SUB)
    d.text((hx + 16, hy - 10), "ХОЛОДИЛЬНИК", font=f, fill=(150, 200, 255), stroke_width=4, stroke_fill=(10, 10, 14))
    d.text((mx - 60, my - 60), "МОЙ ДОМ", font=f, fill=YEL, stroke_width=4, stroke_fill=(10, 10, 14))
    return img


def store_outside(t, z=0.0):
    img = P3.card_dive()
    img = push(img, z, .5, .5, .45)
    return bubbles(img, t, 360, 1000, 12)


def k02(t, L, cue):
    img = Image.blend(store_outside(t), Image.new("RGB", (W, H)), .3)
    img = P2.choice_banner(img, t, "НЫРЯТЬ", L - .05, sub="92% голосов в опросе")
    hud(img, "20 мин", "8 м")
    return img


def store_inside(t, cans=0, second=0.0, x_hero=200):
    """внутри магазина: ряды полок, плывущий герой с фонарём; second — второй фонарь из-за стеллажа"""
    img = Image.new("RGB", (W * SK, H * SK))
    d = SD(img, 0, 0, SK)
    d.rectangle([0, 0, W, H], fill=(30, 54, 70))
    for row, (y0, s_) in enumerate(((380, .8), (640, 1.0))):
        for x0 in range(-40, W + 40, 260 if row else 200):
            w_ = 220 * s_
            d.rectangle([x0, y0, x0 + w_, y0 + 320 * s_], fill=(80, 70, 60), outline=OUT, width=4)
            for r in range(3):
                y = y0 + 40 + r * 100 * s_
                d.rectangle([x0 + 6, y + 50 * s_, x0 + w_ - 6, y + 60 * s_], fill=(150, 120, 90))
                for c in range(5):
                    col = [(200, 60, 50), (230, 190, 60), (190, 200, 210), (80, 160, 90)][(c + r + x0 // 10) % 4]
                    d.rounded_rectangle([x0 + 12 + c * 40 * s_, y, x0 + 40 + c * 40 * s_, y + 48 * s_], radius=5, fill=col, outline=OUT, width=2)
    d.rectangle([0, 1100, W, H], fill=(54, 60, 64))
    canvas = d.d._image
    hero = P3.lying_hero("angry")
    canvas.paste(hero, (int(x_hero * 2), 1640), hero)
    P3.scuba(d, x_hero + 70, 870, .5)
    # сетка с банками
    d.polygon([(x_hero + 190, 900), (x_hero + 250, 900), (x_hero + 260, 990), (x_hero + 180, 990)], fill=(60, 60, 64), outline=OUT)
    rr = random.Random(5)
    for i in range(cans):
        cx, cy = x_hero + 192 + (i % 3) * 22, 980 - (i // 3) * 22
        d.rounded_rectangle([cx - 9, cy - 11, cx + 9, cy + 11], radius=4, fill=[(200, 60, 50), (230, 190, 60), (190, 200, 210)][i % 3], outline=OUT, width=2)
    img = img.resize((W, H), Image.LANCZOS)
    img = under(img, .5)
    img = P3.beam(img, x_hero + 300, 930, -.25, 520, .25)
    lights = [(x_hero + 420, 860, 260), (x_hero + 150, 930, 160)]
    if second > 0:
        sx = W - 120 * second
        img = P3.beam(img, sx, 760, math.pi + .15, 520 * second, .25)
        lights.append((sx - 200, 780, 260 * second))
    img = P3.darkness(img, lights, .8)
    return bubbles(img, t, x_hero + 170, 900, 8, 20)


def k03(t, L, cue):   # спуск → внутри полные полки, набивает сетку
    p = P(cue, "03", t)
    if p < .3:
        img = store_outside(t, p / .3)
        pill(img, "8 МЕТРОВ", W / 2, 190, (20, 22, 30), YEL, 34)
    else:
        n = int(max(0, (p - .55) / .45) * 10)
        img = store_inside(t, cans=n)
        pill(img, "ПОЛНЫЕ ПОЛКИ" if p < .6 else f"БАНОК: {n}", W / 2, 190, (20, 22, 30), YEL, 34)
    hud(img, f"{int(18 - 6 * p)} мин", "8 м")
    return img


def diver(d, x, y, s, t, point_up=False):
    """аквалангист из троих: лысый в красном, маска, баллон, топор на поясе"""
    P3.scuba(d, x - 40 * s, y - 20 * s, .55 * s)
    chibi(d, "m1", x, y, 1.3 * s, t, "angry", -1, arm="up" if point_up else None)
    d.rounded_rectangle([x - 34 * s, y - 158 * s, x + 2 * s, y - 136 * s], radius=8, fill=(60, 120, 170), outline=OUT, width=3)
    d.line([x + 18 * s, y - 80 * s, x + 24 * s, y - 40 * s], fill=(120, 84, 56), width=6 * s)
    d.polygon([(x + 10 * s, y - 86 * s), (x + 32 * s, y - 90 * s), (x + 32 * s, y - 66 * s)], fill=(176, 182, 190), outline=OUT)


def k04(t, L, cue):   # чужой фонарь, аквалангист с топором
    p = P(cue, "04", t)
    if p < .45:
        img = store_inside(t, cans=10, second=min(1, p / .3))
        pill(img, "НЕ МОЙ ФОНАРЬ", W / 2, 190, (150, 30, 30), WHITE, 34)
    else:
        img = Image.new("RGB", (W * SK, H * SK))
        d = SD(img, 0, 0, SK)
        d.rectangle([0, 0, W, H], fill=(30, 54, 70))
        d.rectangle([0, 300, 200, 1100], fill=(80, 70, 60), outline=OUT, width=4)
        diver(d, 420, 1150, 2.4, t)
        img = img.resize((W, H), Image.LANCZOS)
        img = under(img, .5)
        img = P3.darkness(img, [(420, 760, 320)], .75)
        img = bubbles(img, t, 400, 640, 10)
        if p > .7:
            big(img, "ТОПОР", 300, RED, 110)
    hud(img, "11 мин", "8 м", (255, 200, 90))
    return shake(img, t, 5 if .45 < p < .52 else 0)


def k05(t, L, cue):   # пишет пальцем на мутной витрине
    p = P(cue, "05", t)
    img = Image.new("RGB", (W, H), (60, 96, 104))
    r = np.random.default_rng(3)
    arr = np.asarray(img).astype(np.int16) + r.integers(-14, 14, (H, W, 1))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
    img = under(img, .35)
    d = ImageDraw.Draw(img)
    txt = "ХОЛОДИЛЬНИК.\n      ТЫ?"
    n = int(len(txt) * min(1, max(0, (p - .3) / .6)))
    f = F(66, FONT_SUB)
    for i, ln in enumerate(txt[:n].split("\n")):
        d.text((50, 470 + i * 110), ln, font=f, fill=(170, 210, 210), stroke_width=2, stroke_fill=(90, 130, 130))
    if 0 < n < len(txt):   # палец
        lines = txt[:n].split("\n")
        fx = 50 + f.getlength(lines[-1]) + 10
        fy = 470 + (len(lines) - 1) * 110 + 50
        d.rounded_rectangle([fx - 18, fy - 8, fx + 18, fy + 260], radius=18, fill=(214, 170, 136), outline=OUT, width=4)
    pill(img, "ПИШЕТ НА ВИТРИНЕ", W / 2, 190, (20, 22, 30), WHITE, 32)
    hud(img, "9 мин", "8 м", (255, 200, 90))
    return bubbles(img, t, 380, 1100, 8)


def k06(t, L, cue):   # киваю — показывает наверх
    p = P(cue, "06", t)
    img = Image.new("RGB", (W * SK, H * SK))
    d = SD(img, 0, 0, SK)
    d.rectangle([0, 0, W, H], fill=(30, 60, 80))
    diver(d, 480, 1150, 2.0, t, point_up=p > .5)
    img = img.resize((W, H), Image.LANCZOS)
    img = under(img, .45)
    g = Image.new("RGB", (W, H))
    ImageDraw.Draw(g).polygon([(200, 0), (520, 0), (420, 1280), (300, 1280)], fill=(60, 80, 90))   # свет сверху
    img = ImageChops.add(img, g.filter(ImageFilter.GaussianBlur(40)))
    img = bubbles(img, t, 480, 700, 14)
    if p > .5:
        d = ImageDraw.Draw(img)
        d.polygon([(360, 260), (320, 330), (345, 330), (345, 420), (375, 420), (375, 330), (400, 330)], fill=YEL, outline=(10, 10, 12))
        pill(img, "НАВЕРХ", W / 2, 190, (150, 30, 30), WHITE, 34)
    hud(img, "6 мин", "8 м", RED)
    return img


def surface_island(t, boats=0, people=0, smoke=True):
    img, tip = P1.island(t, hero=False)
    img = Image.blend(img, Image.new("RGB", (W, H), (200, 190, 170)), .12)
    if boats or people:
        lay = Image.new("RGBA", (W * SK, H * SK), (0, 0, 0, 0))
        d = SD(lay, 0, 0, SK)
        rr = random.Random(6)
        for i in range(people):   # люди на острове — все разные
            x = 150 + i * (440 / max(1, people)) + rr.uniform(-8, 8)
            who, sc = CROWD[i % len(CROWD)]
            chibi(d, who, x, 666, sc, t + i, ["neutral", "smile", "sad"][i % 3], rr.choice((-1, 1)), arm="up" if i % 5 == 1 else None)
        for i in range(boats):    # лодки у берега, в каждой свой экипаж
            x = 40 + (i % 8) * 92 + rr.uniform(-10, 10)
            y = 850 + (i // 8) * 70 + rr.uniform(-6, 6)
            crew = [CROWD[(i * 3 + j + 5) % len(CROWD)][0] for j in range(1 + i % 3)]
            P1.boat(d, x, y, .45, t + i, wave=i % 4 == 0, axe=False, crew=crew)
        lay = lay.resize((W, H), Image.LANCZOS)
        img.paste(lay, (0, 0), lay)
    if smoke:
        P2.smoke(img, 220 + .62 * 220 * .85 + 9, 664 - 120 * .85 - 92 * .85, t, .9)
    glow(img, (258, 612), 34, (255, 190, 100), .8)
    return img


def k07(t, L, cue):   # всплываю: дым из моей трубы
    p = P(cue, "07", t)
    img = surface_island(t, people=2)
    lay = Image.new("RGBA", (W * SK, H * SK), (0, 0, 0, 0))
    d = SD(lay, 0, 0, SK)
    chibi(d, "vlad", 540, 1395, 2.6, t, "shock", -1)           # голова над водой
    d.rounded_rectangle([476, 1040, 604, 1072], radius=12, fill=(60, 120, 170), outline=OUT, width=3)   # маска на лбу
    lay = lay.resize((W, H), Image.LANCZOS)
    img.paste(lay, (0, 0), lay)
    d2 = ImageDraw.Draw(img)
    HF.sea(SD(img, 0, 0, 1), 1186, t * 1.5)
    img = push(img, min(1, p * 1.2), .08, .4, .3)
    if p > .45:
        pill(img, "ДЫМ ИЗ МОЕЙ ТРУБЫ", W / 2, 190, (150, 30, 30), WHITE, 32)
    hud(img, "2 мин", "0 м", RED)
    return img


def k08(t, L, cue):   # десятки лодок у берега
    p = P(cue, "08", t)
    img = surface_island(t, boats=int(4 + 20 * min(1, p * 1.5)), people=int(3 + 9 * min(1, p * 1.5)))
    pill(img, "ДЕСЯТКИ ЛОДОК", W / 2, 190, (150, 30, 30), WHITE, 34)
    if p > .6:
        big(img, "ЛАГЕРЯ НЕТ", 330, YEL, 90)
    hud(img, "—", "0 м")
    return img


def k09(t, L, cue):   # «обманул город — теперь в доме живёт город»
    p = P(cue, "09", t)
    img = surface_island(t, boats=24, people=12)
    img = push(img, min(1, t / L), .3, .35, .45)
    img = Image.blend(img, Image.new("RGB", (W, H), (200, 90, 40)), .12)
    if p > .1:
        big(img, "ОБМАНУЛ ГОРОД", 230, RED, 84)
    if p > .55:
        big(img, "ГОРОД У МЕНЯ ДОМА", 340, YEL, 70)
    return img


def k10(t, L, cue):   # конец + подписка
    bg = surface_island(t, boats=24, people=12).filter(ImageFilter.GaussianBlur(8))
    img = Image.blend(bg, Image.new("RGB", (W, H)), .6)
    d = ImageDraw.Draw(img)
    f1 = F(104, FONT_SUB)
    d.text(((W - f1.getlength("ПОД ВОДОЙ")) / 2, 330), "ПОД ВОДОЙ", font=f1, fill=(244, 238, 228), stroke_width=8, stroke_fill=(10, 10, 12))
    f2 = F(40, FONT_SUB)
    d.text(((W - f2.getlength("КОНЕЦ")) / 2, 470), "КОНЕЦ", font=f2, fill=RED)
    pill(img, "ПОДПИШИСЬ · ЗАВТРА НОВАЯ ИСТОРИЯ", W / 2, 620, (150, 30, 30), WHITE, 28)
    return Image.blend(bg.point(lambda v: v * .4), img, min(1, t / .4))


def final_bed(path, total, under_from, under_to):
    sr = 44100
    n = int(total * sr)
    g = np.random.default_rng(9)
    tt = np.arange(n) / sr
    wind = np.convolve(g.normal(0, 1, n), np.ones(500) / 500, "same") * 2.0
    waves = np.convolve(g.normal(0, 1, n), np.ones(90) / 90, "same") * .7
    rumble = np.convolve(g.normal(0, 1, n), np.ones(1500) / 1500, "same") * 6
    a, b = int(under_from * sr), int(under_to * sr)
    env = np.zeros(n); env[a:b] = 1
    env = np.convolve(env, np.ones(8000) / 8000, "same")
    mix = (wind + waves) * (1 - env) + rumble * env
    for _ in range(int((under_to - under_from) * 3)):   # пузыри
        i = g.integers(a, max(a + 1, b))
        m = int(.08 * sr)
        tk = np.arange(min(m, n - i)) / sr
        mix[i:i + len(tk)] += .3 * np.sin(2 * np.pi * (500 + 1500 * tk / .08) * tk) * np.exp(-tk * 40)
    mix[-int(.8 * sr):] *= np.linspace(1, 0, int(.8 * sr))
    (np.tanh(mix * 1.1) * .4).astype(np.float32).tofile(path)


if __name__ == "__main__":
    out = toonlib.OUT
    if os.environ.get("PREVIEW"):
        run({n: globals()[n] for n, *_ in PLAN})
        sys.exit()
    toonlib.OUT = out + ".voice.mp4"
    run({n: globals()[n] for n, *_ in PLAN})
    span = {n: (s, l) for n, s, l, _ in toonlib.scenes}
    bed = out + ".bed.f32"
    final_bed(bed, toonlib.TOTAL, span["k02"][0], span["k07"][0])
    subprocess.check_call(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", toonlib.OUT, "-f", "f32le", "-ar", "44100", "-ac", "1", "-i", bed,
                           "-filter_complex", "[0:a]volume=1.3[v];[1:a]volume=0.8[b];[v][b]amix=inputs=2:duration=first:normalize=0[a]",
                           "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out])
    os.remove(bed); os.remove(toonlib.OUT)
    print("готово:", out)
