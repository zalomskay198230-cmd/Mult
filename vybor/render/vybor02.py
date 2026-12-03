"""«ВЫ РЕШАЕТЕ». Серия 2 (зрители выбрали воду): тащит канистру по пустому городу; из подъезда выходит худая собака,
смотрит на воду; за ней ещё три. Выбор: отдать воду и бежать / прорваться в подъезд.
Запуск: python3 vybor02.py ../tts/v02 ../vybor02.mp4"""
import os, sys, math, random, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_argv = sys.argv[:]
sys.argv[1:3] = [os.path.join(HERE, "..", "tts", "v01_golos"), "x.mp4"]
import vybor01 as V1           # улица, реквизит, HUD, карточки, грейдинг
sys.argv[:] = _argv
import toonlib
toonlib.TTS = sys.argv[1] if len(sys.argv) > 1 else "../tts/v02"
toonlib.OUT = sys.argv[2] if len(sys.argv) > 2 else "../vybor02.mp4"
from toonlib import setup, run, dur, shake, glow, FONT_SUB
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import numpy as np

S, K = V1.S, V1.K
W, H, SS, F, INK = V1.W, V1.H, V1.SS, V1.F, V1.INK
YEL, RED, WHITE, GREEN = V1.YEL, V1.RED, V1.WHITE, V1.GREEN
pill, big, ease = V1.pill, V1.big, V1.ease
DOGC, DOGD = (120, 106, 92), (90, 78, 68)

LINES = {
    "01": "Вы выбрали за меня *воду*. А через десять минут я пожалел, что не взял ^обрез^.",
    "02": "Вы выбрали — *воду*.",
    "03": "Канистра — *двадцать литров*. Тащу её по пустой улице. До заката — ^сорок минут^.",
    "04": "И тут из подъезда выходит ^собака^. Огромная. Худая. Без ошейника.",
    "05": "Она не лает. Она смотрит… на мою ^воду^.",
    "06": "А за ней из темноты — ещё ^три^.",
    "07": "*Отдать* им канистру и бежать… или *прорваться* в подъезд, откуда они вышли? ^Решайте. Быстро^.",
}
PLAN = [(f"k{k}", [(k, 0.05)], 0.12) for k in LINES]
PLAN[0] = ("k01", [("01", 0.3)], 0.2)
PLAN[-1] = ("k07", [("07", 0.05)], 1.4)
setup(LINES, PLAN)
toonlib.draw_subs = K.draw_caps


def P(cue, key, t):
    return max(0.0, (t - cue[key]) / dur(key + ".mp3"))


def timer(t_abs):
    sec = max(0, 2400 - int(t_abs * 9))
    return f"{sec // 60:02d}:{sec % 60:02d}"


def hud(img, t_abs):
    V1.hud(img, timer(t_abs))


def carry_can(d, wr):
    V1.canister(d, wr[0] + 4 * SS, wr[1] + 136 * SS, .8 * SS)


# ---------------- собака ----------------
def dog(d, x, y, s, t, walk=0.0, face=1, look_up=0.0, eyes_glow=False, col=DOGC):
    """x,y — земля под собакой; face=1 смотрит вправо"""
    f = face
    bob = 3 * s * abs(math.sin(t * 6)) * walk
    by = y - 70 * s - bob
    # дальние лапы
    for k, ph in ((-1, math.pi), (1, 0)):
        a = .45 * walk * math.sin(t * 6 + ph + math.pi / 2)
        hx = x + k * 46 * s * f
        S.capsule(d, (hx, by + 14 * s), (hx + f * 50 * s * math.sin(a), by + 14 * s + 54 * s * math.cos(a)), 11 * s, 8 * s, DOGD)
    # тело — худое, рёбра
    d.ellipse([x - 72 * s, by - 32 * s, x + 72 * s, by + 32 * s], fill=INK)
    d.ellipse([x - 69 * s, by - 29 * s, x + 69 * s, by + 29 * s], fill=col)
    for k in range(4):
        rx = x + f * (8 + k * 12) * s
        d.arc([rx - 10 * s, by - 10 * s, rx + 10 * s, by + 20 * s], 30 if f > 0 else 150, 150 if f > 0 else 30, fill=DOGD, width=max(1, int(2 * s)))
    # хвост
    tx = x - f * 66 * s
    d.line([tx, by - 6 * s, tx - f * 40 * s, by - 30 * s + 6 * s * math.sin(t * 3)], fill=INK, width=int(9 * s))
    d.line([tx, by - 6 * s, tx - f * 40 * s, by - 30 * s + 6 * s * math.sin(t * 3)], fill=col, width=int(5 * s))
    # ближние лапы
    for k, ph in ((-1, 0), (1, math.pi)):
        a = .45 * walk * math.sin(t * 6 + ph)
        hx = x + k * 50 * s * f
        S.capsule(d, (hx, by + 12 * s), (hx + f * 50 * s * math.sin(a), by + 12 * s + 56 * s * math.cos(a)), 12 * s, 9 * s, col)
    # шея и голова
    hx0, hy0 = x + f * 70 * s, by - 34 * s - 20 * s * look_up
    S.capsule(d, (x + f * 44 * s, by - 8 * s), (hx0, hy0), 22 * s, 18 * s, col)
    d.ellipse([hx0 - 34 * s, hy0 - 30 * s, hx0 + 34 * s, hy0 + 28 * s], fill=INK)
    d.ellipse([hx0 - 31 * s, hy0 - 27 * s, hx0 + 31 * s, hy0 + 25 * s], fill=col)
    mx = hx0 + f * 52 * s
    d.polygon([(hx0 + f * 10 * s, hy0 - 6 * s), (mx, hy0 + 2 * s), (mx, hy0 + 16 * s), (hx0 + f * 8 * s, hy0 + 18 * s)], fill=col, outline=INK)   # морда
    d.ellipse([mx - 6 * s, hy0, mx + 6 * s, hy0 + 10 * s], fill=INK)                                                                                  # нос
    for k in (-1, 1):   # уши торчком
        ex = hx0 - f * 6 * s + k * 10 * s
        d.polygon([(ex - 9 * s, hy0 - 16 * s), (ex + 9 * s, hy0 - 16 * s), (ex + k * 2 * s, hy0 - 46 * s)], fill=DOGD, outline=INK)
    ey = hy0 - 6 * s
    exx = hx0 + f * 14 * s
    d.ellipse([exx - 8 * s, ey - 6 * s, exx + 8 * s, ey + 6 * s], fill=(250, 230, 180), outline=INK, width=max(1, int(2 * s)))
    d.ellipse([exx - 3 * s + f * 2 * s, ey - 4 * s, exx + 5 * s + f * 2 * s, ey + 4 * s], fill=(255, 200, 60) if eyes_glow else (30, 22, 18))
    return (exx, ey)


def doorway(d, x, base, s=1.0):
    """подъезд панельки: козырёк, тёмная распахнутая дверь"""
    d.rectangle([x - 120 * s, base - 330 * s, x + 120 * s, base], fill=(130, 110, 108))
    d.rectangle([x - 140 * s, base - 350 * s, x + 140 * s, base - 320 * s], fill=(90, 76, 76))   # козырёк
    d.rectangle([x - 60 * s, base - 260 * s, x + 60 * s, base], fill=(10, 8, 10))                # чернота подъезда
    d.polygon([(x + 60 * s, base - 260 * s), (x + 110 * s, base - 250 * s), (x + 110 * s, base + 6 * s), (x + 60 * s, base)], fill=(120, 60, 50))   # распахнутая дверь
    d.rectangle([x - 150 * s, base, x + 150 * s, base + 20 * s], fill=(110, 100, 98))            # крыльцо


# ---------------- сцены ----------------
def k01(t, L, cue):   # крупно, мрачно: пожалел, что не взял обрез
    p = P(cue, "01", t)
    img = V1.street(t, 120, 380, turn=1.0, blink=V1.blink_at(t, (1.6,)), zoom=2.1 + .3 * t / L, zc=(260, 670))
    img = Image.blend(img, Image.new("RGB", (W, H), (30, 10, 20)), .18)
    big(img, "Я ПОЖАЛЕЛ" if p > .45 else "ВЫ ВЫБРАЛИ", 210, RED if p > .45 else YEL, 104)
    return V1.finish(img)


def walking(t, L, k0=0.0, k1=1.0, cam0=0.0):
    k = k0 + (k1 - k0) * t / L
    dist = 300 * k
    return V1.street(t, cam0 + dist * .55, 180 + dist, walk=.75, phase=t * 5.4, carry=carry_can)


def k02(t, L, cue):
    img = Image.blend(walking(t, L, 0, .2), Image.new("RGB", (W, H)), .3)
    img = V1.choice_banner(img, t, "ВОДУ", L - .05, sub="так решили в опросе") if hasattr(V1, "choice_banner") else banner(img, t, L)
    hud(img, toonlib.span("k02")[0] + t)
    return V1.finish(img)


def banner(img, t, L):
    full = L - .05
    if t >= full:
        return img
    a = min(1, t / .15, (full - t) / .25)
    lay = img.copy()
    d = ImageDraw.Draw(lay)
    d.rectangle([0, 420, W, 760], fill=(10, 12, 18))
    d.rectangle([0, 420, W, 428], fill=YEL); d.rectangle([0, 752, W, 760], fill=YEL)
    f1, f2, f3 = F(40, FONT_SUB), F(84, FONT_SUB), F(26)
    for s_, f, y, col in (("ВЫ ВЫБРАЛИ", f1, 460, (200, 200, 206)), ("ВОДУ", f2, 525, (120, 200, 255)), ("так решили в опросе", f3, 660, (170, 170, 176))):
        d.text(((W - f.getlength(s_)) / 2, y), s_, font=f, fill=col)
    return Image.blend(img, lay, a)


def k03(t, L, cue):   # тащит канистру
    p = P(cue, "03", t)
    img = walking(t, L, .2, .75)
    pill(img, "20 ЛИТРОВ" if p < .6 else "ДО ЗАКАТА 40 МИНУТ", W / 2, 190, (20, 22, 30), (120, 200, 255) if p < .6 else RED, 32)
    hud(img, toonlib.span("k03")[0] + t)
    return V1.finish(img)


DOOR_X = 760   # подъезд (мировая x), впереди героя


def street_dogs(t, hero_x, cam, dogs=(), eyes_in_door=0, hero_walk=0.0, turn=0.0, zoom=1.0, zc=None):
    def props(d, hx, hy):
        doorway(d, (DOOR_X - cam) * SS, 862 * SS, SS)
        for i in range(eyes_in_door):   # глаза в темноте подъезда
            ex = (DOOR_X - cam - 36 + i * 30) * SS
            ey = (700 + (i % 2) * 40) * SS
            for k in (-1, 1):
                d.ellipse([ex + k * 8 * SS - 4 * SS, ey - 3 * SS, ex + k * 8 * SS + 4 * SS, ey + 3 * SS], fill=(255, 220, 90))
    def front(d, hx, hy):
        for (dx, s, walk, face, look) in dogs:
            dog(d, (dx - cam) * SS, 1084 * SS, s * SS, t, walk, face, look)
    img = V1.street(t, cam, hero_x, walk=hero_walk, phase=t * 5.4, turn=turn, props=props, front=front, carry=carry_can, zoom=zoom, zc=zc)
    if eyes_in_door:
        for i in range(eyes_in_door):
            glow(img, (DOOR_X - cam - 36 + i * 30, 700 + (i % 2) * 40), 16, (255, 200, 60), .7)
    return img


CAM = 300 * .75 * .55
HX = 180 + 300 * .75


def k04(t, L, cue):   # из подъезда выходит собака
    p = P(cue, "04", t)
    k = ease(p / .6)
    dx = DOOR_X + 20 - 150 * k
    img = street_dogs(t, HX, CAM, dogs=[(dx, 1.5, 1 - k * .7 if k < 1 else 0, -1, 0)], hero_walk=max(0, .75 - p * 2))
    lab = "СОБАКА" if p < .35 else ("ОГРОМНАЯ" if p < .55 else ("ХУДАЯ" if p < .75 else "БЕЗ ОШЕЙНИКА"))
    pill(img, lab, W / 2, 190, (150, 30, 30), WHITE, 34)
    hud(img, toonlib.span("k04")[0] + t)
    return V1.finish(img)


def dog_close(t, look=1.0):
    img = Image.new("RGB", (W * SS, H * SS), (60, 48, 56))
    d = ImageDraw.Draw(img)
    for y in range(0, H * SS, 8):
        k = y / (H * SS)
        d.rectangle([0, y, W * SS, y + 8], fill=(int(70 + 120 * (1 - k)), int(50 + 60 * (1 - k)), int(70 + 20 * (1 - k))))
    dog(d, 150 * SS, 1120 * SS, 3.6 * SS, t, 0, 1, -.1 * look)
    V1.canister(d, 640 * SS, 1300 * SS, 1.6 * SS)
    img = img.resize((W, H), Image.LANCZOS)
    img = V1.S.god_rays(img, 600, 300, .4)
    return img


def k05(t, L, cue):   # смотрит на воду
    p = P(cue, "05", t)
    img = dog_close(t)
    img = img.resize((W, H), Image.LANCZOS, box=(0 + 40 * p, 0, W - 40 * (1 - p) * 0, H)) if False else img
    pill(img, "НЕ ЛАЕТ" if p < .45 else "СМОТРИТ НА ВОДУ", W / 2, 190, (20, 22, 30) if p < .45 else (150, 30, 30), WHITE, 32)
    hud(img, toonlib.span("k05")[0] + t)
    return V1.finish(shake(img, t, 1))


def k06(t, L, cue):   # ещё три из темноты
    p = P(cue, "06", t)
    n = min(3, int(p * 4.5))
    dogs = [(DOOR_X - 130, 1.5, 0, -1, 0)]
    for i in range(n):
        dogs.append((DOOR_X + 30 + i * 80, 1.2, .3, -1, 0))
    img = street_dogs(t, HX, CAM, dogs=dogs, eyes_in_door=3 - n + 2 if p < .3 else 0)
    img = Image.blend(img, Image.new("RGB", (W, H), (30, 0, 0)), .15)
    if p > .3:
        big(img, "ЕЩЁ ТРИ", 300, RED, 110)
    hud(img, toonlib.span("k06")[0] + t)
    return V1.finish(shake(img, t, 4 if .3 < p < .4 else 0))


_ART = {}


def k07(t, L, cue):   # выбор
    p = P(cue, "07", t)
    dogs = [(DOOR_X - 130, 1.5, 0, -1, 0)] + [(DOOR_X + 30 + i * 80, 1.2, 0, -1, 0) for i in range(3)]
    if p < .2:
        img = street_dogs(t, HX, CAM, dogs=dogs, turn=ease(p / .15), zoom=1 + .8 * ease(p / .2), zc=(HX - CAM, 520))
        hud(img, toonlib.span("k07")[0] + t)
        return V1.finish(img)
    if not _ART:
        a = Image.new("RGB", (W * SS, H * SS), (84, 70, 74))
        d = ImageDraw.Draw(a)
        V1.canister(d, 360 * SS, 900 * SS, 1.4 * SS)
        for i, (x, f) in enumerate(((180, 1), (560, -1))):
            dog(d, x * SS, 960 * SS, 1.1 * SS, 0, 0, f, -.2)
        _ART["give"] = a.resize((W, H), Image.LANCZOS)
        b = Image.new("RGB", (W * SS, H * SS), (130, 110, 108))
        doorway(ImageDraw.Draw(b), 360 * SS, 1000 * SS, 2.2 * SS)
        for i in range(4):
            ex, ey = (300 + i * 40) * SS, (720 + (i % 2) * 50) * SS
            for k in (-1, 1):
                ImageDraw.Draw(b).ellipse([ex + k * 10 * SS - 5 * SS, ey - 4 * SS, ex + k * 10 * SS + 5 * SS, ey + 4 * SS], fill=(255, 220, 90))
        _ART["door"] = b.resize((W, H), Image.LANCZOS)
    bg = street_dogs(t, HX, CAM, dogs=dogs, turn=1.0, zoom=1.8, zc=(HX - CAM, 520)).filter(ImageFilter.GaussianBlur(9))
    img = Image.blend(bg, Image.new("RGB", (W, H)), .5)
    d = ImageDraw.Draw(img)
    f = F(46, FONT_SUB)
    d.text(((W - f.getlength("ЧТО ДЕЛАЮ?")) / 2, 170), "ЧТО ДЕЛАЮ?", font=f, fill=WHITE, stroke_width=5, stroke_fill=(8, 8, 10))
    pulse = .5 + .5 * math.sin(t * 4)
    k = t - L * .2
    img = V1.card(img, 36, 300, 310, 480, _ART["give"], "1", "ОТДАТЬ\nВОДУ", (90, 170, 240), min(1, k / .3), pulse)
    img = V1.card(img, 374, 300, 310, 480, _ART["door"], "2", "В ПОДЪЕЗД", (230, 90, 60), min(1, max(0, k - .25) / .3), 1 - pulse)
    d = ImageDraw.Draw(img)
    d.ellipse([W / 2 - 40, 500, W / 2 + 40, 580], fill=YEL, outline=(10, 10, 14), width=5)
    fi = F(24, FONT_SUB)
    d.text((W / 2 - fi.getlength("ИЛИ") / 2, 525), "ИЛИ", font=fi, fill=(20, 20, 24))
    hud(img, toonlib.span("k07")[0] + t)
    return V1.finish(img)


def bed(path, total):
    sr = 44100
    n = int(total * sr)
    g = np.random.default_rng(6)
    tt = np.arange(n) / sr
    mix = np.convolve(g.normal(0, 1, n), np.ones(600) / 600, "same") * 3 * (1 + .5 * np.sin(tt * .9))
    for name in ("k02", "k03"):   # тяжёлые шаги с канистрой
        s0, l0 = toonlib.span(name)
        for k in range(int(l0 * 5.4 / math.pi)):
            t0 = s0 + (k * math.pi + math.pi / 2) / 5.4
            i = int(t0 * sr); m = int(.14 * sr); tk = np.arange(m) / sr
            mix[i:i + m] += (np.convolve(g.normal(0, 1, m), np.ones(6) / 6, "same") * np.exp(-tk * 34) * .4)[: max(0, n - i)]
    s4 = toonlib.span("k04")[0]
    for t0 in (s4 + .8, toonlib.span("k06")[0] + .4):   # низкое рычание
        i = int(t0 * sr); m = int(1.6 * sr); tk = np.arange(m) / sr
        gr = np.sin(2 * np.pi * 70 * tk + 3 * np.sin(2 * np.pi * 9 * tk)) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 23 * tk)))
        mix[i:i + m] += (gr * .25 * np.minimum(1, tk * 6) * np.exp(-tk * .8))[: max(0, n - i)]
    i = int(toonlib.span("k06")[0] * sr); m = int(2 * sr); tk = np.arange(m) / sr
    mix[i:i + m] += (.5 * np.sin(2 * np.pi * (40 + 20 * np.exp(-tk * 4)) * tk) * np.exp(-tk * 1.5))[: max(0, n - i)]
    c0 = int(toonlib.span("k02")[0] * sr); k = 0
    while c0 + k * sr // 2 < n:   # таймер тикает
        i = c0 + k * sr // 2; m = int(.03 * sr)
        mix[i:i + m] += (np.sin(2 * np.pi * 1200 * np.arange(m) / sr) * .05)[: max(0, n - i)]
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
    bed(b, toonlib.TOTAL)
    subprocess.check_call(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", toonlib.OUT, "-f", "f32le", "-ar", "44100", "-ac", "1", "-i", b,
                           "-filter_complex", "[0:a]volume=1.3[v];[1:a]volume=0.8[b];[v][b]amix=inputs=2:duration=first:normalize=0[a]",
                           "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out])
    os.remove(b); os.remove(toonlib.OUT)
    print("готово:", out)
