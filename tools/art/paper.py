"""Blank sheets as they come off the scanner: fibres, folds, foxing, rust, damp, worn edges.

Run:  python tools/art/paper.py
"""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from common import W, H, noise, smooth, save

YY, XX = np.meshgrid(np.arange(H, dtype=np.float32), np.arange(W, dtype=np.float32), indexing='ij')


def fibres(rng, n, length, strength):
    """Short curved hairs pressed into the sheet."""
    a = np.zeros((H, W), np.float32)
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        t, bend = rng.uniform(0, 6.28), rng.normal(0, 0.05)
        v = rng.normal(0, strength)
        for _ in range(int(rng.uniform(0.4, 1) * length)):
            x += np.cos(t)
            y += np.sin(t)
            t += bend
            if 0 <= x < W and 0 <= y < H:
                a[int(y), int(x)] += v
    return ndi.gaussian_filter(a, 0.55)


def crease(rng, height, wear, horizontal, at, depth):
    """A fold: a ridge that catches the lamp, with the surface rubbed off along it."""
    n = W if horizontal else H
    wander = ndi.gaussian_filter1d(rng.standard_normal(n), 60) * 14 + ndi.gaussian_filter1d(rng.standard_normal(n), 5) * 1.6
    line = at + wander
    d = (YY - line[None, :]) if horizontal else (XX - line[:, None])
    height += depth * np.exp(-np.abs(d) / 5.0)
    height += depth * 0.9 * np.exp(-np.abs(d) / 60.0)
    along = noise(H, W, 26, rng, 3)
    wear += np.exp(-(d / 1.5) ** 2) * smooth(-0.3, 1.5, along) * 0.8 + np.exp(-(d / 6) ** 2) * smooth(0.6, 2.2, along) * 0.35


def copier_dirt(rng, rgb, amount):
    """What a copier adds: dust on the glass in drifts, toner spatter near the edges, a hair, dropout. Few, uneven, mostly tiny."""
    a = np.zeros((H, W), np.float32)
    drift = noise(H, W, 300, rng, 3)
    tries = int(900 * amount)
    xs, ys = rng.uniform(0, W, tries), rng.uniform(0, H, tries)
    edge = np.minimum(np.minimum(xs, W - xs), np.minimum(ys, H - ys))
    keep = rng.random(tries) < 0.03 + 0.20 * smooth(0.6, 2.2, drift[ys.astype(int), xs.astype(int)]) + 0.55 * np.exp(-edge / 26)
    for x, y in zip(xs[keep], ys[keep]):
        r = min(0.35 + rng.pareto(2.6) * 0.42, 3.4)
        x0, y0 = int(x) - 6, int(y) - 6
        if x0 < 0 or y0 < 0 or x0 + 13 > W or y0 + 13 > H:
            continue
        gy, gx = np.mgrid[y0:y0 + 13, x0:x0 + 13].astype(np.float32)
        th = rng.uniform(0, 3.14)
        u, v = (gx - x) * np.cos(th) + (gy - y) * np.sin(th), (gy - y) * np.cos(th) - (gx - x) * np.sin(th)
        d = np.hypot(u * rng.uniform(0.55, 1), v) + rng.normal(0, 0.12, (13, 13))
        a[y0:y0 + 13, x0:x0 + 13] = np.maximum(a[y0:y0 + 13, x0:x0 + 13], smooth(r + 0.55, r - 0.35, d) * rng.uniform(0.35, 0.95))
    for _ in range(rng.poisson(0.5 * amount)):  # a hair on the glass
        x, y, t, b = rng.uniform(60, W - 60), rng.uniform(60, H - 60), rng.uniform(0, 6.28), rng.normal(0, 0.007)
        for _ in range(int(rng.uniform(40, 130))):
            x, y, t, b = x + np.cos(t) * 0.7, y + np.sin(t) * 0.7, t + b, b * 0.99 + rng.normal(0, 0.0022)
            if 1 < x < W - 2 and 1 < y < H - 2:
                a[int(y), int(x)] = max(a[int(y), int(x)], 0.55)
    a = ndi.gaussian_filter(a, 0.42) * 1.15
    rgb *= 1 - np.clip(a, 0, 0.92)[..., None]


def next_page(rng, strength):
    """The sheet behind, showing faintly through: lines of type, mirrored or not, too soft to read."""
    a = np.zeros((H, W), np.float32)
    y, x0 = rng.uniform(150, 230), rng.uniform(140, 170)
    while y < H - 260:
        for _ in range(int(rng.integers(3, 9))):
            x, end = x0, x0 + (894 if rng.random() < 0.8 else rng.uniform(200, 800))
            while x < end:
                w = rng.integers(2, 10) * 11.6
                a[int(y):int(y) + 11, int(x):int(min(x + w, end))] = rng.uniform(0.6, 1)
                x += w + 11.6
            y += 28.5
        y += rng.uniform(16, 50)
    a *= np.clip(0.75 + 0.25 * noise(H, W, 5, rng, 2), 0, 1.4)
    a = ndi.gaussian_filter(a, 2.6)
    return a * strength * np.clip(0.8 + 0.5 * noise(H, W, 260, rng, 2), 0, 1.6)


def corner(rng, rgb, size, holes_at):
    """The top left corner after a staple has been turned over it many times: a soft diagonal fold and the holes."""
    c = size + noise(H, W, 40, rng, 2) * 1.6
    d = (XX + YY * 0.92) - c
    lit = np.exp(-(np.clip(d, 0, None) / 1.4) ** 2) * (d > -1) * 0.07 - np.exp(-(np.clip(-d, 0, None) / 5) ** 2) * (d <= 0) * 0.17
    far = 1 / (1 + (np.hypot(XX - size / 2, YY - size / 2) / (size * 0.9)) ** 6)
    rgb *= 1 + (lit * far)[..., None]
    rgb *= 1 - (smooth(6, -50, d) * 0.035 * far)[..., None]
    for x, y in holes_at:
        q = np.hypot(XX - x, (YY - y) * 1.25)
        rgb *= 1 - (smooth(2.5, 0.9, q) * 0.82 + np.exp(-(q / 6) ** 2) * 0.16)[..., None]


def blotch(rng, cx, cy, r, rough):
    """Signed distance from the irregular edge of a dried puddle; negative inside."""
    ang = np.arctan2(YY - cy, XX - cx)
    k = np.zeros_like(ang)
    for f in range(2, 9):
        k += np.cos(f * ang + rng.uniform(0, 6.28)) * rng.normal(0, rough / f)
    return np.hypot(YY - cy, XX - cx) - r * (1 + k) - noise(H, W, 38, rng, 3) * r * 0.035


def sheet(name, seed, base, *, tone=0.5, edge=26, fox=0, folds=(), wrinkles=0.0, damp=(), rust=None, holes=(), staple=False,
          torn=0.0, bed=16, margin=(10, 9, 12, 8), skew=0.0, copy=0.0, through=0.0, turned=0, dogear=0, fibre=900, quality=80):
    rng = np.random.default_rng(seed)
    base = np.array(base, np.float32)
    # Machine-made paper: no visible fibre, only a faint tooth and an uneven density when light passes it
    height = noise(H, W, 2.6, rng, 2, 0.6) * (0.035 + 0.05 * tone)
    formation = noise(H, W, 22, rng, 3, 0.6) * 0.0035 + noise(H, W, 700, rng, 2) * 0.010
    wear = np.zeros((H, W), np.float32)
    if wrinkles:
        n1, n2 = noise(H, W, 260, rng, 3), noise(H, W, 190, rng, 3)
        height += (np.exp(-np.abs(n1) * 16) * 3.2 + np.exp(-np.abs(n2) * 20) * 2.6) * wrinkles
        height += noise(H, W, 150, rng, 2) * 5 * wrinkles
    for horizontal, at, depth in folds:
        crease(rng, height, wear, horizontal, at * (H if horizontal else W), depth)
    gy, gx = np.gradient(height)
    light = 1 - (gx * 0.55 + gy * 0.8) * 0.16
    light = np.clip(light, 0.72, 1.16)

    # Age: slow unevenness, then acid browning working in from the edges.
    cloud = noise(H, W, 420, rng, 4, 0.55)
    fine = noise(H, W, 14, rng, 3, 0.7)
    d_edge = np.minimum(np.minimum(XX, W - XX), np.minimum(YY, H - YY))
    d_edge = d_edge + noise(H, W, 120, rng, 4, 0.6) * edge * 0.55
    brown = np.exp(-np.clip(d_edge, 0, None) / edge) * tone + np.exp(-np.clip(d_edge, 0, None) / (edge * 5)) * tone * 0.35
    age = np.clip(0.055 * cloud * tone + 0.016 * fine * (0.4 + tone) + brown * 0.62, -0.08, 0.95)
    dark = np.array([0.60, 0.42, 0.22], np.float32)
    rgb = base[None, None] * (1 - age[..., None] * (1 - dark))

    rgb *= 1 + formation[..., None]
    if through:
        rgb *= 1 - next_page(rng, through)[..., None]
    f = fibres(rng, int(fibre * tone), 14, 0.02 + 0.03 * tone)
    rgb *= (1 + f[..., None] * np.array([0.9, 1.0, 1.15]))
    rgb *= light[..., None]
    rgb = rgb * (1 - wear[..., None] * 0.35) + np.minimum(base * 1.1, 252)[None, None] * wear[..., None] * 0.35

    for _ in range(fox):
        cx, cy = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.gamma(1.6, 2.4) + 1.2
        box = 40 + 9 * r  # wide enough that a large spot fades out before the edge of its square
        x0, x1, y0, y1 = int(max(0, cx - box)), int(min(W, cx + box)), int(max(0, cy - box)), int(min(H, cy + box))
        dd = np.hypot(XX[y0:y1, x0:x1] - cx, (YY[y0:y1, x0:x1] - cy) * rng.uniform(0.75, 1.3)) + fine[y0:y1, x0:x1] * r * 0.28
        s = (np.exp(-(dd / r) ** 2) * 0.55 + np.exp(-(dd / (r * 2.8)) ** 2) * 0.22) * rng.uniform(0.25, 1)
        rgb[y0:y1, x0:x1] *= 1 - s[..., None] * np.array([0.28, 0.48, 0.68])

    for cx, cy, r, strength in damp:
        for shrink in (1.0, 0.86):
            d = blotch(rng, cx * W, cy * H, r * W * shrink, 0.32)
            inside = smooth(6, -10, d)
            rim = np.exp(-(np.clip(d, None, 0) / 9) ** 2) * inside + np.exp(-(np.clip(d, None, 0) / 40) ** 2) * inside * 0.3
            s = strength * (rim * (0.9 + 0.35 * cloud) + inside * 0.16)
            rgb *= 1 - np.clip(s, 0, 0.8)[..., None] * np.array([0.30, 0.46, 0.66])

    if rust:  # the ghost of a paper clip
        px, py, rot = rust
        u = (XX - px * W) * np.cos(rot) + (YY - py * H) * np.sin(rot)
        v = -(XX - px * W) * np.sin(rot) + (YY - py * H) * np.cos(rot)

        def capsule(hw, y0, y1):
            q = np.abs(np.hypot(u, v - np.clip(v, y0, y1)) - hw)
            return q
        q = np.minimum(np.where(v > -30, capsule(15, -46, 46), 99), np.where(v < 34, capsule(9.5, -60, 22), 99))
        s = np.exp(-(q / 2.1) ** 2) * smooth(-1.4, 0.7, fine + cloud * 0.4) * 0.75 + np.exp(-(q / 9) ** 2) * 0.22
        rgb *= 1 - s[..., None] * np.array([0.42, 0.68, 0.86])

    if copy:  # a photocopy of a photocopy
        rgb *= 1 - 0.030 * copy * (np.clip(noise(H, W, 1.5, rng), 0, 3) * smooth(-0.6, 1.6, noise(H, W, 210, rng, 3)))[..., None]  # background toner, in patches
        copier_dirt(rng, rgb, copy)
        for _ in range(int(rng.integers(1, 4))):  # scratches on the drum
            sx = rng.uniform(0.04, 0.96) * W + np.arange(H) * rng.normal(0, 0.0004)
            on = smooth(0.1, 1.5, noise(H, W, 40, rng, 2, stretch=(12, 1)))
            rgb *= 1 - (np.exp(-((XX - sx[:, None]) / 0.6) ** 2) * on * rng.uniform(0.12, 0.42) * copy)[..., None]
        band = rng.uniform(0.2, 0.8) * H
        rgb *= 1 - (0.022 * copy * np.exp(-((YY - band) / rng.uniform(20, 60)) ** 2))[..., None]

    if turned:
        corner(rng, rgb, turned, [(58, 86), (106, 47)])
    if dogear:  # a corner folded once, and flattened again
        d = (W - XX) + (H - YY) * 1.15 - dogear + noise(H, W, 60, rng, 2) * 2
        rgb *= 1 - (np.exp(-(np.clip(d, 0, None) / 3.0) ** 2) * (d > 0) * 0.13 - np.exp(-(np.clip(-d, 0, None) / 1.6) ** 2) * (d <= 0) * 0.04 + smooth(4, -40, d) * 0.03)[..., None]

    # The sheet lies slightly crooked on a dark bed.
    l, t, r, b = margin
    xs, ys = XX + (YY - H / 2) * skew, YY - (XX - W / 2) * skew
    jag = noise(H, W, 34, rng, 4, 0.62) * (0.35 + 1.3 * torn)
    m = np.minimum(np.minimum(xs - l, W - r - xs), np.minimum(ys - t, H - b - ys)) + jag * 0.8
    if torn:
        cx, cy = (W, H) if seed % 2 else (0, H)
        m = np.minimum(m, np.hypot(xs - cx, (ys - cy) * 1.3) - torn * 80 - noise(H, W, 26, rng, 4, 0.7) * 7)
        for _ in range(int(5 * torn) + 1):
            ex, ey = (rng.choice([0, W]), rng.uniform(0.1, 0.9) * H)
            m = np.minimum(m, np.hypot((xs - ex) * 0.55, (ys - ey) * 2.4) - rng.uniform(4, 11) - jag * 2)
    for hx, hy, hr in holes:
        d = np.hypot(XX - hx, YY - hy) - hr + noise(H, W, 9, rng) * 0.35
        m = np.minimum(m, d)
    paper = smooth(-0.5, 0.9, m)
    lip = np.exp(-(np.clip(m, 0, None) / 1.7) ** 2)
    rgb = rgb * (1 - lip[..., None] * 0.10) + 255 * lip[..., None] * 0.05
    bedc = np.array([bed, bed * 0.98, bed * 0.95]) * (1 + (0.16 if bed < 40 else 0.006) * noise(H, W, 2, rng) + (0.35 if bed < 40 else 0.0) * noise(H, W, 260, rng, 2))[..., None]
    if bed < 40:  # the lid stands open a little: grey light comes under it from one side
        bedc = bedc + (46 * smooth(0.25, 1.0, (XX / W if seed % 2 else 1 - XX / W) * 0.7 + YY / H * 0.5 + 0.10 * noise(H, W, 180, rng, 2)) * (0.6 + 0.4 * np.clip(noise(H, W, 1.6, rng), -1, 1)))[..., None]
    shadow = np.exp(np.clip(m, None, 0) / 7.0)
    bedc = bedc * (1 - 0.28 * shadow[..., None]) if bed > 40 else bedc
    rgb = rgb * paper[..., None] + bedc * (1 - paper[..., None])

    if staple:
        # 12 mm of wire half a millimetre thick, pulled slightly into the paper at its ends
        half, th = 33, -0.66 + rng.normal(0, 0.05)
        u, v = (XX - 82) * np.cos(th) + (YY - 66) * np.sin(th), -(XX - 82) * np.sin(th) + (YY - 66) * np.cos(th)
        v = v + 0.0011 * u * u - 0.5
        on = np.abs(u) < half
        rgb *= 1 - (np.exp(-((v - 2.6) / 1.7) ** 2) * (np.abs(u - 1.5) < half) * 0.50)[..., None]
        bar = smooth(1.75, 0.95, np.abs(v)) * on
        metal = 118 + 95 * np.exp(-((v + 0.45) / 0.55) ** 2) + 26 * ndi.gaussian_filter1d(rng.standard_normal((H, W)), 5, axis=1)
        rgb = rgb * (1 - bar[..., None]) + metal[..., None] * np.array([1.0, 0.99, 0.965]) * bar[..., None]
        for e in (-half, half):
            q = np.hypot(u - e, v)
            rgb *= 1 - (np.exp(-(q / 2.0) ** 2) * 0.8 + np.exp(-(q / 8) ** 2) * 0.13)[..., None]

    rgb = ndi.gaussian_filter(rgb, (0.45, 0.45, 0)) + rng.normal(0, 1.3, (H, W, 1)) + rng.normal(0, 0.7, (H, W, 3))
    save(Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), 'RGB'), name, quality)


THIRDS = [(True, 0.335, 1.5), (True, 0.668, 1.35)]
CROSS = [(True, 0.5, 1.6), (False, 0.5, 1.3)]
TWO = [(47, 552, 17), (47, 1130, 17)]

# Margins may be negative: the sheet then runs off the glass on that side, as most do.
SHEETS = [
    ('old-1', 11, (226, 210, 174), dict(tone=0.6, edge=34, fox=80, folds=CROSS + [(True, 0.25, 0.7)], wrinkles=0.35, damp=[(1.02, 0.93, 0.36, 0.42)], rust=(0.12, 0.035, 0.09), torn=0.8, skew=0.0035)),
    ('old-2', 12, (220, 202, 163), dict(tone=0.72, edge=42, fox=130, folds=THIRDS, wrinkles=0.45, damp=[(0.06, 0.02, 0.40, 0.36)], torn=0.55, skew=-0.004)),
    ('old-3', 15, (229, 214, 181), dict(tone=0.55, edge=28, fox=70, folds=CROSS, wrinkles=0.3, damp=[], rust=(0.86, 0.034, -0.12), torn=0.3, skew=0.002)),
    ('typed-1', 21, (235, 226, 202), dict(tone=0.42, edge=30, fox=26, wrinkles=0.14, rust=(0.10, 0.034, 0.05), holes=TWO, copy=0.25, through=0.020, margin=(15, -8, 4, 5), skew=0.0045)),
    ('typed-2', 22, (231, 222, 197), dict(tone=0.5, edge=34, fox=40, folds=THIRDS[:1], wrinkles=0.16, damp=[(0.98, 0.04, 0.27, 0.3)], holes=TWO, copy=0.2, through=0.024, margin=(12, 8, -9, -6), skew=-0.004)),
    ('typed-3', 24, (238, 230, 209), dict(tone=0.36, edge=24, fox=14, wrinkles=0.10, staple=True, torn=0.12, copy=0.3, through=0.016, margin=(13, 10, -5, 6), skew=0.0025)),
    ('laser-1', 31, (241, 240, 234), dict(tone=0.10, edge=14, wrinkles=0.05, holes=TWO, copy=0.9, through=0.018, margin=(19, -10, 3, 4), skew=0.0055)),
    ('laser-2', 32, (238, 237, 231), dict(tone=0.12, edge=16, wrinkles=0.08, staple=True, copy=1.1, through=0.016, margin=(-8, 7, 4, 15), skew=-0.0035)),
    ('modern-1', 41, (249, 249, 247), dict(tone=0.03, edge=10, wrinkles=0.035, staple=True, bed=232, margin=(9, 3, 4, -6), copy=0.16, through=0.010, skew=0.0015)),
    ('modern-2', 42, (247, 248, 246), dict(tone=0.04, edge=10, wrinkles=0.05, holes=TWO, folds=[(True, 0.5, 0.35)], bed=232, margin=(8, -5, 3, 7), copy=0.22, through=0.012, skew=-0.002)),
    # Inner pages: the same stock without the clip or staple, so that no two sheets in a file match
    ('typed-4', 26, (234, 225, 200), dict(tone=0.45, edge=30, fox=20, wrinkles=0.18, damp=[(0.02, 1.0, 0.22, 0.2)], holes=TWO, copy=0.3, through=0.026, margin=(9, 6, -7, 12), skew=0.003)),
    ('typed-5', 27, (237, 228, 206), dict(tone=0.4, edge=26, fox=30, folds=THIRDS, wrinkles=0.12, turned=215, copy=0.2, through=0.020, margin=(12, 8, -4, 9), skew=-0.003)),
    ('typed-6', 28, (236, 228, 208), dict(tone=0.34, edge=24, fox=12, wrinkles=0.10, turned=190, dogear=150, copy=0.35, through=0.018, margin=(11, -7, 3, 8), skew=0.002)),
    ('typed-7', 29, (233, 224, 199), dict(tone=0.46, edge=32, fox=24, wrinkles=0.14, holes=TWO, dogear=120, copy=0.2, through=0.022, margin=(14, 9, -4, -8), skew=-0.0025)),
    ('laser-3', 33, (240, 239, 233), dict(tone=0.12, edge=15, wrinkles=0.09, holes=TWO, copy=1.2, through=0.020, margin=(12, 5, -9, 7), skew=-0.0045)),
    ('laser-4', 34, (240, 239, 234), dict(tone=0.11, edge=15, wrinkles=0.05, turned=205, copy=0.8, through=0.015, margin=(8, 14, 2, -8), skew=0.003)),
    ('laser-5', 35, (242, 241, 236), dict(tone=0.09, edge=13, wrinkles=0.06, holes=TWO, dogear=170, copy=0.7, through=0.022, margin=(9, -8, -6, 11), skew=0.0015)),
    ('laser-6', 36, (237, 236, 229), dict(tone=0.13, edge=17, wrinkles=0.10, turned=230, dogear=110, copy=1.3, through=0.017, margin=(16, 6, -9, 5), skew=-0.002)),
    ('modern-3', 43, (248, 248, 246), dict(tone=0.03, edge=10, wrinkles=0.05, turned=195, bed=232, margin=(6, 7, -4, 5), copy=0.2, through=0.012, skew=-0.0015)),
    ('modern-4', 44, (248, 248, 247), dict(tone=0.03, edge=10, wrinkles=0.04, holes=TWO, bed=232, margin=(6, 5, -5, 9), copy=0.25, through=0.010, skew=0.002)),
    ('modern-5', 45, (249, 249, 248), dict(tone=0.02, edge=10, wrinkles=0.03, turned=220, dogear=130, bed=232, margin=(7, -6, 3, 4), copy=0.12, through=0.013, skew=0.001)),
]


def small_parts():
    """The reviewer's slip and the staple through it, scanned with the page."""
    import os
    from common import OUT
    rng = np.random.default_rng(77)
    h, w = 420, 1000
    a = 250 + 1.6 * noise(h, w, 300, rng, 2) + 0.8 * noise(h, w, 2, rng) + rng.normal(0, 1.0, (h, w))
    save(Image.fromarray(np.clip(np.stack([a, a, a - 2], -1), 0, 255).astype(np.uint8)), 'slip', 70)
    h, w = 34, 150
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v, u = y - 13 + 0.0009 * (x - w / 2) ** 2, x - w / 2
    bar, sh = smooth(3.1, 1.9, np.abs(v)) * (np.abs(u) < 66), np.exp(-((v - 5) / 3.0) ** 2) * (np.abs(u - 2) < 66) * 0.42
    ends = sum(np.exp(-(np.hypot(u - e, v) / 3.6) ** 2) for e in (-66, 66)) * 0.85
    metal = 112 + 105 * np.exp(-((v + 0.9) / 1.0) ** 2) + 22 * ndi.gaussian_filter1d(rng.standard_normal((h, w)), 9, axis=1)
    alpha = np.clip(np.maximum(bar, np.maximum(sh, ends)), 0, 1)
    c = metal * bar * (1 - ends * 0.8) / np.maximum(alpha, 1e-3)
    Image.fromarray(np.clip(np.stack([c, c, c * 0.97, alpha * 255], -1), 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'marks', 'staple.webp'), 'WEBP', quality=85)


def job(s):
    sheet(s[0], s[1], s[2], **s[3])


if __name__ == '__main__':
    import sys
    from multiprocessing import Pool
    if len(sys.argv) < 2 or 'slip' in sys.argv:
        small_parts()
    todo = [s for s in SHEETS if len(sys.argv) < 2 or s[0].startswith(tuple(sys.argv[1:]))]
    with Pool(3) as pool:
        pool.map(job, todo, chunksize=1)
