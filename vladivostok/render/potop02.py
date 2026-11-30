"""«ПОД ВОДОЙ». Серия 2 (зрители выбрали «пусть плывут дальше»): лодка уплыла к соседней сопке, оттуда кричали;
ночью радио — заморозки до −45, сидеть дома, топить печь; герой топит, выходит — его дым единственный над городом,
и к нему плывут огни. Выбор: потушить печь / топить дальше. Без мата.
Запуск: python3 potop02.py ../tts/p02 ../potop02.mp4"""
import os, sys, math, random, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_argv = sys.argv[:]
sys.argv[1:3] = [os.path.join(HERE, "..", "tts", "p01_golos"), "x.mp4"]
import potop01 as P1           # лодка, остров, двор, дождь, карточки; тянет K/HF/MR
sys.argv[:] = _argv
import toonlib
toonlib.TTS = sys.argv[1] if len(sys.argv) > 1 else "../tts/p02"
toonlib.OUT = sys.argv[2] if len(sys.argv) > 2 else "../potop02.mp4"
from toonlib import setup, run, dur, shake, glow, FONT_SUB
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import numpy as np
from flatworld import SD, chibi, OUT

K, HF, B = P1.K, P1.HF, P1.B
W, H, F = P1.W, P1.H, P1.F
YEL, RED, WHITE, GREEN = P1.YEL, P1.RED, P1.WHITE, P1.GREEN
pill, big, push, SK = P1.pill, P1.big, P1.push, P1.SK
ICE = (150, 210, 250)

LINES = {
    "01": "Вчера я прогнал от своего острова лодку с ^топором^.",
    "02": "Вы выбрали — пусть плывут *дальше*.",
    "03": "Они уплыли к соседней сопке. Весь вечер оттуда ^кричали^.",
    "04": "А ночью заговорило *радио*.",
    "05": "«Внимание! Ожидаются сильные заморозки, до ^минус сорока пяти^. Оставайтесь дома. Топите печи как можно *сильнее*».",
    "06": "Затопил печь. Дров — на *три ночи*, если не жалеть.",
    "07": "Вышел во двор и увидел свой ^дым^. Единственный над всем затопленным городом.",
    "08": "И к нему уже плывут ^огни^. Много огней.",
    "09": "Короче. *Потушить* печь и мёрзнуть… или *топить* дальше, пусть видят? ^Голосуй^ в опросе.",
}
PLAN = [(f"k{k}", [(k, 0.04)], 0.1) for k in LINES]
PLAN[0] = ("k01", [("01", 0.0)], 0.1)
PLAN[4] = ("k05", [("05", 0.25)], 0.2)
PLAN[-1] = ("k09", [("09", 0.05)], 1.0)
setup(LINES, PLAN)
toonlib.draw_subs = K.draw_caps


def P(cue, key, t):
    return max(0.0, (t - cue[key]) / dur(key + ".mp3"))


def hud(img, temp="−8°", wood="—", tc=ICE):
    d = ImageDraw.Draw(img)
    for i, (lab, val, c) in enumerate((("ДЕНЬ 4 · ТЕМП.", temp, tc), ("ДРОВА", wood, YEL))):
        x0 = 40 + i * 340
        lay = img.crop((x0, 40, x0 + 300, 124)).point(lambda v: v * .4)
        img.paste(lay, (x0, 40))
        d.rounded_rectangle([x0, 40, x0 + 300, 124], radius=14, outline=(110, 150, 210), width=3)
        d.text((x0 + 150 - F(20).getlength(lab) / 2, 48), lab, font=F(20), fill=(200, 216, 240))
        fv = F(38, FONT_SUB)
        d.text((x0 + 150 - fv.getlength(val) / 2, 72), val, font=fv, fill=c)


def night(img, k=.55):
    return Image.blend(img, Image.new("RGB", (W, H), (4, 8, 22)), k)


def smoke(img, x, y, t, s=1.0, n=14, tall=1.0):
    """дым из трубы: клубы поднимаются и сносятся ветром вправо"""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i in range(n):
        ph = ((t * .35 + i / n) % 1.0)
        yy = y - ph * 520 * tall * s
        xx = x + ph * 120 * s + 10 * s * math.sin(t * 2 + i)
        r = (14 + 60 * ph) * s
        a = int(170 * (1 - ph))
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(176, 180, 190, a))
    lay = lay.filter(ImageFilter.GaussianBlur(6 * s))
    img.paste(lay, (0, 0), lay)
    return img


def frost(img, k):
    """иней по краям кадра"""
    if k <= 0:
        return img
    m = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(m)
    r = random.Random(4)
    for _ in range(160):
        side = r.choice((0, 1, 2, 3))
        x = r.uniform(0, W) if side < 2 else (r.uniform(0, 90) if side == 2 else W - r.uniform(0, 90))
        y = r.uniform(0, H) if side >= 2 else (r.uniform(0, 90) if side == 0 else H - r.uniform(0, 90))
        rr = r.uniform(10, 50)
        md.ellipse([x - rr, y - rr, x + rr, y + rr], fill=int(200 * k))
    m = m.filter(ImageFilter.GaussianBlur(18))
    img.paste((220, 236, 250), (0, 0), m)
    return img


# ---------- сцены ----------
def k01(t, L, cue):   # вчера прогнал лодку: лодка уходит
    img = Image.new("RGB", (W * SK, H * SK))
    d = SD(img, 0, 0, SK)
    HF.sky(d, (24, 28, 40), (90, 96, 116))
    HF.sea(d, 640, t * 1.5)
    k = min(1.0, t / L)
    P1.boat(d, 420 + 160 * k, 690 - 10 * k, 1.0 - .4 * k, t, wave=False)
    d.polygon([(0, 1280), (0, 760), (W, 780), (W, 1280)], fill=(70, 90, 64))
    for kx in range(-2, 22):
        fx = kx * 36
        d.polygon([(fx, 1000), (fx + 24, 1000), (fx + 24, 820), (fx + 12, 800), (fx, 820)], fill=(170, 140, 100), outline=OUT)
    chibi(d, "vlad", 300, 1010, 2.2, t, "angry", 1)
    img = img.resize((W, H), Image.LANCZOS)
    P1.rain(img, t, 120, 70)
    pill(img, "ВЧЕРА", W / 2, 190, (20, 22, 30), WHITE, 34)
    hud(img, "−2°")
    return img


def k02(t, L, cue):
    bg = k01(t + 3, L, cue)
    img = Image.blend(bg, Image.new("RGB", (W, H)), .35)
    img = choice_banner(img, t, "ПЛЫВУТ ДАЛЬШЕ", L - .05, sub="так решили в опросе")
    hud(img, "−2°")
    return img


def choice_banner(img, t, txt, full, sub=""):
    if t >= full:
        return img
    a = min(1, t / .15, (full - t) / .25)
    lay = img.copy()
    d = ImageDraw.Draw(lay)
    d.rectangle([0, 420, W, 760], fill=(10, 12, 18))
    d.rectangle([0, 420, W, 428], fill=YEL); d.rectangle([0, 752, W, 760], fill=YEL)
    f1, f2, f3 = F(40, FONT_SUB), F(64, FONT_SUB), F(26)
    for s_, f, y, col in (("ВЫ ВЫБРАЛИ", f1, 460, (200, 200, 206)), (txt, f2, 527, YEL), (sub, f3, 660, (170, 170, 176))):
        d.text(((W - f.getlength(s_)) / 2, y), s_, font=f, fill=col)
    return Image.blend(img, lay, a)


def neighbor_view(t, shout=0.0, lights=0.0, smoke_on=False, dark=.0):
    """вид с острова героя: море, соседняя сопка с домиками; лодка у её берега"""
    img = Image.new("RGB", (W * SK, H * SK))
    d = SD(img, 0, 0, SK)
    HF.sky(d, (20, 24, 40), (70, 74, 96))
    HF.sea(d, 760, t * 1.2)
    d.polygon([(x, 760 - 170 * math.exp(-((x - 470) / 150) ** 2)) for x in range(180, 780, 10)] + [(780, 780), (180, 780)], fill=(44, 52, 50))
    for hx in (420, 470, 520):
        gy = 760 - 170 * math.exp(-((hx - 470) / 150) ** 2)
        d.rectangle([hx - 18, gy - 30, hx + 18, gy + 4], fill=(90, 84, 80), outline=OUT, width=2)
        d.polygon([(hx - 22, gy - 30), (hx, gy - 46), (hx + 22, gy - 30)], fill=(70, 50, 46), outline=OUT)
    P1.boat(d, 340, 772, .55, t, wave=False)
    img = img.resize((W, H), Image.LANCZOS)
    if dark:
        img = night(img, dark)
    if shout > 0:
        for i, (sx, sy) in enumerate(((430, 520), (520, 470), (470, 420))):
            if shout > i / 3:
                d2 = ImageDraw.Draw(img)
                f = F(46, FONT_SUB)
                d2.text((sx, sy), "!", font=f, fill=RED, stroke_width=4, stroke_fill=(10, 10, 12))
    return img


def k03(t, L, cue):   # уплыли к соседней сопке, оттуда кричали
    p = P(cue, "03", t)
    img = neighbor_view(t, shout=max(0, (p - .5) * 2.5), dark=.15 + .25 * p)
    P1.rain(img, t, 90, 60)
    pill(img, "СОСЕДНЯЯ СОПКА" if p < .5 else "ОТТУДА КРИЧАЛИ", W / 2, 190, (20, 22, 30) if p < .5 else (150, 30, 30), WHITE, 32)
    hud(img, "−5°")
    return img


def room(t, fire=0.0, radio=0.0, face="neutral", frost_k=0.0, logs=False, zoom_radio=False, hero=True, extra=None):
    img = Image.new("RGB", (W * SK, H * SK))
    d = SD(img, 0, 0, SK)
    d.rectangle([0, 0, W, H], fill=(92, 70, 52))
    for y in range(0, 900, 46):
        d.line([0, y, W, y], fill=(78, 58, 42), width=3)
    d.rectangle([0, 900, W, H], fill=(70, 52, 40))
    for x in range(0, W, 90):
        d.line([x, 900, x - 40, H], fill=(60, 44, 34), width=3)
    # окно — ночь, иней
    d.rectangle([60, 260, 260, 480], fill=(14, 20, 40), outline=OUT, width=6)
    d.line([160, 260, 160, 480], fill=OUT, width=5); d.line([60, 370, 260, 370], fill=OUT, width=5)
    # печь-буржуйка с трубой
    sx = 540
    d.line([sx, 0, sx, 640], fill=(40, 40, 44), width=26)
    d.rounded_rectangle([sx - 90, 640, sx + 90, 900], radius=16, fill=(50, 50, 56), outline=OUT, width=5)
    d.rectangle([sx - 50, 720, sx + 50, 820], fill=(20, 16, 14) if fire < .05 else (255, int(140 + 60 * fire), 40), outline=OUT, width=4)
    if fire > .05:
        r = random.Random(int(t * 12))
        for _ in range(6):
            fx = sx + r.uniform(-36, 36)
            d.polygon([(fx - 10, 818), (fx + 10, 818), (fx + r.uniform(-6, 6), 818 - r.uniform(30, 80) * fire)], fill=(255, 220, 90))
    if logs:   # дрова у печи
        for k in range(3):
            for j in range(4 - k):
                cx, cy = sx - 170 + j * 30 + k * 15, 890 - k * 26
                d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=(190, 150, 100), outline=OUT, width=2)
    # стол и радио
    d.rectangle([60, 700, 360, 720], fill=(120, 84, 56), outline=OUT, width=4)
    d.line([80, 720, 80, 900], fill=(100, 70, 48), width=10); d.line([340, 720, 340, 900], fill=(100, 70, 48), width=10)
    d.rounded_rectangle([120, 600, 300, 700], radius=10, fill=(70, 60, 54), outline=OUT, width=4)
    d.ellipse([140, 618, 200, 678], fill=(40, 36, 34), outline=OUT, width=3)
    for k in range(4):
        d.line([146, 628 + k * 12, 194, 628 + k * 12], fill=(80, 74, 70), width=2)
    d.rectangle([214, 620, 288, 650], fill=(255, 200, 90) if radio > 0 else (60, 56, 50), outline=OUT, width=3)
    d.line([290, 600, 360, 470], fill=(170, 170, 176), width=4)
    if extra:
        extra(d)
    if hero:
        chibi(d, "vlad", 420, 1060, 2.6, t, face, -1)
    img = img.resize((W, H), Image.LANCZOS)
    if fire > .05:
        glow(img, (sx, 780), 260, (255, 150, 60), .5 * fire)
    if radio > 0:
        glow(img, (250, 635), 90, (255, 200, 90), .5)
        dd = ImageDraw.Draw(img, "RGBA")
        for k in range(3):   # волны звука
            rr = 40 + ((t * 80 + k * 40) % 120)
            dd.arc([210 - rr, 650 - rr, 210 + rr, 650 + rr], 200, 340, fill=(255, 220, 120, int(200 * (1 - rr / 160))), width=4)
    if fire < .05:
        img = night(img, .35)
    img = frost(img, frost_k)
    if zoom_radio:
        img = push(img, 1, .9, .1, .48)
    return img


def k04(t, L, cue):   # ночью заговорило радио
    p = P(cue, "04", t)
    img = room(t, radio=1 if p > .4 else 0, face="shock" if p > .4 else "sad", frost_k=.3)
    pill(img, "НОЧЬ", W / 2, 190, (20, 22, 30), WHITE, 34)
    hud(img, "−12°")
    return img


def k05(t, L, cue):   # сообщение по радио
    p = P(cue, "05", t)
    img = room(t, radio=1, face="shock", frost_k=.3 + .5 * p, zoom_radio=True)
    # помехи
    arr = np.asarray(img).astype(np.int16)
    rng = np.random.default_rng(int(t * 24))
    arr += rng.integers(-18, 18, (H, W, 1))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    pill(img, "📻 РАДИО" if False else "РАДИО", W / 2, 190, (150, 30, 30), WHITE, 34)
    if .25 < p < .7:
        big(img, "−45°", 330, ICE, 140)
    if p >= .7:
        big(img, "ТОПИТЕ ПЕЧИ", 330, (255, 170, 60), 80)
    hud(img, "−45°" if p > .25 else "−12°", "—", RED if p > .25 else ICE)
    return shake(img, t, 2)


def k06(t, L, cue):   # затопил печь, дров на три ночи
    p = P(cue, "06", t)
    img = room(t, fire=min(1, p * 2.5), face="smile" if p > .5 else "angry", frost_k=.6 * (1 - p), logs=True)
    if p > .45:
        pill(img, "ДРОВ НА 3 НОЧИ", W / 2, 190, (20, 22, 30), YEL, 34)
    hud(img, "−25°", "3 ночи" if p > .45 else "—")
    return img


def k07(t, L, cue):   # вышел во двор — свой дым, единственный над городом
    p = P(cue, "07", t)
    if p < .45:   # остров ночью, дым из трубы
        img, tip = P1.island(t)
        img = night(img, .55)
        glow(img, tip, 26, (255, 40, 30), .8)
        glow(img, (258, 612), 40, (255, 170, 80), .9)
        chim = (220 + .62 * 220 * .85 + 9, 664 - 120 * .85 - 92 * .85)
        smoke(img, chim[0], chim[1], t, .9)
        img = push(img, p / .45, .25, .45, .45)
        pill(img, "МОЙ ДЫМ", W / 2, 190, (20, 22, 30), WHITE, 34)
    else:          # общий план: тёмный город, один дым
        img = panorama(t, lights=0.0)
        pill(img, "ЕДИНСТВЕННЫЙ", W / 2, 190, (150, 30, 30), WHITE, 34)
    hud(img, "−32°", "3 ночи")
    return img


def panorama(t, lights=0.0, smoke_k=1.0):
    """ночь: тёмная вода, силуэты сопок-островов, справа свой остров с дымом; огни лодок плывут к нему"""
    img = Image.new("RGB", (W * SK, H * SK))
    d = SD(img, 0, 0, SK)
    HF.sky(d, (6, 8, 18), (24, 30, 50))
    r = random.Random(8)
    for _ in range(70):
        x, y = r.uniform(0, W), r.uniform(0, 500)
        d.ellipse([x - 1.2, y - 1.2, x + 1.2, y + 1.2], fill=(200, 210, 230))
    HF.sea(d, 720, t, col=(10, 18, 36))
    for x0, w_, h_ in ((-40, 220, 90), (180, 160, 60), (330, 200, 110)):
        d.ellipse([x0, 720 - h_, x0 + w_, 720 + h_], fill=(18, 22, 34))
    d.polygon([(x, 720 - 200 * math.exp(-((x - 620) / 120) ** 2)) for x in range(440, 780, 10)] + [(780, 740), (440, 740)], fill=(22, 28, 30))
    d.rectangle([570, 500, 640, 530], fill=(40, 34, 32))
    d.polygon([(562, 500), (605, 470), (648, 500)], fill=(60, 30, 28))
    img = img.resize((W, H), Image.LANCZOS)
    glow(img, (590, 515), 26, (255, 170, 80), .9)
    if smoke_k > 0:
        smoke(img, 622, 470, t, .8 * smoke_k, tall=1.3 * smoke_k)
    if lights > 0:
        rr = random.Random(3)
        n = int(3 + 12 * lights)
        for i in range(n):
            a = rr.uniform(0, 1)
            sx, sy = rr.uniform(-40, 420), rr.uniform(760, 1200)
            k = min(1, lights * 1.2) * (.3 + .5 * a)
            x = sx + (600 - sx) * k * .5 + 4 * math.sin(t * 2 + i)
            y = sy + (740 - sy) * k * .5
            glow(img, (x, y), 18, (255, 220, 140), .9)
            dd = ImageDraw.Draw(img)
            dd.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 240, 190))
            dd.line([x, y + 10, x, y + 40], fill=(120, 110, 80), width=3)   # отражение
    return img


def k08(t, L, cue):   # к дыму плывут огни
    p = P(cue, "08", t)
    img = panorama(t, lights=min(1, .2 + p))
    pill(img, "ОНИ ВИДЯТ ДЫМ", W / 2, 190, (150, 30, 30), WHITE, 34)
    if p > .5:
        big(img, "МНОГО ОГНЕЙ", 330, (255, 220, 140), 80)
    hud(img, "−38°", "3 ночи")
    return img


def card_off():
    img = room(0, fire=0, face="sad", frost_k=.8)
    return img


def card_on():
    return panorama(1.0, lights=1.0)


def k09(t, L, cue):
    B._cards["off"] = B._cards.get("off") or card_off()
    B._cards["on"] = B._cards.get("on") or card_on()
    bg = panorama(t, lights=1.0).filter(ImageFilter.GaussianBlur(10))
    img = Image.blend(bg, Image.new("RGB", (W, H)), .5)
    d = ImageDraw.Draw(img)
    f = F(44, FONT_SUB)
    d.text(((W - f.getlength("ЧТО ДЕЛАЕШЬ?")) / 2, 170), "ЧТО ДЕЛАЕШЬ?", font=f, fill=WHITE, stroke_width=4, stroke_fill=(8, 8, 10))
    pulse = .5 + .5 * math.sin(t * 4)
    img = B.pretty_card(img, 36, 300, 310, 470, "off", "1", "Потушить печь\nи мёрзнуть", ICE, min(1, t / .3), pulse)
    img = B.pretty_card(img, 374, 300, 310, 470, "on", "2", "Топить дальше,\nпусть видят", (255, 150, 60), min(1, max(0, t - .25) / .3), 1 - pulse)
    d = ImageDraw.Draw(img)
    d.ellipse([W / 2 - 40, 495, W / 2 + 40, 575], fill=YEL, outline=(10, 10, 14), width=5)
    fi = F(24, FONT_SUB)
    d.text((W / 2 - fi.getlength("ИЛИ") / 2, 520), "ИЛИ", font=fi, fill=(20, 20, 24))
    hud(img, "−42°", "3 ночи")
    return img


def cold_bed(path, total, fire_from, fire_to):
    sr = 44100
    n = int(total * sr)
    g = np.random.default_rng(5)
    tt = np.arange(n) / sr
    wind = np.convolve(g.normal(0, 1, n), np.ones(500) / 500, "same") * 2.6 * (1 + .6 * np.sin(tt * .9))
    waves = np.convolve(g.normal(0, 1, n), np.ones(90) / 90, "same") * .6
    mix = wind + waves
    a, b = int(fire_from * sr), int(fire_to * sr)   # треск печи
    for _ in range(int((fire_to - fire_from) * 14)):
        i = g.integers(a, max(a + 1, b))
        m = int(.03 * sr)
        mix[i:i + m] += g.normal(0, .4, min(m, n - i)) * np.exp(-np.arange(min(m, n - i)) / sr * 120)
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
    cold_bed(bed, toonlib.TOTAL, span["k06"][0], span["k07"][0])
    subprocess.check_call(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", toonlib.OUT, "-f", "f32le", "-ar", "44100", "-ac", "1", "-i", bed,
                           "-filter_complex", "[0:a]volume=1.3[v];[1:a]volume=0.8[b];[v][b]amix=inputs=2:duration=first:normalize=0[a]",
                           "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out])
    os.remove(bed); os.remove(toonlib.OUT)
    print("готово:", out)
