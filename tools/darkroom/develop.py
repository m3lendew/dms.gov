"""Turns a clean render into a photograph of its year. Needs numpy only, which Blender includes."""
import numpy as np

GLYPH = {c: r.split() for c, r in {
    '0': '01110 10001 10011 10101 11001 10001 01110', '1': '00100 01100 00100 00100 00100 00100 01110', '2': '01110 10001 00001 00010 00100 01000 11111',
    '3': '11111 00010 00100 00010 00001 10001 01110', '4': '00010 00110 01010 10010 11111 00010 00010', '5': '11111 10000 11110 00001 00001 10001 01110',
    '6': '00110 01000 10000 11110 10001 10001 01110', '7': '11111 00001 00010 00100 01000 01000 01000', '8': '01110 10001 10001 01110 10001 10001 01110',
    '9': '01110 10001 10001 01111 00001 00010 01100', ':': '00000 00100 00100 00000 00100 00100 00000', '-': '00000 00000 00000 11111 00000 00000 00000',
    '/': '00000 00001 00010 00100 01000 10000 00000', ' ': '00000 ' * 7,
    "'": '00100 00100 00000 00000 00000 00000 00000',
    'A': '01110 10001 10001 11111 10001 10001 10001',
    'B': '11110 10001 10001 11110 10001 10001 11110',
    'C': '01110 10001 10000 10000 10000 10001 01110',
    'D': '11110 10001 10001 10001 10001 10001 11110',
    'E': '11111 10000 10000 11110 10000 10000 11111',
    'F': '11111 10000 10000 11110 10000 10000 10000',
    'G': '01110 10001 10000 10111 10001 10001 01111',
    'H': '10001 10001 10001 11111 10001 10001 10001',
    'I': '01110 00100 00100 00100 00100 00100 01110',
    'J': '00111 00010 00010 00010 00010 10010 01100',
    'K': '10001 10010 10100 11000 10100 10010 10001',
    'L': '10000 10000 10000 10000 10000 10000 11111',
    'M': '10001 11011 10101 10101 10001 10001 10001',
    'N': '10001 11001 10101 10011 10001 10001 10001',
    'O': '01110 10001 10001 10001 10001 10001 01110',
    'P': '11110 10001 10001 11110 10000 10000 10000',
    'Q': '01110 10001 10001 10001 10101 10010 01101',
    'R': '11110 10001 10001 11110 10100 10010 10001',
    'S': '01111 10000 10000 01110 00001 00001 11110',
    'T': '11111 00100 00100 00100 00100 00100 00100',
    'U': '10001 10001 10001 10001 10001 10001 01110',
    'V': '10001 10001 10001 10001 10001 01010 00100',
    'W': '10001 10001 10001 10101 10101 11011 10001',
    'X': '10001 10001 01010 00100 01010 10001 10001',
    'Y': '10001 10001 01010 00100 00100 00100 00100',
    'Z': '11111 00001 00010 00100 01000 10000 11111',
    '.': '00000 00000 00000 00000 00000 01100 01100',
    ',': '00000 00000 00000 00000 01100 00100 01000',
    '"': '01010 01010 00000 00000 00000 00000 00000',
    '>': '01000 00100 00010 00001 00010 00100 01000',
    '_': '00000 00000 00000 00000 00000 00000 11111',
}.items()}


def lum(a):
    return a @ np.array([0.2126, 0.7152, 0.0722], np.float32)


def blur(a, s):
    """Gaussian blur by Fourier transform, with the edges mirrored."""
    if s <= 0.05:
        return a
    if a.ndim == 3:
        return np.stack([blur(a[..., i], s) for i in range(a.shape[2])], -1)
    p = int(min(max(4, s * 3), min(a.shape) - 1))
    b = np.pad(a, p, mode='reflect')
    fy, fx = np.fft.fftfreq(b.shape[0])[:, None], np.fft.rfftfreq(b.shape[1])[None]
    r = np.fft.irfft2(np.fft.rfft2(b) * np.exp(-2 * (np.pi * s) ** 2 * (fx * fx + fy * fy)), b.shape)
    return r[p:-p, p:-p].astype(np.float32)


def cloud(h, w, s, rng):
    c = blur(rng.standard_normal((h, w)).astype(np.float32), s)
    return c / (c.std() + 1e-9)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def resize(a, h, w):
    """Bilinear."""
    y, x = np.linspace(0, a.shape[0] - 1, h), np.linspace(0, a.shape[1] - 1, w)
    y0, x0 = np.minimum(y.astype(int), a.shape[0] - 2), np.minimum(x.astype(int), a.shape[1] - 2)
    fy, fx = (y - y0)[:, None, None], (x - x0)[None, :, None]
    return a[y0][:, x0] * (1 - fy) * (1 - fx) + a[y0 + 1][:, x0] * fy * (1 - fx) + a[y0][:, x0 + 1] * (1 - fy) * fx + a[y0 + 1][:, x0 + 1] * fy * fx


def stamp(img, s, x, y, k, color, alpha=1.0):
    for i, c in enumerate(s):
        for r, row in enumerate(GLYPH.get(c, GLYPH[' '])):
            for q, v in enumerate(row):
                if v == '1':
                    yy, xx = int(y + r * k), int(x + (i * 6 + q) * k)
                    img[yy:yy + k, xx:xx + k] = img[yy:yy + k, xx:xx + k] * (1 - alpha) + np.array(color) * alpha
    return img


def shift(a, dx, dy=0):
    return np.roll(a, (dy, dx), (0, 1))


def develop(a, look, seed=1, note='', ev=1.0, shake=None, rough=1.0):
    """a: linear light, (h, w, 3), top row first. Returns 0 to 1, ready to save.
    shake: how far the camera moved during the exposure, in pixels of a print 1500 wide. rough: more grain or noise."""
    rng = np.random.default_rng(seed)
    h, w = a.shape[:2]
    u = w / 1500  # everything is sized for a print 1500 wide
    yy, xx = np.meshgrid(np.linspace(-1, 1, h), np.linspace(-1, 1, w), indexing='ij')
    rad = np.sqrt(xx ** 2 + (yy * h / w) ** 2)
    a = np.nan_to_num(np.clip(a, 0, 60)).astype(np.float32)
    if shake:
        t = np.linspace(-0.5, 0.5, 9)
        a = sum(shift(a, round(2 * u * shake[0] * q), round(2 * u * shake[1] * (q + 0.9 * (q * q - 0.08)))) for q in t) / len(t)
    # Expose for the bright part of the subject, within limits, so that no print is lost
    key = np.percentile(blur(lum(a), 6 * u), 88)
    target, lo, hi = {'glass': (0.42, 0.4, 6), 'bw': (0.40, 0.4, 6), 'color70': (0.40, 0.4, 6), 'print90': (0.42, 0.4, 6), 'cctv': (0.36, 0.4, 5), 'digital': (0.42, 0.4, 5), 'night': (0.22, 0.4, 5), 'film': (0.26, 0.5, 4)}[look]
    a = np.minimum(a * np.clip(target / (key + 1e-6), lo, hi) * ev, 14)  # past this a glint would ring
    curve = lambda v, k=1.0: 1 - np.exp(-1.55 * v * k)
    gamma = lambda v, g=2.2: np.clip(v, 0, 1) ** (1 / g)

    if look == 'glass':  # Orthochromatic plate, 1911: blind to red, soft at the corners, light spreading in the emulsion
        g = a @ np.array([0.10, 0.45, 0.45], np.float32)
        g = g + 0.16 * blur(np.clip(g - 0.6, 0, 4), 22 * u)
        soft = step(0.35, 1.05, rad)
        g = blur(g, 0.8 * u) * (1 - soft) + blur(g, 3.6 * u) * soft
        g = gamma(curve(g)) * (1 - 0.42 * step(0.45, 1.2, rad))
        lo_, hi_ = np.percentile(g, 1), np.percentile(g, 99.5)
        g = np.clip((g - lo_) / max(hi_ - lo_, 0.35), 0, 1) * 0.94
        g = 0.07 + 0.86 * (g + 0.9 * g * (1 - g) * (2 * g - 1))
        g += 0.022 * cloud(h, w, 0.8 * u, rng) + 0.018 * cloud(h, w, 60 * u, rng)
        creep = 0.045 * cloud(h, w, 70 * u, rng) + 0.020 * cloud(h, w, 16 * u, rng) + 0.010 * cloud(h, w, 4 * u, rng)
        silver = step(0.86, 1.05, np.maximum(np.abs(xx), np.abs(yy)) + creep)
        g = g * (1 - 0.42 * silver) + 0.30 * silver * (0.80 + 0.05 * cloud(h, w, 2.2 * u, rng) + 0.07 * cloud(h, w, 30 * u, rng))
        spots = step(3.7, 4.2, cloud(h, w, 1.6 * u, rng))
        g = np.clip(g + spots * 0.4, 0, 1)
        for _ in range(5):  # scratches in the emulsion
            x0, y0, t, ln = rng.uniform(0, w), rng.uniform(0, h), rng.normal(1.45, 0.16), rng.uniform(50, 330) * u
            s = np.arange(int(ln))
            px, py = (x0 + s * np.cos(t)).astype(int), (y0 + s * np.sin(t) + 2 * np.sin(s / 70)).astype(int)
            ok = (px >= 0) & (px < w - 1) & (py >= 0) & (py < h - 1)
            g[py[ok], px[ok]] = np.clip(g[py[ok], px[ok]] + rng.uniform(0.06, 0.22) * np.sin(np.linspace(0.1, 3.0, len(s)))[ok], 0, 1)
        # A corner of the plate is broken away
        cr = step(0.0, 0.012, (xx - 0.80) + (yy - 0.78) * 0.7 + 0.012 * cloud(h, w, 26 * u, rng) - 0.13)
        g = g * (1 - cr) + 0.93 * cr
        return np.clip(np.stack([g * 0.98 + 0.03, g * 0.925 + 0.018, g * 0.80 + 0.005], -1), 0, 1)

    if look == 'bw':  # Press camera with flash, panchromatic film, glossy print
        g = a @ np.array([0.30, 0.45, 0.25], np.float32)
        g = g + 0.10 * blur(np.clip(g - 0.8, 0, 5), 14 * u)
        g = gamma(curve(blur(g, 0.55 * u), 1.05))
        g = np.clip(0.5 + (g - 0.5) * 1.16, 0, 1) * (1 - 0.26 * step(0.5, 1.2, rad))
        g += (0.012 + 0.030 * g * (1 - g)) * cloud(h, w, 0.75 * u, rng)
        g = 0.035 + 0.90 * np.clip(g, 0, 1)
        dust = step(4.0, 4.4, cloud(h, w, 1.1 * u, rng))
        g = np.clip(g + dust * 0.5, 0, 1)
        return np.clip(np.stack([g * 1.0, g * 0.985, g * 0.945], -1), 0, 1)

    if look == 'color70':  # Consumer colour print, faded toward red and yellow
        a = a + 0.11 * blur(np.clip(a - 0.7, 0, 5), 12 * u) * np.array([1.3, 0.8, 0.5])
        a = gamma(curve(blur(a, 0.9 * u)))
        a = a * (1 - 0.32 * step(0.5, 1.2, rad))[..., None]
        m = lum(a)[..., None]
        a = m + (a - m) * 0.98
        a = np.clip(0.5 + (a - 0.5) * 1.12, 0, 1)
        a = np.array([0.078, 0.052, 0.046]) + a * np.array([0.89, 0.85, 0.76])
        a += np.stack([cloud(h, w, 0.9 * u, rng) for _ in range(3)], -1) * 0.014
        return np.clip(a, 0, 1)

    if look == 'print90':  # A flash print from the 1990s, kept in a file: a little warm, blacks gone soft, colour still there
        a = a + 0.09 * blur(np.clip(a - 0.8, 0, 5), 10 * u) * np.array([1.15, 0.9, 0.7])
        a = gamma(curve(blur(a, 0.6 * u), 1.02))
        a = a * (1 - 0.24 * step(0.5, 1.2, rad))[..., None]
        m = lum(a)[..., None]
        a = m + (a - m) * 1.02
        a = np.clip(0.5 + (a - 0.5) * 1.10, 0, 1)
        a = np.array([0.052, 0.043, 0.046]) + a * np.array([0.915, 0.90, 0.855])
        fine = cloud(h, w, 0.7 * u, rng)
        a += (fine[..., None] * 0.010 + np.stack([cloud(h, w, 0.9 * u, rng) for _ in range(3)], -1) * 0.009) * (0.6 + 0.8 * (1 - m))
        specks = step(4.3, 4.6, cloud(h, w, 1.0 * u, rng))
        return np.clip(a + specks[..., None] * 0.35, 0, 1)

    if look == 'film':  # 35 mm motion picture stock, low key: the opening
        a = a + 0.13 * blur(np.clip(a - 0.5, 0, 6), 26 * u) * np.array([1.15, 1.0, 0.85])
        a = np.stack([shift(a[..., 0], max(0, round(0.7 * u))), a[..., 1], shift(a[..., 2], -max(0, round(0.7 * u)))], -1)
        a = gamma(curve(blur(a, 0.5 * u), 0.9), 2.05)
        m = lum(a)[..., None]
        a = m + (a - m) * 0.62
        a = a * np.array([0.98, 1.0, 0.93]) * (1 - 0.45 * step(0.45, 1.15, rad))[..., None]
        a += rough * cloud(h, w, (0.55 + 0.25 * rough) * u, rng)[..., None] * (0.010 + 0.016 * np.clip(1 - 1.6 * lum(a), 0, 1))[..., None] + 0.010
        return np.clip(a, 0, 1)

    if look in ('digital', 'night'):  # Compact camera: smeared shadows, coloured noise, hard flash
        a = np.stack([shift(a[..., 0], max(1, round(1.1 * u))), a[..., 1], shift(a[..., 2], -max(1, round(1.1 * u)))], -1)
        a = a + 0.06 * blur(np.clip(a - 1.0, 0, 6), 9 * u)
        g = gamma(curve(a, 1.05), 2.25)
        weak = step(0.42, 0.05, lum(g))[..., None]
        noise = rough * np.stack([cloud(h, w, 1.3 * u, rng) for _ in range(3)], -1) * (0.015 if look == 'digital' else 0.021)
        grey = cloud(h, w, 0.75 * u, rng)[..., None] * (0.012 if look == 'digital' else 0.020)
        g = blur(g, 0.7 * u) * weak + g * (1 - weak) + (noise + grey) * (0.30 + 0.70 * weak)
        g = g + 0.40 * (g - blur(g, 1.4 * u))
        g = np.clip(0.5 + (g - 0.5) * 1.08, 0, 1)
        g = np.clip(g * np.array([1.0, 1.0, 0.955]) * (1 - 0.2 * step(0.55, 1.2, rad))[..., None], 0, 1)
        if note:
            k = max(2, round(4.4 * u))
            s = blur(stamp(np.zeros((h, w, 3), np.float32), note, w - len(note) * 6 * k - 50 * u, h - 62 * u, k, (1, 1, 1)), 0.6 * u)
            halo = blur(s, 4 * u)
            g = g * (1 - s) + s * np.array([1.0, 0.55, 0.12]) + halo * np.array([0.5, 0.16, 0.02])
        return np.clip(g, 0, 1)

    # cctv: a cheap colour camera at night, recorded small and compressed
    sh, sw = 240, int(240 * w / h) // 8 * 8
    s = resize(gamma(curve(blur(a, 2.2 * u)), 2.1), sh, sw)
    m = lum(s)[..., None]
    s = m * np.array([0.93, 1.0, 0.95]) + (s - m) * 0.22
    s = s + rng.normal(0, 0.024, (sh, sw, 1)) + 0.05 * step(3.2, 4.0, cloud(sh, sw, 0.7, rng))[..., None]
    s = s + 0.5 * (s - blur(s, 1.2))
    # Blocks, as left by the recorder's compression
    bh, bw = sh // 8 * 8, sw
    b = s[:bh].reshape(bh // 8, 8, bw // 8, 8, 3)
    mean = b.mean((1, 3), keepdims=True)
    flat = np.exp(-(b.std((1, 3), keepdims=True) / 0.055) ** 2)
    s[:bh] = (mean * flat * 0.62 + b * (1 - flat * 0.62)).reshape(bh, bw, 3)
    tear = rng.integers(40, sh - 40)
    s[tear:tear + 5] = np.roll(s[tear:tear + 5], int(rng.integers(3, 9)), 1)
    cam, clock = (note + '|').split('|')[:2]
    for t, x in ((cam, 10), (clock, sw - len(clock) * 6 - 10)):
        stamp(s, t, x + 1, 11, 1, (0.02, 0.02, 0.02))
        stamp(s, t, x, 10, 1, (0.88, 0.90, 0.88))
    o = resize(s, h, w)
    o *= (1 - 0.055 * (0.5 + 0.5 * np.cos(np.arange(h) * 2 * np.pi * sh / h)))[:, None, None]
    return np.clip(o * (1 - 0.25 * step(0.5, 1.2, rad))[..., None], 0, 1)
