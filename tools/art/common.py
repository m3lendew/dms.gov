"""Shared helpers for drawing the scanned papers, ink and exhibits."""
import functools
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'public', 'assets', 'paper')
os.makedirs(OUT, exist_ok=True)
FONTS = os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts')

# A4 at 144 dpi, half as large again as the page is shown.
W, H = 1191, 1684


@functools.lru_cache(maxsize=512)
def font(file, size):
    return ImageFont.truetype(os.path.join(FONTS, file), size)


def noise(h, w, cell, rng, octaves=1, fall=0.5, stretch=(1, 1)):
    """Smooth value noise, mean 0, deviation 1. cell is the feature size in pixels."""
    if min(cell * stretch[0], cell * stretch[1]) * fall ** 0 / 2 ** (octaves - 1) >= 12 and h * w > 60000:
        # Large features do not need full resolution.
        small = noise(h // 4 + 2, w // 4 + 2, cell / 4, rng, octaves, fall, stretch)
        big = Image.fromarray(small).resize(((w // 4 + 2) * 4, (h // 4 + 2) * 4), Image.BICUBIC)
        return np.asarray(big)[:h, :w].astype(np.float32)
    out = np.zeros((h, w), np.float32)
    amp = 1.0
    for _ in range(octaves):
        ch, cw = max(1.5, cell * stretch[0]), max(1.5, cell * stretch[1])
        gh, gw = int(h / ch) + 4, int(w / cw) + 4
        g = rng.standard_normal((gh, gw)).astype(np.float32)
        yy = np.arange(h, dtype=np.float32) / ch + 1
        xx = np.arange(w, dtype=np.float32) / cw + 1
        rows = ndi.map_coordinates(g, np.meshgrid(yy, np.arange(gw), indexing='ij'), order=3, mode='nearest')
        out += amp * ndi.map_coordinates(rows, np.meshgrid(np.arange(h), xx, indexing='ij'), order=3, mode='nearest')
        amp *= fall
        cell /= 2
    return (out - out.mean()) / (out.std() + 1e-6)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def save(img, name, quality=62):
    p = os.path.join(OUT, name + '.webp')
    img.save(p, 'WEBP', quality=quality, method=6)
    print(f'{name:24s} {img.width}x{img.height} {os.path.getsize(p) // 1024} KB')


def ink_image(cover, color):
    """RGBA image of one ink from a coverage map between 0 and 1."""
    h, w = cover.shape
    a = np.zeros((h, w, 4), np.uint8)
    a[..., :3] = color
    a[..., 3] = (np.clip(cover, 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(a, 'RGBA')


def warp(a, amount, cell, rng, order=1):
    h, w = a.shape[:2]
    dy = noise(h, w, cell, rng) * amount
    dx = noise(h, w, cell, rng) * amount
    yy, xx = np.meshgrid(np.arange(h), np.arange(w), indexing='ij')
    return ndi.map_coordinates(a, [yy + dy, xx + dx], order=order, mode='constant')
