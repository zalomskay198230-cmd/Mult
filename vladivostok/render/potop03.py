"""«ПОД ВОДОЙ». Серия 3 (зрители выбрали «потушить печь»): кутается у остывшей печи; огни всё равно плывут —
VPN (логотип klassvpn на экране) + анонимная рассылка через вышку: «тёплый лагерь на сопке Холодильник»;
лодки разворачиваются; утром мороз ушёл, еды нет; в погребе акваланг. Выбор: нырять в «Пятёрочку» / ловить чаек.
Запуск: python3 potop03.py ../tts/p03 ../potop03.mp4"""
import os, sys, math, random, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, HERE)
_argv = sys.argv[:]
sys.argv[1:3] = [os.path.join(HERE, "..", "tts", "p02_golos"), "x.mp4"]
import potop02 as P2           # комната, печь, дым, ночная панорама, иней, HUD-стиль; тянет P1/K/HF
sys.argv[:] = _argv
import toonlib
toonlib.TTS = sys.argv[1] if len(sys.argv) > 1 else "../tts/p03"
toonlib.OUT = sys.argv[2] if len(sys.argv) > 2 else "../potop03.mp4"
from toonlib import setup, run, dur, shake, glow, FONT_SUB
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from flatworld import SD, chibi, OUT

P1, K, HF, B = P2.P1, P2.K, P2.HF, P2.B
W, H, F = P2.W, P2.H, P2.F
YEL, RED, WHITE, GREEN, ICE = P2.YEL, P2.RED, P2.WHITE, P2.GREEN, P2.ICE
pill, big, push, SK, night = P2.pill, P2.big, P2.push, P2.SK, P2.night
BADGE = Image.open(os.path.join(ROOT, "den365", "ad", "klassvpn_badge.png")).convert("RGBA")

LINES = {
    "01": "На мой дым со всего затопленного города плыли лодки. И я его ^потушил^.",
    "02": "Вы выбрали — *потушить* печь.",
    "03": "Собрал все одеяла и куртки. Кровать — к тёплой печке. Укутался по самые глаза.",
    "04": "Но огни не разворачивались. Сопку они уже ^увидели^.",
    "05": "Тогда я взял телефон. Включил *VPN*. И с анонимного номера — рассылка всем, кто рядом с вышкой:",
    "06": "«Тёплый лагерь на сопке *Холодильник*. Еда и печи. Плывите туда».",
    "07": "Огни замерли… и ^повернули^. Все. Туда, где вчера были те трое.",
    "08": "Утром мороз ушёл. А еда — ^кончилась^.",
    "09": "В погребе нашёл старый отцовский *акваланг*.",
    "10": "Короче. *Нырять* в затопленную Пятёрочку за консервами… или ловить *чаек*? ^Голосуй^ в опросе.",
}
PLAN = [(f"k{k}", [(k, 0.04)], 0.1) for k in LINES]
PLAN[0] = ("k01", [("01", 0.0)], 0.1)
PLAN[-1] = ("k10", [("10", 0.05)], 1.0)
setup(LINES, PLAN)
toonlib.draw_subs = K.draw_caps


def P(cue, key, t):
    return max(0.0, (t - cue[key]) / dur(key + ".mp3"))


def hud(img, temp="−42°", food="—", tc=ICE, fc=YEL):
    d = ImageDraw.Draw(img)
    for i, (lab, val, c) in enumerate((("ДЕНЬ 5 · ТЕМП.", temp, tc), ("ЕДА", food, fc))):
        x0 = 40 + i * 340
        lay = img.crop((x0, 40, x0 + 300, 124)).point(lambda v: v * .4)
        img.paste(lay, (x0, 40))
        d.rounded_rectangle([x0, 40, x0 + 300, 124], radius=14, outline=(110, 150, 210), width=3)
        d.text((x0 + 150 - F(20).getlength(lab) / 2, 48), lab, font=F(20), fill=(200, 216, 240))
        fv = F(38, FONT_SUB)
        d.text((x0 + 150 - fv.getlength(val) / 2, 72), val, font=fv, fill=c)


def darkness(img, lights, amount=.88):
    m = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(m)
    for x, y, r in lights:
        md.ellipse([x - r, y - r, x + r, y + r], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(60))
    dark = img.point(lambda v: int(v * (1 - amount)))
    dark.paste(img, (0, 0), m)
    return dark


def beam(img, x, y, ang, length=420, spread=.35):
    from PIL import ImageChops
    lay = Image.new("RGB", (W, H))
    ImageDraw.Draw(lay).polygon([(x, y), (x + length * math.cos(ang - spread), y + length * math.sin(ang - spread)),
                                 (x + length * math.cos(ang + spread), y + length * math.sin(ang + spread))], fill=(120, 110, 70))
    return ImageChops.add(img, lay.filter(ImageFilter.GaussianBlur(24)))


def choice_banner(img, t, txt, full, sub=""):
    return P2.choice_banner(img, t, txt, full, sub)


# ---------- сцены ----------
def k01(t, L, cue):   # огни плывут на дым — дым гаснет
    p = P(cue, "01", t)
    img = P2.panorama(t, lights=.7, smoke_k=max(0, 1 - max(0, p - .7) / .3))
    pill(img, "ДЫМ ВИДНО ОТОВСЮДУ" if p < .7 else "ПОТУШИЛ", W / 2, 190, (20, 22, 30) if p < .7 else (150, 30, 30), WHITE, 32)
    hud(img, "−42°", "1 банка")
    return img


def k02(t, L, cue):
    bg = P2.panorama(t, lights=.75, smoke_k=0)
    img = Image.blend(bg, Image.new("RGB", (W, H)), .3)
    img = choice_banner(img, t, "ПОТУШИТЬ ПЕЧЬ", L - .05, sub="так решили в опросе")
    hud(img, "−42°", "1 банка")
    return img


_LYING = {}


def lying_hero(face="sad"):
    """герой лёжа: рисуем стоя на отдельном холсте и поворачиваем — голова вправо (к печке)"""
    if face not in _LYING:
        tmp = Image.new("RGBA", (800, 1000), (0, 0, 0, 0))
        chibi(SD(tmp, 0, 0, 2), "vlad", 200, 480, 1.7, .5, face, 0, shadow=False)
        tmp = tmp.crop(tmp.getbbox()).rotate(-90, expand=True, resample=Image.BICUBIC)
        _LYING[face] = tmp
    return _LYING[face]


def bed(d, t, cover=1.0):
    """кровать у печки: герой лежит, голова на подушке; одеяла ложатся сверху по одному"""
    canvas = d.d._image
    d.rectangle([180, 870, 660, 900], fill=(120, 84, 56), outline=OUT, width=4)          # рама
    d.line([192, 900, 192, 980], fill=(100, 70, 48), width=12); d.line([648, 900, 648, 980], fill=(100, 70, 48), width=12)
    d.rectangle([170, 800, 192, 900], fill=(120, 84, 56), outline=OUT, width=3)           # спинки
    d.rectangle([648, 780, 670, 900], fill=(120, 84, 56), outline=OUT, width=3)
    d.rounded_rectangle([192, 846, 648, 874], radius=10, fill=(214, 210, 200), outline=OUT, width=3)   # матрас
    d.rounded_rectangle([556, 812, 644, 852], radius=18, fill=(236, 234, 226), outline=OUT, width=3)   # подушка
    hero = lying_hero("sad")
    hw, hh = hero.size
    x = int(648 * 2 - hw - 6)
    y = int(852 * 2 - hh + 16)
    canvas.paste(hero, (x, y), hero)
    cols = [(170, 60, 60), (70, 110, 150), (200, 170, 90), (90, 120, 80), (140, 100, 150)]
    n = int(round(5 * cover))
    body_top = (y + 0) / 2                 # верх тела в мировых координатах
    head_x = (x + hw * .62) / 2            # левая граница головы (по горизонтали)
    for i in range(n):   # одеяла: горкой поверх всего тела до подбородка, каждый слой выше
        top = body_top + 10 - i * 9
        d.rounded_rectangle([196 - i * 2, top, head_x - i * 3, 880], radius=34, fill=cols[i % 5], outline=OUT, width=3)
        for k in range(6):
            d.line([224 + k * 56, top + 8, 224 + k * 56, 876], fill=tuple(int(c * .85) for c in cols[i % 5]), width=3)


def k03(t, L, cue):   # одеяла, кровать к печке
    p = P(cue, "03", t)
    img = P2.room(t, fire=0, face="sad", frost_k=.75, hero=False, extra=lambda d: bed(d, t, min(1, p * 1.3)))
    pill(img, "ВСЕ ОДЕЯЛА" if p < .6 else "КРОВАТЬ К ПЕЧКЕ", W / 2, 190, (20, 22, 30), YEL, 32)
    hud(img, "−45°", "1 банка", RED)
    return img


def k04(t, L, cue):   # огни не разворачиваются
    p = P(cue, "04", t)
    img = P2.panorama(t, lights=.75 + .25 * p, smoke_k=0)
    pill(img, "ОГНИ НЕ УХОДЯТ", W / 2, 190, (150, 30, 30), WHITE, 32)
    hud(img, "−45°", "1 банка", RED)
    return img


def phone(t, stage, k=1.0):
    """крупно: рука с телефоном. stage 0 — VPN включается; 1 — рассылка; 2 — отправлено"""
    img = P2.room(t, fire=0, frost_k=.6, hero=False, extra=lambda d: bed(d, t, 1.0)).filter(ImageFilter.GaussianBlur(8))
    img = night(img, .3)
    d = ImageDraw.Draw(img)
    # рука
    d.rounded_rectangle([250, 980, 520, 1300], radius=80, fill=(234, 190, 156), outline=OUT, width=5)
    d.rounded_rectangle([150, 260, 570, 1060], radius=48, fill=(24, 24, 28), outline=OUT, width=6)
    sx0, sy0, sx1, sy1 = 170, 300, 550, 1020
    d.rounded_rectangle([sx0, sy0, sx1, sy1], radius=32, fill=(236, 238, 244))
    d.rounded_rectangle([320, 276, 400, 290], radius=6, fill=(50, 50, 56))
    f = F(26, FONT_SUB); fs = F(22)
    d.text((190, 320), "1 ▂▃", font=F(22, FONT_SUB), fill=(40, 40, 44))
    d.text((490, 320), "4%", font=F(22, FONT_SUB), fill=(200, 40, 40))
    if stage == 0:
        b = BADGE.resize((300, int(300 * BADGE.height / BADGE.width)), Image.LANCZOS)
        img.paste(b, (210, 400), b)
        d = ImageDraw.Draw(img)
        on = k > .35
        d.text((360 - f.getlength("VPN") / 2, 520), "VPN", font=F(48, FONT_SUB), fill=(30, 30, 36))
        tx0, ty0 = 300, 600
        d.rounded_rectangle([tx0, ty0, tx0 + 120, ty0 + 60], radius=30, fill=(80, 200, 110) if on else (190, 190, 196))
        cx = tx0 + (90 if on else 30)
        d.ellipse([cx - 26, ty0 + 4, cx + 26, ty0 + 56], fill=WHITE, outline=(160, 160, 166), width=2)
        lab = "ВКЛЮЧЁН" if on else "ВЫКЛЮЧЕН"
        d.text((360 - f.getlength(lab) / 2, 690), lab, font=f, fill=(40, 150, 70) if on else (120, 120, 126))
        if on:
            d.text((360 - fs.getlength("номер скрыт") / 2, 740), "номер скрыт", font=fs, fill=(90, 90, 100))
    else:
        d.rectangle([sx0, sy0 + 50, sx1, sy0 + 110], fill=(220, 224, 232))
        d.text((190, sy0 + 64), "Кому: ВСЕ РЯДОМ (37)", font=F(22, FONT_SUB), fill=(40, 40, 50))
        d.text((190, sy0 + 130), "От: Неизвестный номер", font=fs, fill=(120, 120, 130))
        msg = ["Тёплый лагерь", "на сопке", "ХОЛОДИЛЬНИК.", "Еда и печи.", "Плывите туда."]
        n = max(1, int(len(msg) * min(1, k * 1.4))) if stage == 1 else len(msg)
        bx0, by0 = 200, 520
        d.rounded_rectangle([bx0, by0, 530, by0 + 40 + 44 * n], radius=26, fill=(60, 140, 240))
        for i, ln in enumerate(msg[:n]):
            d.text((bx0 + 22, by0 + 18 + i * 44), ln, font=F(28, FONT_SUB), fill=WHITE)
        if stage == 2:
            d.text((360 - fs.getlength("✓ Отправлено: 37") / 2, 880), "✓ Отправлено: 37", font=F(26, FONT_SUB), fill=(40, 150, 70))
    glow(img, (360, 640), 260, (120, 150, 220), .25)
    return img


def k05(t, L, cue):   # телефон: VPN, рассылка
    p = P(cue, "05", t)
    img = phone(t, 0 if p < .55 else 1, p / .55 if p < .55 else (p - .55) / .45 * .3)
    pill(img, "РЕКЛАМА · klassvpn", W / 2, 1180, (20, 22, 30), WHITE, 22) if p < .55 else None
    hud(img, "−45°", "1 банка", RED)
    return img


def k06(t, L, cue):   # текст рассылки → отправлено, волны от вышки
    p = P(cue, "06", t)
    img = phone(t, 1 if p < .85 else 2, .3 + p)
    if p > .85:
        big(img, "ОТПРАВЛЕНО", 200, GREEN, 70)
    hud(img, "−45°", "1 банка", RED)
    return img


def turn_lights(img, t, k):
    """огни сначала плывут к острову героя, потом разворачиваются к Холодильнику (слева)"""
    rr = random.Random(3)
    d = ImageDraw.Draw(img)
    for i in range(15):
        a = rr.uniform(0, 1)
        sx, sy = rr.uniform(-40, 420), rr.uniform(760, 1200)
        near = .3 + .5 * a
        x1 = sx + (600 - sx) * near * .6
        y1 = sy + (740 - sy) * near * .6
        tx, ty = 70 + rr.uniform(-30, 30), 730 + rr.uniform(-10, 30)
        x = x1 + (tx - x1) * k + 4 * math.sin(t * 2 + i)
        y = y1 + (ty - y1) * k
        glow(img, (x, y), 18, (255, 220, 140), .9)
        d = ImageDraw.Draw(img)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 240, 190))
    return img


def k07(t, L, cue):   # огни разворачиваются к Холодильнику
    p = P(cue, "07", t)
    img = P2.panorama(t, lights=0, smoke_k=0)
    d = ImageDraw.Draw(img)
    # сигнал от вышки
    for kk in range(3):
        rr = 30 + ((t * 120 + kk * 60) % 180)
        d.arc([600 - rr, 470 - rr, 600 + rr, 470 + rr], 150, 390, fill=(120, 200, 255), width=3)
    img = turn_lights(img, t, min(1, max(0, (p - .2) / .7)))
    d = ImageDraw.Draw(img)
    f = F(28, FONT_SUB)
    d.text((20, 600), "ХОЛОДИЛЬНИК", font=f, fill=(150, 200, 255), stroke_width=4, stroke_fill=(10, 10, 14))
    d.line([(100, 640), (100, 690)], fill=(150, 200, 255), width=3)
    pill(img, "ПОВЕРНУЛИ" if p > .3 else "ЗАМЕРЛИ…", W / 2, 190, (150, 30, 30) if p > .3 else (20, 22, 30), WHITE, 34)
    hud(img, "−45°", "1 банка", RED)
    return img


def morning(t):
    img, tip = P1.island(t)
    img = Image.blend(img, Image.new("RGB", (W, H), (230, 200, 160)), .18)
    glow(img, (120, 300), 120, (255, 220, 150), .8)
    return img


def k08(t, L, cue):   # утро: мороз ушёл, еда кончилась
    p = P(cue, "08", t)
    img = morning(t)
    pill(img, "УТРО" if p < .5 else "ЕДА КОНЧИЛАСЬ", W / 2, 190, (20, 22, 30) if p < .5 else (150, 30, 30), WHITE, 34)
    hud(img, "−3°", "0" if p > .5 else "1 банка", (255, 220, 140), RED if p > .5 else YEL)
    return img


def scuba(d, x, y, s=1.0):
    d.rounded_rectangle([x - 30 * s, y - 160 * s, x + 30 * s, y], radius=26 * s, fill=(240, 200, 40), outline=OUT, width=4)
    d.rectangle([x - 10 * s, y - 186 * s, x + 10 * s, y - 160 * s], fill=(150, 150, 156), outline=OUT, width=3)
    d.line([x + 10 * s, y - 176 * s, x + 60 * s, y - 200 * s, x + 90 * s, y - 150 * s], fill=(40, 40, 46), width=6 * s)
    d.rounded_rectangle([x + 60 * s, y - 120 * s, x + 150 * s, y - 70 * s], radius=20 * s, fill=(60, 120, 170), outline=OUT, width=4)   # маска
    d.rounded_rectangle([x + 70 * s, y - 112 * s, x + 140 * s, y - 78 * s], radius=14 * s, fill=(170, 220, 240), outline=OUT, width=2)
    for fx in (x - 120 * s, x - 60 * s):   # ласты
        d.polygon([(fx, y), (fx + 40 * s, y), (fx + 56 * s, y - 70 * s), (fx - 16 * s, y - 70 * s)], fill=(30, 60, 120), outline=OUT)


def k09(t, L, cue):   # погреб — акваланг
    p = P(cue, "09", t)
    img = Image.new("RGB", (W * SK, H * SK))
    d = SD(img, 0, 0, SK)
    d.rectangle([0, 0, W, H], fill=(46, 40, 36))
    for y in range(0, H, 60):
        for x in range((y // 60) % 2 * 45, W, 90):
            d.rectangle([x, y, x + 86, y + 56], fill=(60, 52, 46), outline=(40, 34, 30), width=2)
    d.rectangle([60, 300, 260, 700], fill=(90, 66, 46), outline=OUT, width=4)   # полки с пустыми банками
    for r in range(3):
        d.line([60, 420 + r * 120, 260, 420 + r * 120], fill=OUT, width=4)
        for c in range(3):
            d.rounded_rectangle([80 + c * 60, 370 + r * 120, 120 + c * 60, 418 + r * 120], radius=6, fill=(200, 220, 230), outline=OUT, width=2)
    d.line([560, 0, 520, 900], fill=(130, 96, 66), width=10); d.line([640, 0, 600, 900], fill=(130, 96, 66), width=10)   # лестница
    for y in range(40, 900, 80):
        d.line([555 - y * .045, y, 635 - y * .045, y], fill=(130, 96, 66), width=8)
    scuba(d, 360, 1000, 1.3)
    img = img.resize((W, H), Image.LANCZOS)
    img = beam(img, 600, 120, math.pi * .62, 900, .28)
    img = darkness(img, [(380, 820, 260 + 80 * p), (600, 150, 120)], .85)
    if p > .45:
        pill(img, "АКВАЛАНГ", W / 2, 190, (20, 22, 30), YEL, 36)
    hud(img, "−3°", "0", (255, 220, 140), RED)
    return img


def seagull(d, x, y, s, t, ph=0.0):
    f = math.sin(t * 7 + ph)
    d.ellipse([x - 22 * s, y - 9 * s, x + 22 * s, y + 9 * s], fill=(245, 245, 245), outline=OUT, width=2)
    d.ellipse([x + 14 * s, y - 14 * s, x + 30 * s, y + 2 * s], fill=(245, 245, 245), outline=OUT, width=2)
    d.polygon([(x + 29 * s, y - 7 * s), (x + 40 * s, y - 4 * s), (x + 29 * s, y - 2 * s)], fill=(250, 190, 40), outline=OUT)
    d.ellipse([x + 22 * s, y - 10 * s, x + 25 * s, y - 7 * s], fill=OUT)
    for sg in (-1, 1):
        tipx, tipy = x - 6 * s + sg * 4 * s, y - 34 * s * f
        d.polygon([(x - 8 * s, y - 2 * s), (x + 8 * s, y - 2 * s), (tipx + sg * 10 * s, tipy)], fill=(160, 166, 176), outline=OUT)
        d.line([tipx + sg * 10 * s, tipy, tipx + sg * 4 * s, tipy + 8 * s * (1 if f > 0 else -1)], fill=OUT, width=5 * s)


def card_dive():
    """затопленная «Пятёрочка»: зелёный фасад, красный круг с пятёркой, витрины с полками; герой в акваланге"""
    img = Image.new("RGB", (W * SK, H * SK))
    d = SD(img, 0, 0, SK)
    for y in range(0, H, 6):
        k = y / H
        d.rectangle([0, y, W, y + 6], fill=(int(30 - 20 * k), int(90 - 50 * k), int(140 - 70 * k)))
    d.rectangle([20, 560, 700, 1140], fill=(70, 74, 72), outline=OUT, width=5)          # стены
    d.rectangle([20, 440, 700, 560], fill=(60, 150, 50), outline=OUT, width=5)          # зелёный козырёк
    for x in range(20, 700, 68):
        d.line([x, 440, x, 560], fill=(50, 128, 42), width=4)
    d.ellipse([60, 448, 164, 552], fill=(220, 30, 36), outline=(250, 250, 250), width=6)  # красный круг
    f5 = F(84, FONT_SUB); bb = f5.getbbox("5")
    d.text((112 - (bb[0] + bb[2]) / 2, 500 - (bb[1] + bb[3]) / 2), "5", font=f5, fill=(255, 255, 255))
    d.text((184, 462), "Пятёрочка", font=F(68, FONT_SUB), fill=(255, 255, 255))
    for k in range(4):                                                                    # витрины
        x0 = 50 + k * 162
        d.rectangle([x0, 600, x0 + 146, 1100], fill=(40, 70, 90), outline=OUT, width=4)
        for r in range(4):
            y = 680 + r * 110
            d.rectangle([x0 + 8, y, x0 + 138, y + 10], fill=(160, 140, 110))
            for c in range(4):
                col = [(200, 60, 50), (230, 190, 60), (190, 200, 210), (80, 160, 90)][(c + r + k) % 4]
                d.rounded_rectangle([x0 + 14 + c * 31, y - 42, x0 + 38 + c * 31, y], radius=5, fill=col, outline=OUT, width=2)
    chibi(d, "vlad", 380, 1240, 2.0, 0, "angry", -1)
    scuba(d, 300, 1160, .8)
    r = random.Random(2)
    for _ in range(16):
        x, y = r.uniform(300, 470), r.uniform(380, 1050)
        d.ellipse([x - 8, y - 8, x + 8, y + 8], outline=(200, 230, 250), width=3)
    img = img.resize((W, H), Image.LANCZOS)
    return Image.blend(img, Image.new("RGB", (W, H), (20, 70, 110)), .18)   # толща воды


def card_gulls(t=0.0):
    img = morning(t)
    img2 = Image.new("RGBA", (W * SK, H * SK), (0, 0, 0, 0))
    d = SD(img2, 0, 0, SK)
    for i, (x, y, s) in enumerate(((150, 300, 2.0), (330, 220, 2.6), (520, 330, 1.8), (240, 430, 1.6), (600, 200, 1.4))):
        seagull(d, x + 20 * math.sin(t + i), y + 10 * math.cos(t * 1.3 + i), s, t, i)
    img2 = img2.resize((W, H), Image.LANCZOS)
    img.paste(img2, (0, 0), img2)
    return img


def k10(t, L, cue):
    B._cards["dive"] = B._cards.get("dive") or card_dive()
    B._cards["gulls"] = B._cards.get("gulls") or card_gulls()
    bg = card_gulls(t).filter(ImageFilter.GaussianBlur(10))
    img = Image.blend(bg, Image.new("RGB", (W, H)), .5)
    d = ImageDraw.Draw(img)
    f = F(44, FONT_SUB)
    d.text(((W - f.getlength("ГДЕ ЕДА?")) / 2, 170), "ГДЕ ЕДА?", font=f, fill=WHITE, stroke_width=4, stroke_fill=(8, 8, 10))
    pulse = .5 + .5 * math.sin(t * 4)
    img = B.pretty_card(img, 36, 300, 310, 470, "dive", "1", "Нырять\nв Пятёрочку", (90, 170, 240), min(1, t / .3), pulse)
    img = B.pretty_card(img, 374, 300, 310, 470, "gulls", "2", "Ловить\nчаек", (240, 200, 80), min(1, max(0, t - .25) / .3), 1 - pulse)
    d = ImageDraw.Draw(img)
    d.ellipse([W / 2 - 40, 495, W / 2 + 40, 575], fill=YEL, outline=(10, 10, 14), width=5)
    fi = F(24, FONT_SUB)
    d.text((W / 2 - fi.getlength("ИЛИ") / 2, 520), "ИЛИ", font=fi, fill=(20, 20, 24))
    hud(img, "−3°", "0", (255, 220, 140), RED)
    return img


def bed_sound(path, total, gull_from):
    sr = 44100
    n = int(total * sr)
    g = np.random.default_rng(7)
    tt = np.arange(n) / sr
    wind = np.convolve(g.normal(0, 1, n), np.ones(500) / 500, "same") * 2.4 * (1 + .6 * np.sin(tt * .8))
    waves = np.convolve(g.normal(0, 1, n), np.ones(90) / 90, "same") * .6
    mix = wind + waves
    i0 = int(gull_from * sr)   # крики чаек в конце
    for c in range(6):
        i = i0 + int(g.uniform(0, max(1, n - i0 - sr)))
        m = int(.45 * sr)
        tk = np.arange(min(m, n - i)) / sr
        f = 1500 + 900 * np.exp(-tk * 6) * np.sin(2 * np.pi * 7 * tk)
        mix[i:i + len(tk)] += .25 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tk * 4) * (1 - np.exp(-tk * 60))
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
    bed_sound(bed, toonlib.TOTAL, span["k10"][0])
    subprocess.check_call(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", toonlib.OUT, "-f", "f32le", "-ar", "44100", "-ac", "1", "-i", bed,
                           "-filter_complex", "[0:a]volume=1.3[v];[1:a]volume=0.8[b];[v][b]amix=inputs=2:duration=first:normalize=0[a]",
                           "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out])
    os.remove(bed); os.remove(toonlib.OUT)
    print("готово:", out)
