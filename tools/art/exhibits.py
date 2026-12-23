"""Full-page attachments drawn on the scanned sheets.

Run:  python tools/art/exhibits.py [name ...]
"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageOps
from scipy import ndimage as ndi
from common import OUT, W, H, font, noise, smooth, ink_image, warp
from marks import write, pen, pen_line, PENCIL, seed_of

DIR = os.path.join(OUT, 'plates')
os.makedirs(DIR, exist_ok=True)
BROWN, FADED, INK, BALL = (58, 38, 30), (92, 66, 48), (24, 24, 28), (26, 44, 118)
RED = (150, 26, 28)


class Page:
    def __init__(self, sheet, seed):
        self.img = Image.open(os.path.join(OUT, sheet + '.webp')).convert('RGB')
        self.rng = np.random.default_rng(seed)

    def ink(self, cover, color, x=0, y=0):
        """Multiplies an ink into the paper so that its texture shows through."""
        h, w = cover.shape
        x, y = int(x), int(y)
        x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        a = np.asarray(self.img, np.float32).copy()
        c = np.clip(cover[y0 - y:y1 - y, x0 - x:x1 - x], 0, 1)[..., None]
        part = a[y0:y1, x0:x1]
        a[y0:y1, x0:x1] = part * (1 - c) + part * (np.array(color, np.float32) / 255) * c
        self.img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

    def hand(self, text, x, y, face='BRADHITC.TTF', size=34, color=INK, kind='ball', loose=1.0, slope=0.0, squeeze=0.0, strength=1.0):
        """x, y is the left end of the baseline."""
        k = 2
        a = pen(write(text, face, size * k, self.rng, slope, loose, squeeze=squeeze), self.rng, kind)
        im = Image.fromarray((a * 255).astype(np.uint8)).resize((a.shape[1] // k, a.shape[0] // k), Image.LANCZOS)
        c = np.asarray(im, np.float32) / 255 * strength
        if face in ('PALSCRI.TTF', 'KUNSTLER.TTF'):  # hairline faces
            c = np.clip(ndi.gaussian_filter(c, 0.5) * 2.1, 0, 0.95)
        self.ink(c, color, x - size * 0.9, y - size * 1.428 - font(face, size).getmetrics()[0])
        return c

    def type(self, text, x, y, file='cour.ttf', size=20, color=INK, anchor='la', wear=0.3):
        f = font(file, size)
        l, t, r, b = f.getbbox(text)
        w, h = int(f.getlength(text)) + 12, b + 12
        im = Image.new('L', (w, h), 0)
        ImageDraw.Draw(im).text((4, 4), text, font=f, fill=255)
        a = ndi.gaussian_filter(np.asarray(im, np.float32) / 255, 0.5) * 1.15
        a *= 1 - wear * smooth(0.2, 2.2, noise(h, w, 3, self.rng, 2))
        dx = {'l': 0, 'm': w / 2, 'r': w}[anchor[0]]
        self.ink(a, color, x - dx, y)
        return w

    def lines(self, segs, width=1.5, color=INK, strength=0.85, shake=0.0):
        k = 2
        im = Image.new('L', (W * k, H * k), 0)
        d = ImageDraw.Draw(im)
        for pts in segs:
            p = [(x * k, y * k) for x, y in pts]
            if shake:
                q = np.array(p, float)
                n = max(8, int(np.abs(np.diff(q, axis=0)).sum() / 14))
                t = np.linspace(0, len(q) - 1, n)
                xs, ys = np.interp(t, range(len(q)), q[:, 0]), np.interp(t, range(len(q)), q[:, 1])
                xs += ndi.gaussian_filter1d(self.rng.standard_normal(n), 3) * shake * k * 3
                ys += ndi.gaussian_filter1d(self.rng.standard_normal(n), 3) * shake * k * 3
                p = list(zip(xs, ys))
            d.line(p, fill=255, width=max(1, int(width * k)), joint='curve')
        a = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255 * strength
        a *= 1 - 0.25 * smooth(0, 2, noise(H, W, 40, self.rng, 2))
        self.ink(a, color)

    def save(self, name, quality=66, wobble=0.6):
        a = np.asarray(self.img)
        p = os.path.join(DIR, name + '.webp')
        Image.fromarray(a).save(p, 'WEBP', quality=quality, method=6)
        print(f'{name:18s} {os.path.getsize(p) // 1024} KB')


# The last leaf of the township registry. Also copied out by hand in 2009.
REGISTRY = [
    (397, 'Teague, Ruth', 34, '58'), (398, 'Teague, infant', 0, '58'), (399, 'Tolliver, Jos.', 71, '59'), (400, 'Vane, Miss Alma', 26, '60'),
    (401, 'Voss, Henrik', 45, '61'), (402, 'Voss, Marta', 41, '61'), (403, 'Voss, Peter', 9, '61'), (404, 'Voss, Elsie', 6, '61'),
    (405, 'Wadley, Rev. Thos.', 63, '62'), (406, 'Weir, Agnes', 80, '63'), (407, 'Whitlock, Geo.', 38, '64'), (408, 'Whitlock, Cora', 35, '64'),
    (409, 'Yates, Saml.', 33, '65'), (410, 'Yates, infant dau.', 0, '65'), (411, 'Orme, D., Twp. Clerk', 32, 'T. Hall'),
]


def registry():
    p = Page('old-2', 401)
    p.type('REGISTER OF INHABITANTS', W / 2, 118, 'CENSCBK.TTF', 40, BROWN, 'ma')
    p.type('Township of Ashwood, County of Hollis', W / 2, 172, 'CENSCBK.TTF', 25, BROWN, 'ma')
    top, rh = 262, 68
    xs = [96, 190, 660, 760, 900, 1096]
    p.lines([[(xs[0], top + rh * i), (xs[-1], top + rh * i)] for i in range(1, 19)], 1, (70, 96, 130), 0.42)
    p.lines([[(x, top - 26), (x, top + rh * 18)] for x in xs] + [[(xs[0], top - 26), (xs[-1], top - 26)], [(xs[0], top), (xs[-1], top)]], 1.3, RED, 0.5)
    for x, t in zip(xs, ['No.', 'Name', 'Age', 'House', 'Present']):
        p.type(t, x + 8, top - 25, 'CENSCBK.TTF', 18, BROWN)
    for i, (n, name, age, house) in enumerate(REGISTRY):
        y = top + rh * (i + 1) - 12
        c = (52, 34, 34) if i < 14 else (40, 28, 34)
        p.hand(str(n), xs[0] + 8, y, 'KUNSTLER.TTF', 46, c, 'nib', 0.5)
        p.hand(name, xs[1] + 14, y, 'KUNSTLER.TTF', 52, c, 'nib', 0.6, -0.004)
        p.hand('inf.' if age == 0 else str(age), xs[2] + 16, y, 'KUNSTLER.TTF', 46, c, 'nib', 0.5)
        p.hand(house, xs[3] + 14, y, 'KUNSTLER.TTF', 46, c, 'nib', 0.5)
        if i < 14:
            p.hand('pr.', xs[4] + 40, y, 'KUNSTLER.TTF', 46, c, 'nib', 0.7)
    # Line 412, written over until the paper gave way.
    y = top + rh * 16 - 10
    p.hand('412', xs[0] + 8, y, 'KUNSTLER.TTF', 46, (40, 28, 34), 'nib', 0.5)
    for i, t in enumerate(['Orme, D.', 'Halloran', 'Vane, A.', 'present', 'Whitcomb', 'Orme, D.', 'Marsh, E.', 'Ambrose', 'Rourke', 'present', 'Pruitt, H.', 'Mbeki', 'Orme, D.', 'present']):
        p.hand(t, xs[1] + 14 + p.rng.uniform(-10, 60), y + p.rng.uniform(-9, 8), 'KUNSTLER.TTF', int(50 + p.rng.uniform(-6, 12)), (34, 22, 26), 'nib', 1.4, p.rng.uniform(-0.03, 0.02), strength=0.8)
    a = np.asarray(p.img, np.float32).copy()
    yy, xx = np.meshgrid(np.arange(H), np.arange(W), indexing='ij')
    d = np.hypot((xx - 350) / 78, (yy - y + 12) / 15) + noise(H, W, 20, p.rng, 3, 0.7) * 0.17
    hole = smooth(1.0, 0.94, d)[..., None]
    fray = (np.exp(-((d - 1.06) / 0.10) ** 2) * 0.55)[..., None]
    a = a * (1 - fray * 0.25) + 60 * fray * 0.25
    a = a * (1 - hole) + 13 * hole
    p.img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    p.hand('411 counted. E.T.M. 18 Oct.', 640, 1560, 'PALSCRI.TTF', 48, (40, 34, 60), 'nib', 0.7, -0.02)
    p.save('registry-1911')


def ledger09():
    """The custodian's copy. The last entry was not made with a pen."""
    p = Page('modern-1', 77)
    p.type('DUTY LEDGER', 110, 120, 'arialbd.ttf', 30)
    p.type('GPO 1994 O-364-119', 110, 158, 'arial.ttf', 14)
    top, rh = 214, 76
    p.lines([[(96, top + rh * i), (1096, top + rh * i)] for i in range(0, 18)], 1.2, (70, 130, 110), 0.55)
    p.lines([[(196, top), (196, top + rh * 17)]], 1.5, RED, 0.5)
    for i, (n, name, age, house) in enumerate(REGISTRY):
        y = top + rh * (i + 1) - 18
        tired = 0.8 + i * 0.05
        p.hand(str(n), 112, y, 'BRADHITC.TTF', 36, BALL, 'ball', tired)
        p.hand(f"{name.replace('Orme, D., Twp. Clerk', 'Orme, D., clerk')}   {'inf' if age == 0 else age}", 218, y + p.rng.uniform(-3, 3), 'BRADHITC.TTF', 38, BALL, 'ball', tired, 0.002 * i)
    y = top + rh * 16 - 14
    a = write('412', 'Inkfree.ttf', 120, p.rng, 0, 1.6)
    b = write('Pruitt  H', 'Inkfree.ttf', 128, p.rng, -0.02, 1.7)
    for c, x in ((a, 40), (b, 272)):
        c = ndi.grey_dilation(c, size=(9, 9))
        c = smooth(0.25, 0.75, ndi.gaussian_filter(c, 3.2) + 0.07 * noise(*c.shape, 9, p.rng, 2))
        drag = smooth(-1.1, 0.6, noise(*c.shape, 5, p.rng, 2, stretch=(0.7, 7)) + 0.5)
        rim = np.clip(c - ndi.gaussian_filter(c, 4), 0, 1)
        cover = np.clip(c * (0.50 + 0.38 * drag) + rim * 0.7, 0, 0.97)
        im = Image.fromarray((cover * 255).astype(np.uint8)).resize((int(c.shape[1] * 0.78), int(c.shape[0] * 0.78)), Image.LANCZOS)
        p.ink(np.asarray(im, np.float32) / 255, (92, 26, 18), x, y - 138)
    # The heel of a hand, resting
    yy, xx = np.meshgrid(np.arange(H), np.arange(W), indexing='ij')
    d = np.hypot((xx - 800) / 120, (yy - 1500) / 62) + 0.28 * noise(H, W, 60, p.rng, 4, 0.6)
    ridge = 0.5 + 0.5 * np.sin((yy * 0.9 + xx * 0.25 + 9 * noise(H, W, 60, p.rng, 2)) * 1.05)
    p.ink(smooth(1.0, 0.55, d) * (0.16 + 0.30 * ridge) * smooth(-1.2, 0.8, noise(H, W, 26, p.rng, 3)), (110, 40, 28))
    p.save('ledger-2009')


def survey_map():
    p = Page('old-3', 88)
    r = p.rng
    p.lines([[(84, 84), (1107, 84), (1107, 1600), (84, 1600), (84, 84)], [(94, 94), (1097, 94), (1097, 1590), (94, 1590), (94, 94)]], 1.4, BROWN, 0.7, 0.15)
    road = lambda pts, w: p.lines([[(x - w * nx, y - w * ny) for x, y, nx, ny in pts], [(x + w * nx, y + w * ny) for x, y, nx, ny in pts]], 1.4, BROWN, 0.8, 0.5)
    road([(600, 96, 1, 0), (590, 420, 1, 0), (604, 800, 1, 0), (596, 1180, 1, 0), (560, 1588, 1, 0.1)], 15)
    road([(96, 770, 0, 1), (400, 780, 0, 1), (585, 784, 0, 1)], 11)
    road([(618, 784, 0, 1), (860, 772, 0, 1), (1096, 740, 0, 1)], 11)
    # creek
    cy = np.linspace(96, 1588, 60)
    cx = 1002 + 34 * np.sin(cy / 160) + 20 * np.sin(cy / 61 + 1)
    p.lines([list(zip(cx, cy)), list(zip(cx + 13 + 4 * np.sin(cy / 40), cy))], 1.2, (56, 74, 104), 0.7, 0.4)
    houses, n = [], 0
    lots = [(sx, y) for y in range(170, 740, 82) for sx in (-1, 1)] + [(sx, y) for y in range(850, 1180, 82) for sx in (-1, 1)]
    for sx, y in lots:
        x = 598 + sx * (74 + r.uniform(-6, 10))
        w, h, t = r.uniform(20, 28), r.uniform(15, 20), r.uniform(-0.08, 0.08)
        c = [(x + a * w * np.cos(t) - b * h * np.sin(t), y + a * w * np.sin(t) + b * h * np.cos(t)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
        houses.append(c)
        n += 1
        k = r.integers(2, 9)
        p.hand(str(k), x + sx * 46 - 8, y + 12, 'PALSCRI.TTF', 34, (44, 40, 66), 'nib', 0.8)
    for i in range(6):
        x, y = 150 + i * 60, 742 if i % 2 else 822
        houses.append([(x - 20, y - 14), (x + 20, y - 14), (x + 20, y + 14), (x - 20, y + 14), (x - 20, y - 14)])
        p.hand(str(r.integers(1, 8)), x - 8, y - 26 if i % 2 else y + 46, 'PALSCRI.TTF', 32, (44, 40, 66), 'nib', 0.8)
    p.lines(houses, 1.6, BROWN, 0.85, 0.25)
    # town hall, hatched
    th = (690, 690, 800, 752)
    p.lines([[(th[0], th[1]), (th[2], th[1]), (th[2], th[3]), (th[0], th[3]), (th[0], th[1])]] + [[(x, th[1]), (x - 40 if x - 40 > th[0] else th[0], min(th[3], th[1] + (x - max(th[0], x - 40)) * 1.55))] for x in range(th[0] + 12, th[2], 12)], 1.5, BROWN, 0.85, 0.2)
    # trees and hachures
    for _ in range(150):
        x, y = r.uniform(110, 1080), r.uniform(110, 1560)
        if abs(x - 600) < 190 or abs(x - 1002) < 60 or (x < 480 and y < 460) or (x > 780 and y < 360) or abs(y - 780) < 110 or (120 < x < 470 and 1180 < y < 1560) or (640 < x < 1096 and 1250 < y):
            continue
        s = r.uniform(5, 10)
        a = np.linspace(0, 6.3, 9)
        p_ = [(x + s * np.cos(t) * r.uniform(0.7, 1.2), y + s * np.sin(t) * r.uniform(0.6, 1.0)) for t in a]
        houses.append(p_)
    p.lines([h for h in houses if len(h) > 5], 1.0, FADED, 0.6)
    # the plot
    q = [(140, 1230), (440, 1218), (452, 1420), (150, 1434), (140, 1230)]
    p.lines([q] + [[(150 + 5.6 * i, 1240 + (i % 3)), (152 + 5.6 * i, 1262 + (i % 2) * 3)] for i in range(50)] + [[(150 + 5.6 * i, 1278), (152 + 5.6 * i, 1300)] for i in range(50)]
            + [[(152 + 5.6 * i, 1316), (154 + 5.6 * i, 1338)] for i in range(50)] + [[(153 + 5.6 * i, 1354), (155 + 5.6 * i, 1376)] for i in range(50)], 1.3, (44, 40, 66), 0.8, 0.2)
    hand = lambda t, x, y, s=44, sl=0.0: p.hand(t, x, y, 'PALSCRI.TTF', s, (44, 34, 44), 'nib', 0.6, sl)
    hand('Ashwood', 130, 178, 92)
    hand('Hollis County.', 132, 236, 40)
    hand('Sketch by pacing,', 132, 280, 40)
    hand('not to scale.', 132, 324, 40)
    hand('E. T. Marsh', 132, 384, 40)
    hand('19 Oct. 1911', 132, 428, 40)
    hand('Town Hall', 812, 716, 44)
    hand('clock stopped 4.19', 812, 752, 34)
    hand('Creek', 880, 470, 40, 0.02)
    hand('Schoolhouse  30', 690, 1190, 38)
    hand('here 411', 190, 1484, 56)
    hand('Depot', 118, 700, 36)
    hand('Figures are the number', 640, 1390, 38)
    hand('found in each house.', 640, 1434, 38)
    hand('Doors not locked.', 640, 1486, 38)
    hand('Lamps lit in all,', 640, 1530, 38)
    hand('oil not used up.', 640, 1574, 38)
    p.lines([[(850, 320), (850, 170)], [(836, 206), (850, 166), (864, 206)], [(828, 260), (872, 260)]], 1.8, BROWN, 0.85)
    hand('N', 836, 154, 42)
    # Added by someone else
    p.lines([[(674 + 40 * np.cos(t), 1096 + 31 * np.sin(t)) for t in np.linspace(0.3, 7.0, 30)]], 2.6, (52, 52, 58), 0.55, 0.6)
    p.hand('smoke', 780, 1090, 'BRADHITC.TTF', 32, PENCIL, 'pencil', 1.2)
    p.hand('every morning', 780, 1124, 'BRADHITC.TTF', 32, PENCIL, 'pencil', 1.2)
    p.save('map-1911')


def ward_chart():
    p = Page('typed-1', 71)
    p.type('DMS FORM 118-N (3-64)', 110, 96, 'arial.ttf', 15)
    p.type('NIGHT OBSERVATION CHART', 110, 122, 'framd.ttf', 36)
    p.type('WARD', 110, 186, 'arial.ttf', 14)
    p.type('DATE', 330, 186, 'arial.ttf', 14)
    p.type('NURSE IN CHARGE', 700, 186, 'arial.ttf', 14)
    pen1 = dict(face='FREESCPT.TTF', color=(28, 34, 78), kind='nib')
    p.hand('4B', 170, 236, size=48, **pen1)
    p.hand('Aug. 19 - 20, 1971', 390, 236, size=48, **pen1)
    p.hand('M. Halvorsen', 700, 248, size=50, **pen1)
    x0, y0, cw, rh = 176, 330, 72, 92
    hours = ['10 PM', '11 PM', '12 M', '1 AM', '2 AM', '3 AM', '4 AM', '4:10', '5 AM', '6 AM']
    p.lines([[(96, y0 + rh * i), (x0 + cw * 11, y0 + rh * i)] for i in range(len(hours) + 1)] + [[(96, y0 - 46), (x0 + cw * 11, y0 - 46)]]
            + [[(x, y0 - 46), (x, y0 + rh * len(hours))] for x in [96] + [x0 + cw * i for i in range(12)]], 1.6, INK, 0.85)
    p.type('BED', 106, y0 - 34, 'arialbd.ttf', 16)
    for b in range(11):
        p.type(str(b + 1), x0 + cw * b + cw / 2, y0 - 38, 'arialbd.ttf', 22, INK, 'ma')
    # A twelfth column, ruled in by hand
    x12 = x0 + cw * 11
    p.lines([[(x12 + cw - 4, y0 - 50), (x12 + cw + 3, y0 + rh * 10 + 6)], [(x12, y0 - 45), (x12 + cw, y0 - 48)]] + [[(x12, y0 + rh * i), (x12 + cw - 2, y0 + rh * i + p.rng.uniform(-5, 5))] for i in range(1, 11)], 1.9, (28, 34, 78), 0.8, 0.5)
    p.hand('12', x12 + 18, y0 - 8, size=44, **pen1)
    for i, t in enumerate(hours):
        p.type(t, 106, y0 + rh * i + 34, 'arial.ttf', 17)
        for b in range(12):
            if b == 11 and i not in (6, 7, 8):
                continue
            t = 's' if not (i == 7 and b in (1, 4, 6, 10)) else 'eyes'
            if b == 11:
                t = {6: 's', 7: 'up', 8: 's'}[i]
            if i == 4 and b == 6:
                t = 'light'
            p.hand(t, x0 + cw * b + (26 if len(t) < 3 else 9), y0 + rh * i + 60 + p.rng.uniform(-5, 6), size=46 if len(t) < 3 else 33, loose=0.8 + 0.12 * i, **pen1)
    y = y0 + rh * 10 + 34
    p.type('s = sleeping   a = awake   r = restless', 106, y, 'arial.ttf', 17)
    p.type('REMARKS', 106, y + 46, 'arialbd.ttf', 16)
    p.lines([[(96, y + 120 + 52 * i), (1090, y + 120 + 52 * i)] for i in range(4)], 1.1, INK, 0.6)
    for i, t in enumerate(['All settled. Bed 7 asked for the light off.', 'Counted again at 4. Twelve.', 'I have helped them to keep watch.', 'Quiet now.']):
        p.hand(t, 112, y + 114 + 52 * i, size=46, loose=0.9 + 0.2 * i, **pen1)
    p.hand('who added this column', 800, 150, 'BRADHITC.TTF', 30, (168, 30, 30), 'pencil', 1.2)
    p.save('chart-1971')


def eeg():
    p = Page('typed-3', 82)
    p.type('EXP-82-D   SESSION 6   SUBJECT D-5   TANK TK-1', 104, 100, 'cour.ttf', 21)
    p.type('PAPER SPEED 30 MM/SEC   GAIN 7   LF 1   HF 70', 104, 130, 'cour.ttf', 21)
    y0, gap, n = 250, 142, 8
    yy = [[(x, 200), (x, 1420)] for x in np.arange(140, 1100, 38.4)]
    p.lines(yy, 1.0, (150, 60, 60), 0.28)
    p.lines([[(140, y), (1100, y)] for y in np.arange(200, 1421, 30.5)], 0.6, (150, 60, 60), 0.16)
    x = np.linspace(140, 1096, 2600)
    r = p.rng
    names = ['Fp1-F3', 'F3-C3', 'C3-P3', 'P3-O1', 'Fp2-F4', 'F4-C4', 'ECG', '8  (spare)']
    fade = smooth(610, 470, x)
    traces = []
    for i in range(n):
        base = y0 + gap * i
        t = (x - 140) / 38.4
        rough = ndi.gaussian_filter1d(r.standard_normal(2600), 5) * 26 + ndi.gaussian_filter1d(r.standard_normal(2600), 1.4) * 7
        theta = 17 * np.sin(2 * np.pi * (5.4 * t + 0.3 * np.sin(t))) * (0.5 + 0.5 * np.sin(t * 0.7 + i))
        if i < 6:
            y = (rough + theta) * (0.05 + 0.95 * fade) + ndi.gaussian_filter1d(r.standard_normal(2600), 2) * 2.2
        elif i == 6:
            y = np.zeros_like(x)
            beat, period = 0.4, 0.92
            while beat < t[-1]:
                k = 1.0 if beat < 13.2 else 0.16
                for dt, amp, wd in ((-0.18, 5, 0.04), (0, -46, 0.012), (0.035, 17, 0.014), (0.27, 9, 0.07)):
                    y += k * amp * np.exp(-((t - beat - dt) / wd) ** 2)
                period += 0.09
                beat += period
            y += ndi.gaussian_filter1d(r.standard_normal(2600), 2) * 2
        else:  # no electrode was attached to this channel
            y = 20 * np.sin(2 * np.pi * 1.0 * t) * np.exp(-((t % 1) * 1.6)) * 1.9 + 11 * np.sin(2 * np.pi * 10 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 4.12)) * smooth(300, 640, x) + ndi.gaussian_filter1d(r.standard_normal(2600), 2) * 3
        traces.append(list(zip(x + 0.016 * y, base + y)))
        p.type(names[i], 58, base - 38, 'cour.ttf', 16)
    p.lines(traces, 1.5, (24, 26, 40), 0.9)
    p.hand('lid closed 3 hr 10', 170, 188, 'Inkfree.ttf', 30, BALL, 'ball')
    p.hand('no breath signs', 640, 340, 'Inkfree.ttf', 32, BALL, 'ball')
    p.lines([[(612, 214), (612, 1400)]], 2.0, BALL, 0.6, 0.5)
    p.hand('this one is not', 760, 1168, 'Inkfree.ttf', 32, BALL, 'ball')
    p.hand('plugged in', 760, 1200, 'Inkfree.ttf', 32, BALL, 'ball')
    p.lines([[(860, 1205), (846, 1236)], [(836, 1222), (846, 1238), (860, 1228)]], 2.2, BALL, 0.8, 0.3)
    p.hand('11/24/82  03:19   raised lid 03:52', 110, 1500, 'Inkfree.ttf', 34, BALL, 'ball')
    p.save('eeg-1982')


def stair_section():
    p = Page('laser-1', 97)
    blue = (40, 60, 150)
    p.lines([[(86, 90), (1106, 90), (1106, 1600), (86, 1600), (86, 90)]], 2.4, blue, 0.7)
    segs, y, n = [], 1330, 13
    fl = 62
    for i in range(n):
        x0, x1 = (300, 560) if i % 2 == 0 else (560, 300)
        steps = 9
        pts = []
        for s in range(steps):
            a, b = x0 + (x1 - x0) * s / steps, x0 + (x1 - x0) * (s + 1) / steps
            pts += [(a, y - fl * s / steps), (a, y - fl * (s + 1) / steps), (b, y - fl * (s + 1) / steps)]
        segs.append(pts)
        segs.append([(x0, y + 9), (x1, y - fl + 9)])
        y -= fl
        lx = (560, 640) if i % 2 == 0 else (220, 300)
        segs += [[(lx[0], y), (lx[1], y)], [(lx[0], y + 9), (lx[1], y + 9)]]
        p.type(f'L{i + 1}', 656 if i % 2 == 0 else 176, y - 10, 'arial.ttf', 15, blue)
    segs += [[(212, 1332), (212, 470)], [(202, 1332), (202, 470)], [(648, 1332), (648, 470)], [(200, 1332), (660, 1332)], [(202, 470), (648, 470)], [(196, 458), (654, 458)], [(196, 458), (202, 470)]]
    p.lines(segs, 1.5, blue, 0.75)
    p.lines([[(86, 1440), (1106, 1440)], [(700, 1440), (700, 1600)], [(700, 1492), (1106, 1492)], [(700, 1546), (1106, 1546)]], 1.8, blue, 0.7)
    p.type('SECTION THROUGH STAIR C', 112, 1462, 'arialbd.ttf', 27, blue)
    p.type('ANNEX B   AS BUILT   13 LANDINGS', 112, 1502, 'arial.ttf', 20, blue)
    p.type('SCALE 1/8" = 1\'-0"', 112, 1534, 'arial.ttf', 17, blue)
    p.type('DRAWN  R.F.     CHECKED  J.T.', 716, 1456, 'arial.ttf', 17, blue)
    p.type('DATE  4-11-52', 716, 1510, 'arial.ttf', 17, blue)
    p.type('SHEET  A-31', 716, 1562, 'arial.ttf', 17, blue)
    # The surveyor carried on where the drawing stopped.
    pencil, y, k = [], 458, 0
    while y > 104:
        x0, x1 = (560, 300) if k % 2 == 0 else (300, 560)
        x0 += p.rng.uniform(-8, 8)
        pencil.append([(x0, y), (x1, y - 34)])
        pencil.append([(x1, y - 34), (x1 + (76 if x1 > 400 else -76), y - 34 + p.rng.uniform(-3, 3))])
        y -= 34
        k += 1
    p.lines(pencil, 2.0, (54, 54, 58), 0.72, 0.6)
    note = lambda t, x, y, s=32: p.hand(t, x, y, 'Inkfree.ttf', s, PENCIL, 'pencil', 1.0)
    note('roof should be here', 690, 470)
    p.lines([[(684, 462), (662, 462)]], 2, PENCIL, 0.7, 0.4)
    note('14   4:09', 690, 424)
    note('22   4:21   lights fine', 690, 386)
    note('61   4:58   doors say 4-W', 690, 348)
    note('air is warm', 690, 310)
    note('300?   5:40', 690, 272)
    note('ran out of sheet', 690, 140)
    x = 700
    marks = []
    for g in range(33):
        gx, gy = 700 + (g % 11) * 35, 560 + (g // 11) * 52
        marks += [[(gx + 6 * j, gy + p.rng.uniform(-2, 2)), (gx + 6 * j + p.rng.uniform(-2, 2), gy + 28)] for j in range(4)] + [[(gx - 4, gy + 24), (gx + 23, gy + 5)]]
    p.lines(marks, 1.9, (54, 54, 58), 0.7, 0.35)
    note('T.O.', 1010, 760)
    p.save('stair-1997')


def fingerprints():
    p = Page('laser-2', 94)
    p.type('DMS FORM 9-F (REV. 1-88)', 104, 96, 'arial.ttf', 14)
    p.type('FINGERPRINT CARD', 104, 118, 'framd.ttf', 34)
    for x, lab, v in ((104, 'NAME', 'PETRAKIS, LORRAINE'), (520, 'CASE', '94-0303'), (760, 'TAKEN BY', 'County ME')):
        p.type(lab, x, 178, 'arial.ttf', 13)
        p.type(v, x, 196, 'cour.ttf', 22)
    p.type('CONDITION', 104, 238, 'arial.ttf', 13)
    p.type('Post mortem. Finger pads absent.', 104, 256, 'cour.ttf', 22)
    fingers = ['THUMB', 'INDEX', 'MIDDLE', 'RING', 'LITTLE']
    bw, bh = 196, 270
    yy, xx = np.meshgrid(np.arange(bh), np.arange(bw), indexing='ij')
    for row, side in enumerate(['R.', 'L.']):
        for c in range(5):
            x, y = 104 + c * bw, 330 + row * (bh + 34)
            p.lines([[(x, y), (x + bw, y), (x + bw, y + bh), (x, y + bh), (x, y)]], 1.8, INK, 0.85)
            p.type(f'{row * 5 + c + 1}. {side} {fingers[c]}', x + 6, y + 5, 'arial.ttf', 14)
            rx, ry = (56 if c == 0 else 46), 74
            cx, cy = bw / 2 + p.rng.uniform(-8, 8), bh / 2 + 18 + p.rng.uniform(-6, 6)
            d = np.hypot((xx - cx) / rx, (yy - cy) / ry) + 0.05 * noise(bh, bw, 26, p.rng, 3)
            ph = np.hypot((xx - cx) * 1.15, (yy - cy + 20) * 0.9) + 5 * noise(bh, bw, 50, p.rng, 2)
            ridge = smooth(-0.35, 0.45, np.sin(ph * 2 * np.pi / 7.4) + 0.45 * noise(bh, bw, 4, p.rng))
            edge = smooth(1.03, 0.97, d)
            rim = smooth(0.62, 0.95, d)
            blot = smooth(-1.4, 0.8, noise(bh, bw, 7, p.rng, 3, 0.7) - 0.35)
            cover = edge * (rim * ridge * 0.85 + (1 - rim) * (0.34 + 0.5 * blot))
            p.ink(cover, (26, 24, 30), x, y)
    y = 330 + 2 * (bh + 34) + 10
    for x, w, t in ((104, 392, 'L. FOUR FINGERS TAKEN TOGETHER'), (496, 196, 'THUMBS'), (692, 392, 'R. FOUR FINGERS TAKEN TOGETHER')):
        p.lines([[(x, y), (x + w, y), (x + w, y + 210), (x, y + 210), (x, y)]], 1.8, INK, 0.85)
        p.type(t, x + 6, y + 5, 'arial.ttf', 14)
    p.hand('not taken', 220, y + 130, 'Inkfree.ttf', 38, BALL, 'ball')
    p.hand('not taken', 810, y + 130, 'Inkfree.ttf', 38, BALL, 'ball')
    p.type('SEARCHED AGAINST', 104, y + 246, 'arial.ttf', 13)
    p.type('Badge file. Payroll file. FBI civil file.', 104, y + 266, 'cour.ttf', 22)
    p.type('RESULT', 104, y + 316, 'arial.ttf', 13)
    p.type('No record of this person under any name.', 104, y + 336, 'cour.ttf', 22)
    p.hand('her handwriting is on my birthday card', 104, y + 432, 'FREESCPT.TTF', 46, PENCIL, 'pencil', 1.0)
    p.save('prints-1994')


def register():
    p = Page('modern-2', 14)
    p.type('VISITOR REGISTER', 116, 90, 'arialbd.ttf', 30)
    p.type('ANNEX B FRONT DESK.  ALL VISITORS MUST SIGN IN AND OUT.  PLEASE PRINT.', 116, 130, 'arial.ttf', 17)
    xs = [104, 196, 470, 690, 860, 978, 1096]
    top, rh = 196, 84
    rows = [
        ('10/1', 'D. Orme', 'Twp. Clerk', 'Records', '3:58', '', 'o'), ('10/2', 'D. Orme', 'Twp. Clerk', 'Records', '3:58', '', 'o'),
        ('10/2', 'B Costa', 'Otis Elevator', 'Facilities', '8:40', '11:15', 'a'), ('10/3', 'D. Orme', 'Twp. Clerk', 'Records', '3:58', '', 'o'),
        ('10/5', '~', '', 'Rm 14', '2:40', '', 'x'), ('10/6', 'D. Orme', 'Twp. Clerk', 'Records', '3:58', '', 'o'),
        ('10/7', 'Janet Wills', 'GSA', 'Facilities', '1:05', '1:50', 'c'), ('10/9', 'D. Orme', 'Twp. Clerk', 'Records', '3:58', '', 'o'),
        ('10/11', '', '', 'Ward 4B', '1:12', '', 'k'), ('10/12', 'D. Orme', 'Twp. Clerk', 'Records', '3:58', '', 'o'),
        ('10/13', 'D. Orme', 'Twp. Clerk', 'Records', '3:58', '', 'o'), ('10/13', 'R. Teller', 'Xerox', 'Copy rm', '9:30', '10:10', 'b'),
        ('10/14', 'H. Pruitt', 'Night cust.', 'Records', '3:57', '', 'p'), ('10/14', 'D. Orme', 'Twp. Clerk', 'Records', '3:58', '4:21', 'o'),
    ]
    p.lines([[(xs[0], top + rh * i), (xs[-1], top + rh * i)] for i in range(len(rows) + 2)] + [[(x, top), (x, top + rh * (len(rows) + 1))] for x in xs], 1.4, INK, 0.75)
    for x, t in zip(xs, ['DATE', 'NAME', 'AFFILIATION', 'TO SEE', 'IN', 'OUT']):
        p.type(t, x + 8, top + 30, 'arialbd.ttf', 16)
    hands = {'o': ('KUNSTLER.TTF', 52, (74, 48, 34), 'nib', 0.25), 'a': ('Inkfree.ttf', 36, BALL, 'ball', 1.3), 'b': ('BRADHITC.TTF', 36, INK, 'ball', 1.2), 'c': ('FREESCPT.TTF', 46, BALL, 'ball', 1.0),
             'p': ('BRADHITC.TTF', 38, BALL, 'ball', 1.0), 'x': ('Inkfree.ttf', 36, INK, 'ball', 2.4), 'k': ('Inkfree.ttf', 37, (60, 50, 160), 'ball', 2.4)}
    for i, row in enumerate(rows):
        face, size, col, kind, loose = hands[row[6]]
        y = top + rh * (i + 2) - 26
        for x, t in zip(xs, row[:6]):
            if t == '~':
                p.lines([[(x + 14, y - 8), (x + 40, y - 22), (x + 62, y + 2), (x + 84, y - 18), (x + 108, y - 2), (x + 190, y - 10)]], 2, INK, 0.8, 0.9)
            elif t:
                p.hand(t, x + 12, y, face, size, col, kind, loose)
    p.save('register-2009')


def clipping():
    p = Page('typed-2', 174)
    base = Image.new('RGB', (620, 1080), (222, 205, 160))
    a = np.asarray(base, np.float32) * (1 + 0.02 * noise(1080, 620, 4, p.rng, 2)[..., None] + 0.03 * noise(1080, 620, 160, p.rng, 3)[..., None])
    clip = Page.__new__(Page)
    clip.rng = p.rng
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    ink = (40, 34, 30)
    d.line([(24, 30), (596, 30)], fill=ink, width=3)
    d.text((310, 40), 'Death Notices', font=font('BOOKOS.TTF', 46), fill=ink, anchor='ma')
    d.line([(24, 106), (596, 106)], fill=ink, width=1)
    body, head = font('CENSCBK.TTF', 21), font('ARLRDBD.TTF', 21) if os.path.exists(r'C:\Windows\Fonts\ARLRDBD.TTF') else font('arialbd.ttf', 20)
    items = [
        ('HARGROVE, Louise M.', '61, records clerk, federal service, passed Oct. 14 at her desk. Survived by a sister. In lieu of flowers, the family asks that you write to her.'),
        ('PELL, Walter', '58, clerk, passed Oct. 14 at home, seated. Services Thursday, 2 p.m., First Methodist.'),
        ('DUNMORE, A.', '66, clerk, retired, passed Oct. 15. No services.'),
        ('KATZ, Bernard', '49, clerk, passed Oct. 16 in his automobile, in the federal annex parking lot. Survived by his wife Ida and two sons.'),
        ('ORME, Daniel', 'clerk, formerly of Ashwood Township, age 95. Predeceased by his parents, his wife and three children. Services private.'),
        ('PORTER, Baby Girl', 'infant daughter of Mr. and Mrs. Dale Porter, Oct. 13. Graveside service was held Tuesday.'),
        ('CARD OF THANKS', 'The family of Louise Hargrove wishes to thank her co-workers for their kindness, and for the call on Friday evening, which was a comfort, as it sounded so like her.'),
    ]
    y = 124
    for h, t in items:
        d.text((32, y), h, font=head, fill=ink)
        words, line, x0 = t.split(), '', 32 + int(head.getlength(h)) + 10
        x = x0
        for w in words:
            if x + body.getlength(line + w) > 586:
                d.text((x, y), line, font=body, fill=ink)
                y, x, line = y + 27, 32, ''
            line += w + ' '
        d.text((x, y), line, font=body, fill=ink)
        y += 44
        d.line([(250, y - 8), (370, y - 8)], fill=(110, 96, 76), width=1)
    im = im.crop((0, 0, 620, min(1080, y + 20)))
    show = noise(im.height, 620, 90, p.rng, 2)
    a = np.asarray(im, np.float32)
    # Halftone from the other side of the page showing through
    yy, xx = np.meshgrid(np.arange(im.height), np.arange(620), indexing='ij')
    dots = 0.5 + 0.5 * np.sin(xx * 1.1 + yy * 1.1) * np.sin(xx * 1.1 - yy * 1.1)
    a = a * (1 - 0.055 * smooth(-0.2, 1.2, show)[..., None] * dots[..., None])
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
    big = Image.new('RGBA', (im.width + 80, im.height + 80), (0, 0, 0, 0))
    big.paste(im, (40, 40))
    big = big.rotate(-1.7, Image.BICUBIC, expand=True)
    mask = np.asarray(big.getchannel('A'), np.float32) / 255
    sh = ndi.gaussian_filter(np.roll(mask, (6, 5), (0, 1)), 6) * 0.42
    ox, oy = 262, 214
    p.ink(sh, (20, 16, 10), ox, oy)
    p.img.paste(big.convert('RGB'), (ox, oy), big.getchannel('A'))
    # Old tape
    for tx, ty, ang in ((ox + 40, oy + 26, 38), (ox + 560, oy + 14, -40)):
        t = Image.new('L', (190, 62), 0)
        ImageDraw.Draw(t).rectangle([10, 8, 180, 54], fill=255)
        t = t.rotate(ang, Image.BICUBIC, expand=True)
        c = np.asarray(t, np.float32) / 255
        p.ink(c * (0.42 + 0.06 * noise(*c.shape, 14, p.rng, 3)) + np.clip(c - ndi.gaussian_filter(c, 3), 0, 1) * 0.35, (176, 120, 40), tx, ty - 40)
    p.type('HOLLIS COUNTY LEDGER', 104, 116, 'cour.ttf', 22)
    p.type('OCT 17 1974   P. 14', 104, 146, 'cour.ttf', 22)
    p.hand('check: Reel 44', 780, 162, 'BRADHITC.TTF', 40, (168, 30, 30), 'pencil', 1.1)
    p.hand('who called the family', 640, 1420, 'BRADHITC.TTF', 40, (168, 30, 30), 'pencil', 1.1)
    p.save('clipping-1974')


# ---------- the printed body outline ----------
HALF = [(0, 0), (22, 4), (36, 20), (40, 42), (42, 50), (46, 47), (47, 58), (42, 70), (38, 72), (33, 88), (21, 101), (20, 108), (20, 118), (24, 128), (46, 139), (72, 147), (92, 158), (104, 178), (108, 206),
        (111, 238), (117, 270), (123, 300), (129, 330), (137, 366), (142, 396), (145, 410), (153, 421), (164, 438), (169, 452), (164, 457), (155, 448), (157, 470), (157, 493), (151, 495), (149, 474), (149, 502), (142, 504),
        (141, 477), (140, 501), (133, 500), (133, 474), (131, 491), (126, 489), (127, 464), (126, 440), (127, 412), (125, 398), (117, 366), (107, 330), (102, 304), (95, 272), (87, 236), (81, 210), (79, 214), (78, 240), (72, 275),
        (66, 306), (65, 330), (69, 360), (76, 388), (81, 418), (83, 452), (80, 504), (72, 552), (65, 586), (63, 612), (67, 646), (63, 690), (53, 730), (48, 752), (50, 764), (60, 776), (63, 786), (51, 792), (36, 790), (28, 784),
        (26, 768), (26, 750), (25, 710), (20, 662), (24, 622), (27, 600), (23, 560), (13, 502), (5, 442), (0, 426)]


def curve(pts, n=7):
    q = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(q) - 2):
        p0, p1, p2, p3 = (np.array(q[j], float) for j in (i - 1, i, i + 1, i + 2))
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)))
    return out + [tuple(pts[-1])]


FRONT = [[(8, 146), (38, 140), (70, 150)], [(0, 156), (0, 232)], [(10, 238), (42, 246), (70, 226)], [(14, 322), (40, 292), (52, 262)], [(56, 372), (30, 402), (8, 420)], [(33, 584), (44, 576), (56, 584)], [(34, 612), (44, 618), (55, 611)],
         [(11, 50), (18, 46), (26, 49)], [(12, 55), (19, 52), (26, 55), (19, 58), (12, 55)], [(0, 54), (5, 70), (0, 73)], [(0, 83), (12, 82)], [(0, 88), (7, 87)], [(0, 319), (2, 323), (0, 327)], [(104, 300), (112, 306), (120, 302)]]
BACK = [[(0, 130), (0, 404)], [(16, 176), (44, 168), (60, 188), (50, 226), (28, 236), (16, 206)], [(0, 404), (0, 440)], [(4, 446), (34, 458), (66, 446)], [(18, 372), (8, 392)], [(30, 598), (44, 602), (58, 597)], [(30, 640), (40, 668), (56, 648)], [(30, 776), (40, 784), (50, 776)], [(105, 302), (113, 306), (121, 301)]]


def body(name, sheet, seed, form, head, callouts, wounds):
    p = Page(sheet, seed)
    p.type(form, 104, 96, 'arial.ttf', 14)
    p.type('BODY DIAGRAM', 104, 118, 'framd.ttf', 34)
    for x, lab, v in head:
        p.type(lab, x, 178, 'arial.ttf', 13)
        p.type(v, x, 196, 'cour.ttf', 22)
    p.lines([[(96, 236), (1096, 236)]], 1.4)
    s, y0 = 1.36, 268
    cx = {'f': 338, 'b': 846}
    for side, extra in (('f', FRONT), ('b', BACK)):
        segs = []
        for path in [HALF] + extra:
            c = curve(path)
            segs += [[(cx[side] + m * x * s, y0 + y * s) for x, y in c] for m in (1, -1)]
        p.lines(segs[:2], 2.0, INK, 0.9)
        p.lines(segs[2:], 1.1, INK, 0.62)
    p.type('FRONT', cx['f'], y0 + 812 * s, 'arialbd.ttf', 17, INK, 'ma')
    p.type('BACK', cx['b'], y0 + 812 * s, 'arialbd.ttf', 17, INK, 'ma')
    p.type('R', cx['f'] - 220, y0 + 780 * s, 'arial.ttf', 16)
    p.type('L', cx['f'] + 205, y0 + 780 * s, 'arial.ttf', 16)
    r = p.rng
    for side, x, y, n, sx, sy, kind in wounds:
        marks, shade = [], np.zeros((H, W), np.float32)
        for i in range(n):
            px, py = cx[side] + (x + r.normal(0, sx)) * s, y0 + (y + r.normal(0, sy)) * s
            if kind == 'stab':
                t = r.normal(1.2, 0.25)
                marks.append([(px - 5 * np.cos(t), py - 5 * np.sin(t)), (px + 5 * np.cos(t), py + 5 * np.sin(t))])
            elif kind == 'cut':
                py = y0 + (y + sy * (2 * i / max(1, n - 1) - 1)) * s
                marks.append([(cx[side] + (x - sx) * s, py + r.uniform(-1, 1)), (cx[side] + (x + sx) * s, py + r.uniform(-2, 2))])
            elif kind == 'tally':
                g, j = divmod(i, 5)
                gx, gy = cx[side] + (x - sx + (g % 2) * sx) * s, y0 + (y - sy + (g // 2) * 9.5) * s
                marks.append([(gx + j * 3.4, gy), (gx + j * 3.4 + r.uniform(-1, 1), gy + 9)] if j < 4 else [(gx - 2, gy + 8), (gx + 13, gy + 1)])
            else:
                yy, xx = np.ogrid[:H, :W]
                shade = np.maximum(shade, np.exp(-(((xx - px) / r.uniform(6, 11)) ** 2 + ((yy - py) / r.uniform(5, 9)) ** 2)))
        if marks:
            p.lines(marks, 2.1, BALL, 0.92)
        if kind == 'bruise':
            p.ink(shade * smooth(-0.9, 0.7, noise(H, W, 3, r, 2)) * 0.62, PENCIL)
    second = ('4 mm apart', '11+ grips', 'alive for this', 'side only')  # second lines of a note
    for text, tx, ty, side, x, y in callouts:
        x1, y1 = cx[side] + x * s, y0 + y * s
        tw = font('Inkfree.ttf', 27).getlength(text) * 1.12
        ax, ay = float(np.clip(x1, tx - 6, tx + tw)), float(np.clip(y1, ty - 28, ty + 8))
        if text not in second:
            p.lines([[(ax, ay), (x1, y1)]], 1.5, BALL, 0.7, 0.35)
        p.hand(text, tx, ty, 'Inkfree.ttf', 27, BALL, 'ball', 1.0)
    p.save(name)


def bodies(which):
    if which == 'body-2009':
        body('body-2009', 'modern-1', 9, 'ME FORM 12-A', [(104, 'CASE', 'ME-09-1014'), (420, 'NAME', 'PRUITT, HAROLD J.'), (820, 'WT / HT', '91 kg / 178 cm')],
             [('1 to 11', 560, 470, 'f', 34, 214), ('12, 13, 14', 520, 330, 'f', 20, 118), ('9 parallel,', 985, 1016, 'b', 141, 446), ('4 mm apart', 985, 1048, 'b', 141, 430), ('no defense wounds', 474, 1040, 'f', 145, 500)],
             [('f', 28, 212, 11, 11, 10, 'stab'), ('f', 13, 116, 3, 3, 3.5, 'stab'), ('b', 141, 430, 9, 9, 14, 'cut')])
    if which == 'body-1994':
        body('body-1994', 'laser-1', 94, 'ME FORM 12-A', [(104, 'CASE', 'ME-94-0303'), (420, 'NAME', 'PETRAKIS, LORRAINE'), (820, 'WT / HT', '58 kg / 163 cm')],
             [('hyoid broken.', 500, 330, 'f', 12, 114), ('11+ grips', 500, 362, 'f', 12, 116), ('burned, flat', 96, 330, 'f', -26, 60), ('pads removed', 84, 1026, 'f', -141, 502), ('alive for this', 84, 1058, 'f', -146, 498)],
             [('f', 0, 114, 16, 12, 5, 'bruise'), ('b', 0, 112, 8, 13, 5, 'bruise'), ('f', 0, 62, 12, 17, 15, 'bruise'), ('f', -141, 496, 5, 11, 4, 'cut'), ('f', 141, 496, 5, 11, 4, 'cut')])
    if which == 'body-2013':
        body('body-2013', 'modern-2', 13, 'ME FORM 12-A', [(104, 'CASE', '13-0419'), (420, 'NAME', 'ROURKE, DANIEL'), (820, 'WT / HT', '81 kg / 184 cm')],
             [('in fives', 500, 420, 'f', 40, 230), ('82 groups + 2', 520, 660, 'f', 128, 338), ('all shallow', 500, 1190, 'f', 60, 520), ('none here', 622, 440, 'b', -20, 190), ('lividity front', 985, 1050, 'b', 64, 540), ('side only', 985, 1082, 'b', 64, 540)],
             [('f', 6, 214, 50, 24, 24, 'tally'), ('f', -36, 510, 70, 14, 36, 'tally'), ('f', 48, 510, 70, 14, 36, 'tally'), ('f', -122, 350, 40, 6, 22, 'tally'), ('f', 127, 350, 40, 6, 22, 'tally')])


ALL = {'registry-1911': registry, 'ledger-2009': ledger09, 'map-1911': survey_map, 'chart-1971': ward_chart, 'eeg-1982': eeg, 'stair-1997': stair_section, 'prints-1994': fingerprints,
       'register-2009': register, 'clipping-1974': clipping, 'body-2009': None, 'body-1994': None, 'body-2013': None}


def run(name):
    try:
        ALL[name]() if ALL[name] else bodies(name)
    except Exception as e:  # keep the others going
        import traceback
        print('FAILED', name)
        traceback.print_exc()


if __name__ == '__main__':
    from multiprocessing import Pool
    with Pool(3) as pool:
        pool.map(run, sys.argv[1:] or list(ALL), chunksize=1)
