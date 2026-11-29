"""Снимает с карты-скриншота (Яндекс) береговую линию, зелень и дороги → ../ref/terrain.npz (720×1280).
Сама картинка карты в ролик не идёт — только маски."""
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

SRC = "../ref/yandex_src.png"
W, H = 720, 1280
im = Image.open(SRC).convert("RGB")
crop = im.crop((0, 229, 1320, 229 + 2347)).resize((W, H), Image.LANCZOS)
a = np.asarray(crop).astype(np.int16)
r, g, b = a[..., 0], a[..., 1], a[..., 2]


def D(x, y):
    """экранные координаты скриншота (921×2000) → кадр 720×1280"""
    return x * .7818, (y * 1.433 - 229) * .5454


water = ((b - r) > 50) & (b > 210)
green = (g - r > 12) & (g - b > 0) & ~water
road = (np.abs(r - g) < 14) & ((b - r) > 8) & ((b - r) < 40) & (r > 140) & (r < 205)

# кнопки и панели интерфейса — неизвестная зона, заполняем ближайшим известным
unk = np.zeros((H, W), bool)
for x0, y0, x1, y1 in ((0, 0, W, 30), (15, 0, 104, 60), (615, 0, W, 158), (615, 560, W, 748), (15, 585, 104, 728),
                       (15, 1155, 115, 1240), (510, 1140, W, 1245), (0, 1238, W, H)):
    unk[y0:y1, x0:x1] = True
idx = ndi.distance_transform_edt(unk, return_distances=False, return_indices=True)
water = water[idx[0], idx[1]]
green = green[idx[0], idx[1]] & ~unk
road = road & ~unk

# чистка: реки и тонкие линии на суше, надписи и пунктир парома на воде
water = ndi.binary_opening(water, iterations=3)
land = ~water
land = ndi.binary_opening(land, iterations=3)
lab, n = ndi.label(land)
sizes = ndi.sum(land, lab, range(1, n + 1))
dt = ndi.distance_transform_edt(land)
thick = ndi.maximum(dt, lab, range(1, n + 1))
land = np.isin(lab, 1 + np.nonzero((sizes > 400) & (np.array(thick) > 7))[0])
land = ndi.gaussian_filter(land.astype(np.float32), 3) > .5
water = ~land
lab, n = ndi.label(water)
sizes = ndi.sum(water, lab, range(1, n + 1))
water = np.isin(lab, 1 + np.nonzero(sizes > 300)[0])
land = ~water
road = road & land
for x0, y0, x1, y1 in ((345, 725, 585, 790), (570, 945, 735, 1002), (440, 1195, 655, 1255), (85, 1080, 315, 1128),
                       (510, 770, 655, 830), (452, 885, 485, 1025), (515, 1085, 685, 1135), (310, 205, 365, 385),
                       (710, 1035, 805, 1070), (420, 1415, 495, 1450), (720, 0, 921, 140)):
    (a0, b0), (a1, b1) = D(x0, y0), D(x1, y1)
    road[int(max(0, b0)):int(b1), int(a0):int(a1)] = False
lab, n = ndi.label(road)
sizes = ndi.sum(road, lab, range(1, n + 1))
road = np.isin(lab, 1 + np.nonzero(sizes > 120)[0])

# высоты: удалённость от берега + зелень (леса на склонах) + отмеченные сопки − долины вдоль больших дорог
dist = ndi.distance_transform_edt(land)
dist = np.clip(dist / 90, 0, 1)
gre = ndi.gaussian_filter(green.astype(np.float32), 22)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
PEAKS = {"Седанка": (392, 400, 1.0), "Зубрицкого": (512, 500, .95), "Проценко": (610, 568, .9), "Варгина": (805, 545, .95),
         "Сопка Попова": (717, 635, .9), "Суворова": (703, 850, .85), "Орлиное гнездо": (243, 1040, 1.6), "": (425, 935, .75),
         " ": (520, 1260, .7), "  ": (640, 1190, .6), "   ": (330, 1560, .7), "    ": (90, 1580, .5)}
hgt = .35 * dist + .45 * gre / max(1e-3, gre.max())
for name, (x, y, a_) in PEAKS.items():
    px, py = D(x, y)
    hgt += a_ * .6 * np.exp(-((xx - px) ** 2 + (yy - py) ** 2) / (2 * (48 if a_ > 1.2 else 38) ** 2))
big_road = ndi.gaussian_filter(ndi.binary_dilation(road, iterations=1).astype(np.float32), 10)
hgt = hgt * (1 - .5 * np.clip(big_road / max(1e-3, big_road.max()) * 2, 0, 1))
rng = np.random.default_rng(4)
noise = ndi.gaussian_filter(rng.random((H, W)).astype(np.float32), 10)
hgt = (hgt + .4 * (noise - noise.mean())) * land
hgt /= hgt.max()
np.savez_compressed("../ref/terrain.npz", land=land, hgt=hgt.astype(np.float32), road=road, green=green & land,
                    peaks=np.array([(n_, *D(x, y)) for n_, (x, y, _) in PEAKS.items() if n_.strip()], dtype=object))
Image.fromarray((np.dstack([hgt * 255 * land, land * 120, water * 200])).astype(np.uint8)).save("../ref/terrain_preview.png")
print("ok", land.mean())
