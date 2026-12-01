"""«ВЛАД ПОД ВОДОЙ». Серия 1: море +20 м, от города остались сопки; герой на Орлином гнезде (домик, бочка, вышка связи);
к острову плывёт лодка — трое, у одного топор, второй смотрит на вышку. Выбор: подпустить или пусть плывут дальше.
Запуск: python3 potop01.py ../tts/p01 ../potop01.mp4"""
import os, sys, math, random, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "krepost", "render"))
_argv = sys.argv[:]
sys.argv[1:3] = [os.path.join(ROOT, "krepost", "tts", "s01"), "x.mp4"]
import seriya01 as K           # плашки, крупный текст, карточки выбора, субтитры с цензурой (§ → *)
sys.argv[:] = [_argv[0]]
import map_real as MR          # карта сверху, море поднимается
import hero_frames as HF       # домик, вышка, море, небо, дождь
sys.argv[:] = _argv
import toonlib
toonlib.TTS = sys.argv[1] if len(sys.argv) > 1 else "../tts/p01"
toonlib.OUT = sys.argv[2] if len(sys.argv) > 2 else "../potop01.mp4"
from toonlib import setup, run, dur, shake, glow, FONT_SUB
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import flatworld as FW
from flatworld import SD, chibi, OUT

W, H, F, B = K.W, K.H, K.F, K.B
YEL, RED, WHITE, GREEN = K.YEL, K.RED, K.WHITE, K.GREEN
pill, big = K.pill, K.B.M.big
SK = 2

FW.CHAR["m1"] = dict(skin=(226, 176, 140), hair=(40, 34, 30), top=(150, 44, 40), pants=(40, 42, 50), shoes=(40, 36, 34), style="bald", beard=(50, 40, 34))
FW.CHAR["m2"] = dict(skin=(214, 170, 136), hair=(30, 30, 32), top=(70, 96, 60), pants=(50, 52, 60), shoes=(40, 36, 34), style="spiky")
FW.CHAR["m3"] = dict(skin=(230, 190, 158), hair=(44, 36, 32), top=(90, 90, 100), pants=(46, 48, 56), shoes=(40, 36, 34), style="short", beard=(60, 50, 44))

LINES = {
    "01": "Вчера море поднялось на *двадцать* метров. Владивостока больше ^нет^. Остались только сопки.",
    "02": "Моя — *Орлиное гнездо*. Домик, бочка воды… и *вышка*. Единственная, где ещё ловит связь.",
    "03": "Третий день я ^один^.",
    "04": "А сегодня к острову плывёт ^лодка^.",
    "05": "Трое мужиков. Машут, орут: «Братан, мы *помочь*!»",
    "06": "Только у одного на поясе — ^топор^.",
    "07": "А второй смотрит не на меня… а на ^вышку^.",
    "08": "Короче. *Подпустить* их к берегу… или пусть плывут *дальше*? ^Голосуй^ в опросе.",
}
PLAN = [(f"k{k}", [(k, 0.04)], 0.1) for k in LINES]
PLAN[0] = ("k01", [("01", 0.3)], 0.2)
PLAN[-1] = ("k08", [("08", 0.05)], 1.0)
setup(LINES, PLAN)
toonlib.draw_subs = K.draw_caps


def P(cue, key, t):
    return max(0.0, (t - cue[key]) / dur(key + ".mp3"))


def hud(img):
    d = ImageDraw.Draw(img)
    for i, (lab, val, c) in enumerate((("ДЕНЬ", "3", YEL), ("МОРЕ", "+20 м", (110, 190, 250)))):
        x0 = 40 + i * 340
        lay = img.crop((x0, 40, x0 + 300, 124)).point(lambda v: v * .4)
        img.paste(lay, (x0, 40))
        d.rounded_rectangle([x0, 40, x0 + 300, 124], radius=14, outline=(110, 150, 210), width=3)
        d.text((x0 + 150 - F(20).getlength(lab) / 2, 48), lab, font=F(20), fill=(200, 216, 240))
        fv = F(38, FONT_SUB)
        d.text((x0 + 150 - fv.getlength(val) / 2, 72), val, font=fv, fill=c)


def rain(img, t, n=200, a=100):
    d = ImageDraw.Draw(img, "RGBA")
    r = random.Random(1)
    for _ in range(n):
        x, y, l = r.uniform(-150, W), r.uniform(0, H), r.uniform(22, 44)
        yy = (y + t * 1500) % (H + 60) - 60
        xx = x + ((y + t * 1500) // (H + 60)) * 37 % 200
        d.line([(xx, yy), (xx + l * .35, yy + l)], fill=(190, 200, 220, a), width=2)
    return img


def push(img, k, z=.1, cx=.5, cy=.5):
    s = 1 + z * k
    w, h = W / s, H / s
    x0, y0 = (W - w) * cx, (H - h) * cy
    return img.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))


def HILLY(x):
    return 900 - 236 * (1.0 if abs(x - 360) < 225 else math.exp(-((abs(x - 360) - 225) / 85) ** 2))


def boat(d, x, y, s, t, wave=True, axe=True, look_tower=False, n=3, crew=None):
    """лодка с тремя мужиками; y — ватерлиния"""
    bob = 6 * s * math.sin(t * 2.4)
    y = y + bob
    who = crew or ["m3", "m1", "m2"][:n]
    for i, w in enumerate(who):
        cx = x + (i - 1) * 44 * s
        arm = "up" if wave and w != "m1" else None
        face = "smile" if w == "m3" else ("angry" if w == "m1" else "neutral")
        look = 1 if (w == "m2" and look_tower) else -1
        chibi(d, w, cx, y - 6 * s, .62 * s, t + i, face, look, arm=arm)
        if w == "m1" and axe:
            d.line([cx + 14 * s, y - 40 * s, cx + 20 * s, y - 14 * s], fill=(120, 84, 56), width=3 * s)
            d.polygon([(cx + 10 * s, y - 44 * s), (cx + 22 * s, y - 46 * s), (cx + 22 * s, y - 34 * s)], fill=(170, 176, 184), outline=OUT)
    d.polygon([(x - 90 * s, y - 14 * s), (x + 90 * s, y - 14 * s), (x + 70 * s, y + 14 * s), (x - 74 * s, y + 14 * s)], fill=(220, 220, 214), outline=OUT)
    d.rectangle([x - 86 * s, y - 14 * s, x + 86 * s, y - 6 * s], fill=(40, 90, 150))
    d.line([x - 80 * s, y + 18 * s, x + 80 * s, y + 18 * s], fill=(200, 220, 240), width=2 * s)


# ---------- сцены ----------
def k01(t, L, cue):   # карта: море заливает Влад
    MR.DUR = L
    return MR.frame(int(t * MR.FPS))


def island(t, k_tower=0.0, hero=True):
    img = Image.new("RGB", (W * SK, H * SK))
    d = SD(img, 0, 0, SK)
    HF.sky(d)
    for x0, w_, h_ in ((40, 90, 40), (600, 120, 50)):
        d.ellipse([x0, 840 - h_, x0 + w_, 840 + h_], fill=(50, 56, 72))
    d.polygon([(x, HILLY(x)) for x in range(-20, W + 40, 10)] + [(W + 40, H), (-20, H)], fill=(60, 74, 62))
    for x in (40, 70, 100, 620, 650, 680):
        y = HILLY(x)
        d.ellipse([x - 22, y - 16, x + 22, y + 14], fill=(48, 64, 52))
    tip = HF.tower(d, 545, 666, 320, .85)
    HF.domik(d, 220, 664, .85)
    if hero:
        chibi(d, "vlad", 440, 666, .6, t, "neutral", -1)
    HF.sea(d, 840, t * 1.5)
    img = img.resize((W, H), Image.LANCZOS)
    blink = .6 + .4 * (math.sin(t * 5) > 0)
    glow(img, tip, 26 + 30 * k_tower, (255, 40, 30), blink)
    glow(img, (258, 612), 30, (255, 200, 120), .5)
    return img, tip


def k02(t, L, cue):
    p = P(cue, "02", t)
    img, tip = island(t, 1.0 if p > .55 else 0.0)
    img = push(img, t / L, .12, .55, .45)
    rain(img, t)
    if p < .5:
        pill(img, "ОРЛИНОЕ ГНЕЗДО · ТЕПЕРЬ ОСТРОВ", W / 2, 190, (20, 22, 30), WHITE, 30)
    else:
        pill(img, "📶 ТУТ ЕЩЁ ЛОВИТ СВЯЗЬ" if False else "ТУТ ЕЩЁ ЛОВИТ СВЯЗЬ", W / 2, 190, (150, 30, 30), WHITE, 32)
    hud(img)
    return img


def k03(t, L, cue):   # один
    img = Image.new("RGB", (W * SK, H * SK))
    d = SD(img, 0, 0, SK)
    HF.sky(d, (30, 34, 48), (80, 88, 108))
    HF.sea(d, 820, t * 1.5)
    HF.tower(d, 560, 1280, 1300, 2.0)
    chibi(d, "vlad", 330, 1700, 7.0, t, "sad", 1)
    img = img.resize((W, H), Image.LANCZOS)
    img = push(img, t / L, .06)
    rain(img, t)
    pill(img, "3 ДНЯ · ОДИН", W / 2, 190, (20, 22, 30), YEL, 34)
    hud(img)
    return img


def yard(t, boat_k=None, look_tower=False):
    img = Image.new("RGB", (W * SK, H * SK))
    d = SD(img, 0, 0, SK)
    HF.sky(d, (24, 28, 40), (90, 96, 116))
    HF.sea(d, 700, t * 1.5)
    for x0, y0 in ((60, 690), (600, 690)):
        d.rectangle([x0, y0 - 30, x0 + 90, y0 + 10], fill=(110, 100, 96), outline=OUT, width=3)
    if boat_k is not None:   # лодка приближается из глубины
        s = .35 + .55 * boat_k
        boat(d, 470 - 40 * boat_k, 712 + 30 * boat_k, s, t, wave=boat_k > .5, look_tower=look_tower)
    d.polygon([(0, 1280), (0, 860), (W, 880), (W, 1280)], fill=(70, 90, 64))
    tip = HF.tower(d, 610, 880, 720, 1.3)
    HF.domik(d, -60, 880, 1.7)
    d.rectangle([0, 1000, W, 1280], fill=(84, 76, 66))
    chibi(d, "vlad", 420, 1120, 2.6, t, "shock" if boat_k is not None else "neutral", -1 if boat_k is None else -1)
    img = img.resize((W, H), Image.LANCZOS)
    glow(img, tip, 30, (255, 40, 30), .6 + .4 * (math.sin(t * 5) > 0))
    return img


def k04(t, L, cue):   # лодка вдали
    p = P(cue, "04", t)
    img = yard(t, boat_k=min(1, p) * .35)
    rain(img, t)
    if p > .4:
        pill(img, "ЛОДКА", W / 2, 190, (150, 30, 30), WHITE, 36)
    hud(img)
    return img


def sea_view(t, k, look_tower=False, wave=True, axe=True):
    """вид с берега на лодку крупнее"""
    img = Image.new("RGB", (W * SK, H * SK))
    d = SD(img, 0, 0, SK)
    HF.sky(d, (24, 28, 40), (90, 96, 116))
    HF.sea(d, 600, t * 1.5)
    boat(d, 360, 820, 2.4 + .6 * k, t, wave=wave, axe=axe, look_tower=look_tower)
    for kx in range(-2, 22):   # забор героя на переднем плане
        fx = kx * 36
        d.polygon([(fx, 1290), (fx + 24, 1290), (fx + 24, 1130), (fx + 12, 1112), (fx, 1130)], fill=(170, 140, 100), outline=OUT)
    return img.resize((W, H), Image.LANCZOS)


def k05(t, L, cue):   # трое, машут: «мы помочь!»
    p = P(cue, "05", t)
    img = sea_view(t, p)
    rain(img, t)
    pill(img, "ТРОЕ", W / 2, 190, (20, 22, 30), WHITE, 36)
    if p > .45:
        d = ImageDraw.Draw(img)
        f = F(54, FONT_SUB)
        txt = "«МЫ ПОМОЧЬ!»"
        x0, y0 = (W - f.getlength(txt)) / 2 - 24, 300
        d.rounded_rectangle([x0, y0, x0 + f.getlength(txt) + 48, y0 + 86], radius=40, fill=(245, 245, 240), outline=OUT, width=4)
        d.polygon([(W / 2 - 20, y0 + 84), (W / 2 + 10, y0 + 84), (W / 2 - 30, y0 + 130)], fill=(245, 245, 240), outline=OUT)
        d.text((x0 + 24, y0 + 12), txt, font=f, fill=(20, 20, 24))
    hud(img)
    return img


def k06(t, L, cue):   # топор на поясе крупно
    p = P(cue, "06", t)
    img = Image.new("RGB", (W * SK, H * SK))
    d = SD(img, 0, 0, SK)
    HF.sky(d, (24, 28, 40), (90, 96, 116))
    HF.sea(d, 760, t * 1.5)
    cx, cy = 340, 1250
    chibi(d, "m1", cx, cy, 3.4, t, "angry", -1)
    d.line([cx + 70, 1010, cx + 95, 1190], fill=(120, 84, 56), width=14)            # топорище за поясом
    d.polygon([(cx + 48, 990), (cx + 130, 966), (cx + 136, 1050), (cx + 88, 1036)], fill=(176, 182, 190), outline=OUT)
    d.line([cx + 130, 966, cx + 136, 1050], fill=(230, 236, 240), width=5)            # лезвие
    img = img.resize((W, H), Image.LANCZOS)
    img = push(img, min(1, p * 1.5), .35, .7, .75)
    rain(img, t)
    if p > .55:
        big(img, "ТОПОР", 300, RED, 120)
    hud(img)
    return shake(img, t, 6 if .55 < p < .62 else 0)


def k07(t, L, cue):   # второй смотрит на вышку
    p = P(cue, "07", t)
    img = Image.new("RGB", (W * SK, H * SK))
    d = SD(img, 0, 0, SK)
    HF.sky(d, (24, 28, 40), (90, 96, 116))
    HF.sea(d, 820, t * 1.5)
    tip = HF.tower(d, 610, 900, 800, 1.4)
    chibi(d, "m2", 280, 1300, 4.4, t, "neutral", 1 if p > .45 else -1)
    img = img.resize((W, H), Image.LANCZOS)
    glow(img, tip, 40, (255, 40, 30), .6 + .4 * (math.sin(t * 5) > 0))
    rain(img, t)
    if p > .5:
        pill(img, "СМОТРИТ НА ВЫШКУ", W / 2, 190, (150, 30, 30), WHITE, 32)
        d = ImageDraw.Draw(img)
        d.line([(350, 860), (560, 340)], fill=(255, 220, 90), width=4)   # линия взгляда
        d.polygon([(560, 340), (538, 358), (556, 372)], fill=(255, 220, 90))
    hud(img)
    return img


def card_let():
    img = Image.new("RGB", (W * SK, H * SK))
    d = SD(img, 0, 0, SK)
    HF.sky(d, (24, 28, 40), (90, 96, 116))
    HF.sea(d, 640)
    boat(d, 360, 700, 1.6, 0, wave=True)
    d.polygon([(0, 1280), (0, 760), (W, 780), (W, 1280)], fill=(70, 90, 64))
    chibi(d, "vlad", 360, 1000, 2.2, 0, "neutral", -1, arm="up")
    return img.resize((W, H), Image.LANCZOS)


def card_away():
    img = Image.new("RGB", (W * SK, H * SK))
    d = SD(img, 0, 0, SK)
    HF.sky(d, (24, 28, 40), (90, 96, 116))
    HF.sea(d, 640)
    boat(d, 560, 690, .9, 0, wave=False)
    d.polygon([(0, 1280), (0, 760), (W, 780), (W, 1280)], fill=(70, 90, 64))
    for kx in range(-2, 22):
        fx = kx * 36
        d.polygon([(fx, 1000), (fx + 24, 1000), (fx + 24, 820), (fx + 12, 800), (fx, 820)], fill=(170, 140, 100), outline=OUT)
    chibi(d, "vlad", 300, 1010, 2.2, 0, "angry", 1)
    return img.resize((W, H), Image.LANCZOS)


def k08(t, L, cue):
    B._cards["let"] = B._cards.get("let") or card_let()
    B._cards["away"] = B._cards.get("away") or card_away()
    bg = island(t)[0].filter(ImageFilter.GaussianBlur(10))
    img = Image.blend(bg, Image.new("RGB", (W, H)), .55)
    d = ImageDraw.Draw(img)
    f = F(44, FONT_SUB)
    d.text(((W - f.getlength("ЧТО ДЕЛАЕШЬ?")) / 2, 170), "ЧТО ДЕЛАЕШЬ?", font=f, fill=WHITE, stroke_width=4, stroke_fill=(8, 8, 10))
    pulse = .5 + .5 * math.sin(t * 4)
    img = B.pretty_card(img, 36, 300, 310, 470, "let", "1", "Подпустить\nк берегу", (90, 190, 120), min(1, t / .3), pulse)
    img = B.pretty_card(img, 374, 300, 310, 470, "away", "2", "Пусть плывут\nдальше", (220, 60, 50), min(1, max(0, t - .25) / .3), 1 - pulse)
    d = ImageDraw.Draw(img)
    d.ellipse([W / 2 - 40, 495, W / 2 + 40, 575], fill=YEL, outline=(10, 10, 14), width=5)
    fi = F(24, FONT_SUB)
    d.text((W / 2 - fi.getlength("ИЛИ") / 2, 520), "ИЛИ", font=fi, fill=(20, 20, 24))
    hud(img)
    return rain(img, t, 120, 70)


def storm_bed(path, total, flashes):
    sr = 44100
    n = int(total * sr)
    g = np.random.default_rng(2)
    tt = np.arange(n) / sr
    rain_ = np.convolve(g.normal(0, 1, n), np.ones(4) / 4, "same") * .05
    wind = np.convolve(g.normal(0, 1, n), np.ones(400) / 400, "same") * 2.2 * (1 + .5 * np.sin(tt * 1.1))
    waves = np.convolve(g.normal(0, 1, n), np.ones(90) / 90, "same") * .9 * (1 + .6 * np.sin(tt * .7))
    mix = rain_ + wind + waves
    for f in flashes:
        i = int((f + .15) * sr)
        m = int(2.2 * sr)
        tk = np.arange(m) / sr
        th = np.convolve(g.normal(0, 1, m), np.ones(200) / 200, "same") * 6 * np.exp(-tk * 1.8) * (1 - np.exp(-tk * 30))
        mix[i:i + m] += th[: max(0, min(m, n - i))]
    mix[-int(.8 * sr):] *= np.linspace(1, 0, int(.8 * sr))
    (np.tanh(mix * 1.1) * .45).astype(np.float32).tofile(path)


if __name__ == "__main__":
    out = toonlib.OUT
    if os.environ.get("PREVIEW"):
        run({n: globals()[n] for n, *_ in PLAN})
        sys.exit()
    toonlib.OUT = out + ".voice.mp4"
    run({n: globals()[n] for n, *_ in PLAN})
    bed = out + ".bed.f32"
    storm_bed(bed, toonlib.TOTAL, MR.FLASH)
    subprocess.check_call(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", toonlib.OUT, "-f", "f32le", "-ar", "44100", "-ac", "1", "-i", bed,
                           "-filter_complex", "[0:a]volume=1.3[v];[1:a]volume=0.8[b];[v][b]amix=inputs=2:duration=first:normalize=0[a]",
                           "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out])
    os.remove(bed); os.remove(toonlib.OUT)
    print("готово:", out)
