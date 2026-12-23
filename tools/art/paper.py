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


def blotch(rng, cx, cy, r, rough):
    """Signed distance from the irregular edge of a dried puddle; negative inside."""
    ang = np.arctan2(YY - cy, XX - cx)
    k = np.zeros_like(ang)
    for f in range(2, 9):
        k += np.cos(f * ang + rng.uniform(0, 6.28)) * rng.normal(0, rough / f)
    return np.hypot(YY - cy, XX - cx) - r * (1 + k) - noise(H, W, 38, rng, 3) * r * 0.035


def sheet(name, seed, base, *, tone=0.5, edge=26, fox=0, folds=(), wrinkles=0.0, damp=(), rust=None, holes=(), staple=False,
          torn=0.0, bed=16, margin=(10, 9, 12, 8), skew=0.0, copy=0.0, fibre=5200, quality=60):
    rng = np.random.default_rng(seed)
    base = np.array(base, np.float32)
    height = noise(H, W, 5, rng, 3, 0.6) * 0.16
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

    f = fibres(rng, fibre, 26, 0.05 + 0.03 * tone)
    rgb *= (1 + f[..., None] * np.array([0.9, 1.0, 1.15]))
    rgb *= light[..., None]
    rgb = rgb * (1 - wear[..., None] * 0.35) + np.minimum(base * 1.1, 252)[None, None] * wear[..., None] * 0.35

    for _ in range(fox):
        cx, cy = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.gamma(1.6, 2.4) + 1.2
        x0, x1, y0, y1 = int(max(0, cx - 40)), int(min(W, cx + 40)), int(max(0, cy - 40)), int(min(H, cy + 40))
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
        speck = noise(H, W, 2.2, rng)
        rgb *= 1 - (speck > 3.55)[..., None] * 0.7
        rgb *= 1 - (ndi.gaussian_filter((noise(H, W, 3, rng) > 3.3).astype(np.float32), 0.8) * 1.5)[..., None] * copy
        shade = smooth(0.985, 1.0, XX / W + noise(H, W, 300, rng) * 0.004) * 0.5 + smooth(0.02, 0, XX / W) * 0.45 + smooth(0.012, 0, YY / H) * 0.5
        rgb *= 1 - (shade * copy)[..., None]
        for _ in range(3):
            sx = rng.uniform(0.05, 0.95) * W
            rgb *= 1 - (np.exp(-((XX - sx) / 0.8) ** 2) * smooth(-0.8, 1.2, noise(H, W, 60, rng, 1, stretch=(9, 1))) * 0.22 * copy)[..., None]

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
    bedc = np.array([bed, bed * 0.96, bed * 0.92]) * (1 + (0.12 if bed < 40 else 0.006) * noise(H, W, 3, rng))[..., None]
    shadow = np.exp(np.clip(m, None, 0) / 7.0)
    bedc = bedc * (1 - 0.28 * shadow[..., None]) if bed > 40 else bedc
    rgb = rgb * paper[..., None] + bedc * (1 - paper[..., None])

    if staple:
        sx, sy = 74, 70
        u, v = (XX - sx) * 0.77 + (YY - sy) * -0.64, (XX - sx) * 0.64 + (YY - sy) * 0.77
        bar = smooth(2.1, 1.1, np.abs(v)) * (np.abs(u) < 19)
        sh = np.exp(-((v - 4) / 3.2) ** 2) * (np.abs(u - 1) < 20) * 0.4
        rgb *= 1 - sh[..., None]
        metal = 150 + 70 * np.exp(-((v + 0.7) / 0.8) ** 2) + 12 * fine
        rgb = rgb * (1 - bar[..., None]) + metal[..., None] * bar[..., None]
        for e in (-19, 19):
            rgb *= 1 - (np.exp(-((u - e) ** 2 + v ** 2) / 7) * 0.7)[..., None]

    rgb += rng.normal(0, 1.5, (H, W, 1))
    save(Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), 'RGB'), name, quality)


THIRDS = [(True, 0.335, 1.5), (True, 0.668, 1.35)]
CROSS = [(True, 0.5, 1.6), (False, 0.5, 1.3)]
TWO = [(47, 552, 17), (47, 1130, 17)]

SHEETS = [
    ('old-1', 11, (226, 210, 174), dict(tone=0.6, edge=34, fox=80, folds=CROSS + [(True, 0.25, 0.7)], wrinkles=0.35, damp=[(1.02, 0.93, 0.36, 0.42)], rust=(0.12, 0.035, 0.09), torn=0.8, skew=0.0035)),
    ('old-2', 12, (220, 202, 163), dict(tone=0.72, edge=42, fox=130, folds=THIRDS, wrinkles=0.45, damp=[(0.06, 0.02, 0.40, 0.36)], torn=0.55, skew=-0.004)),
    ('old-3', 15, (229, 214, 181), dict(tone=0.55, edge=28, fox=70, folds=CROSS, wrinkles=0.3, damp=[], rust=(0.86, 0.034, -0.12), torn=0.3, skew=0.002)),
    ('typed-1', 21, (238, 230, 208), dict(tone=0.42, edge=30, fox=34, folds=[], wrinkles=0.16, rust=(0.10, 0.034, 0.05), holes=TWO, skew=0.0025)),
    ('typed-2', 22, (234, 226, 203), dict(tone=0.5, edge=34, fox=52, folds=THIRDS[:1], wrinkles=0.2, damp=[(0.98, 0.04, 0.27, 0.3)], holes=TWO, skew=-0.003)),
    ('typed-3', 24, (240, 233, 214), dict(tone=0.36, edge=24, fox=20, folds=[], wrinkles=0.12, staple=True, torn=0.12, skew=0.0015)),
    ('laser-1', 31, (243, 241, 234), dict(tone=0.13, edge=16, wrinkles=0.1, holes=TWO, copy=0.8, skew=0.0035)),
    ('laser-2', 32, (238, 237, 231), dict(tone=0.16, edge=18, wrinkles=0.16, staple=True, copy=1.0, skew=-0.002)),
    ('modern-1', 41, (249, 249, 246), dict(tone=0.05, edge=12, wrinkles=0.07, staple=True, bed=226, margin=(4, 3, 7, 6), copy=0.18, skew=0.001, fibre=2500)),
    ('modern-2', 42, (247, 247, 244), dict(tone=0.06, edge=12, wrinkles=0.12, holes=TWO, folds=[(True, 0.5, 0.5)], bed=226, margin=(6, 5, 3, 7), copy=0.22, skew=-0.0015, fibre=2500)),
    # Inner pages: the same stock without the clip, so that no two sheets in a file match
    ('typed-4', 26, (237, 229, 206), dict(tone=0.45, edge=30, fox=26, folds=[], wrinkles=0.22, damp=[(0.02, 1.0, 0.22, 0.2)], holes=TWO, skew=0.002)),
    ('typed-5', 27, (239, 231, 211), dict(tone=0.4, edge=26, fox=44, folds=THIRDS, wrinkles=0.18, staple=True, skew=-0.002)),
    ('laser-3', 33, (241, 239, 231), dict(tone=0.15, edge=17, wrinkles=0.2, holes=TWO, copy=1.0, skew=-0.003)),
    ('laser-4', 34, (240, 239, 233), dict(tone=0.14, edge=17, wrinkles=0.1, staple=True, copy=0.7, skew=0.002)),
    ('modern-3', 43, (248, 248, 245), dict(tone=0.05, edge=12, wrinkles=0.14, staple=True, bed=226, margin=(3, 6, 5, 4), copy=0.2, skew=-0.001, fibre=2500)),
    ('modern-4', 44, (248, 248, 246), dict(tone=0.05, edge=12, wrinkles=0.08, holes=TWO, bed=226, margin=(5, 4, 6, 3), copy=0.25, skew=0.0015, fibre=2500)),
]


def job(s):
    sheet(s[0], s[1], s[2], **s[3])


if __name__ == '__main__':
    import sys
    from multiprocessing import Pool
    todo = [s for s in SHEETS if len(sys.argv) < 2 or s[0].startswith(tuple(sys.argv[1:]))]
    with Pool(3) as pool:
        pool.map(job, todo, chunksize=1)
