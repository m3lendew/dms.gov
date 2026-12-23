"""Everything put on a page after it was typed: rubber stamps, signatures, margin notes.

Run:  python tools/art/marks.py [name prefix]
"""
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
from common import ROOT, OUT, font, noise, smooth, ink_image, warp

DIR = os.path.join(OUT, 'marks')
os.makedirs(DIR, exist_ok=True)
S = 3  # drawn at three times the size, then reduced
RED, VIOLET, BLUE, BLACK, PENCIL = (150, 26, 28), (62, 48, 122), (24, 40, 96), (22, 22, 26), (58, 58, 62)
SIZES = {}


def seed_of(s):
    h = 2166136261
    for c in s:
        h = ((h ^ ord(c)) * 16777619) & 0xFFFFFFFF
    return h


def put(img, name):
    box = img.getchannel('A').point(lambda v: 255 if v > 6 else 0).getbbox()
    img = img.crop(box)
    img.save(os.path.join(DIR, name + '.webp'), 'WEBP', quality=80, method=6)
    SIZES[name] = [img.width, img.height]


# ---------- rubber ----------

def rubber(cover, rng, press=0.0):
    """Uneven ink from a rubber stamp: starved patches, a heavy edge, a slight slip."""
    h, w = cover.shape
    cover = warp(cover, 0.7, 7, rng)
    patch = noise(h, w, 70, rng, 3, 0.6)
    grain = noise(h, w, 3.2, rng, 2, 0.7)
    yy, xx = np.meshgrid(np.linspace(-1, 1, h), np.linspace(-1, 1, w), indexing='ij')
    tilt = xx * rng.uniform(-0.6, 0.6) + yy * rng.uniform(-0.5, 0.5)
    amount = 0.95 + 0.34 * patch + 0.42 * tilt + press
    hold = smooth(-1.7, 0.1, grain + amount * 1.25)
    rim = np.clip(cover - ndi.gaussian_filter(cover, 3.2), 0, 1) * 0.55
    slip = np.roll(ndi.gaussian_filter(cover, 1.2), (rng.integers(1, 4), rng.integers(-4, 4)), (0, 1)) * 0.16
    return np.clip(cover * hold * (0.70 + 0.10 * patch) + rim * hold + slip * hold, 0, 0.96)


def layout(lines, pad=16, border=0, gap=4, inner=0):
    """Lines are (text, font, tracking). Returns a coverage map."""
    rows = []
    for text, f, track in lines:
        ww = sum(f.getlength(c) + track for c in text) - track
        a, d = f.getmetrics()
        rows.append((text, f, track, ww, a + d))
    w = int(max(r[3] for r in rows)) + 2 * (pad + border + inner)
    h = int(sum(r[4] for r in rows) + gap * (len(rows) - 1)) + 2 * (pad + border + inner)
    m = 24
    img = Image.new('L', (w + 2 * m, h + 2 * m), 0)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle([m, m, m + w, m + h], outline=255, width=border)
        if inner:
            d.rectangle([m + inner, m + inner, m + w - inner, m + h - inner], outline=255, width=max(2, border // 3))
    y = m + border + pad + inner
    for text, f, track, ww, hh in rows:
        x = m + (w - ww) / 2
        for c in text:
            d.text((x, y), c, font=f, fill=255)
            x += f.getlength(c) + track
        y += hh + gap
    return np.asarray(img, np.float32) / 255


def shrink(img, by=S):
    return img.resize((max(1, img.width // by * 2), max(1, img.height // by * 2)), Image.LANCZOS)


def pen_line(w, h, pts, width, rng, dry=0.0):
    """One stroke of a pen or marker through the points given."""
    img = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(img)
    p = np.array(pts, float)
    t = np.linspace(0, len(p) - 1, 400)
    x, y = np.interp(t, range(len(p)), p[:, 0]), np.interp(t, range(len(p)), p[:, 1])
    y = y + ndi.gaussian_filter1d(rng.standard_normal(400), 18) * 8
    x = x + ndi.gaussian_filter1d(rng.standard_normal(400), 22) * 6
    pr = width * (0.86 + 0.5 * ndi.gaussian_filter1d(rng.standard_normal(400), 14) * 3)
    for i in range(400):
        r = max(1.0, pr[i] / 2)
        d.ellipse([x[i] - r, y[i] - r, x[i] + r, y[i] + r], fill=255)
    a = np.asarray(img, np.float32) / 255
    if dry:
        a *= smooth(-1.9, -0.6, noise(h, w, 5, rng, 2, stretch=(0.5, 9)) + 1.4 - dry)
    return ndi.gaussian_filter(a, 0.8)


def level_stamps():
    f = font('framd.ttf', 88)
    for level in ['RESTRICTED', 'CONFIDENTIAL', 'SECRET', 'TOP SECRET']:
        for k in range(6):
            rng = np.random.default_rng(seed_of(level) + k + (100 if k > 2 else 0))
            c = rubber(layout([(level, f, 9)], pad=6), rng, 0.05)
            im = ink_image(c, RED)
            h, w = c.shape
            for j in range(1 if k % 3 else 2):
                y0 = h * (0.46 + 0.12 * j)
                line = pen_line(w, h, [(20, y0 + rng.uniform(-9, 12)), (w * 0.5, y0 + rng.uniform(-5, 5)), (w - 16, y0 + rng.uniform(-12, 7))], 8, rng, 0.35)
                im = Image.alpha_composite(im, ink_image(line * 0.93, BLACK))
            im = im.rotate(rng.uniform(-2.4, 2.4), Image.BICUBIC, expand=True)
            put(shrink(im), f'level-{level.lower().replace(" ", "-")}-{k}')
        # Printed by a word processor, struck through by hand
        rng = np.random.default_rng(seed_of(level) + 9)
        c = layout([(level, font('arialbd.ttf', 58), 3)], pad=6)
        h, w = c.shape
        im = ink_image(ndi.gaussian_filter(c, 0.8), (18, 18, 18))
        line = pen_line(w, h, [(12, h * 0.52), (w * 0.5, h * 0.46), (w - 10, h * 0.55)], 6, rng)
        put(shrink(Image.alpha_composite(im, ink_image(line * 0.95, BLUE))), f'level-{level.lower().replace(" ", "-")}-p')


# ---------- handwriting ----------

def write(text, face, size, rng, slope=0.0, loose=1.0, width=2.0, squeeze=0.0):
    """Writes a line one letter at a time, no two alike. Returns a coverage map."""
    f = font(face, size)
    total = int(sum(f.getlength(c) for c in text) * 1.15) + size * 3
    H = int(size * 3.4)
    a = np.zeros((H, total), np.float32)
    x, base = size * 0.9, H * 0.42
    drift = 0.0
    n = max(1, len(text) - 1)
    for i, c in enumerate(text):
        if c == ' ':
            x += size * rng.uniform(0.24, 0.38)
            continue
        sz = size * (1 + rng.normal(0, 0.035) * loose) * (1 - squeeze * (i / n) ** 1.3)
        g = Image.new('L', (int(size * 3.2), int(size * 3.2)), 0)
        ImageDraw.Draw(g).text((size * 0.8, size * 0.6), c, font=font(face, max(8, int(sz))), fill=255)
        ang = rng.normal(0, 1.7) * loose
        sh = rng.normal(0, 0.035) * loose
        g = g.transform(g.size, Image.AFFINE, (1, sh, -sh * size * 1.6, 0, 1, 0), Image.BICUBIC).rotate(ang, Image.BICUBIC, center=(size * 0.8, size * 1.6))
        drift = drift * 0.8 + rng.normal(0, 0.012) * size * loose
        ga = np.asarray(g, np.float32) / 255
        px, py = int(x - size * 0.8), int(base - size * 0.6 + drift + (size - sz) * 0.8 + slope * x)
        y0, y1 = max(0, py), min(H, py + ga.shape[0])
        x0, x1 = max(0, px), min(total, px + ga.shape[1])
        if y1 > y0 and x1 > x0:
            a[y0:y1, x0:x1] = np.maximum(a[y0:y1, x0:x1], ga[y0 - py:y1 - py, x0 - px:x1 - px])
        x += font(face, max(8, int(sz))).getlength(c) * (1 + rng.normal(0, 0.03) * loose)
    a = warp(a, size * 0.022 * loose, size * 0.5, rng)
    return a


def pen(a, rng, kind='ball'):
    """Turns drawn letters into a pen, a fountain pen or a pencil."""
    h, w = a.shape
    press = noise(h, w, 34, rng, 2)
    if kind == 'pencil':
        tooth = noise(h, w, 2.4, rng, 2, 0.8)
        return np.clip(ndi.gaussian_filter(a, 0.7) * smooth(-1.5, 0.9, tooth + 0.25 * press + 0.6) * 0.88, 0, 1)
    if kind == 'nib':
        thick = ndi.gaussian_filter(a, 1.0)
        pool = smooth(0.4, 1.0, ndi.gaussian_filter(a, 5)) * 0.35
        return np.clip(thick * (0.70 + 0.10 * press) + pool * a, 0, 0.97)
    skip = smooth(-2.6, -1.3, noise(h, w, 6, rng, 2, stretch=(1, 3)))
    return np.clip(ndi.gaussian_filter(a, 0.7) * (0.80 + 0.09 * press) * skip, 0, 0.95)


SIGNATURES = {
    # name: (as signed, typeface, size, pen, colour, slope, trailing shrink, flourish)
    'E. T. Marsh': ('E. T. Marsh', 'PALSCRI.TTF', 150, 'nib', (44, 34, 44), -0.03, 0.05, 1),
    'A. J. Whitcomb': ('A. J. Whitcomb', 'KUNSTLER.TTF', 142, 'nib', (40, 32, 40), -0.02, 0.05, 2),
    'C. Dressler': ('C Dressler', 'RAGE.TTF', 118, 'nib', (26, 34, 80), -0.05, 0.42, 1),
    'J. Sayre': ('J. Sayre', 'VLADIMIR.TTF', 140, 'nib', (24, 28, 58), -0.04, 0.2, 3),
    'R. Calloway, Ph.D.': ('R Calloway', 'FREESCPT.TTF', 146, 'ball', (26, 26, 34), -0.06, 0.4, 0),
    'H. Moss, Ph.D.': ('H Moss', 'MISTRAL.TTF', 132, 'ball', (24, 40, 100), -0.05, 0.3, 1),
    'A. Vance, M.D.': ('A. Vance', 'BRUSHSCI.TTF', 118, 'ball', (22, 26, 40), -0.07, 0.55, 3),
    'N. Orlov': ('N. Orlov', 'FREESCPT.TTF', 150, 'ball', (24, 40, 110), -0.08, 0.35, 2),
    'Records Officer': ('M T Dunne', 'FREESCPT.TTF', 140, 'ball', (24, 40, 110), -0.03, 0.35, 0),
}


def signatures():
    for name, (text, face, size, kind, color, slope, squeeze, flourish) in SIGNATURES.items():
        rng = np.random.default_rng(seed_of(name) + 3)
        a = write(text, face, size, rng, slope, 0.8, squeeze=squeeze)
        h, w = a.shape
        ys, xs = np.where(a > 0.3)
        x1, yb = xs.max(), np.percentile(ys[xs > xs.max() - size], 70)
        big = np.zeros((h, w + size * 2), np.float32)
        big[:, :w] = a
        ww = w + size * 2
        if flourish == 1:
            big = np.maximum(big, pen_line(ww, h, [(x1 - 8, yb), (x1 + size * 0.5, yb - size * 0.10), (x1 + size * 1.1, yb - size * 0.16)], size * 0.032, rng))
        if flourish == 2:
            big = np.maximum(big, pen_line(ww, h, [(x1 + size * 0.2, yb + 8), (x1 - size * 1.2, yb + size * 0.32), (xs.min() + size * 0.3, yb + size * 0.42)], size * 0.028, rng))
        if flourish == 3:
            big = np.maximum(big, pen_line(ww, h, [(x1 - 5, yb), (x1 + size * 0.7, yb + size * 0.05), (x1 + size * 0.1, yb + size * 0.30), (xs.min() + size * 0.8, yb + size * 0.36)], size * 0.030, rng))
        big = warp(big, size * 0.03, size * 0.9, rng)
        put(shrink(ink_image(pen(big, rng, kind), color)), 'sign-' + name.split(',')[0].lower().replace('.', '').replace(' ', '-'))


# Notes in the margins. Key: text, hand, colour, pen.
HANDS = {'a': ('BRADHITC.TTF', 74, 1.3), 'b': ('Inkfree.ttf', 76, 1.2), 'c': ('FREESCPT.TTF', 96, 1.0), 'd': ('segoesc.ttf', 62, 1.1), 'e': ('PRISTINA.TTF', 88, 1.0)}
NOTES = json.load(open(os.path.join(ROOT, 'src', 'data', 'marginalia.json'), encoding='utf8'))


def note_image(key, lines, hand, color, kind):
    face, size, loose = HANDS[hand]
    rng = np.random.default_rng(seed_of(key))
    rows = [write(t, face, size, rng, rng.uniform(-0.035, 0.005), loose) for t in lines]
    w = max(r.shape[1] for r in rows)
    lead = int(size * (0.86 if hand in 'ce' else 1.08))
    H = rows[0].shape[0] + lead * (len(rows) - 1)
    a = np.zeros((H, w), np.float32)
    for i, r in enumerate(rows):
        off = int(rng.uniform(0, size * 0.25))
        rr = r[:, :w - off]
        a[i * lead:i * lead + r.shape[0], off:off + rr.shape[1]] = np.maximum(a[i * lead:i * lead + r.shape[0], off:off + rr.shape[1]], rr)
    ink = {'pencil': PENCIL, 'red': (168, 30, 30), 'blue': (26, 44, 118), 'black': (24, 24, 28)}[color]
    return ink_image(pen(a, rng, kind), ink)


def notes(k=0, of=1):
    for key, n in list(NOTES.items())[k::of]:
        put(shrink(note_image(key, n['text'].split('\n'), n['hand'], n['ink'], 'pencil' if n['ink'] == 'pencil' else 'ball')), 'note-' + key)


def scribbles():
    """Ticks, brackets, underlines and rings, for use beside a line of type."""
    rng = np.random.default_rng(77)
    for name, w, h, pts, width, col, kind in [
        ('bracket-pencil', 70, 420, [(58, 8), (20, 16), (14, 210), (18, 402), (60, 412)], 6, PENCIL, 'pencil'),
        ('bracket-red', 70, 420, [(52, 10), (24, 20), (18, 200), (22, 398), (56, 408)], 7, (168, 30, 30), 'pencil'),
        ('tick-red', 120, 130, [(10, 66), (42, 116), (112, 8)], 8, (168, 30, 30), 'pencil'),
        ('cross-a', 100, 100, [(12, 12), (88, 90)], 7, BLUE, 'ball'),
        ('line-red', 760, 40, [(6, 18), (380, 24), (752, 14)], 6, (168, 30, 30), 'pencil'),
        ('line-pencil', 760, 40, [(6, 22), (380, 15), (752, 21)], 5, PENCIL, 'pencil'),
    ]:
        a = pen_line(w + 20, h + 20, [(x + 10, y + 10) for x, y in pts], width, rng)
        put(shrink(ink_image(pen(a, rng, kind), col)), 'mark-' + name)


def declassified():
    """The authority stamp, with its blanks filled in by three different clerks."""
    for i, (who, hand) in enumerate([('RJK', 'a'), ('MTD', 'c'), ('LPW', 'b')]):
        rng = np.random.default_rng(900 + i)
        small = font('framd.ttf', 34)
        c = layout([('DECLASSIFIED', font('framd.ttf', 82), 8), ('AUTH: ORDER OF COURT, 1:22-CV-09913', small, 2), ('BY ____________  DATE ______________', small, 2)], pad=18, border=8, gap=8)
        im = ink_image(rubber(c, rng, 0.12), VIOLET)
        h, w = c.shape
        for text, x in ((who, 0.17), ('11/20/26', 0.63)):
            n = note_image(f'd{i}{text}', [text], hand, 'black', 'ball')
            box = n.getchannel('A').getbbox()
            n = n.crop(box)
            k = min(62 / n.height, w * (0.30 if '/' in text else 0.2) / n.width)
            n = n.resize((int(n.width * k), int(n.height * k)), Image.LANCZOS)
            layer = Image.new('RGBA', im.size)
            layer.paste(n, (int(w * x), int(h * 0.60 + rng.uniform(-3, 5))))
            im = Image.alpha_composite(im, layer)
        put(shrink(im.rotate(rng.uniform(-4, 3), Image.BICUBIC, expand=True)), f'declassified-{i}')


def grain():
    """Alpha noise laid over live type so that no letter prints evenly."""
    rng = np.random.default_rng(5)
    h, w = 700, 700
    ribbon = smooth(-2.7, 0.5, noise(h, w, 3.0, rng, 2, 0.8) + 0.55 * noise(h, w, 46, rng, 2) + 0.9)
    a = np.zeros((h, w, 4), np.uint8)
    a[..., 3] = (255 * np.clip(0.40 + 0.60 * ribbon, 0, 1)).astype(np.uint8)
    Image.fromarray(a, 'RGBA').save(os.path.join(DIR, 'ribbon.webp'), 'WEBP', quality=60, method=6)

    def tile(h, cell, octaves, fall):
        """Noise that repeats without a seam."""
        n = noise(h * 2, h * 2, cell, rng, octaves, fall)
        r = smooth(0, 1, np.linspace(0, 1, h, dtype=np.float32))
        x = n[:, :h] * np.sqrt(r) + n[:, h:] * np.sqrt(1 - r)
        return x[:h] * np.sqrt(r)[:, None] + x[h:] * np.sqrt(1 - r)[:, None]

    def keep(alpha, name, q):
        a = np.zeros((*alpha.shape, 4), np.uint8)
        a[..., 3] = (255 * np.clip(alpha, 0, 1)).astype(np.uint8)
        Image.fromarray(a, 'RGBA').save(os.path.join(DIR, name + '.webp'), 'WEBP', quality=q, alpha_quality=q, method=6)
    n = 900  # shown at 600
    # Rubber: starved patches, the weave of the pad, and pinholes
    patch, weave, pin = tile(n, 150, 3, 0.55), tile(n, 5.5, 2, 0.7), tile(n, 2.4, 1, 0.5)
    keep((0.50 + 0.50 * smooth(-1.6, 0.4, patch)) * (0.20 + 0.80 * smooth(-1.95, -0.65, weave + 0.55 * patch)) * smooth(-2.5, -1.5, pin + 0.3 * patch), 'rubber', 55)
    # Toner: letters keep their weight but lose crumbs from the edges, and a whole line may run a little light
    keep((0.74 + 0.26 * smooth(-1.7, 0.2, tile(n, 95, 2, 0.6))) * (0.58 + 0.42 * smooth(-2.2, -0.9, tile(n, 2.5, 2, 0.7))), 'toner', 50)
    keep((0.88 + 0.12 * smooth(-1.6, 0.2, tile(n, 120, 2, 0.6))) * (0.80 + 0.20 * smooth(-2.0, -0.6, tile(n, 2.3, 1, 0.7))), 'print', 45)


def part(job):
    name, k = job
    PARTS[name]() if k is None else PARTS[name](k, 2)
    return SIZES


PARTS = dict(level=level_stamps, sign=signatures, note=notes, mark=scribbles, declassified=declassified, grain=grain)

if __name__ == '__main__':
    want = sys.argv[1:] or list(PARTS)
    path = os.path.join(ROOT, 'src', 'data', 'markSizes.json')
    if os.path.exists(path):
        SIZES.update(json.load(open(path)))
    jobs = [(p, k) for p in want for k in ((0, 1) if p == 'note' else (None,))]
    from multiprocessing import Pool
    with Pool(3) as pool:
        for sizes in pool.map(part, jobs, chunksize=1):
            SIZES.update(sizes)
    json.dump(dict(sorted(SIZES.items())), open(path, 'w'), indent=0)
    print(len(SIZES), 'marks,', sum(os.path.getsize(os.path.join(DIR, f)) for f in os.listdir(DIR)) // 1024, 'KB')
