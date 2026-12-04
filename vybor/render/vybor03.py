"""«ВЫ РЕШАЕТЕ». Серия 3 (зрители выбрали «в подъезд»): держит дверь, снаружи бьются собаки; тёмная лестница,
надпись мелом «ВЫШЕ 5-ГО НЕ ХОДИ»; на 3-м этаже приоткрытая дверь со свечой; сверху кто-то спускается.
Выбор: квартира со свечой / встретить того, кто сверху.  Запуск: python3 vybor03.py ../tts/v03 ../vybor03.mp4"""
import os, sys, math, random, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_argv = sys.argv[:]
sys.argv[1:3] = [os.path.join(HERE, "..", "tts", "v02_golos"), "x.mp4"]
import vybor02 as V2           # собаки, канистра в руке, баннер; тянет V1/S/K
sys.argv[:] = _argv
import toonlib
toonlib.TTS = sys.argv[1] if len(sys.argv) > 1 else "../tts/v03"
toonlib.OUT = sys.argv[2] if len(sys.argv) > 2 else "../vybor03.mp4"
from toonlib import setup, run, dur, shake, glow, FONT_SUB
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import numpy as np

V1, S, K = V2.V1, V2.S, V2.K
W, H, SS, F, INK = V1.W, V1.H, V1.SS, V1.F, V1.INK
YEL, RED, WHITE, GREEN = V1.YEL, V1.RED, V1.WHITE, V1.GREEN
pill, big, ease = V1.pill, V1.big, V1.ease
CANDLE = (255, 190, 100)

LINES = {
    "01": "Вы отправили меня в подъезд, откуда вышли собаки. И я понял, почему они оттуда ^ушли^.",
    "02": "Вы выбрали — *подъезд*.",
    "03": "Влетаю внутрь, захлопываю дверь. Собаки ^бьются^ в неё снаружи.",
    "04": "Темно. Пахнет сыростью. На стене — свежая надпись мелом: «^Выше пятого не ходи^».",
    "05": "А на третьем этаже — приоткрытая дверь. Оттуда свет. *Свечка*.",
    "06": "И тут сверху — ^шаги^. Кто-то медленно спускается.",
    "07": "Спрятаться в квартиру со *свечкой*… или встретить того, кто идёт *сверху*? ^Решайте^.",
}
PLAN = [(f"k{k}", [(k, 0.05)], 0.12) for k in LINES]
PLAN[0] = ("k01", [("01", 0.3)], 0.2)
PLAN[-1] = ("k07", [("07", 0.05)], 1.4)
setup(LINES, PLAN)
toonlib.draw_subs = K.draw_caps
T0 = 37.0   # время прошлых серий для таймера заката


def P(cue, key, t):
    return max(0.0, (t - cue[key]) / dur(key + ".mp3"))


def hud(img, t_abs):
    V1.hud(img, V2.timer(T0 + t_abs))


def darkness(img, lights, amount=.86):
    m = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(m)
    for x, y, r in lights:
        md.ellipse([x - r, y - r, x + r, y + r], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(70))
    dark = img.point(lambda v: int(v * (1 - amount)))
    dark.paste(img, (0, 0), m)
    return dark


# ---------------- подъезд ----------------
def walls(d):
    d.rectangle([0, 0, W * SS, H * SS], fill=(196, 190, 176))                    # побелка
    d.rectangle([0, 620 * SS, W * SS, H * SS], fill=(54, 92, 78))                # зелёная панель
    d.rectangle([0, 612 * SS, W * SS, 622 * SS], fill=(40, 70, 60))
    r = random.Random(7)
    for _ in range(40):   # трещины, отбитая краска
        x, y = r.uniform(0, W) * SS, r.uniform(80, 1200) * SS
        d.line([x, y, x + r.uniform(-60, 60) * SS, y + r.uniform(-40, 40) * SS], fill=(120, 116, 104), width=SS)
    for _ in range(14):
        x, y = r.uniform(0, W) * SS, r.uniform(640, 1100) * SS
        d.ellipse([x, y, x + r.uniform(20, 50) * SS, y + r.uniform(10, 30) * SS], fill=(150, 146, 132))


def entrance(t, bang=0.0, hero_x=300):
    """вход изнутри: железная дверь слева, герой прижимает её спиной"""
    img = Image.new("RGB", (W * SS, H * SS))
    d = ImageDraw.Draw(img)
    walls(d)
    d.rectangle([0, 1080 * SS, W * SS, H * SS], fill=(90, 84, 78))               # пол-плитка
    for x in range(0, W, 60):
        d.line([x * SS, 1080 * SS, x * SS - 40 * SS, H * SS], fill=(76, 70, 66), width=2 * SS)
    dx = int(6 * bang * math.sin(t * 60))
    d.rectangle([(40 + dx) * SS, 460 * SS, (230 + dx) * SS, 1084 * SS], fill=(110, 70, 56), outline=INK, width=6 * SS)   # дверь
    d.rectangle([(200 + dx) * SS, 760 * SS, (216 + dx) * SS, 800 * SS], fill=(190, 190, 196))
    d.rectangle([60 * SS, 470 * SS, 210 * SS, 500 * SS], fill=(240, 230, 200))   # щель света над дверью
    for k in range(6):   # почтовые ящики
        d.rectangle([(320 + k * 60) * SS, 520 * SS, (370 + k * 60) * SS, 600 * SS], fill=(70, 90, 110), outline=INK, width=3 * SS)
    S.hero(d, hero_x * SS, 846 * SS, t, 0, 0, 0, V1.blink_at(t, (1.2,)), carry=V2.carry_can)
    img = img.resize((W, H), Image.LANCZOS)
    img = darkness(img, [(135, 490, 200), (hero_x, 700, 280)], .7)
    return img


def stairs(t, hero_k=0.0, walk=0.0, chalk=0.0, door=0.0, shadow_up=0.0, hero_on=True, cam_y=0.0):
    """лестничный пролёт сбоку: ступени вверх вправо; на площадке дверь квартиры; надпись мелом"""
    img = Image.new("RGB", (W * SS, H * SS))
    d = ImageDraw.Draw(img)
    walls(d)
    x0, y0, x1, y1 = 40, 1160, 560, 640                                            # пролёт
    n = 12
    for i in range(n):
        sx = x0 + (x1 - x0) * i / n
        sy = y0 + (y1 - y0) * i / n
        d.rectangle([sx * SS, sy * SS, (sx + (x1 - x0) / n + 2) * SS, H * SS], fill=(120, 112, 104), outline=(84, 78, 72), width=2 * SS)
    d.rectangle([x1 * SS, y1 * SS, W * SS, H * SS], fill=(112, 104, 98))           # площадка
    for i in range(n + 1):   # перила
        sx = x0 + (x1 - x0) * i / n
        sy = y0 + (y1 - y0) * i / n
        d.line([sx * SS, sy * SS, sx * SS, (sy - 110) * SS], fill=(40, 36, 36), width=3 * SS)
    d.line([x0 * SS, (y0 - 110) * SS, x1 * SS, (y1 - 110) * SS], fill=(120, 70, 50), width=10 * SS)
    # дверь квартиры на площадке
    dx0 = 590
    d.rectangle([dx0 * SS, 300 * SS, (dx0 + 120) * SS, 642 * SS], fill=(70, 50, 44), outline=INK, width=5 * SS)
    if door > 0:
        d.polygon([(dx0 * SS, 300 * SS), ((dx0 + 46) * SS, 312 * SS), ((dx0 + 46) * SS, 632 * SS), (dx0 * SS, 642 * SS)], fill=CANDLE)
    d.text(((dx0 + 30) * SS, 330 * SS), "17", font=F(40 * SS, FONT_SUB), fill=(200, 180, 120))
    # надпись мелом
    if chalk > 0:
        txt = "ВЫШЕ 5-ГО\nНЕ ХОДИ"
        n_ = int(len(txt) * min(1, chalk))
        for i, ln in enumerate(txt[:n_].split("\n")):
            d.text((70 * SS, (330 + i * 86) * SS), ln, font=F(68 * SS, FONT_SUB), fill=(236, 236, 230))
    hx = x0 + 60 + (x1 - x0 - 60) * hero_k
    hy = y0 + (y1 - y0) * (hx + 20 - x0) / (x1 - x0) - 246   # ступни на линии ступеней
    if hero_on:
        S.hero(d, hx * SS, hy * SS, t, t * 5.4, walk, 0, V1.blink_at(t, (2.0,)), carry=V2.carry_can)
    img = img.resize((W, H), Image.LANCZOS)
    lights = [(hx, hy + 40, 300), (260, 410, 260 * chalk)] if hero_on else [(260, 410, 280)]
    if door > 0:
        lights.append((dx0 + 20, 470, 300 * door))
        glow(img, (dx0 + 23, 470), 120, CANDLE, .5 * door)
    img = darkness(img, lights, .84)
    if shadow_up > 0:   # тень спускающегося на стене сверху
        sh = Image.new("L", (W, H), 0)
        sd = ImageDraw.Draw(sh)
        sx, sy = 520 - 160 * shadow_up, 40 + 120 * shadow_up
        sd.ellipse([sx - 40, sy - 60, sx + 40, sy + 20], fill=200)
        sd.polygon([(sx - 60, sy + 10), (sx + 60, sy + 10), (sx + 50, sy + 300), (sx - 50, sy + 300)], fill=200)
        img.paste((10, 8, 10), (0, 0), sh.filter(ImageFilter.GaussianBlur(14)))
    if cam_y:
        img = img.resize((W, H), Image.LANCZOS, box=(0, cam_y, W, H + cam_y)) if cam_y < 0 else img
    return img


# ---------------- сцены ----------------
def k01(t, L, cue):   # крупно в темноте: «понял, почему ушли»
    p = P(cue, "01", t)
    img = Image.new("RGB", (W * SS, H * SS))
    d = ImageDraw.Draw(img)
    walls(d)
    S.hero(d, 360 * SS, 900 * SS, t, 0, 0, 1.0, V1.blink_at(t, (1.4, 4.6)))
    img = img.resize((W, H), Image.LANCZOS)
    img = img.resize((W, H), Image.LANCZOS, box=(150, 380, 570, 1126))
    img = darkness(img, [(380, 640, 330)], .8)
    big(img, "Я ПОНЯЛ" if p > .5 else "ПОДЪЕЗД", 210, RED if p > .5 else YEL, 110)
    return V1.finish(img)


def k02(t, L, cue):
    img = Image.blend(entrance(t, 0), Image.new("RGB", (W, H)), .3)
    full = L - .05
    if t < full:
        a = min(1, t / .15, (full - t) / .25)
        lay = img.copy()
        d = ImageDraw.Draw(lay)
        d.rectangle([0, 420, W, 760], fill=(10, 12, 18))
        d.rectangle([0, 420, W, 428], fill=YEL); d.rectangle([0, 752, W, 760], fill=YEL)
        f1, f2, f3 = F(40, FONT_SUB), F(84, FONT_SUB), F(26)
        for s_, f, y, col in (("ВЫ ВЫБРАЛИ", f1, 460, (200, 200, 206)), ("ПОДЪЕЗД", f2, 525, (230, 120, 90)), ("так решили в опросе", f3, 660, (170, 170, 176))):
            d.text(((W - f.getlength(s_)) / 2, y), s_, font=f, fill=col)
        img = Image.blend(img, lay, a)
    hud(img, toonlib.span("k02")[0] + t)
    return V1.finish(img)


BANGS = (.15, .45, .75)


def k03(t, L, cue):   # держит дверь — удары
    p = P(cue, "03", t)
    hit = any(0 < p - b < .08 for b in BANGS)
    img = entrance(t, 1.0 if hit else 0, hero_x=300)
    if p > .3:
        big(img, "БАМ!", 330, RED, 120) if hit else pill(img, "СОБАКИ СНАРУЖИ", W / 2, 190, (150, 30, 30), WHITE, 32)
    hud(img, toonlib.span("k03")[0] + t)
    return V1.finish(shake(img, t, 12 if hit else 0))


def k04(t, L, cue):   # темно, надпись мелом
    p = P(cue, "04", t)
    img = stairs(t, hero_k=.1 + .28 * min(1, t / L), walk=.7, chalk=max(0, (p - .45) / .45))
    pill(img, "ТЕМНО" if p < .45 else "НАДПИСЬ МЕЛОМ", W / 2, 190, (20, 22, 30), WHITE, 34)
    hud(img, toonlib.span("k04")[0] + t)
    return V1.finish(img)


def k05(t, L, cue):   # 3-й этаж: приоткрытая дверь, свеча
    p = P(cue, "05", t)
    k = min(.6, .38 + .3 * t / L)
    img = stairs(t, hero_k=k, walk=.7 if k < .6 else 0, chalk=1, door=min(1, p * 2))
    pill(img, "3 ЭТАЖ" if p < .5 else "СВЕЧКА", W / 2, 190, (20, 22, 30), CANDLE, 34)
    hud(img, toonlib.span("k05")[0] + t)
    return V1.finish(img)


def k06(t, L, cue):   # шаги сверху
    p = P(cue, "06", t)
    img = stairs(t, hero_k=.6, chalk=1, door=1, shadow_up=min(1, p * 1.2))
    img = Image.blend(img, Image.new("RGB", (W, H), (20, 0, 0)), .12)
    pill(img, "ШАГИ СВЕРХУ", W / 2, 190, (150, 30, 30), WHITE, 34)
    if p > .5:
        big(img, "КТО-ТО ИДЁТ", 330, RED, 84)
    hud(img, toonlib.span("k06")[0] + t)
    return V1.finish(img)


_ART = {}


def k07(t, L, cue):   # выбор
    p = P(cue, "07", t)
    if not _ART:
        a = Image.new("RGB", (W * SS, H * SS), (40, 30, 26))
        d = ImageDraw.Draw(a)
        d.rectangle([180 * SS, 200 * SS, 540 * SS, 1200 * SS], fill=(70, 50, 44), outline=INK, width=8 * SS)
        d.polygon([(180 * SS, 200 * SS), (330 * SS, 240 * SS), (330 * SS, 1160 * SS), (180 * SS, 1200 * SS)], fill=CANDLE)
        d.rectangle([340 * SS, 820 * SS, 360 * SS, 900 * SS], fill=(240, 236, 220))
        d.ellipse([336 * SS, 790 * SS, 364 * SS, 826 * SS], fill=(255, 210, 120))
        _ART["room"] = darkness(a.resize((W, H), Image.LANCZOS), [(330, 700, 360)], .6)
        _ART["up"] = stairs(0, hero_on=False, chalk=1, shadow_up=1)
    bg = stairs(t, hero_k=.6, chalk=1, door=1, shadow_up=1).filter(ImageFilter.GaussianBlur(9))
    img = Image.blend(bg, Image.new("RGB", (W, H)), .45)
    d = ImageDraw.Draw(img)
    f = F(46, FONT_SUB)
    d.text(((W - f.getlength("КУДА?")) / 2, 170), "КУДА?", font=f, fill=WHITE, stroke_width=5, stroke_fill=(8, 8, 10))
    pulse = .5 + .5 * math.sin(t * 4)
    img = V1.card(img, 36, 300, 310, 480, _ART["room"], "1", "КВАРТИРА\nСО СВЕЧКОЙ", CANDLE, min(1, t / .3), pulse)
    img = V1.card(img, 374, 300, 310, 480, _ART["up"], "2", "ВСТРЕТИТЬ\nСВЕРХУ", (200, 70, 60), min(1, max(0, t - .25) / .3), 1 - pulse)
    d = ImageDraw.Draw(img)
    d.ellipse([W / 2 - 40, 500, W / 2 + 40, 580], fill=YEL, outline=(10, 10, 14), width=5)
    fi = F(24, FONT_SUB)
    d.text((W / 2 - fi.getlength("ИЛИ") / 2, 525), "ИЛИ", font=fi, fill=(20, 20, 24))
    hud(img, toonlib.span("k07")[0] + t)
    return V1.finish(img)


def bed(path, total):
    sr = 44100
    n = int(total * sr)
    g = np.random.default_rng(8)
    tt = np.arange(n) / sr
    mix = np.convolve(g.normal(0, 1, n), np.ones(2000) / 2000, "same") * 6 * (1 + .3 * np.sin(tt * .5))   # гул пустого подъезда
    s3, l3 = toonlib.span("k03")
    for b in BANGS:   # удары в железную дверь + лай
        i = int((s3 + .05 + b * dur("03.mp3")) * sr); m = int(.6 * sr); tk = np.arange(m) / sr
        mix[i:i + m] += (.6 * np.sin(2 * np.pi * (70 + 30 * np.exp(-tk * 20)) * tk) * np.exp(-tk * 6) + g.normal(0, .3, m) * np.exp(-tk * 30))[: max(0, n - i)]
    for name in ("k04", "k05"):   # шаги по бетонным ступеням
        s0, l0 = toonlib.span(name)
        for k in range(int(l0 * 5.4 / math.pi)):
            t0 = s0 + (k * math.pi + math.pi / 2) / 5.4
            i = int(t0 * sr); m = int(.12 * sr); tk = np.arange(m) / sr
            mix[i:i + m] += (np.convolve(g.normal(0, 1, m), np.ones(4) / 4, "same") * np.exp(-tk * 40) * .35)[: max(0, n - i)]
    s6, l6 = toonlib.span("k06")
    for k in range(int(l6 / .8) + 3):   # медленные шаги сверху, с эхом
        t0 = s6 + .3 + k * .8
        i = int(t0 * sr); m = int(.5 * sr); tk = np.arange(m) / sr
        step = np.convolve(g.normal(0, 1, m), np.ones(8) / 8, "same") * np.exp(-tk * 30) * .5
        step += np.roll(step, int(.12 * sr)) * .4 + np.roll(step, int(.24 * sr)) * .2
        mix[i:i + m] += step[: max(0, n - i)]
    i = int(s6 * sr); m = int(2 * sr); tk = np.arange(m) / sr
    mix[i:i + m] += (.5 * np.sin(2 * np.pi * (40 + 20 * np.exp(-tk * 4)) * tk) * np.exp(-tk * 1.5))[: max(0, n - i)]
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
    bed(b, toonlib.TOTAL)
    subprocess.check_call(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", toonlib.OUT, "-f", "f32le", "-ar", "44100", "-ac", "1", "-i", b,
                           "-filter_complex", "[0:a]volume=1.3[v];[1:a]volume=0.8[b];[v][b]amix=inputs=2:duration=first:normalize=0[a]",
                           "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out])
    os.remove(b); os.remove(toonlib.OUT)
    print("готово:", out)
