"""The photographs. Each function builds one scene and returns how it was taken.

blender -b --factory-startup -P tools/darkroom/scenes.py -- [--only ward,tank] [--scale 1] [--samples 512] [--out folder] [--again]
"""
import json
import math
import os
import random
import sys
import tempfile
import time
import traceback
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit
from kit import *  # noqa: F401,F403
from develop import develop

ROOT = os.path.dirname(os.path.dirname(HERE))
PI = math.pi
WARM, COOL = (1, 0.62, 0.28), (0.86, 0.95, 1.0)


# ---------- the building ----------

def diffuser(on, k=0):
    """The plastic panel under a fluorescent fitting: two tubes behind it, dust, and what has died in there."""
    name = f'panel{on:.2f}{k}'
    if name in kit._mats:
        return kit._mats[name]
    from develop import blur, cloud, step
    h, w, rs = 256, 112, np.random.default_rng(40 + k)
    yy, xx = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
    ends = step(0.0, 0.10, np.minimum(yy, 1 - yy)) * 0.55 + 0.45
    a = 0.42 + 0.62 * (np.exp(-((xx - 0.29) / 0.10) ** 2) + np.exp(-((xx - 0.71) / 0.10) ** 2)) * ends
    a *= 0.90 + 0.05 * cloud(h, w, 20, rs)
    dust = np.ones((h, w))
    for _ in range(14):  # they collect at one end
        cy, cx, r = h - 1 - abs(rs.normal(0, 26)), rs.uniform(4, w - 4), rs.uniform(0.7, 1.9)
        dust *= 1 - 0.75 * np.exp(-(((np.mgrid[0:h, 0:w][0] - cy) / r) ** 2 + ((np.mgrid[0:h, 0:w][1] - cx) / r) ** 2))
    a = np.clip(a * dust, 0, 1)[..., None]
    if on:
        return glow(name, (1, 1, 1), 21 * on, picture(name, (a * np.array([0.93, 1.0, 0.88])).astype(np.float32) ** (1 / 2.2)))
    return mat(name, (1, 1, 1), 0.35, image=picture(name, ((0.20 + 0.20 * a) * np.array([1.0, 1.0, 0.92])).astype(np.float32) ** (1 / 2.2)), dirt=0.3, coat=0.3)


def tube_light(x, y, z, on=1.0, along='y', length=1.2):
    """A recessed fluorescent fitting. on=0 is dark."""
    s = (0.56, length) if along == 'y' else (length, 0.56)
    fr = mat('troffer', (0.62, 0.62, 0.58), 0.5, dirt=0.35)
    for sx, sy, dx, dy in ((s[0], 0.036, 0, s[1] / 2 - 0.018), (s[0], 0.036, 0, 0.018 - s[1] / 2), (0.036, s[1], s[0] / 2 - 0.018, 0), (0.036, s[1], 0.018 - s[0] / 2, 0)):
        box((sx, sy, 0.034), (x + dx, y + dy, z - 0.017), fr, bevel=0.004)
    q = quad(0.49, length - 0.07, (x, y, z - 0.012 + 0.0015 * math.sin(x * 7 + y * 5)), diffuser(on, int(abs(x * 3 + y * 7)) % 4), (PI, 0, 0 if along == 'y' else PI / 2))


def shell(x0, x1, y0, y1, h, floor, wall, ceil, lower=None, band=1.1, skirt=True):
    """Four walls, floor and ceiling, seen from inside."""
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    box((w + 0.4, d + 0.4, 0.1), (cx, cy, -0.05), floor, bevel=0)
    if ceil:
        box((w + 0.4, d + 0.4, 0.1), (cx, cy, h + 0.05), ceil, bevel=0)
    wx, wy = wall if isinstance(wall, tuple) else (wall, wall)
    for sx, sy, lx, ly, m in ((0.1, d, x0 - 0.05, cy, wx), (0.1, d, x1 + 0.05, cy, wx), (w, 0.1, cx, y0 - 0.05, wy), (w, 0.1, cx, y1 + 0.05, wy)):
        if m.get('relief'):  # the wall proper stands a little behind its plastered face
            side = 1 if (lx < cx if sx < sy else ly < cy) else -1
            if sx < sy:
                box((sx, sy, h), (lx - side * 0.03, ly, h / 2), m, bevel=0)
                kit.grid(d, h, (cx - side * w / 2, cy, h / 2), m, (PI / 2, 0, side * PI / 2))
            else:
                box((sx + 0.1, sy, h), (lx, ly - side * 0.03, h / 2), m, bevel=0)
                kit.grid(w, h, (cx, cy - side * d / 2, h / 2), m, (PI / 2, 0, PI if side > 0 else 0))
        else:
            box((sx, sy, h), (lx, ly, h / 2), m, bevel=0)
    sk = mat('skirting', (0.035, 0.03, 0.028), 0.4, dirt=0.4)
    for x, s in ((x0, 1), (x1, -1)):
        if skirt:
            box((0.012, d, 0.10), (x + 0.006 * s, cy, 0.05), sk, bevel=0.002)
        if lower:
            box((0.004, d, band), (x + 0.002 * s, cy, band / 2), lower, bevel=0)
            box((0.007, d, 0.03), (x + 0.0035 * s, cy, band), sk, bevel=0)
    if skirt:
        for y, s in ((y0, 1), (y1, -1)):
            box((w, 0.012, 0.10), (cx, y + 0.006 * s, 0.05), sk, bevel=0.002)


def lino(c=(0.30, 0.29, 0.24), c2=(0.25, 0.245, 0.205), rough=0.26):
    return mat(f'lino{c}', c, rough, tile=(0.305, 0.305), groutw=0.0025, grout=(0.09, 0.085, 0.07), c2=c2, dirt=0.5, dirtc=(0.07, 0.06, 0.045), dscale=0.9, coat=0.25)


def acoustic():
    return mat('acoustic', (0.60, 0.60, 0.55), 0.9, tile=(0.61, 0.61), groutw=0.022, grout=(0.33, 0.33, 0.30), bump=0.7, bscale=150, dirt=0.45, dirtc=(0.36, 0.29, 0.18), dscale=0.6)


def ceiling_life(x0, x1, y0, y1, h, n=6, seed=3, vents=1):
    """What a tiled ceiling collects: tiles that have been wet, one that has slipped, grilles, a smoke head."""
    rs = random.Random(seed)
    g = 0.61
    cells = [(i, j) for i in range(math.ceil(x0 / g), math.floor(x1 / g)) for j in range(math.ceil(y0 / g), math.floor(y1 / g))]
    rs.shuffle(cells)
    from develop import blur, cloud, step
    for k, (i, j) in enumerate(cells[:n]):
        x, y = (i + 0.5) * g, (j + 0.5) * g
        name = f'wettile{k % 4}'
        if name not in kit._mats:  # a brown ring, darker at its edge
            r = np.random.default_rng(60 + k)
            yy, xx = np.mgrid[0:200, 0:200] / 200
            d = np.hypot(xx - r.uniform(0.2, 0.8), yy - r.uniform(0.2, 0.8)) / r.uniform(0.30, 0.55) + 0.07 * cloud(200, 200, 14, r) + 0.02 * cloud(200, 200, 3, r)
            wet = step(1.0, 0.93, d) * 0.30 + np.exp(-((d - 0.96) / 0.035) ** 2) * 0.55 + np.exp(-((d - 0.70) / 0.05) ** 2) * 0.18
            a = np.array([0.58, 0.58, 0.53]) * (1 - wet[..., None]) + np.array([0.27, 0.17, 0.075]) * wet[..., None]
            a *= 1 - 0.10 * (r.random((200, 200, 1)) > 0.93)
            picture(name, a.astype(np.float32) ** (1 / 2.2))
            mat(name, (1, 1, 1), 0.9, image=bpy.data.images[name], bump=0.7, bscale=150, dirt=0.1)
        quad(0.585, 0.585, (x, y, h - 0.004), kit._mats[name], (PI, rs.uniform(-0.004, 0.012), rs.randrange(4) * PI / 2))
    fr = mat('grille', (0.50, 0.50, 0.46), 0.45, dirt=0.5, dirtc=(0.12, 0.11, 0.09), dscale=14)
    for i, j in cells[n:n + vents]:
        x, y = (i + 0.5) * g, (j + 0.5) * g
        box((0.58, 0.58, 0.012), (x, y, h - 0.008), fr, bevel=0.003)
        quad(0.50, 0.50, (x, y, h - 0.0145), mat('ductdark', (0.012, 0.012, 0.011), 0.9), (PI, 0, 0))
        for q in range(9):
            box((0.50, 0.040, 0.0015), (x, y - 0.22 + q * 0.055, h - 0.020), fr, (0.7, 0, 0), 0)


def socket(loc, rot=0.0, kind='socket'):
    """A wall plate facing -Y before rotation: socket, switch, or blank."""
    e = group(loc, rot)
    pl = mat('wallplate', (0.52, 0.50, 0.42), 0.35, dirt=0.45, dirtc=(0.20, 0.17, 0.11), dscale=30)
    dk = mat('slot', (0.01, 0.01, 0.01), 0.6)
    box((0.070, 0.006, 0.115), (0, -0.003, 0), pl, bevel=0.0025, parent=e)
    if kind == 'socket':
        for z in (-0.026, 0.026):
            box((0.034, 0.003, 0.028), (0, -0.007, z), pl, bevel=0.0014, parent=e)
            for x in (-0.0065, 0.0065):
                box((0.0022, 0.001, 0.009), (x, -0.0087, z + 0.003), dk, parent=e, bevel=0)
            cyl(0.0026, 0.001, (0, -0.0087, z - 0.007), dk, (PI / 2, 0, 0), parent=e, n=10)
    elif kind == 'switch':
        box((0.011, 0.014, 0.024), (0, -0.010, 0.004), pl, (0.35, 0, 0), 0.002, e)
    for z in (0.0,) if kind == 'socket' else (-0.03, 0.03):
        cyl(0.003, 0.002, (0, -0.0068, z), steel(0.5), (PI / 2, 0, 0), parent=e, n=10)
    return e


def notice(loc, rot, lines, w=0.216, h=0.279, size=0.022, c=(0.70, 0.69, 0.62), ink=(0.03, 0.03, 0.03), font='gothic', tape_=True, tilt=0.0):
    """A sheet with large print, fixed to a wall; faces -Y before rotation."""
    e = group(loc, rot)
    paper((0, -0.003, 0), (PI / 2, tilt, 0), w, h, mat(f'noticepaper{c}', c, 0.8, dirt=0.25, dirtc=[v * 0.7 for v in c], dscale=8), 0.006).parent = e
    text(lines, size, (0, -0.0062, 0), mat(f'noticeink{ink}', ink, 0.7, dirt=0), (PI / 2, tilt, 0), 0.00005, parent=e, font=font)
    if tape_:
        t = mat('sellotape', (0.55, 0.50, 0.34), 0.25, coat=0.5)
        for x in (-w / 2, w / 2):
            box((0.045, 0.0006, 0.016), (x * 0.92, -0.0062, h / 2 * 0.96), t, (0, 0.7 if x < 0 else -0.7, 0), 0, e)
    return e


def scuffs(n, x, y0, y1, z0, z1, m, side=1, seed=8, long=0.35):
    """Marks left on a side wall by trolleys and shoes."""
    rs = random.Random(seed)
    for _ in range(n):
        y, z, l = rs.uniform(y0, y1), z0 + (z1 - z0) * rs.random() ** 1.8, rs.uniform(0.03, long)
        tube([(x, y, z), (x, y + l * 0.5, z + rs.uniform(-0.012, 0.012)), (x, y + l, z + rs.uniform(-0.03, 0.03))], rs.uniform(0.0006, 0.0022), m, taper=[0.2, 1, 0.1])


def corridor(lit, length=60.0, w=2.3, h=2.55, start=-3.0, step=4.0):
    """Corridor 4-W. lit(i) gives the brightness of fitting i, counted from the viewer."""
    wall = mat('corridorwall', (0.50, 0.49, 0.41), 0.62, bump=0.35, bscale=110, dirt=0.35, dirtc=(0.25, 0.22, 0.15), dscale=0.7)
    lower = mat('dado', (0.115, 0.15, 0.125), 0.34, bump=0.12, bscale=90, dirt=0.45, dirtc=(0.045, 0.05, 0.04), dscale=1.1, low=0.3, coat=0.2)
    shell(-w / 2, w / 2, start, start + length, h, lino(), wall, acoustic(), lower, 1.15)
    ceiling_life(-w / 2, w / 2, start, start + length, h, 15, 5, 5)
    i, y = 0, start + 3.0
    while y < start + length - 1:
        tube_light(0, y, h, lit(i))
        i, y = i + 1, y + step
    end = start + length
    door((0, end - 0.03, 0), 0, 1.0, 2.1, (0.17, 0.13, 0.09))
    rail = mat('rail', (0.10, 0.06, 0.035), 0.35, brush=(60, 3, 60), dirt=0.3, coat=0.3)
    iron = steel(0.4)
    for s in (-1, 1):
        k, y = 0, start + 0.4
        while y < end - 1:  # lengths of rail that do not quite meet, on brackets
            ln = 3.62
            box((0.028, ln - 0.006, 0.14), (s * (w / 2 - 0.050), y + ln / 2, 0.92 + R.uniform(-0.003, 0.003)), rail, (R.uniform(-0.0008, 0.0008), 0, 0), bevel=0.010, seg=3)
            for u in (0.4, 1.8, 3.2):
                box((0.036, 0.03, 0.05), (s * (w / 2 - 0.018), y + u, 0.915), iron)
                cyl(0.006, 0.004, (s * (w / 2 - 0.0655), y + u, 0.92), iron, (0, PI / 2, 0), n=12)
            k, y = k + 1, y + ln
    # Services along the top of the wall
    con = mat('conduit', (0.42, 0.42, 0.39), 0.5, dirt=0.5)
    tube([(-w / 2 + 0.05, start, h - 0.07), (-w / 2 + 0.05, end, h - 0.07)], 0.021, con, False)
    tube([(-w / 2 + 0.035, start, h - 0.125), (-w / 2 + 0.035, end, h - 0.13)], 0.009, mat('cablegrey', (0.20, 0.20, 0.19), 0.6), False)
    y = start + 1.0
    while y < end:
        box((0.05, 0.018, 0.10), (-w / 2 + 0.028, y, h - 0.085), iron)
        y += 1.9
    for y in (3.9, 16.7, 30.1):
        box((0.06, 0.13, 0.13), (-w / 2 + 0.035, y, h - 0.09), con)
        tube([(-w / 2 + 0.02, y, h - 0.15), (-w / 2 + 0.02, y, 1.36)], 0.010, con, False)
        socket((-w / 2, y, 1.32), PI / 2, 'switch')
    for y in (7.3, 23.0, 41.0):
        box((0.035, 0.3, 0.4), (w / 2 - 0.02, y, 1.55), mat('panel', (0.36, 0.36, 0.33), 0.45, 0.3, dirt=0.4))
        box((0.006, 0.27, 0.37), (w / 2 - 0.040, y, 1.55), mat('panel', (0.36, 0.36, 0.33), 0.45, 0.3, dirt=0.4), bevel=0.002)
        cyl(0.009, 0.008, (w / 2 - 0.046, y + 0.10, 1.55), iron, (0, PI / 2, 0), n=14)
    for s, y in ((1, 2.1), (-1, 9.4), (1, 17.5), (-1, 26.0)):
        socket((s * (w / 2 - 0.004), y, 0.33), -s * PI / 2)
    # An extinguisher on its hook, a call point, a sign over it, a notice board
    e = prop('korean_fire_extinguisher_01', (-w / 2 + 0.115, 5.2, 0.62), PI / 2 + 0.2, 0.60, above=0.075)
    if e:
        box((0.012, 0.10, 0.20), (-w / 2 + 0.008, 5.2, 1.06), iron)
    if not prop('fire_alarm', (-w / 2 + 0.018, 6.1, 1.33), PI / 2):
        box((0.04, 0.10, 0.13), (-w / 2 + 0.02, 6.1, 1.4), mat('extinguisher', (0.30, 0.015, 0.012), 0.3))
    notice((-w / 2 + 0.004, 5.2, 1.66), PI / 2, 'FIRE\nEXTINGUISHER', 0.20, 0.14, 0.022, (0.50, 0.035, 0.025), (0.75, 0.74, 0.70), 'bold', False)
    box((0.02, 1.2, 0.8), (w / 2 - 0.012, 11.0, 1.62), mat('cork', (0.27, 0.17, 0.085), 0.95, bump=1, bscale=130, dirt=0.3))
    for y in (10.39, 11.61):
        box((0.028, 0.03, 0.84), (w / 2 - 0.014, y, 1.62), rail)
    for z in (1.21, 2.03):
        box((0.028, 1.25, 0.03), (w / 2 - 0.014, 11.0, z), rail)
    for k in range(9):
        paper((w / 2 - 0.026 - 0.0004 * k, 10.55 + (k % 4) * 0.27 + R.uniform(-0.04, 0.04), 1.80 - (k // 4) * 0.27 + R.uniform(-0.03, 0.03)), (PI / 2, R.uniform(-0.07, 0.07), -PI / 2), curl=0.03, m=typed(k % 6, [(0.72, 0.71, 0.66), (0.66, 0.60, 0.36), (0.72, 0.71, 0.66), (0.50, 0.62, 0.62)][k % 4]))
    notice((w / 2 - 0.004, 0.55, 1.60), -PI / 2, 'NO\nTHROUGH\nACCESS', 0.216, 0.279, 0.036, tilt=0.02)
    # Trolley marks, and tape left where something used to be
    dark, pale = mat('scuffdark', (0.020, 0.021, 0.018), 0.6, dirt=0), mat('scuffpale', (0.36, 0.37, 0.32), 0.6, dirt=0)
    for s in (-1, 1):
        scuffs(46, s * (w / 2 - 0.0045), start, start + 26, 0.12, 0.80, dark, s, 11 + s)
        scuffs(26, s * (w / 2 - 0.0045), start, start + 26, 0.30, 0.86, pale, s, 21 + s)
        scuffs(16, s * (w / 2 - 0.0005), start, start + 26, 1.22, 1.75, mat('scuffwall', (0.26, 0.24, 0.19), 0.7, dirt=0), s, 31 + s, 0.16)
    # Something has stood in the damp by the left wall
    return h


# ---------- the opening ----------

def opening(n):
    lights = {0: 15, 1: 6, 2: 4, 3: 2, 4: 1, 5: 0}[n]
    corridor(lambda i: 0.0 if i >= lights else (0.42 if i == lights - 1 and n else 0.85), start=-3.0)
    if n == 2:
        human('watcher', (0.10, 17.6, 0))
        area((0.25, 16.2, 2.5), (0.10, 17.6, 1.35), 0.5, 7.0, (0.86, 0.96, 0.80), 1.0)  # what still comes down the passage
    if n == 3:
        human('watcher', (-0.10, 9.3, 0), tuck=0.05)
        area((0.10, 7.9, 2.5), (-0.10, 9.3, 1.35), 0.5, 2.6, (0.86, 0.96, 0.80), 1.0)
    if n == 4:
        human('watcher', (0.05, 4.35, 0), tuck=0.10)
    if n == 5:
        human('watcher', (0.0, 0.98, -0.13), tuck=0.15, tilt=0.05)
        # One dying tube, beside and above him: most of the face is in its own shadow. The lens is still set for
        # the far end of the passage, so he is too near to be sharp.
        area((0.62, 0.86, 2.30), (0, 0.94, 1.66), 0.16, 4.2, (0.86, 0.96, 0.80), 0.5)
        area((-1.05, 1.5, 1.95), (0, 0.98, 1.62), 0.7, 0.30, (0.72, 0.95, 0.86))
        camera((0.0, 0.10, 1.66), (0.0, 0.92, 1.675), 42, 9, 9.0, 0.02)
        return dict(look='film', size=(1920, 1080), seed=20 + n, ev=0.50, rough=1.6)
    camera((0.18, -2.4, 1.52), (0.0, 14, 1.36), 27, 4, 9, 0.006)
    return dict(look='film', size=(1920, 1080), seed=20 + n)


for _n in range(6):
    globals()[f'opening_{_n}'] = (lambda k: lambda: opening(k))(_n)


# ---------- Corridor 4-W ----------

def cctv_corridor(figures, clock):
    corridor(lambda i: 0.75 if i % 5 != 3 else 0.0, start=-8.0)
    for i in range(figures):
        human('orderly' if i == 0 else 'second', (-0.02 - i * 0.36, 10.4 - i * 0.80, 0), PI + (0.03 if i else 0), tuck=0.16 if i == 0 else 0.0)
    camera((0.82, -0.6, 2.38), (-0.15, 8.2, 0.85), 22, 11, 7, -0.02)
    return dict(look='cctv', size=(1280, 960), note='CAM 4-W|' + clock, seed=6)


def corridor_empty():
    return cctv_corridor(0, '03/15/17 06:45:02')


def corridor_one():
    return cctv_corridor(1, '03/12/17 23:06:14')


def corridor_two():
    return cctv_corridor(2, '03/13/17 09:41:50')


def barrier(a, b, sag=0.13, wide=0.075):
    """Printed plastic tape between two points: it hangs, twists and creases, and its ends are wound round the rail."""
    n, m = 160, 6
    a, b = np.array(a), np.array(b)
    from develop import cloud
    rs = np.random.default_rng(5)
    c1, c2 = cloud(n, n, 5, rs)[n // 2], cloud(n, n, 16, rs)[n // 2]
    v = []
    for i in range(n):
        t = i / (n - 1)
        p = a + (b - a) * t - np.array([0, 0, sag * 4 * t * (1 - t)])
        turn = 0.25 * math.sin(t * 5.1 + 0.4) + 1.5 * math.exp(-((t - 0.70) / 0.05) ** 2) + 0.05 * c2[i]
        for j in range(m):
            s = (j / (m - 1) - 0.5) * wide
            v.append(tuple(p + np.array([0, math.sin(turn) * s + 0.0022 * c1[i] * math.cos(j * 1.3), math.cos(turn) * s])))
    f = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(n - 1) for j in range(m - 1)]
    me = bpy.data.meshes.new('barrier')
    me.from_pydata(v, [], f)
    uv = me.uv_layers.new()
    for lp in me.loops:
        uv.data[lp.index].uv = ((lp.vertex_index // m) / (n - 1), (lp.vertex_index % m) / (m - 1))
    im = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prints', 'barrier.png'), check_existing=True)
    me.materials.append(mat('scenetapeprint', (1, 1, 1), 0.30, image=im, dirt=0.15, coat=0.3))
    for q in me.polygons:
        q.use_smooth = True
    o = bpy.data.objects.new('barrier', me)
    bpy.context.scene.collection.objects.link(o)
    return o


def corridor_far():
    corridor(lambda i: 0.012 if i != 9 else 0.8, start=-3.0)
    human('watcher', (0.05, 34.4, 0))
    tape = mat('scenetape', (0.75, 0.55, 0.03), 0.5, dirt=0.2)
    barrier((-1.10, 3.4, 1.02), (1.10, 3.52, 0.97))
    box((0.24, 0.24, 0.002), (-0.55, 2.3, 0.001), mat('marker', (0.80, 0.62, 0.05), 0.5, dirt=0.2), (0, 0, 0.3), 0)
    camera((0.25, -2.3, 1.58), (0, 20, 1.22), 46, 4, 8, flash=42)
    return dict(look='night', note="10-14 '09", seed=9)


# ---------- Ward 4B ----------

def ward():
    sky(0.02, 0.025, 0.04, 0.4)
    wall = mat('wardwall', (0.52, 0.53, 0.46), 0.55, bump=0.3, bscale=80, dirt=0.45, dirtc=(0.26, 0.21, 0.13), dscale=0.7)
    lower = mat('wardtile', (0.42, 0.47, 0.40), 0.18, tile=(0.152, 0.152), proj='yz', groutw=0.005, grout=(0.16, 0.15, 0.12), dirt=0.45, dirtc=(0.14, 0.11, 0.07), low=0.35, coat=0.6)
    shell(-3.6, 3.6, -1.5, 21, 3.5, lino((0.20, 0.17, 0.14), (0.17, 0.145, 0.12), 0.22), wall, mat('plaster', (0.55, 0.54, 0.48), 0.9, bump=0.4, bscale=30, dirt=0.6, dirtc=(0.30, 0.21, 0.11), dscale=0.5), lower, 1.5)
    spots = [(-1, 0), (1, 0), (-1, 1), (1, 1), (-1, 2), (1, 2), (-1, 3), (1, 3), (-1, 4), (1, 4), (-1, 5)]
    for n, (s, k) in enumerate(spots, 1):
        used = n in (2, 5, 7, 11)
        bed((s * 2.42, 2.4 + k * 2.9, 0), -s * PI / 2, True, True, dent=0.035 if used else 0.0)
        box((0.40, 0.36, 0.62), (s * 3.32, 2.4 + k * 2.9 + 0.86, 0.33), mat('locker', (0.45, 0.46, 0.41), 0.4, dirt=0.5))
        text(str(n), 0.16, (s * 3.592, 2.4 + k * 2.9, 1.86), mat('bednumber', (0.05, 0.05, 0.05), 0.6), (PI / 2, 0, -s * PI / 2))
    iron = steel(0.35)
    for k in range(6):
        for s in (-1, 1):
            y = 2.4 + k * 2.9 + 1.45
            box((0.05, 1.1, 1.5), (s * 3.6, y, 2.3), mat('blackglass', (0.004, 0.004, 0.006), 0.05, dirt=0.1, coat=1), bevel=0)
            for b in range(-2, 3):
                tube([(s * 3.55, y + b * 0.22, 1.55), (s * 3.55, y + b * 0.22, 3.05)], 0.009, iron, False)
    enamel = mat('enamel', (0.05, 0.11, 0.08), 0.3, dirt=0.3, coat=0.4)
    for k in range(5):
        y = 3.0 + k * 3.8
        tube([(0, y, 3.5), (0, y, 2.82)], 0.006, iron, False)
        lathe([(0.02, 0.16), (0.045, 0.13), (0.20, 0.02), (0.205, 0.0), (0.195, 0.004), (0.04, 0.11)], (0, y, 2.68), enamel)
        ball(0.035, (0, y, 2.72), glow('bulb', (1, 0.75, 0.42), 14 if k in (1, 4) else 0.0))
    # The desk the picture was taken from
    box((1.3, 0.6, 0.04), (-0.5, -0.45, 0.76), mat('desk', (0.14, 0.075, 0.04), 0.35, brush=(3, 40, 40), dirt=0.35, coat=0.3))
    paper((-0.35, -0.35, 0.785), (0, 0, 0.16), curl=0.006)
    paper((-0.75, -0.42, 0.784), (0, 0, -0.1), curl=0.004)
    tube([(-0.28, -0.30, 0.79), (-0.18, -0.42, 0.79)], 0.004, mat('pen', (0.02, 0.02, 0.05), 0.2), False)
    # Four spools' worth of thread from the dressings cart
    e = group((0.95, 1.1, 0), 0.25)
    for z in (0.35, 0.82):
        box((0.75, 0.45, 0.02), (0, 0, z), steel(0.6), parent=e)
    for x in (-0.35, 0.35):
        for y in (-0.2, 0.2):
            tube([(x, y, 0.05), (x, y, 0.95)], 0.010, steel(0.6), False, e)
    lathe([(0.11, 0), (0.13, 0.05), (0.135, 0.05), (0.115, -0.003)], (0.12, 0, 0.836), mat('kidney', (0.70, 0.70, 0.66), 0.2, coat=0.8), scale=(1.4, 0.8, 1), parent=e)
    for k in range(3):
        cyl(0.014, 0.035, (-0.22 + k * 0.05, 0.05, 0.85), mat('silk', (0.01, 0.01, 0.012), 0.6), parent=e)
    camera((0.15, -1.25, 1.62), (0.0, 7.5, 0.72), 24, 8, 4.5, 0.008, 150, flash_at=(0.24, 0.10))
    return dict(look='bw', seed=71)


# ---------- the canteen ----------

def canteen():
    wall = mat('canteenwall', (0.47, 0.42, 0.30), 0.6, bump=0.25, bscale=90, dirt=0.4, dscale=0.8)
    shell(-9.5, 9.5, -2.5, 27, 2.75, lino((0.33, 0.29, 0.21), (0.27, 0.235, 0.17)), wall, acoustic(), mat('canteentile', (0.36, 0.20, 0.11), 0.25, tile=(0.2, 0.1), proj='yz', offset=0.5, groutw=0.006, dirt=0.4, coat=0.4), 1.2)
    top, trim = mat('formica', (0.50, 0.47, 0.38), 0.3, dirt=0.3, dirtc=(0.25, 0.19, 0.1), dscale=2.5, coat=0.3), steel(0.5)
    china = mat('china', (0.72, 0.71, 0.65), 0.12, dirt=0.12, coat=0.9)
    white, yolk = mat('eggwhite', (0.72, 0.69, 0.60), 0.28, bump=0.3, bscale=70, dirt=0.35, dirtc=(0.35, 0.22, 0.09), dscale=14, coat=0.5), mat('yolk', (0.70, 0.30, 0.02), 0.16, dirt=0.15, dscale=20, coat=0.8)
    bread, coffee = mat('bread', (0.52, 0.34, 0.16), 0.95, bump=1, bscale=190, dirt=0.4, dscale=16), mat('coffee', (0.012, 0.006, 0.003), 0.04, dirt=0, coat=1)
    place = group((0, 0, -50))
    lathe([(0.001, 0.004), (0.075, 0.004), (0.118, 0.018), (0.121, 0.017), (0.08, 0.0), (0.001, 0.0)], (0, 0, 0), china, n=48, parent=place)
    for dx, dy in ((-0.028, 0.016), (0.030, -0.012)):
        ball(0.040, (dx, dy, 0.008), white, (1.0, 0.86, 0.13), parent=place, rot=(0, 0, dx * 30))
        ball(0.014, (dx, dy, 0.013), yolk, (1, 1, 0.6), parent=place)
    for i in range(2):
        box((0.095, 0.088, 0.012), (0.148 + i * 0.012, 0.03 - i * 0.02, 0.012 + i * 0.013), bread, (0.05 * i, 0.10, 0.2 + i * 0.25), 0.005, place)
    lathe([(0.028, 0.0), (0.036, 0.02), (0.040, 0.078), (0.0365, 0.078), (0.033, 0.02), (0.001, 0.012)], (-0.155, 0.075, 0), china, n=32, parent=place)
    lathe([(0.001, 0.066), (0.0385, 0.066)], (-0.155, 0.075, 0), coffee, n=32, parent=place)
    for x, wd in ((-0.145, 0.018), (0.232, 0.014)):
        box((wd, 0.17, 0.002), (x, -0.035, 0.003), steel(0.7), bevel=0.0008, parent=place)
    n, seat_at = 0, None
    for t in range(11):
        x = -7.6 + t * 1.52
        for yb in range(12):
            box((0.76, 1.95, 0.03), (x, 0.4 + yb * 1.98, 0.735), top, bevel=0.006)
            for dy in (-0.8, 0.8):
                tube([(x, 0.4 + yb * 1.98 + dy, 0), (x, 0.4 + yb * 1.98 + dy, 0.72)], 0.022, trim, False)
        for k in range(38):
            if n >= 412:
                break
            s = -1 if k % 2 else 1
            y = -0.25 + (k // 2) * 1.235
            clone(place, (x + s * 0.23, y + R.uniform(-0.01, 0.01), 0.752), s * PI / 2 + R.uniform(-0.05, 0.05))
            n += 1
            if 3 <= t <= 7 or k % 3 == 0:
                g = group((x + s * 0.62, y, 0), s * PI / 2 + R.uniform(-0.05, 0.05))
                if 'canteenchair' not in kit._meshes:
                    kit._meshes['canteenchair'] = plain_chair((0, 0, -60), 0, (0.24, 0.06, 0.03))
                c = clone(kit._meshes['canteenchair'], g.location, g.rotation_euler[2])
    for i in range(6):
        for j in (-1, 0, 1):
            tube_light(j * 5.2, 1.2 + i * 4.4, 2.75, 0.55 if (i, j) in ((0, 0), (0, 1), (1, -1), (2, 0)) else 0.05)
    camera((0.02, -1.95, 1.46), (0.3, 9.0, 0.62), 24, 9, 3.4, 0.0, 95, flash_at=(0.02, 0.12))
    return dict(look='color70', seed=87)


# ---------- Ashwood ----------

def clapboard(name, c, proj):
    return mat(name + proj, c, 0.85, tile=(3.2, 0.14), proj=proj, offset=0.37, groutw=0.014, grout=(0.02, 0.018, 0.015), brush=(4, 4, 90), bump=0.6, dirt=0.5, dirtc=(0.10, 0.085, 0.065), dscale=1.2, low=0.6)


def sash(loc, rot, m_lit, w=0.8, h=1.35, shade=None):
    e = group(loc, rot)
    fr = mat('sash', (0.42, 0.40, 0.34), 0.7, dirt=0.5, bump=0.3)
    quad(w, h, (0, -0.012, 0), m_lit, (PI / 2, 0, 0), parent=e)
    for x in (-w / 2, 0, w / 2):
        box((0.035 if x == 0 else 0.09, 0.05, h + 0.1), (x, -0.035, 0), fr, parent=e)
    for z in (-h / 2, 0, h / 2):
        box((w + 0.1, 0.055, 0.045 if z == 0 else 0.10), (0, -0.036, z), fr, parent=e)
    if shade:  # someone standing inside, near the glass
        ball(0.105, (shade, -0.016, 0.13), mat('shade', (0.004, 0.003, 0.002), 1.0, dirt=0), (0.82, 0.03, 1.15), parent=e)
        ball(0.23, (shade, -0.016, -0.34), mat('shade', (0.004, 0.003, 0.002), 1.0, dirt=0), (1.0, 0.012, 1.45), parent=e)
    return e


def lamp_pane(name, k=1.0):
    """Lamplight on a curtain."""
    h, w = 128, 80
    yy, xx = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
    a = np.exp(-(((xx - 0.42) / 0.45) ** 2 + ((yy - 0.62) / 0.42) ** 2)) * (0.75 + 0.25 * np.sin(xx * 46 + np.sin(yy * 5)))
    return glow(name, (1, 0.6, 0.25), 1.5 * k, picture(name, np.stack([a, a * 0.74, a * 0.46], -1).astype(np.float32)))


def house(x, y, side, c, w=6.2, d=7.0, h=5.4, shade=True):
    e_wall = clapboard(f'boards{c}', c, 'yz')
    f_wall = clapboard(f'boards{c}', c, 'xz')
    front = x + side * 0  # wall facing the street
    cx = x - side * d / 2
    for sx, lx in ((0.12, x), (0.12, x - side * d)):
        box((sx, w, h), (lx, y, h / 2), e_wall, bevel=0)
    for ly in (y - w / 2, y + w / 2):
        box((d, 0.12, h), (cx, ly, h / 2), f_wall, bevel=0)
    roof = mat('shingle', (0.055, 0.05, 0.045), 0.95, tile=(0.24, 0.16), proj='yz', offset=0.5, groutw=0.02, bump=0.8, dirt=0.4)
    for s in (-1, 1):
        box((d + 0.9, w * 0.66, 0.10), (cx, y + s * w * 0.27, h + w * 0.17), roof, (s * -0.62, 0, 0), 0)
    gab = [(x + side * 0.0, y - w / 2, h), (x, y + w / 2, h), (x, y, h + w * 0.36)]
    obj(kit._mesh('gable', gab, [(0, 1, 2)]), e_wall)
    lit = lamp_pane('pane1', 2.6)
    for dy in (-1.75, 1.75):
        for z in (1.65, 4.1):
            sash((x + side * 0.075, y + dy, z), side * PI / 2, lit, shade=R.uniform(-0.12, 0.12) if shade else None)
    door((x + side * 0.06, y, 0.30), side * PI / 2, 0.95, 2.1, (0.09, 0.06, 0.04), False)
    post = mat('porchpost', (0.40, 0.38, 0.32), 0.75, dirt=0.5, bump=0.3)
    box((1.7, w * 0.8, 0.26), (x + side * 0.88, y, 0.15), mat('porchfloor', (0.16, 0.13, 0.10), 0.85, tile=(0.12, 4), proj='yx', groutw=0.012, dirt=0.4))
    box((1.95, w * 0.86, 0.07), (x + side * 0.92, y, 2.78), roof, (0, side * 0.13, 0))
    for dy in (-w * 0.38, -w * 0.13, w * 0.13, w * 0.38):
        box((0.10, 0.10, 2.4), (x + side * 1.62, y + dy, 1.5), post)
    cb = mat('chimney', (0.16, 0.07, 0.05), 0.9, tile=(0.21, 0.07), proj='yz', offset=0.5, groutw=0.012, dirt=0.5)
    box((0.6, 0.6, 1.7), (cx, y + 0.5, h + w * 0.36), cb, bevel=0)


def mud(name='mud', c=(0.10, 0.075, 0.05), size=(60, 160), at=(0, 60), rough=0.72, amp=0.05):
    m = mat(name, c, rough, bump=1.0, bscale=16, dirt=0.5, dscale=0.5, wet=0.7)
    o = quad(size[0], size[1], (at[0], at[1], 0), m, sub=180)
    for v in o.data.vertices:
        x, y = v.co.x, v.co.y
        v.co.z = amp * (math.sin(x * 2.3 + math.sin(y * 0.35)) * 0.5 + math.sin(y * 1.1 + x * 0.6) * 0.35 + math.sin(x * 5.1 + y * 2.7) * 0.3)
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    return o


def ashwood_street():
    kit.FOG.update(color=(0.27, 0.28, 0.29), density=0.0105)
    sky(0.42, 0.45, 0.48, 0.55)
    mud()
    for k in range(9):
        for s in (-1, 1):
            c = [(0.34, 0.32, 0.27), (0.22, 0.20, 0.17), (0.38, 0.36, 0.31)][(k + (s > 0)) % 3]
            house(s * 7.2, 6 + k * 9.2 + (1.5 if s > 0 else 0), -s, c, R.uniform(5.8, 6.6), 7, R.uniform(5.1, 5.7))
    walk = mat('boardwalk', (0.19, 0.16, 0.12), 0.85, tile=(0.18, 2.0), proj='yx', groutw=0.016, bump=0.5, dirt=0.4)
    for s in (-1, 1):
        box((1.3, 95, 0.12), (s * 4.7, 42, 0.05), walk, bevel=0)
    pole = mat('pole', (0.075, 0.055, 0.04), 0.9, brush=(20, 20, 2), bump=0.6, dirt=0.4)
    tops = []
    for k in range(5):
        y = 3 + k * 19
        cyl(0.13, 8.4, (3.75, y, 4.2), pole, (0.015 * (k % 2), 0.01, 0))
        for z in (7.4, 8.0):
            box((1.7, 0.09, 0.11), (3.75, y, z), pole)
        tops.append(y)
    for dx in (-0.7, 0.7):
        for z in (7.5, 8.1):
            for a, b in zip(tops, tops[1:]):
                tube([(3.75 + dx, a, z), (3.75 + dx, (a + b) / 2, z - 0.5), (3.75 + dx, b, z)], 0.008, mat('wire', (0.02, 0.02, 0.02), 0.6))
    # A cart left standing, and one shoe
    e = group((-2.0, 13.5, 0), 0.5)
    box((1.3, 2.4, 0.09), (0, 0, 0.85), walk, parent=e)
    for x in (-0.74, 0.74):
        for y in (-0.8, 0.8):
            tube([(x, y + 0.48 * math.cos(t), 0.5 + 0.48 * math.sin(t)) for t in np.linspace(0, 6.29, 25)], 0.028, pole, parent=e)
            for t in np.linspace(0, PI, 6, endpoint=False):
                tube([(x, y + 0.47 * math.cos(t), 0.5 + 0.47 * math.sin(t)), (x, y - 0.47 * math.cos(t), 0.5 - 0.47 * math.sin(t))], 0.015, pole, False, e)
    ball(0.10, (0.35, 4.6, 0.06), mat('boot', (0.03, 0.02, 0.015), 0.5), (0.45, 1.3, 0.5), rot=(0, 0, 0.7))
    area((-12, 30, 22), (0, 25, 0), 26, 2600, (0.9, 0.95, 1))
    camera((-0.5, -3.5, 1.7), (0.2, 26, 2.15), 32, 11, 16, 0.006)
    return dict(look='glass', seed=11)


def hall_1911():
    kit.FOG.update(color=(0.012, 0.011, 0.009), density=0.03)
    boards = mat('hallfloor', (0.20, 0.13, 0.075), 0.55, tile=(3.0, 0.14), proj='yx', offset=0.4, groutw=0.008, brush=(40, 3, 3), dirt=0.45, coat=0.15)
    wain = mat('wainscot', (0.24, 0.17, 0.10), 0.6, tile=(0.11, 4), proj='yz', groutw=0.012, brush=(5, 5, 2), dirt=0.45)
    pl = mat('hallplaster', (0.44, 0.40, 0.31), 0.9, bump=0.5, bscale=24, dirt=0.55, dirtc=(0.20, 0.15, 0.09), dscale=0.7)
    shell(-4, 4, -2, 13, 4.2, boards, pl, mat('hallceil', (0.28, 0.22, 0.15), 0.8, tile=(0.13, 4), proj='xy', groutw=0.012, dirt=0.5), wain, 1.15)
    oak = mat('oldoak', (0.13, 0.07, 0.032), 0.42, brush=(4, 40, 40), dirt=0.35, coat=0.35)
    # The clerk's desk
    box((1.7, 0.85, 0.05), (0.1, 2.6, 0.78), oak)
    for x in (-0.55, 0.75):
        box((0.42, 0.75, 0.74), (x, 2.6, 0.38), oak)
        for z in (0.18, 0.41, 0.63):
            box((0.36, 0.02, 0.18), (x, 2.215, z), oak)
            ball(0.015, (x, 2.195, z), steel(0.5))
    book = group((0.02, 2.52, 0.81), -0.08)
    leaf = mat('ledgerpage', (0.62, 0.55, 0.40), 0.9, tile=(0.5, 0.017), proj='xy', groutw=0.0016, grout=(0.26, 0.24, 0.24), dirt=0.4, dscale=9)
    for s in (-1, 1):
        o = cloth(0.30, 0.42, (s * 0.152, 0, 0.022), leaf, wave=0.001, sub=24, fn=lambda u, v, s=s: 0.022 * math.sin((u if s > 0 else 1 - u) * PI * 0.62), thick=0.018, parent=book)
    box((0.64, 0.45, 0.012), (0, 0, 0.0), mat('ledgercover', (0.10, 0.025, 0.02), 0.6, bump=0.4), parent=book)
    lathe([(0.032, 0), (0.036, 0.03), (0.018, 0.045), (0.020, 0.055), (0.012, 0.055), (0.012, 0.03), (0.001, 0.028)], (0.48, 2.72, 0.805), glass('inkwell', (0.6, 0.7, 0.75), 0.05))
    cyl(0.028, 0.02, (0.48, 2.72, 0.82), mat('wetink', (0.002, 0.002, 0.006), 0.03, coat=1))
    tube([(0.20, 2.46, 0.848), (0.36, 2.36, 0.845)], 0.0042, mat('penholder', (0.05, 0.02, 0.012), 0.4), False)
    lathe([(0.075, 0), (0.08, 0.02), (0.05, 0.05), (0.075, 0.09), (0.075, 0.13), (0.03, 0.155), (0.03, 0.17)], (-0.52, 2.78, 0.805), mat('lampbrass', (0.42, 0.27, 0.09), 0.3, 1.0, dirt=0.4))
    lathe([(0.03, 0.17), (0.052, 0.22), (0.045, 0.27), (0.026, 0.33), (0.024, 0.42)], (-0.52, 2.78, 0.805), pane('chimneyglass', (0.98, 0.95, 0.88), 0.04))
    ball(0.012, (-0.52, 2.78, 1.02), glow('flame', (1, 0.62, 0.22), 200), (1, 0.6, 2.3))
    point((-0.52, 2.70, 1.05), 26, (1, 0.62, 0.28), 0.03)
    c = wood_chair((0.35, 3.55, 0), 0.5)
    wall_clock((0.9, 12.94, 2.9), (0, 0, 0), 4, 19, 0.30, True)
    # Benches facing the desk, all empty, and one coat for each place
    for k in range(5):
        for s in (-1, 1):
            y = 5.2 + k * 1.45
            box((2.5, 0.36, 0.045), (s * 2.1, y, 0.45), oak)
            box((2.5, 0.03, 0.40), (s * 2.1, y + 0.20, 0.78), oak, (-0.12, 0, 0))
            for x in (-1.05, 1.05):
                box((0.05, 0.36, 0.45), (s * 2.1 + x, y, 0.225), oak)
    for k in range(14):
        x = -3.3 + k * 0.5
        tube([(x, 12.93, 1.72), (x, 12.84, 1.70), (x, 12.83, 1.75)], 0.008, steel(0.3))
        if not 5 <= k <= 6:
            kit.hanging_coat((x + R.uniform(-0.07, 0.07), 12.82, 1.74 + R.uniform(-0.03, 0.02)), R.uniform(-0.25, 0.25), mat(f'coat{k % 3}', [(0.030, 0.027, 0.026), (0.075, 0.055, 0.040), (0.045, 0.050, 0.060)][k % 3], 0.95, bump=0.6), R.uniform(0.80, 1.04))
    for s in (-1, 1):
        for y in (3.4, 7.2, 11.0):
            sash((s * 3.99, y, 2.3), -s * PI / 2, glow('dawn', (0.45, 0.58, 0.75), 1.6), 0.95, 1.9)
    area((3.6, 5, 2.9), (-1.5, 7, 0.5), 1.4, 95, (0.6, 0.75, 1), 2.2)
    area((-3.6, 9.5, 2.9), (1.5, 9.5, 0.5), 1.4, 70, (0.6, 0.75, 1), 2.2)
    camera((-0.95, 0.35, 1.62), (0.42, 5.2, 1.12), 30, 7, 2.6, -0.006)
    return dict(look='glass', seed=12)


def plot_1911():
    kit.FOG.update(color=(0.33, 0.34, 0.345), density=0.020)
    sky(0.50, 0.52, 0.54, 0.6)
    graves = [(-6.65 + (n % 15) * 0.95 + R.uniform(-0.05, 0.05), 7 + (n // 15) * 2.15 + R.uniform(-0.06, 0.06), R.uniform(0.7, 1.25)) for n in range(410)]
    hx, hy, hw, hl, turn = -0.95, 3.75, 0.70, 1.80, 0.05  # the one that has not been closed

    def into(x, y):
        dx, dy = x - hx, y - hy
        return dx * math.cos(turn) + dy * math.sin(turn), -dx * math.sin(turn) + dy * math.cos(turn)

    def ground(x, y):
        z = kit.rolling(x, y, 5, 7.0) * 0.10 + kit.rolling(x, y, 6, 0.7, 0.7) * 0.030
        clods = kit.rolling(x, y, 7, 0.28, 0.75, 4)
        for gx, gy, k in graves:
            near = (np.abs(x - gx) < 0.75) & (np.abs(y - gy - 1.0) < 1.35)
            if near.any():
                u, v = (x[near] - gx) / 0.33, (y[near] - gy - 1.0) / 0.90
                z[near] += k * np.exp(-np.abs(u) ** 3 - np.abs(v) ** 5) * (0.13 + 0.06 * clods[near])
        # What came out of the hole, thrown to the right of it
        u, v = into(x, y)
        heap = np.exp(-((u - 1.02) / 0.42) ** 2 - np.abs(v / 1.15) ** 3)
        z += heap * (0.42 + 0.16 * clods + 0.07 * kit.rolling(x, y, 9, 0.9))
        lip = np.exp(-((np.abs(u) - hw / 2) / 0.16) ** 2) * (np.abs(v) < hl / 2 + 0.1) + np.exp(-((np.abs(v) - hl / 2) / 0.16) ** 2) * (np.abs(u) < hw / 2 + 0.1)
        return z + 0.025 * np.clip(lip, 0, 1) * (1 + clods)

    def edge(u, v):
        return np.maximum(np.abs(u) / (hw / 2 + 0.018 * np.sin(v * 13) + 0.012 * np.sin(v * 31)), np.abs(v) / (hl / 2 + 0.02 * np.sin(u * 17)))

    earth = mat('field', (0.105, 0.080, 0.055), 0.92, dirt=0.35, dscale=0.7, bump=0.5, bscale=60)
    kit.terrain(-6, 5, -2.5, 8, 0.035, ground, earth, lambda x, y: edge(*into(x, y)) > 1.0)
    kit.terrain(-16, 16, 8, 72, 0.11, ground, earth)
    for a, b in ((-40, -16), (16, 40)):
        kit.terrain(a, b, 8, 72, 0.5, lambda x, y: kit.rolling(x, y, 5, 7.0) * 0.10, earth)
    kit.terrain(-16, -6, -2.5, 8, 0.2, ground, earth)
    kit.terrain(5, 16, -2.5, 8, 0.2, ground, earth)
    # The sides of the hole, cut with a spade
    v, f, N, D = [], [], 220, 24
    for k in range(D + 1):
        for q in range(N):
            a = 2 * PI * q / N
            r = 1 / max(abs(math.cos(a)) / (hw / 2 + 0.03), abs(math.sin(a)) / (hl / 2 + 0.03))
            dep = 1.15 * k / D
            r *= 1 + 0.018 * math.sin(a * 23 + k * 0.7) - 0.05 * dep + R.uniform(-0.006, 0.006)
            u, w_ = r * math.cos(a), r * math.sin(a)
            v.append((hx + u * math.cos(turn) - w_ * math.sin(turn), hy + u * math.sin(turn) + w_ * math.cos(turn), 0.05 - dep))
    for k in range(D):
        f += [(k * N + q, (k + 1) * N + q, (k + 1) * N + (q + 1) % N, k * N + (q + 1) % N) for q in range(N)]
    cut = mat('spoil', (0.060, 0.043, 0.028), 0.95, bump=1.0, bscale=40, dirt=0.3)
    obj(kit._mesh('cut', v, f), cut, smooth=True)
    quad(1.6, 2.6, (hx, hy, -1.08), cut)
    at = lambda x, y: float(ground(np.array([[x]]), np.array([[y]]))[0, 0])
    lumps = []  # loose earth
    for k in range(5):
        o = ball(0.05, (0, 0, -9), cut, n=14)
        o.data = o.data.copy()
        for q in o.data.vertices:
            p = np.array(q.co)
            q.co = q.co * float(0.8 + 0.35 * math.sin(p[0] * 60 + k) * math.sin(p[1] * 70 + 2 * k) + 0.2 * math.sin(p[2] * 130 + k))
        lumps.append(o)
    for _ in range(900):
        u, w_ = R.gauss(0.95, 0.42), R.uniform(-1.4, 1.4)
        x, y = hx + u * math.cos(turn) - w_ * math.sin(turn), hy + u * math.sin(turn) + w_ * math.cos(turn)
        if edge(np.array(u), np.array(w_)) > 1.05:
            s = 0.25 + 1.3 * R.random() ** 4
            copy(R.choice(lumps), (x, y, at(x, y) + 0.01), (R.uniform(0, 6), R.uniform(0, 6), 0), (s, s * R.uniform(0.6, 1), s * R.uniform(0.6, 1)))
    # Dead grass at the edges of the plot and between the rows
    def weeds(n):
        out = []
        while len(out) < n:
            d = R.random() ** 1.5 * 40
            x, y = R.uniform(-0.62, 0.62) * (d + 5), -1.6 + d
            if (6.4 < y < 66 and abs(x) < 7.5 and R.random() < 0.93) or edge(*map(np.array, into(x, y))) < 1.25 or 0.5 < into(x, y)[0] < 1.5 and abs(into(x, y)[1]) < 1.2:
                continue
            out.append((x, y, at(x, y) - 0.01))
        return out
    scatter('grass_medium_01', weeds(1500), 0.17, (1.35, 1.0, 0.62), 0.45)
    scatter('grass_medium_02', weeds(900), 0.26, (1.45, 1.05, 0.60), 0.35)
    stake = mat('stake', (0.36, 0.30, 0.20), 0.85, brush=(60, 60, 6), bump=0.8, dirt=0.4)
    masters = []
    for k in range(6):  # split by hand, no two alike
        o, _ = box((0.044 + 0.006 * (k % 3), 0.026 + 0.005 * (k % 2), 0.62), (0, 0, -9 - k), stake, bevel=0.003), 0
        o.data = o.data.copy()
        for q in o.data.vertices:
            q.co.x += (q.co.z + 0.31) * 0.03 * math.sin(k * 2.1)
            if q.co.z > 0.25:
                q.co.z += q.co.x * (0.8 * math.sin(k * 1.7))
        masters.append(o)
    for gx, gy, k in graves:
        copy(R.choice(masters), (gx, gy, at(gx, gy) + 0.23 + R.uniform(-0.05, 0.03)), (R.uniform(-0.09, 0.09), R.uniform(-0.09, 0.09), R.uniform(-0.3, 0.3)))
    copy(masters[2], (-1.72, 4.55, at(-1.72, 4.55) + 0.30), (0.03, 0.08, 0.1), (1.25, 1.25, 1.25))
    e = group((0.42, 4.05, at(0.42, 4.05) + 0.42))
    e.rotation_euler = (-0.30, 0.16, 0.5)
    prop('rusted_spade_01', (0, 0, -0.52), 0, 1.10, tint=(0.8, 0.8, 0.8), sat=0.9).parent = e
    # Bare trees along the far side
    trunk = mat('trunk', (0.035, 0.03, 0.025), 0.95, bump=1, bscale=12)
    def limb(p, d, l, r, depth):
        n, q, pts = 5, Vector(p), [tuple(p)]
        for _ in range(n):
            d = (d + Vector((R.gauss(0, 0.16), R.gauss(0, 0.16), R.gauss(0.03, 0.10)))).normalized()
            q = q + d * l / n
            pts.append(tuple(q))
        tube(pts, r, trunk, taper=[1 - 0.45 * i / n for i in range(n + 1)])
        if depth:
            for k in range(3 if depth > 1 else 4):
                a = R.uniform(0, 6.283)
                side = Vector((math.cos(a), math.sin(a), R.uniform(0.2, 0.9))).normalized()
                limb(pts[R.randint(2, n)], (d * 0.55 + side * 0.8).normalized(), l * R.uniform(0.5, 0.75), r * 0.48, depth - 1)
    for k in range(17):
        x, y = -36 + k * 4.4 + R.uniform(-1.6, 1.6), 72 + R.uniform(-5, 9)
        limb((x, y, -0.2), Vector((R.gauss(0, 0.05), R.gauss(0, 0.05), 1)), R.uniform(4.5, 7), R.uniform(0.16, 0.30), 4)
    area((-20, 10, 25), (0, 15, 0), 24, 3600, (0.95, 0.97, 1))
    camera((0.5, -1.7, 1.62), (-0.35, 16, 0.40), 34, 11, 8)
    return dict(look='glass', seed=13)


def doorway():
    sky(0.006, 0.008, 0.014, 0.35)
    mud('road', (0.085, 0.07, 0.045), (30, 26), (0, 6), 0.8, 0.03)
    wall = clapboard('hall', (0.22, 0.21, 0.175), 'xz')
    board = mat('hallboard', (0.22, 0.21, 0.175), 0.88, brush=(1.5, 30, 30), c2=(0.17, 0.16, 0.13), bump=0.7, dirt=0.7, dirtc=(0.085, 0.07, 0.05), dscale=1.3, low=0.8)
    for x0, x1, z0, z1 in ((-6, -0.62, 0, 5.4), (0.62, 6, 0, 5.4), (-0.62, 0.62, 2.72, 5.4)):
        box((x1 - x0, 0.10, z1 - z0), ((x0 + x1) / 2, 8.05, (z0 + z1) / 2), wall, bevel=0)
        z = z0 + 0.35 if z0 == 0 else z0
        while z < z1:  # boards lapped one over the next, cut to what was to hand
            x = x0
            while x < x1 - 0.01:
                ln = min(R.uniform(1.6, 4.4), x1 - x)
                if x1 - x - ln < 0.5:
                    ln = x1 - x
                box((ln - 0.008, 0.024, 0.176), (x + ln / 2, 7.980 + R.gauss(0, 0.002), z + 0.080), board, (-0.13 + R.gauss(0, 0.012), R.gauss(0, 0.0022), 0), 0.003)
                x += ln
            box((x1 - x0, 0.034, 0.012), ((x0 + x1) / 2, 7.972, z - 0.013), mat('underboard', (0.012, 0.010, 0.008), 1.0, dirt=0), bevel=0)  # what the lamp cannot reach under each board
            z += 0.150
    trim = mat('halltrim', (0.42, 0.40, 0.33), 0.75, dirt=0.6, bump=0.4, dscale=3)
    for x in (-0.68, 0.68):
        box((0.15, 0.20, 2.42), (x, 7.95, 1.58), trim)
    box((1.70, 0.24, 0.20), (0, 7.93, 2.82), trim)
    box((2.50, 0.05, 0.86), (0, 7.90, 3.40), mat('signboard', (0.30, 0.285, 0.23), 0.85, brush=(3, 40, 60), bump=0.7, dirt=0.7, dirtc=(0.11, 0.09, 0.065), dscale=2.5), (0, 0.008, 0), 0.006)
    ink_ = mat('letters', (0.040, 0.034, 0.028), 0.85, dirt=0.75, dirtc=(0.22, 0.205, 0.165), dscale=14)
    text('TOWN HALL', 0.31, (0, 7.872, 3.52), ink_, (PI / 2, 0.008, 0), 0.0006, font='serif', spacing=1.08)
    text('1874', 0.19, (0, 7.872, 3.17), ink_, (PI / 2, 0.008, 0), 0.0006, font='serif', spacing=1.1)
    step_m = mat('step', (0.19, 0.17, 0.14), 0.9, bump=0.6, dirt=0.5, brush=(3, 40, 40))
    for k in range(3):
        box((2.2 - k * 0.1, 0.36, 0.05), (0, 6.75 + k * 0.34, 0.12 + k * 0.115), step_m)
        box((2.1 - k * 0.1, 0.03, 0.11), (0, 6.60 + k * 0.34, 0.06 + k * 0.115), step_m)
    # Beyond the door: a long table, laid
    box((5, 9, 0.06), (0, 12.5, 0.34), mat('insidefloor', (0.12, 0.08, 0.05), 0.6, tile=(3, 0.14), proj='yx', groutw=0.01), bevel=0)
    box((0.95, 7.2, 0.05), (0.62, 13.4, 1.10), mat('tablecloth', (0.42, 0.40, 0.35), 0.95, dirt=0.4))
    for k in range(16):
        for s in (-1, 1):
            lathe([(0.001, 0.004), (0.075, 0.004), (0.118, 0.018), (0.08, 0.0)], (0.62 + s * 0.30, 10.1 + k * 0.42, 1.127), mat('china', (0.72, 0.71, 0.65), 0.12, dirt=0.12, coat=0.9), key='plate')
    iw = mat('insidewall', (0.23, 0.18, 0.11), 0.8, tile=(0.12, 5), proj='yz', groutw=0.01, dirt=0.5)
    for x in (-2.5, 2.5):
        box((0.1, 9, 4), (x, 12.6, 2), iw, bevel=0)
    box((5, 0.1, 4), (0, 17.0, 2), iw, bevel=0)
    box((5, 9, 0.1), (0, 12.6, 3.9), iw, bevel=0)
    for y in (11.0, 14.2):
        point((0.55, y, 2.1), 5, (1, 0.58, 0.24), 0.05)
    box((0.05, 1.18, 2.28), (-0.72, 8.72, 1.54), mat('halldoor', (0.10, 0.065, 0.04), 0.6, tile=(0.2, 4), proj='yz', groutw=0.012, dirt=0.5), (0, 0, 0.12))
    chain = steel(0.25)
    for k in range(11):
        tube([(0.72, 7.83 + 0.012 * math.cos(t) * (k % 2), 1.55 - k * 0.043 + 0.026 * math.sin(t)) if k % 2 else (0.72 + 0.012 * math.cos(t), 7.83, 1.55 - k * 0.043 + 0.026 * math.sin(t)) for t in np.linspace(0, 6.29, 13)], 0.0042, chain)
    for x in (-3.4, 3.4):
        sash((x, 7.90, 2.05), 0, lamp_pane('pane2', 0.09), 1.0, 1.7)
    human('doorway', (0.06, 8.35, 0.37), 0.10, tuck=0.10)  # just inside, where the flash has mostly given out
    area((0.4, 11.5, 3.2), (-0.1, 16.5, 1.2), 0.8, 60, (1, 0.74, 0.46))
    dark = box((1.24, 0.004, 2.4), (0, 7.80, 1.58), mat('stopflash', (0, 0, 0), 1.0, dirt=0), bevel=0)  # keeps the flash off him: he is only an outline
    dark.visible_camera = dark.visible_diffuse = dark.visible_glossy = False
    cells = [(-6 + i * 0.5 + R.uniform(-0.1, 0.1), 0.8 + j * 0.5 + R.uniform(-0.1, 0.1)) for i in range(25) for j in range(15)]
    cells = [q for q in cells if abs(q[0] - 0.12 * (q[1] - 7)) > 1.0 + 0.25 * math.sin(q[1] * 2.1)]
    kit.turf(cells, 0.52, 0.26, 55, 'grass_medium_01', (1.25, 1.05, 0.70), 0.7, pick=('mid', 'tall', 'large'))
    kit.turf(cells[::2], 0.52, 0.38, 14, 'grass_medium_02', (1.35, 1.05, 0.65), 0.55)
    grass = mat('nightgrass', (0.10, 0.11, 0.045), 0.95, dirt=0.3)
    vs, fs = [], []
    for _ in range(1500):
        x, y = R.uniform(-6, 6), R.uniform(0.6, 7.9)
        if abs(x) < 1.2 and R.random() < 0.96:
            continue
        h, a, b = R.uniform(0.08, 0.55), R.uniform(-0.18, 0.18), R.uniform(-0.18, 0.18)
        i = len(vs)
        vs += [(x - 0.005, y, -0.02), (x + 0.005, y, -0.02), (x + a, y + b, h)]
        fs.append((i, i + 1, i + 2))
    obj(kit._mesh('grass', vs, fs), grass)
    camera((0.75, 0.2, 1.62), (0.10, 7.9, 1.62), 38, 5.6, 7.6, 0.022, 34, flash_at=(0.05, 0.07))
    return dict(look='night', note="10-18 '13", seed=14, ev=0.62, shake=(2.0, 0.8), rough=1.4)


# ---------- offices ----------

def screen_text(name, lines, c, w=640, h=480, glowk=1.0, bar=None):
    """Draws terminal text with the small built-in letters."""
    from develop import blur, stamp
    a = np.zeros((h * 2, w * 2, 3), np.float32)
    for i, ln in enumerate(lines):
        stamp(a, ln.upper(), 44, 40 + i * 50, 3, c)
    y = 40 + len(lines) * 50
    a[y:y + 22, 44:60] = c
    a += np.array(c, np.float32) * 0.012
    a[1::4] *= 0.72
    a = a + blur(a, 5.0) * 0.6
    return glow(name, (1, 1, 1), 4.2 * glowk, picture(name, a))


def keyboard(loc, rot=0.0, worn=False):
    e = group(loc, rot)
    p, k1 = mat('kbbody', (0.43, 0.40, 0.31), 0.55, bump=0.3, bscale=400, dirt=0.35, dscale=9), mat('key', (0.56, 0.53, 0.43), 0.45, dirt=0.4, dscale=22)
    k2 = mat('keyworn', (0.30, 0.20, 0.14), 0.35, dirt=0.7, dirtc=(0.06, 0.02, 0.012), dscale=60)
    box((0.47, 0.17, 0.022), (0, 0, 0.014), p, (0.09, 0, 0), 0.007, e)
    n = 0
    for r in range(6):
        for c in range(21):
            if (r == 0 and c in (1, 6, 11)) or c in (15, 19) and r in (0, 5):
                continue
            if r == 5 and 3 <= c <= 8:
                if c == 3:
                    box((0.115, 0.0175, 0.009), (-0.215 + 5.5 * 0.0205, -0.058, 0.026), k2 if worn else k1, (0.09, 0, 0), 0.003, e)
                continue
            y = 0.060 - r * 0.0235
            n += 1
            box((0.0172, 0.0178, 0.010), (-0.215 + c * 0.0205 + (0.008 if c > 14 else 0), y, 0.031 + y * 0.09), k2 if worn and c < 15 and (n * 37) % 10 < 7 else k1, (0.09, 0, 0), 0.003, e, 1)
    return e


def terminal():
    wall = mat('officewall', (0.44, 0.42, 0.36), 0.7, bump=0.3, bscale=120, dirt=0.4)
    shell(-2.2, 2.0, -2.6, 1.3, 2.6, lino((0.25, 0.25, 0.22), (0.21, 0.21, 0.185)), wall, acoustic())
    top = mat('desktop', (0.38, 0.31, 0.22), 0.4, dirt=0.35, dscale=3, coat=0.15)
    if not prop('metal_office_desk', (0, 0.80, 0), 0, 0.7525, tint=(0.95, 0.90, 0.78), sat=0.5):
        box((1.6, 0.80, 0.035), (0, 0.80, 0.735), top)
    people = ['BAXTER, R.', 'WHITLOCK, J.', 'TEAGUE, M.', 'ORDWAY, L.', 'HALE, S.', 'PRUITT, D.', 'CASS, E.', 'LINDQUIST, A.', 'MERCER, T.', 'VANCE, C.', 'DOYLE, P.', 'KESSLER, H.', 'ROURKE, N.', 'STANTON, G.']
    rows = ['CIVIL ROLL  -  SUPPLEMENTAL ENTRY', 'TERMINAL 41        00:00:52  01/01', ''] + [f'{2572 + i}  {p:<16}PRESENT' for i, p in enumerate(people)]
    crt((-0.02, 0.88, 0.755), 0.06, screen_text('amber', rows, (1.0, 0.50, 0.08)))
    keyboard((-0.02, 0.56, 0.755), 0.02)
    cup = mat('papercup', (0.62, 0.60, 0.55), 0.8, dirt=0.2)
    lathe([(0.026, 0), (0.037, 0.093), (0.0385, 0.095), (0.0355, 0.092), (0.025, 0.004), (0.001, 0.003)], (0.40, 0.66, 0.753), cup)
    lathe([(0.001, 0.045), (0.030, 0.045)], (0.40, 0.66, 0.753), mat('coldcoffee', (0.02, 0.01, 0.005), 0.05, coat=1))
    for k in range(5):
        paper((-0.52 + R.uniform(-0.02, 0.02), 0.72 + R.uniform(-0.02, 0.02), 0.756 + k * 0.0012), (0, 0, 0.1 + R.uniform(-0.1, 0.1)), curl=0.004)
    office_chair((0.28, -0.12, 0), PI + 0.55)
    notice((-1.32, 1.296, 1.50), 0, 'JANUARY\n2000', 0.30, 0.38, 0.045, tilt=0.01)
    socket((1.45, 1.296, 1.20), 0, 'switch')
    tube([(-1.75, 1.285, 0.10), (-1.75, 1.285, 2.6)], 0.012, mat('conduit', (0.42, 0.42, 0.39), 0.5, dirt=0.5), False)
    prop('metal_trash_can', (1.55, 0.95, 0), 0.4, 0.42, only=lambda n: n in ('metal_trash_can',), tint=(0.5, 0.5, 0.48))
    prop('stationery_supplies', (0.72, 0.98, 0.755), 0.3, 0.10, only=lambda n: 'cup' in n)
    box((0.10, 0.006, 0.05), (0.52, 0.47, 0.70), mat('tag', (0.75, 0.60, 0.10), 0.7))
    tube([(-0.02, 1.2, 0.9), (-0.3, 1.27, 0.4), (-0.5, 1.26, 0.06), (-0.9, 1.27, 0.25)], 0.006, mat('cable', (0.03, 0.03, 0.03), 0.5))
    box((0.09, 0.012, 0.13), (-0.9, 1.292, 0.3), mat('socket', (0.55, 0.53, 0.45), 0.4))
    wall_clock((0.62, 1.285, 1.72), hh=4, mm=19, r=0.14)
    paper((-0.75, 1.292, 1.52), (PI / 2, 0.03, 0), curl=0.01)
    box((0.05, 0.0012, 0.022), (-0.155, 0.8222, 1.080), mat('dymo', (0.015, 0.015, 0.02), 0.3, coat=0.4), (0, 0, 0.06), 0)
    text('41', 0.019, (-0.155, 0.8212, 1.080), mat('label', (0.7, 0.68, 0.6), 0.6), (PI / 2, 0, 0.06), 0.0001)
    camera((-0.72, -1.55, 1.52), (0.10, 0.72, 0.94), 35, 7, 2.35, 0.01, 18)
    return dict(look='print90', seed=99)


def copier():
    wall = mat('copywall', (0.47, 0.46, 0.41), 0.68, bump=0.3, bscale=100, dirt=0.4)
    shell(-1.6, 1.6, -2.7, 1.3, 2.5, lino((0.31, 0.30, 0.27), (0.27, 0.262, 0.235)), wall, acoustic())
    body, dark = mat('copierbody', (0.50, 0.48, 0.41), 0.42, dirt=0.35, dscale=3), mat('copierdark', (0.05, 0.05, 0.055), 0.4, dirt=0.3)
    e = group((0.05, 0.75, 0), 0.0)
    box((1.25, 0.72, 0.62), (0, 0, 0.36), body, bevel=0.02, parent=e, seg=3)
    box((1.30, 0.75, 0.26), (0, 0, 0.83), body, bevel=0.03, parent=e, seg=3)
    box((1.26, 0.70, 0.05), (0, 0, 0.05), dark, parent=e)
    for x in (-0.31, 0.31):
        box((0.60, 0.012, 0.52), (x, -0.362, 0.36), body, bevel=0.005, parent=e)
        box((0.12, 0.018, 0.02), (x, -0.372, 0.56), dark, parent=e)
    box((0.56, 0.43, 0.010), (-0.18, 0.0, 0.964), mat('platenrim', (0.08, 0.08, 0.08), 0.4), parent=e)
    box((0.46, 0.33, 0.006), (-0.18, 0.0, 0.971), glow('platen', (0.75, 1.0, 0.82), 5.0), parent=e)
    ball(0.10, (-0.18, 0.01, 0.976), mat('residue', (0.045, 0.014, 0.008), 0.6, bump=1, bscale=60, dirt=0.4, dscale=20), (0.75, 1.05, 0.008), parent=e)
    lid = box((0.64, 0.52, 0.055), (-0.18, 0.187, 1.214), body, (-1.12, 0, 0), 0.015, e)
    for x in (-0.40, 0.04):
        box((0.05, 0.05, 0.05), (x, 0.305, 0.975), dark, bevel=0.01, parent=e)
    box((0.58, 0.46, 0.012), (-0.18, 0.157, 1.1995), mat('lidpad', (0.68, 0.67, 0.62), 0.8, dirt=0.5, dirtc=(0.12, 0.05, 0.035), dscale=9), (-1.12, 0, 0), 0.004, e)
    box((0.34, 0.22, 0.02), (0.42, -0.16, 0.972), dark, (0.12, 0, 0), parent=e)
    for r in range(3):
        for c in range(4):
            box((0.026, 0.020, 0.010), (0.33 + c * 0.036, -0.21 + r * 0.032, 0.988 + r * 0.004), mat('ckey', (0.55, 0.55, 0.5), 0.5), (0.12, 0, 0), 0.003, e)
    cyl(0.017, 0.012, (0.53, -0.14, 0.995), glow('go', (0.1, 1, 0.25), 3), (0.12, 0, 0), parent=e)
    box((0.42, 0.46, 0.02), (0.84, 0.0, 0.66), dark, (0, -0.22, 0), 0.005, e)
    # Vents, seams, castors, a counter and the lead
    for k in range(9):
        box((0.008, 0.20, 0.007), (-0.628, 0.05, 0.42 + k * 0.022), dark, parent=e, bevel=0)
    box((1.302, 0.004, 0.005), (0, -0.373, 0.83), dark, parent=e, bevel=0)
    box((1.254, 0.004, 0.006), (0, -0.363, 0.105), dark, parent=e, bevel=0)
    for x in (-0.55, 0.55):
        for y in (-0.28, 0.28):
            cyl(0.028, 0.03, (x, y, 0.028), dark, (0, PI / 2, 0), parent=e)
    box((0.15, 0.004, 0.034), (-0.52, -0.377, 0.905), mat('makerplate', (0.55, 0.55, 0.52), 0.25, 0.9), parent=e, bevel=0.001)
    box((0.065, 0.004, 0.022), (0.27, -0.377, 0.90), mat('counterwin', (0.01, 0.01, 0.01), 0.1, coat=1), parent=e, bevel=0.001)
    text('3706110', 0.013, (0.27, -0.380, 0.90), mat('countertext', (0.8, 0.8, 0.75), 0.5), parent=e, depth=0.0002)
    tube([(-0.6, 0.38, 0.2), (-0.85, 0.42, 0.03), (-1.0, 0.48, 0.05), (-1.02, 0.53, 0.28)], 0.007, dark, parent=e)
    faces = []
    for k in range(4):
        faces.append(face_copy(k))
    for k in range(24):
        paper((0.89 + R.uniform(-0.03, 0.03), 0.75 + R.uniform(-0.03, 0.03), 0.686 + k * 0.0016), (0, -0.22, PI / 2 + R.uniform(-0.12, 0.12)), m=faces[k % 4], curl=0.004)
    for k in range(74):
        a = R.random()
        x, y = R.uniform(-1.45, 1.45), -2.1 + 2.4 * R.random() ** 0.8
        x = x * (0.6 + 0.4 * R.random()) + 0.35 * a
        paper((x, y, 0.004 + k * 0.0011), (R.uniform(-0.05, 0.05), R.uniform(-0.05, 0.05), R.uniform(0, 6.28)), m=faces[k % 4], curl=0.03)
    tag = mat('evtag', (0.80, 0.62, 0.05), 0.5)
    for x, y, s in ((-0.75, -0.62, '02'), (0.72, -1.05, '03')):
        box((0.11, 0.004, 0.13), (x, y, 0.15), tag, (0.25, 0, 0.1))
        text(s, 0.075, (x, y - 0.006, 0.152), mat('evtext', (0.01, 0.01, 0.01), 0.5), (PI / 2 + 0.25, 0, 0.1))
    cb = mat('cabinet', (0.24, 0.25, 0.23), 0.45, dirt=0.4)
    box((0.46, 0.60, 1.34), (-1.34, 0.96, 0.67), cb, bevel=0.006)
    for q in range(4):
        z = 0.20 + q * 0.322
        box((0.42, 0.018, 0.30), (-1.34 + (0.004 if q == 2 else 0), 0.655 - (0.03 if q == 2 else 0), z), cb, bevel=0.004)
        tube([(-1.40, 0.640, z + 0.04), (-1.40, 0.612, z + 0.04), (-1.28, 0.612, z + 0.04), (-1.28, 0.640, z + 0.04)], 0.005, steel(0.65))
        box((0.075, 0.003, 0.035), (-1.34, 0.643, z + 0.10), mat('makerplate', (0.55, 0.55, 0.52), 0.25, 0.9), bevel=0.001)
    prop('cardboard_box_01', (-1.32, 0.98, 1.34), 0.2, 0.26)
    prop('cardboard_box_01', (1.28, 0.45, 0.0), 1.2, 0.30)
    camera((-0.72, -2.38, 1.74), (0.14, 0.15, 0.52), 27, 8, 2.4, -0.012, 48)
    return dict(look='print90', seed=94)


def face_copy(k):
    """A photocopy of a face held against the glass: dark ground, pale where the skin touched."""
    from mathutils import Euler
    from mathutils.bvhtree import BVHTree
    from develop import cloud, blur
    h, w = 300, 233
    rs = np.random.default_rng(300 + k)
    vs, fs, shade = [], [], []
    top = kit._figure('subject')[0]['height']
    for o in kit._figure('subject'):
        part = o.name.split(':')[1]
        if k == 3 and 'poly' in part or 'suit' in part or 'shoes' in part:
            continue
        n, me = len(vs), o.data
        vs += [tuple(v.co) for v in me.vertices]
        hair = 'strand' in part or 'bob' in part
        # Pressed to the glass, the fringe falls aside: leave out hair that lies across the face
        keep = [p for p in me.polygons if not (hair and p.center.y < 0.02 and top - 0.27 < p.center.z < top - 0.055 - 6 * p.center.x ** 2 and abs(p.center.x) < 0.070)]
        fs += [tuple(n + i for i in p.vertices) for p in keep]
        shade += [0.16 if hair else 0.30 if 'brow' in part or 'lash' in part else 0.75 if 'poly' in part else 1.0] * len(keep)
    v = np.array(vs, np.float32) - np.array([0, 0, top - 0.125], np.float32)
    turn = Euler((0.05 * (k - 1), 0.05 * (k - 1.5), (0.16, -0.10, 0.05, 0.0)[k])).to_matrix()
    v = v @ np.array(turn, np.float32).T
    tree = BVHTree.FromPolygons(v.tolist(), fs)
    d, tone = np.full((h, w), 9.0, np.float32), np.zeros((h, w), np.float32)
    down = Vector((0, 1, 0))
    for r in range(h):
        z = 0.155 - r / h * 0.31
        for c in range(w):
            hit = tree.ray_cast(Vector(((c / w - 0.5) * 0.241, -1.0, z)), down)
            if hit[0]:
                d[r, c], tone[r, c] = hit[0].y, shade[hit[2]] * abs(hit[1].y) ** 1.6
    # What touches the glass is bright; it falls off within a few centimetres. The nose and brow are pressed flat.
    mid = d[int(h * 0.30):int(h * 0.72), int(w * 0.30):int(w * 0.70)]
    near = d - np.sort(mid[mid < 5])[int(0.35 * (mid < 5).sum())]
    v = np.where(d < 5, 0.03 + 0.86 * np.exp(-np.clip(near, 0, None) / 0.0125) * tone ** 0.6, 0.03)
    # Pressed skin smears as the head moves under the lamp, and the drum is worn
    pull = int(rs.integers(4, 15))
    v = sum(np.roll(v, q, 0) * (1 - q / pull) for q in range(pull)) / sum(1 - q / pull for q in range(pull))
    v = blur(v.astype(np.float32), 1.6)
    v = np.clip((v - 0.05) * 1.7, 0.02, 1) * (1 - 0.35 * np.clip(cloud(h, w, 14, rs), 0, 1.6)) + 0.05 * np.clip(blur(rs.standard_normal((h, w)).astype(np.float32), 0.6), 0, 9) + 0.06 * (np.abs(np.arange(w) / w - rs.uniform(0.2, 0.8)) < 0.006)[None]
    v = v + rs.normal(0, 0.03, (h, w))
    v = np.clip(v, 0.012, 0.80)
    m = min(int(w * 0.05), 12)
    v[:m] = v[-m:] = 0.72
    v[:, :m] = v[:, -m:] = 0.72
    im = picture(f'face{k}', np.repeat(v[..., None], 3, 2).astype(np.float32))
    return mat(f'facecopy{k}', (1, 1, 1), 0.6, image=im, dirt=0.06)


def booth():
    pad = padx = mat('boothfoam', (0.050, 0.050, 0.055), 0.97, bump=0.6, bscale=420, dirt=0.5, dirtc=(0.085, 0.075, 0.06), dscale=2.2, sheen=0.15)
    shell(-1.25, 1.25, -2.0, 1.0, 2.3, mat('boothfloor', (0.10, 0.10, 0.10), 0.8, bump=0.6, bscale=160, dirt=0.4), (pad, padx), pad, skirt=False)
    kit.foam_wall(3.0, 2.3, (-1.25, -0.5, 0), PI / 2, pad)
    kit.foam_wall(3.0, 2.3, (1.25, -0.5, 0), -PI / 2, pad)
    kit.foam_wall(2.4, 0.6, (0, 1.0, 0.0), 0, pad)
    kit.foam_wall(2.4, 2.4, (0, -2.0, 0.0), PI, pad)
    box((2.2, 0.03, 1.30), (0, 0.985, 1.32), mat('darkglass', (0.002, 0.002, 0.003), 0.015, dirt=0.0, coat=1.0), bevel=0)
    fr = steel(0.35)
    for z in (0.65, 1.99):
        box((2.32, 0.06, 0.07), (0, 0.97, z), fr)
    for x in (-1.13, 1.13):
        box((0.07, 0.06, 1.40), (x, 0.97, 1.32), fr)
    # 61 groups of five in a band at the height of her eyes, and the last stroke
    sc = mat('smear', (0.115, 0.026, 0.016), 0.55, bump=0.8, bscale=300, dirt=0.7, dirtc=(0.30, 0.26, 0.23), dscale=26)
    n = 0
    for row in range(4):
        for c in range(16):
            if n == 61:
                break
            n += 1
            x, z = -0.93 + c * 0.121 + R.gauss(0, 0.007), 1.36 - row * 0.108 + 0.011 * math.sin(c * 0.55 + row) - 0.0012 * c + R.gauss(0, 0.005)
            tall, lean = R.uniform(0.75, 1.25), R.gauss(0.002, 0.004)
            for j in range(4):
                dx = x + j * R.uniform(0.015, 0.020) + R.gauss(0, 0.002)
                tube([(dx + lean, 0.9685, z + 0.032 * tall + R.gauss(0, 0.004)), (dx + R.gauss(0, 0.002), 0.9685, z), (dx - lean + R.gauss(0, 0.003), 0.9685, z - 0.032 * tall + R.gauss(0, 0.005))], R.uniform(0.0009, 0.0021), sc, taper=[R.uniform(0.7, 1.2), R.uniform(0.4, 1), 0.2])
            tube([(x - 0.012, 0.968, z - 0.022 + R.gauss(0, 0.005)), (x + 0.03, 0.968, z + R.gauss(0, 0.003)), (x + 0.068, 0.968, z + 0.022 + R.gauss(0, 0.005))], R.uniform(0.0010, 0.0020), sc, taper=[1, 0.8, 0.3])
    tube([(0.50, 0.968, 1.06), (0.505, 0.968, 0.96), (0.52, 0.968, 0.80), (0.515, 0.968, 0.67)], 0.0034, sc, taper=[1, 0.9, 0.7, 0.2])
    ch = plain_chair((0.0, 0.40, 0), PI, (0.09, 0.09, 0.10))
    # Seen only in the glass
    p = human('subject', (0.16, -0.42, 0), PI)
    stack = list(p.children)
    while stack:
        o = stack.pop()
        stack += list(o.children)
        o.visible_camera = o.visible_shadow = o.visible_diffuse = False
    area((-0.1, -0.35, 2.24), (0.05, -0.40, 1.0), 0.9, 3.2)
    area((0.62, 0.45, 2.1), (0.16, -0.42, 1.5), 0.5, 0.10)
    door((0, -1.98, 0), PI, 0.8, 2.0, (0.10, 0.10, 0.11), False)
    box((0.09, 0.12, 0.05), (-1.15, 0.9, 2.2), mat('boothcam', (0.02, 0.02, 0.02), 0.3))
    camera((-0.42, -1.72, 1.60), (0.08, 0.95, 1.10), 24, 4, 2.3, 0.012, 13, flash_at=(-0.32, 0.35))
    return dict(look='digital', note="06-20 '08", seed=4)


# ---------- basements ----------

def tank():
    t = lambda p: mat('basetile' + p, (0.40, 0.43, 0.38), 0.22, tile=(0.152, 0.152), proj=p, groutw=0.007, grout=(0.10, 0.09, 0.07), dirt=0.6, dirtc=(0.13, 0.10, 0.055), dscale=0.9, low=0.5, coat=0.5)
    shell(-2.6, 2.6, -2.9, 2.7, 2.7, mat('basefloor', (0.30, 0.31, 0.27), 0.3, tile=(0.10, 0.10), groutw=0.008, grout=(0.08, 0.075, 0.06), dirt=0.6, dscale=1.1, wet=0.9), (t('yz'), t('xz')), mat('conc', (0.30, 0.29, 0.26), 0.9, bump=0.7, bscale=30, dirt=0.6), skirt=False)
    fib = mat('fibreglass', (0.50, 0.50, 0.43), 0.33, bump=0.25, bscale=40, dirt=0.55, dirtc=(0.18, 0.13, 0.07), dscale=1.6, low=0.4, coat=0.5)
    e = group((0.1, 0.75, 0), 0.14)
    for x, y, sx, sy in ((0, -0.60, 2.4, 0.07), (0, 0.60, 2.4, 0.07), (-1.17, 0, 0.07, 1.27), (1.17, 0, 0.07, 1.27)):
        box((sx, sy, 0.98), (x, y, 0.52), fib, bevel=0.02, parent=e, seg=3)
    box((2.36, 1.2, 0.08), (0, 0, 0.09), fib, parent=e)
    box((2.52, 0.12, 0.05), (0, -0.63, 1.02), fib, bevel=0.02, parent=e)
    w = quad(2.30, 1.16, (0, 0, 0.955), mat('saltwater', (0.004, 0.006, 0.005), 0.015, dirt=0, coat=1), sub=90, parent=e)
    for v in w.data.vertices:
        d = math.hypot(v.co.x + 0.5, v.co.y)
        v.co.z = 0.0007 * math.sin(d * 30) * math.exp(-d * 1.6)
    w.data.polygons.foreach_set('use_smooth', [True] * len(w.data.polygons))
    lid = group((0, 0.62, 1.0), (1.22, 0, 0))
    lid.parent = e
    box((2.46, 1.26, 0.09), (0, 0.63, 0.05), fib, bevel=0.03, parent=lid, seg=3)
    box((2.30, 1.10, 0.02), (0, 0.63, 0.100), mat('lidfoam', (0.035, 0.035, 0.036), 0.95, bump=1, bscale=50), parent=lid)
    # On the inside of the lid, where hands would reach
    sm = mat('lidmarks', (0.32, 0.30, 0.26), 0.9, bump=0.8, bscale=120, dirt=0.4)
    for cx in (-0.62, -0.30):
        for k in range(11):
            for j in range(4):
                x = cx + j * 0.021 + R.uniform(-0.05, 0.05)
                y = 0.55 + R.uniform(-0.18, 0.2)
                tube([(x, y, 0.1112), (x + R.uniform(-0.03, 0.03), y - R.uniform(0.06, 0.2), 0.1112)], 0.0024, sm, False, lid)
    # Mouldings, hinges, struts, a drain and the maker's plate
    for x in (-0.80, -0.27, 0.27, 0.80):
        box((0.055, 0.028, 0.80), (x, -0.642, 0.50), fib, bevel=0.012, parent=e, seg=3)
    for z in (0.10, 0.94):
        box((2.44, 0.03, 0.05), (0, -0.644, z), fib, bevel=0.012, parent=e, seg=3)
    st_ = steel(0.55)
    for x in (-0.85, 0, 0.85):
        cyl(0.016, 0.16, (x, 0.645, 1.03), st_, (0, PI / 2, 0), parent=e)
    for x in (-1.10, 1.10):
        tube([(x, 0.02, 1.02), (x, 0.80, 1.74)], 0.011, st_, False, e)
        tube([(x, 0.02, 1.02), (x, 0.45, 1.415)], 0.018, mat('rubber', (0.02, 0.02, 0.02), 0.7), False, e)
    tube([(-0.16, -0.66, 0.90), (-0.16, -0.72, 0.90), (0.16, -0.72, 0.90), (0.16, -0.66, 0.90)], 0.010, st_, parent=e)
    box((0.20, 0.004, 0.085), (0.53, -0.632, 0.76), mat('maker', (0.05, 0.05, 0.055), 0.35, 0.5, dirt=0.3), parent=e, bevel=0.001)
    text('TK-1', 0.045, (0.53, -0.636, 0.76), mat('makertext', (0.7, 0.7, 0.66), 0.5), parent=e, depth=0.0004)
    cyl(0.032, 0.09, (0.98, -0.66, 0.16), st_, (PI / 2, 0, 0), parent=e)
    lathe([(0.001, 0.004), (0.055, 0.004), (0.062, 0.001)], (1.45, -0.75, 0.001), steel(0.3))
    for k in range(3):
        box((0.52, 0.24, 0.035), (-0.55, -0.80 - k * 0.24 + 0.05, 0.60 - k * 0.20), mat('steptread', (0.12, 0.10, 0.08), 0.6, bump=0.8, bscale=180, dirt=0.4), parent=e)
    for x in (-0.79, -0.31):
        tube([(x, -0.68, 0.60), (x, -1.32, 0.02)], 0.014, st_, False, e)
        tube([(x, -0.68, 0.60), (x, -0.68, 0.02)], 0.014, st_, False, e)
    pipe = mat('pipe', (0.30, 0.17, 0.09), 0.5, 0.5, dirt=0.7, dirtc=(0.07, 0.10, 0.075), dscale=5)
    for z, r in ((2.42, 0.05), (2.28, 0.032), (2.2, 0.022)):
        tube([(-2.5, 2.60, z), (2.5, 2.60, z)], r, pipe, False)
    tube([(1.75, 2.6, 2.28), (1.75, 2.55, 1.3), (1.6, 1.8, 0.55), (1.35, 1.2, 0.35)], 0.024, mat('hose', (0.03, 0.03, 0.03), 0.5))
    box((0.55, 0.32, 0.75), (-2.1, 2.45, 1.2), mat('panel', (0.36, 0.36, 0.33), 0.45, 0.3, dirt=0.4))
    for k in range(3):
        cyl(0.045, 0.02, (-2.24 + k * 0.14, 2.28, 1.42), mat('gauge', (0.65, 0.63, 0.55), 0.2, coat=1), (PI / 2, 0, 0))
    # Wet footprints. They go to the tank and do not come back.
    wet = mat('footwet', (0.018, 0.020, 0.018), 0.03, dirt=0, coat=1)
    for k in range(6):
        s = 1 if k % 2 else -1
        x, y = -1.75 + k * 0.30, -2.05 + k * 0.33
        a = -0.75
        for u, v, r, sc in ((0, 0.055, 0.046, (0.95, 1.1, 0.03)), (0.006 * s, -0.075, 0.034, (0.95, 1.1, 0.03)), (0.022 * s, -0.01, 0.024, (0.8, 2.0, 0.03))):
            px, py = u + s * 0.09, v
            ball(r, (x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a), 0.001), wet, sc, rot=(0, 0, a))
        for q in range(5):
            px, py = s * 0.09 + s * (-0.030 + q * 0.0155), 0.118 - 0.007 * q
            ball(0.0115 - q * 0.0011, (x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a), 0.001), wet, (1, 1, 0.08))
    tube_light(0, 0.2, 2.7, 0.18)
    camera((-1.45, -2.60, 1.78), (0.24, 0.55, 0.78), 24, 8, 3.2, 0.012, 14)
    return dict(look='color70', seed=82)


def tape_deck():
    pad = mat('foamwall', (0.070, 0.062, 0.050), 0.97, bump=0.6, bscale=420, dirt=0.5, dirtc=(0.12, 0.095, 0.06), dscale=2.2, sheen=0.15)
    shell(-2, 2, -2.4, 1.2, 2.6, lino((0.16, 0.15, 0.13), (0.14, 0.13, 0.115)), pad, acoustic())
    box((3.2, 0.72, 0.045), (0, 0.72, 0.78), mat('bench', (0.24, 0.15, 0.08), 0.42, brush=(3, 40, 40), dirt=0.4, coat=0.2))
    kit.foam_wall(4.2, 1.2, (0, 1.2, 0.10), 0, pad)
    kit.foam_wall(1.2, 1.2, (-1.53, 1.2, 1.30), 0, pad)
    kit.foam_wall(1.2, 1.2, (1.73, 1.2, 1.30), 0, pad)
    kit.foam_wall(3.6, 2.6, (2.0, -0.6, 0), -PI / 2, pad)
    kit.foam_wall(3.6, 2.6, (-2.0, -0.6, 0), PI / 2, pad)
    box((1.9, 0.05, 0.75), (0.1, 1.17, 1.72), mat('darkglass', (0.002, 0.002, 0.003), 0.015, dirt=0.0, coat=1.0), bevel=0)
    for z in (1.33, 2.11):
        box((2.02, 0.09, 0.06), (0.1, 1.16, z), steel(0.3))
    face, black = mat('deckface', (0.44, 0.44, 0.41), 0.34, 0.85, brush=(2, 90, 90), dirt=0.35), mat('deckblack', (0.02, 0.02, 0.021), 0.42, dirt=0.3)
    e = group((0, 0.72, 0.80), 0.0)
    box((0.62, 0.30, 0.76), (0, 0.10, 0.38), black, bevel=0.01, parent=e)
    box((0.58, 0.012, 0.44), (0, -0.056, 0.51), face, parent=e)
    box((0.58, 0.012, 0.23), (0, -0.056, 0.15), face, parent=e)
    tape = mat('tape', (0.045, 0.022, 0.012), 0.22, dirt=0.1, coat=0.4)
    alu = mat('reel', (0.55, 0.55, 0.53), 0.25, 1.0, dirt=0.25, dscale=8)
    for x, fill in ((-0.142, 0.125), (0.142, 0.055)):
        cyl(fill, 0.016, (x, -0.078, 0.585), tape, (PI / 2, 0, 0), 96, e, 0.001)
        cyl(0.040, 0.026, (x, -0.080, 0.585), alu, (PI / 2, 0, 0), 48, e)
        for t in range(3):
            a = t * 2 * PI / 3 + x * 9
            for y in (-0.092, -0.066):
                box((0.047, 0.0014, 0.102), (x + 0.082 * math.sin(a), y, 0.585 + 0.082 * math.cos(a)), alu, (0, a, 0), 0.0006, e)
        for y in (-0.092, -0.066):
            tube([(x + 0.132 * math.cos(t), y, 0.585 + 0.132 * math.sin(t)) for t in np.linspace(0, 6.2832, 49)], 0.0024, alu, parent=e)
    box((0.21, 0.035, 0.062), (0, -0.075, 0.395), black, bevel=0.006, parent=e)
    tube([(-0.142 - 0.122, -0.079, 0.565), (-0.20, -0.079, 0.40), (-0.09, -0.098, 0.385), (0.09, -0.098, 0.385), (0.20, -0.079, 0.40), (0.142 + 0.05, -0.079, 0.565)], 0.0022, tape, parent=e)
    for x in (-0.145, 0.145):
        q = box((0.125, 0.008, 0.075), (x, -0.066, 0.19), mat('vu', (0.62, 0.52, 0.30), 0.3, dirt=0.3, dscale=14), parent=e)
        box((0.0014, 0.001, 0.052), (x + 0.018, -0.0715, 0.188), black, (0, 0.65, 0), 0, e)  # the needles are up
        box((0.135, 0.006, 0.085), (x, -0.062, 0.19), black, parent=e)
    for k in range(6):
        cyl(0.015, 0.024, (-0.215 + k * 0.086, -0.074, 0.088), black, (PI / 2, 0, 0), parent=e)
    box((0.10, 0.002, 0.034), (0.21, -0.064, 0.695), mat('reeltag', (0.70, 0.66, 0.52), 0.8, dirt=0.3), parent=e)
    text('REEL 44', 0.019, (0.21, -0.066, 0.695), mat('evtext', (0.01, 0.01, 0.01), 0.5), parent=e, depth=0.0002)
    for k in range(8):
        a = 0.03 * math.sin(k * 2.1)
        box((0.185, 0.185, 0.018), (0.72 + 0.008 * math.sin(k * 5), 0.72, 0.812 + k * 0.0185), mat(f'tapebox{k % 3}', [(0.17, 0.075, 0.05), (0.33, 0.29, 0.21), (0.11, 0.125, 0.13)][k % 3], 0.8, dirt=0.65, dscale=6), (0, 0, a), 0.001)
    m = group((-0.66, 0.60, 0.803), 0.5)
    cyl(0.055, 0.02, (0, 0, 0.01), black, parent=m)
    tube([(0, 0, 0.02), (0, 0, 0.24), (0, -0.03, 0.28)], 0.006, steel(0.5), parent=m)
    ball(0.024, (0, -0.055, 0.29), steel(0.3), (1, 1.9, 1), parent=m)
    tube([(-0.2, 1.0, 0.82), (-0.5, 0.98, 0.81), (-0.62, 0.75, 0.81)], 0.004, black)
    paper((-0.36, 0.52, 0.806), (0, 0, 0.12), curl=0.006)
    # Another person's reflection, on the observation side
    p = human('clerk', (1.50, -0.52, 0), PI + 0.35)
    st = list(p.children)
    while st:
        o = st.pop()
        st += list(o.children)
        o.visible_camera = o.visible_shadow = o.visible_diffuse = False
    area((1.35, 0.42, 2.25), (1.50, -0.52, 1.55), 0.3, 0.30)
    area((-1.2, -0.5, 2.3), (0, 0.7, 0.9), 0.5, 13, (1, 0.93, 0.8))
    camera((-0.50, -0.86, 1.52), (0.05, 0.75, 1.24), 32, 3.2, 1.66, 0.004, 5)
    return dict(look='color70', seed=44)


def lift_shaft():
    kit.FOG.update(color=(0.004, 0.004, 0.0045), density=0.007)
    c = lambda p: mat('shaftwall' + p, (0.17, 0.165, 0.15), 0.90, tile=(2.4, 1.2), proj=p, groutw=0.012, grout=(0.10, 0.09, 0.08), bump=0.8, bscale=22, dirt=0.7, dirtc=(0.07, 0.055, 0.04), dscale=0.6)
    D, w, d = 118.0, 2.7, 2.5
    for s in (-1, 1):
        box((0.2, d, D), (s * (w / 2 + 0.1), 0, -D / 2 + 1), c('yz'), bevel=0)
        box((w + 0.4, 0.2, D), (0, s * (d / 2 + 0.1), -D / 2 + 1), c('xz'), bevel=0)
    rail, grease = steel(0.4), mat('grease', (0.03, 0.022, 0.014), 0.25, 0.4, dirt=0.4, coat=0.3)
    for s in (-1, 1):
        box((0.05, 0.10, D), (s * (w / 2 - 0.05), 0.1, -D / 2 + 1), rail, bevel=0.003)
        box((0.11, 0.02, D), (s * (w / 2 - 0.02), 0.1, -D / 2 + 1), rail, bevel=0)
    for k in range(4):
        tube([(-0.12 + k * 0.08, 0.12, 1), (-0.12 + k * 0.08, 0.12, -D)], 0.008, grease, False)
    tube([(-1.0, 1.15, 1), (-1.0, 1.12, -20), (-0.95, 1.15, -60), (-1.0, 1.15, -D)], 0.018, grease)
    beam = mat('beam', (0.040, 0.037, 0.033), 0.75, 0.3, dirt=0.7, dirtc=(0.065, 0.036, 0.020))
    for k in range(28):
        z = -1.2 - k * 4.1
        for s in (-1, 1):
            box((w, 0.10, 0.16), (0, s * (d / 2 - 0.05), z), beam)
        # Landing doors stop after the third; the lamps do not
        if k < 4:
            box((1.35, 0.05, 2.2), (0, -d / 2 + 0.03, z - 2.2), mat('liftdoor', (0.28, 0.29, 0.28), 0.4, 0.6, dirt=0.5))
            text(['G', 'SL1', 'SL2', 'SL3'][k], 0.26, (-0.92, -d / 2 + 0.012, z - 1.4), mat('shaftmark', (0.62, 0.50, 0.08), 0.7, dirt=0.5), (PI / 2, 0, PI))
        cage = group((w / 2 - 0.10, -0.72, z + 0.7))
        ball(0.055, (0, 0, 0), glow('shaftlamp', (1, 0.66, 0.32), 22), (0.8, 0.8, 1.2), parent=cage, n=12)
        for a in range(4):
            tube([(0.05, 0, -0.10), (0.075 * math.cos(a * 1.57), 0.075 * math.sin(a * 1.57), 0), (0.05, 0, 0.12)], 0.0035, grease, parent=cage)
        point((w / 2 - 0.22, -0.72, z + 0.7), 7.0, (1, 0.66, 0.34), 0.05)
    ladder = steel(0.3)
    for x in (-0.95, -0.6):
        tube([(x, d / 2 - 0.12, 1), (x, d / 2 - 0.12, -D)], 0.017, ladder, False)
    for k in range(230):
        tube([(-0.95, d / 2 - 0.12, 0.7 - k * 0.3), (-0.6, d / 2 - 0.12, 0.7 - k * 0.3)], 0.010, ladder, False)
    # The sill of the landing it was taken from, and the photographer's lamp
    box((4.2, 0.55, 0.05), (0, -1.42, 1.02), steel(0.45), bevel=0.004)
    for q in range(5):
        box((4.2, 0.012, 0.012), (0, -1.40 + q * 0.05, 1.05), steel(0.3), bevel=0.002)
    camera((-0.18, -0.80, 2.25), (0.06, 0.16, -14), 19, 8, 12, 0.07, 4)
    return dict(look='color70', seed=3)


def stairwell():
    kit.FOG.update(color=(0.010, 0.011, 0.010), density=0.011)
    L, W, H = 4.6, 1.25, 3.3  # inner opening, flight width, storey height
    conc = mat('stairconc', (0.36, 0.35, 0.31), 0.8, bump=0.6, bscale=30, dirt=0.5, dirtc=(0.12, 0.10, 0.075), dscale=0.9)
    paint = lambda p: mat('stairwall' + p, (0.42, 0.43, 0.36), 0.6, bump=0.3, bscale=70, dirt=0.45, dscale=0.5)
    T, half = 44, L / 2
    for s in (-1, 1):
        box((0.2, L + 2 * W, H * T), (s * (half + W + 0.1), 0, H * T / 2), paint('x'), bevel=0)
        box((L + 2 * W + 0.4, 0.2, H * T), (0, s * (half + W + 0.1), H * T / 2), paint('y'), bevel=0)
    # One storey: four short flights round a square opening
    root = group((0, 0, -500))
    rl, rail = mat('stairrail', (0.05, 0.09, 0.07), 0.4, dirt=0.4, coat=0.3), mat('handrail', (0.13, 0.065, 0.03), 0.3, dirt=0.3, coat=0.5)
    for q in range(4):
        a = q * PI / 2
        ca, sa = math.cos(a), math.sin(a)
        at = lambda x, y, z: (x * ca - y * sa, x * sa + y * ca, z)
        z0, z1 = q * H / 4, (q + 1) * H / 4
        run = L
        n = 6
        slab = box((run / math.cos(math.atan2(H / 4, run)), W, 0.14), at(0, -(half + W / 2), (z0 + z1) / 2 - 0.10), conc, (0, -math.atan2(H / 4, run), 0) if q % 4 == 0 else (0, 0, 0), 0.004, root)
        slab.rotation_euler = (Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(-math.atan2(H / 4, run), 3, 'Y')).to_euler()
        for k in range(n):
            x = -half + (k + 0.5) * run / n
            box((run / n + 0.02, W, H / 4 / n), at(x, -(half + W / 2), z0 + (k + 0.5) * H / 4 / n), conc, (0, 0, a), 0.004, root)
        box((W, W, 0.16), at(half + W / 2, -(half + W / 2), z1 - 0.08), conc, (0, 0, a), 0.004, root)
        for k in range(24):
            t = k / 23
            x, z = -half + t * run, z0 + t * (z1 - z0)
            tube([at(x, -half - 0.03, z), at(x, -half - 0.03, z + 0.95)], 0.0085, rl, False, root)
        tube([at(-half, -half - 0.03, z0 + 0.98), at(half, -half - 0.03, z1 + 0.98)], 0.030, rail, False, root)
        tube([at(-half, -half - 0.03, z0 + 0.12), at(half, -half - 0.03, z1 + 0.12)], 0.014, rl, False, root)
    lamp = glow('stairlamp', (0.95, 1.0, 0.85), 18)
    for t in range(T):
        clone(root, (0, 0, t * H), 0)
        on = t not in (5, 6, 17)
        x = half + W - 0.06 if t % 2 else -(half + W - 0.06)
        box((0.06, 1.1, 0.12), (x, 0.9, t * H + 2.5), lamp if on else mat('deadtube', (0.32, 0.32, 0.29), 0.35, dirt=0.3))
    # Someone is looking over the rail, a little above the unlit landings
    z = 3 * H + H * 0.25 + 1.14
    who = human('clerk', (0.9, -half + 0.10, z + 0.16), PI, only_head=True)
    who.rotation_euler = (1.25, 0, PI)
    for dx in (-0.28, 0.30):
        for f in range(4):
            tube([(0.9 + dx + f * 0.02, -half - 0.07, z - 0.14), (0.9 + dx + f * 0.02, -half + 0.012, z - 0.125), (0.9 + dx + f * 0.02, -half + 0.012, z - 0.19)], 0.009, mat('skinx', (0.42, 0.33, 0.27), 0.5))
    camera((0.30, 0.95, 1.1), (0.05, -0.75, 40), 22, 5.6, 12, 0.10)
    return dict(look='print90', seed=97)


def vault():
    kit.FOG.update(color=(0.003, 0.003, 0.003), density=0.05)
    shell(-3.2, 3.2, -2, 26, 3.0, mat('vaultfloor', (0.26, 0.25, 0.22), 0.4, bump=0.3, bscale=40, dirt=0.5, wet=0.3), mat('vaultwall', (0.34, 0.33, 0.30), 0.85, bump=0.6, dirt=0.5), mat('conc', (0.30, 0.29, 0.26), 0.9, bump=0.7, bscale=30, dirt=0.6))
    up = steel(0.22)
    kraft = [mat(f'box{i}', c, 0.85, bump=0.4, bscale=130, dirt=0.4, dscale=3) for i, c in enumerate([(0.30, 0.20, 0.11), (0.26, 0.18, 0.105), (0.34, 0.24, 0.14), (0.22, 0.21, 0.185)])]
    lab, strg = mat('boxlabel', (0.62, 0.58, 0.46), 0.8, dirt=0.35), mat('tapestr', (0.42, 0.38, 0.28), 0.9)
    for s in (-1, 1):
        for k in range(14):
            y = -0.6 + k * 1.8
            for x in (1.05, 1.72):
                box((0.035, 0.035, 2.75), (s * x, y, 1.375), up, bevel=0.002)
            for lv in range(6):
                z = 0.16 + lv * 0.49
                box((0.72, 1.8, 0.03), (s * 1.39, y + 0.9, z), up, bevel=0.002)
                if k > 10:
                    continue
                for b in range(4):
                    if R.random() < (0.05 if s < 0 else 0.10):
                        continue
                    by = y + 0.25 + b * 0.43
                    o = box((0.40, 0.33, 0.27), (s * (1.30 + R.uniform(-0.02, 0.05)), by, z + 0.15), R.choice(kraft), (0, 0, R.uniform(-0.05, 0.05)), 0.004)
                    box((0.002, 0.13, 0.085), (s * 1.098 - s * 0.0, by, z + 0.17), lab, bevel=0)
    # Box 41, on the floor in the middle of the aisle
    box((0.36, 0.42, 0.28), (0.05, 5.6, 0.145), mat('box41', (0.13, 0.115, 0.095), 0.8, bump=0.5, dirt=0.5), (0, 0, 0.09))
    e = group((0.05, 5.6, 0), 0.09)
    box((0.375, 0.030, 0.292), (0, -0.05, 0.146), strg, parent=e, bevel=0.001)
    box((0.030, 0.435, 0.292), (0.02, 0, 0.146), strg, parent=e, bevel=0.001)
    cyl(0.022, 0.008, (0.02, -0.05, 0.296), mat('seal', (0.28, 0.02, 0.015), 0.3, bump=0.6, coat=0.6), parent=e)
    box((0.13, 0.002, 0.085), (-0.06, -0.2125, 0.17), lab, parent=e, bevel=0)
    text('412', 0.055, (-0.06, -0.2145, 0.17), mat('evtext', (0.01, 0.01, 0.01), 0.5), parent=e)
    tube([(0, 5.35, 3.0), (0, 5.35, 2.36)], 0.006, up, False)
    lathe([(0.02, 0.16), (0.045, 0.13), (0.20, 0.02), (0.205, 0.0), (0.195, 0.004), (0.04, 0.11)], (0, 5.35, 2.22), mat('enamel', (0.05, 0.11, 0.08), 0.3, dirt=0.3, coat=0.4))
    ball(0.035, (0, 5.35, 2.26), glow('vaultbulb', (1, 0.78, 0.48), 40))
    area((0, 5.35, 2.24), (0, 5.35, 0), 0.22, 26, (1, 0.80, 0.52))
    camera((-0.14, -0.9, 1.50), (0.08, 6.2, 0.82), 30, 5.6, 6.2, 0.0, 6)
    return dict(look='digital', note="02-11 '19", seed=41)


# ---------- rooms ----------

def broken_pane(x0, x1, z0, z1, y, cx, cz):
    """Annealed glass struck once at (cx, cz): cracks run out to the frame and cross between, and the middle has gone.
    The faces are clear; what shows is the broken edge, the cracks, and a reflection that differs from piece to piece."""
    glass = pane('brokenglass', (0.93, 0.97, 0.95), 0.006)
    edge_m = mat('glassedge', (0.26, 0.33, 0.30), 0.10, dirt=0.0, coat=1.0)
    crack_m = mat('glasscrack', (0.13, 0.16, 0.15), 0.2, dirt=0.0)
    rays, t = [], 0.1
    while t < 2 * PI - 0.05:
        rays.append(t)
        t += R.choice((0.09, 0.14, 0.20, 0.27, 0.36)) * R.uniform(0.8, 1.2)
    n = len(rays)

    def reach(a):
        dx, dz = math.cos(a), math.sin(a)
        return min(((x1 if dx > 0 else x0) - cx) / dx if abs(dx) > 1e-6 else 9, ((z1 if dz > 0 else z0) - cz) / dz if abs(dz) > 1e-6 else 9)
    # Each crack wanders a little on its way out; both neighbours share it
    bend = [(R.gauss(0, 0.020), R.gauss(0, 0.028)) for _ in rays]

    def on(i, k):
        a, d = rays[i % n], reach(rays[i % n]) * k
        off = (bend[i % n][0] * math.sin(k * 4.4) + bend[i % n][1] * (1 - k) * k * 2.4)
        return (cx + math.cos(a) * d - math.sin(a) * off, cz + math.sin(a) * d + math.cos(a) * off)
    # How far in the glass still reaches, crack by crack; more is left low down, and little at the left where the curtain went
    left = []
    for a in rays:
        d = reach(a)
        keep = R.choice((0.05, 0.07, 0.10, 0.14, 0.20, 0.30, 0.42)) * R.uniform(0.8, 1.2)
        keep *= 1.35 if math.sin(a) < -0.3 else 1.0
        keep *= 0.35 if math.cos(a) < -0.55 and math.sin(a) > -0.35 else 1.0
        left.append(1 - min(0.60, keep / d))
    corner = [(math.atan2(z - cz, x - cx) % (2 * PI), x, z) for x in (x0, x1) for z in (z0, z1)]
    for i in range(n):
        a, b = rays[i], rays[(i + 1) % n] + (2 * PI if i == n - 1 else 0)
        rim = [on(i, 1.0)] + [(x, z) for q, x, z in sorted(corner) for q2 in (q, q + 2 * PI) if a < q2 < b] + [on(i + 1, 1.0)]
        k0, k1 = left[i], left[(i + 1) % n]
        wide = (b - a) * reach(a)
        inner = []
        # The free edge: usually a slant from one crack to the next with a notch in it, sometimes a long point
        if R.random() < 0.34:
            tip = min(k0, k1) - R.uniform(0.05, 0.20)
            m0, m1 = on(i, tip), on(i + 1, tip)
            f = R.uniform(0.2, 0.8)
            inner = [on(i + 1, k1), (m0[0] * f + m1[0] * (1 - f), m0[1] * f + m1[1] * (1 - f)), on(i, k0)]
        else:
            p, q = on(i + 1, k1), on(i, k0)
            inner = [p]
            for f in sorted(R.uniform(0.15, 0.85) for _ in range(1 + int(wide > 0.16) + int(wide > 0.3))):
                g = R.gauss(0, 0.016 + 0.05 * wide)
                r = math.hypot(p[0] - cx, p[1] - cz) + 1e-6
                inner.append((p[0] + (q[0] - p[0]) * f + (p[0] - cx) / r * g, p[1] + (q[1] - p[1]) * f + (p[1] - cz) / r * g))
            inner.append(q)
        side = [on(i, k0 + (1 - k0) * f) for f in (0.33, 0.66)]
        side2 = [on(i + 1, 1 - (1 - k1) * f) for f in (0.33, 0.66)]
        ring = rim + side2 + inner + side
        mx, mz = sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)
        lean, turn = R.gauss(0, 0.030), R.gauss(0, 0.030)
        v = [(x, y + (z - mz) * lean + (x - mx) * turn, z) for x, z in ring]
        o = obj(kit._mesh('shard', v, [tuple(range(len(v)))]), glass)
        o.data.materials.append(edge_m)
        md = o.modifiers.new('t', 'SOLIDIFY')
        md.thickness, md.material_offset_rim = 0.004, 1
        at3 = lambda p: (p[0], y - 0.002 + (p[1] - mz) * lean + (p[0] - mx) * turn, p[1])
        # The broken edge catches the flash unevenly along its length
        for p, q in zip(inner[:-1], inner[1:]):
            tube([at3(p), at3(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)), at3(q)], 0.0016, edge_m, False, taper=[R.uniform(0.1, 1.0), R.choice((0.15, 0.4, 0.9, 1.7)), R.uniform(0.1, 1.0)])
        tube([at3(on(i, 1.0)), *[at3(p) for p in side[::-1]], at3(on(i, k0))], 0.0008, crack_m, False, taper=[R.uniform(0.2, 1.3) for _ in range(4)])
        if wide > 0.13 and R.random() < 0.55 and min(k0, k1) < 0.86:  # a crack across the piece
            c0, c1 = 1 - (1 - k0) * R.uniform(0.3, 0.7), 1 - (1 - k1) * R.uniform(0.3, 0.7)
            p, q = on(i, c0), on(i + 1, c1)
            tube([at3(p), at3(((p[0] + q[0]) / 2 + R.gauss(0, 0.008), (p[1] + q[1]) / 2 + R.gauss(0, 0.008))), at3(q)], 0.0007, crack_m, False)
    for k in range(150):  # inside, too few pieces: slivers on the sill, the carpet and the stand
        r = R.random() ** 2.2 * 0.055 + 0.006
        a, sharp = R.uniform(0, 6.28), R.uniform(0.25, 0.9)
        sill = k < 34
        x, py, pz = (R.uniform(-0.66, 0.68), R.uniform(2.445, 2.52), 0.652) if sill else (R.gauss(0.05, 0.42), 2.40 - abs(R.gauss(0, 0.42)), 0.004)
        r = min(r, 0.028) if sill else r
        tip = R.uniform(0.0, 0.45) * r
        pts = [(x, py, pz), (x + r * math.cos(a), py + r * math.sin(a), pz + tip), (x + r * 0.7 * math.cos(a + sharp), py + r * 0.7 * math.sin(a + sharp), pz + tip * 0.4)]
        if R.random() < 0.4:
            pts.append((x + r * 0.35 * math.cos(a + sharp * 1.7), py + r * 0.35 * math.sin(a + sharp * 1.7), pz))
        o = obj(kit._mesh('sliver', pts, [tuple(range(len(pts)))]), glass)
        o.data.materials.append(edge_m)
        md = o.modifiers.new('t', 'SOLIDIFY')
        md.thickness, md.material_offset_rim = 0.003, 1


def window_74():
    sky(0.0006, 0.0007, 0.001, 0.6)
    wp = mat('wallpaper', (0.36, 0.30, 0.18), 0.8, tile=(0.085, 9), proj='xz', groutw=0.028, grout=(0.21, 0.14, 0.07), c2=(0.30, 0.24, 0.13), dirt=0.4)
    carpet = mat('carpet', (0.13, 0.045, 0.03), 1.0, bump=1, bscale=260, dirt=0.4, sheen=0.4)
    box((5.4, 6, 0.1), (0, 0, -0.05), carpet, bevel=0)
    box((5.4, 6, 0.1), (0, 0, 2.75), mat('hotelceil', (0.55, 0.52, 0.45), 0.9, dirt=0.4), bevel=0)
    for s in (-1, 1):
        box((0.1, 6, 2.8), (s * 2.7, 0, 1.4), mat('wallpaperx', (0.33, 0.27, 0.15), 0.8, dirt=0.4, tile=(0.085, 9), proj='yz', groutw=0.028, grout=(0.21, 0.14, 0.07)), bevel=0)
    for x0, x1, z0, z1 in ((-2.7, -0.75, 0, 2.8), (0.75, 2.7, 0, 2.8), (-0.75, 0.75, 0, 0.62), (-0.75, 0.75, 2.25, 2.8)):
        box((x1 - x0, 0.18, z1 - z0), ((x0 + x1) / 2, 2.6, (z0 + z1) / 2), wp, bevel=0)
    fr = mat('windowframe', (0.48, 0.45, 0.37), 0.5, dirt=0.4)
    for x in (-0.74, 0.74):
        box((0.07, 0.16, 1.70), (x, 2.58, 1.44), fr)
    for z in (0.62, 2.26):
        box((1.56, 0.24, 0.06), (0, 2.55, z), fr)
    # What is left of the pane
    broken_pane(-0.705, 0.705, 0.65, 2.23, 2.59, 0.16, 1.52)
    cur = mat('curtain', (0.28, 0.20, 0.09), 0.9, bump=0.5, bscale=180, dirt=0.3, sheen=0.3)
    tube([(-1.25, 2.42, 2.42), (1.25, 2.42, 2.42)], 0.016, mat('lampbrass', (0.42, 0.27, 0.09), 0.3, 1.0, dirt=0.4), False)
    cloth(0.62, 2.0, (0.98, 2.42, 1.42), cur, (PI / 2, 0, 0), 0.055, 2.4)
    # The other curtain has been drawn out through the opening
    cloth(0.62, 2.0, (-0.66, 2.42, 1.42), cur, (PI / 2, 0, 0), 0.05, 2.2, 80, lambda u, v: -1.35 * (1 - v) ** 1.6 * u ** 1.3)
    for x, slept in ((-1.62, True), (1.62, False)):
        e = group((x, 1.28, 0), 0)
        hb = mat('headboard', (0.17, 0.08, 0.035), 0.35, brush=(3, 40, 40), dirt=0.25, coat=0.4)
        box((1.15, 0.05, 0.95), (0, 1.05, 0.5), hb, parent=e)
        box((1.05, 1.98, 0.32), (0, 0, 0.27), mat('hotelmattress', (0.50, 0.47, 0.40), 0.9, dirt=0.2), bevel=0.03, parent=e, seg=4)
        sp = mat('spread', (0.22, 0.13, 0.05), 0.95, bump=0.8, bscale=90, dirt=0.3, sheen=0.3)
        sh = mat('sheet', (0.62, 0.61, 0.56), 0.92, bump=0.35, bscale=200, dirt=0.2)
        kit.bedding('thrown' if slept else 'made', e, sh, sp, sh, (0, 0, -0.03), (1.20, 1.03, 1.0))
    ns = mat('nightstand', (0.17, 0.08, 0.035), 0.35, brush=(3, 40, 40), dirt=0.25, coat=0.4)
    box((0.48, 0.40, 0.55), (-0.72, 2.18, 0.275), ns)
    ph = mat('bakelite', (0.012, 0.012, 0.013), 0.15, dirt=0.15, coat=0.8)
    box((0.17, 0.15, 0.07), (-0.620, 2.160, 0.59), ph, bevel=0.025, seg=4)
    cyl(0.043, 0.012, (-0.620, 2.125, 0.628), steel(0.5), (0.4, 0, 0))
    tube([(-0.800, 2.000, 0.585), (-0.820, 2.060, 0.60), (-0.830, 2.160, 0.60), (-0.820, 2.210, 0.585)], 0.017, ph)
    lathe([(0.06, 0), (0.05, 0.03), (0.02, 0.06), (0.03, 0.16), (0.012, 0.24)], (-0.820, 2.300, 0.55), mat('lampbase', (0.30, 0.24, 0.12), 0.25, coat=0.7))
    lathe([(0.13, 0.22), (0.085, 0.42)], (-0.820, 2.300, 0.55), glow('shadelit', (1, 0.60, 0.25), 1.7))
    point((-0.820, 2.300, 0.87), 14, (1, 0.62, 0.30), 0.05)
    # The city, ten floors up
    for k in range(13):
        x, y, h = -66 + k * 11.0, 70 + (k * 17) % 40, 4 + (k * 11) % 17
        box((10, 8, 90), (x, y, h - 45), mat('tower', (0.010, 0.010, 0.011), 0.95, dirt=0.3), bevel=0)
        for w in range(160):
            if R.random() < 0.13:
                b = R.randrange(5)
                quad(R.uniform(0.22, 0.42), R.uniform(0.25, 0.60), (x - 4.2 + (w % 9) * 1.05, y - 4.05, h - 1.6 - (w // 9) * 3.1), glow(f'citylight{b}', (1, 0.72, 0.38), (0.015, 0.03, 0.06, 0.10, 0.22)[b]), (PI / 2, 0, 0))
    camera((0.30, -2.15, 1.50), (-0.05, 2.5, 1.10), 27, 7, 4.3, 0.012, 34)
    return dict(look='bw', seed=74)


def room_4b2():
    wallt = lambda p: mat('obs' + p, (0.42, 0.43, 0.37), 0.35, tile=(0.2, 0.2), proj=p, groutw=0.005, grout=(0.19, 0.18, 0.15), dirt=0.4, dscale=0.9, coat=0.3)
    shell(-2.5, 2.5, -2.5, 2.5, 2.6, lino((0.24, 0.25, 0.21), (0.21, 0.215, 0.185)), (wallt('yz'), wallt('xz')), acoustic())
    box((1.8, 0.04, 0.8), (-2.48 + 0.0, 0.2, 1.55), mat('darkglass', (0.002, 0.002, 0.003), 0.015, dirt=0.0, coat=1.0), (0, 0, PI / 2), 0)
    n = 0
    down = {3, 7, 8, 12, 14, 17}
    wire = mat('lead', (0.10, 0.11, 0.12), 0.5)
    for r in range(4):
        for c in range(5):
            n += 1
            x, y = -1.35 + c * 0.66, -1.15 + r * 0.82
            ch = plain_chair((x + R.uniform(-0.03, 0.03), y, 0), PI + R.uniform(-0.12, 0.12), (0.22, 0.12, 0.055))
            if n in down:
                a = R.uniform(-0.5, 0.5)
                ch.rotation_euler = (PI / 2 * 0.98, 0, PI + a)
                ch.location = (x, y + 0.1, 0.02 + 0.215)
            tube([(x, y - 0.1, 0.46), (x + 0.12, y + 0.1, 0.2), (x + 0.2, y + 0.3, 0.012), (x + R.uniform(0, 0.5), y + 0.7, 0.012)], 0.0025, wire)
    plain_chair((2.12, 2.12, 0), -PI / 4 + PI - PI / 2 * 0, (0.22, 0.12, 0.055))
    t = group((-0.1, 2.05, 0))
    box((0.8, 0.42, 0.03), (0, 0, 0.73), mat('desktop', (0.38, 0.31, 0.22), 0.4, dirt=0.35, dscale=3, coat=0.15), parent=t)
    for x in (-0.36, 0.36):
        tube([(x, 0, 0), (x, 0, 0.72)], 0.018, steel(0.4), False, t)
    mm = mat('metrowood', (0.16, 0.075, 0.03), 0.3, brush=(9, 9, 50), coat=0.6)
    v = [(-0.06, -0.06, 0), (0.06, -0.06, 0), (0.06, 0.06, 0), (-0.06, 0.06, 0), (-0.028, -0.03, 0.22), (0.028, -0.03, 0.22), (0.028, 0.03, 0.22), (-0.028, 0.03, 0.22)]
    me = obj(kit._mesh('metro', v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]), mm, (0, 0, 0.745), parent=t)
    tube([(0, -0.062, 0.775), (0.075, -0.05, 0.955)], 0.0022, steel(0.7), False, t)
    box((0.02, 0.008, 0.016), (0.052, -0.054, 0.90), steel(0.7), (0, 0.4, 0), parent=t)
    for x, y in ((-1.2, -0.8), (1.2, -0.8), (-1.2, 1.4), (1.2, 1.4)):
        tube_light(x, y, 2.6, {(-1.2, 1.4): 0.9, (1.2, -0.8): 0.10}.get((x, y), 0.0))
    camera((-1.98, -2.2, 1.78), (0.65, 1.2, 0.55), 21, 8, 3.0, 0.0, 5)
    return dict(look='print90', seed=95)


def clock_0419():
    wall = mat('clockwall', (0.46, 0.45, 0.38), 0.6, bump=0.45, bscale=110, dirt=0.5, dirtc=(0.25, 0.20, 0.12), dscale=1.1)
    box((5, 0.1, 4), (0, 0.05, 2), wall, bevel=0)
    box((5, 0.02, 1.4), (0, -0.004, 0.6), mat('dado2', (0.115, 0.15, 0.125), 0.34, dirt=0.4, coat=0.2), bevel=0)
    wall_clock((0, -0.002, 2.05), hh=4, mm=19, r=0.17)
    # Ghost of the clock that hung there before, and its replacement's box
    tube([(0.0, -0.01, 1.87), (0.012, -0.012, 1.62), (-0.01, -0.012, 1.42), (0.0, -0.012, 1.30)], 0.0035, mat('cable2', (0.40, 0.39, 0.33), 0.6))
    box((0.085, 0.02, 0.125), (0, -0.012, 1.25), mat('socket', (0.55, 0.53, 0.45), 0.4))
    paper((0.52, -0.004, 1.86), (PI / 2, 0.02, 0), curl=0.0)
    box((0.10, 0.0006, 0.022), (0.52, -0.0048, 1.997), mat('sellotape', (0.55, 0.50, 0.34), 0.25, coat=0.5), (0, 0.06, 0), 0)
    text('OUT OF\nORDER', 0.05, (0.52, -0.0052, 1.88), mat('evtext', (0.01, 0.01, 0.01), 0.5), (PI / 2, 0.02, 0))
    cloth(0.24, 0.62, (-0.62, -0.003, 2.32), mat('peel', (0.40, 0.385, 0.31), 0.7, dirt=0.5), (PI / 2, 0, 0), 0.002, 2, 40, lambda u, v: 0.06 * max(0, 0.45 - v) ** 1.2)
    area((1.1, -1.8, 2.85), (0, 0, 2), 0.6, 15, (0.92, 1, 0.9))
    camera((-0.36, -1.32, 1.80), (0.06, 0, 2.0), 42, 4, 1.38, 0.018, 3.2)
    return dict(look='digital', note="10-14 '09", seed=19)


def station_2005():
    sky(0.7, 0.75, 0.7, 0.6)
    line = mat('floodwall', (0.42, 0.42, 0.33), 0.75, bump=0.5, bscale=40, dirt=0.8, dirtc=(0.10, 0.085, 0.045), dscale=0.8, low=2.6)
    shell(-3.4, 3.4, -2.2, 9.5, 2.9, mat('silt', (0.09, 0.07, 0.04), 0.6, bump=1, bscale=9, dirt=0.4, wet=0.8), line, acoustic(), skirt=False)
    w = quad(6.8, 11.7, (0, 3.65, 0.30), mat('floodwater', (0.030, 0.024, 0.012), 0.03, dirt=0.35, dirtc=(0.10, 0.085, 0.04), dscale=1.3, coat=1), sub=160)
    for v in w.data.vertices:
        v.co.z = 0.0028 * (math.sin(v.co.x * 7 + v.co.y * 3) + math.sin(v.co.y * 9 - v.co.x * 4) * 0.7)
    w.data.polygons.foreach_set('use_smooth', [True] * len(w.data.polygons))
    ceiling_life(-3.4, 3.4, -2, 9.4, 2.9, 34, 9, 3)
    for n, (x, y, r) in enumerate(((-2.2, 1.6, 1.5), (-2.1, 3.9, 1.62), (-2.25, 6.3, 1.55), (2.2, 2.1, -1.5), (1.5, 4.6, -1.05), (2.2, 6.6, -1.6))):
        bed((x, y, 0.0 if n != 4 else 0.12), r, True, n % 3 == 0, (0.13, 0.12, 0.08), 0.03, (0.33, 0.30, 0.19))
    d = door((0.25, 9.42, 0), 0, 1.05, 2.1, (0.27, 0.27, 0.21), False)
    sc = mat('scratchwood', (0.62, 0.50, 0.32), 0.9, bump=0.6, dirt=0.3)
    for k in range(260):
        x, z = 0.25 + R.gauss(0, 0.19), 1.22 + R.gauss(0, 0.27)
        if abs(x - 0.25) < 0.47:
            tube([(x, 9.394, z), (x + R.uniform(-0.03, 0.03), 9.394, z - R.uniform(0.07, 0.26))], R.uniform(0.0022, 0.0042), sc, False)
    tube([(0.55, 9.35, 1.02), (0.76, 9.33, 1.02)], 0.016, steel(0.4), False)
    pl = mat('plasticjug', (0.55, 0.60, 0.58), 0.25, dirt=0.3, coat=0.3)
    for x, y in ((0.5, 3.2), (-0.7, 5.0), (0.1, 6.9)):
        cyl(0.07, 0.24, (x, y, 0.33), pl, (PI / 2 - 0.12, 0, R.uniform(0, 3)))
    for k in range(9):
        paper((R.uniform(-1.2, 1.6), R.uniform(0.5, 7), 0.305), (0, 0, R.uniform(0, 6)), m=mat('wetpaper', (0.30, 0.265, 0.17), 0.35, dirt=0.85, dirtc=(0.12, 0.095, 0.05), dscale=7, coat=0.3), curl=0.002)
    for y in (2.0, 5.6):
        box((0.05, 1.3, 1.0), (3.38, y, 2.0), glow('floodday', (0.88, 1.0, 0.86), 3.4), bevel=0)
        for b in range(-3, 4):
            tube([(3.32, y + b * 0.18, 1.5), (3.32, y + b * 0.18, 2.5)], 0.010, steel(0.2), False)
    for k in range(3):
        box((0.6, 0.6, 0.02), (-0.75 + k * 0.62, 2.0 + k * 1.9, 0.305), acoustic(), (0.05, 0.04 * k, 0.5 + k))
    camera((-0.35, -1.75, 1.72), (0.18, 6.8, 0.82), 25, 7, 4.5, -0.008, 10)
    return dict(look='digital', note="09-09 '05", seed=5)


def eternal_bed():
    wall = mat('wardwall', (0.50, 0.51, 0.45), 0.55, bump=0.3, bscale=80, dirt=0.4, dirtc=(0.26, 0.21, 0.13), dscale=0.7)
    shell(-2.3, 2.5, -2.8, 1.5, 2.7, lino((0.25, 0.27, 0.25), (0.22, 0.235, 0.22)), wall, acoustic())
    bed((0.55, 0.20, 0), 0.0, True, True, (0.20, 0.22, 0.26), 0.055, (0.55, 0.56, 0.54))
    # The game: a flat green field and a square sun, seen from no particular place
    h, w = 240, 320
    a = np.zeros((h, w, 3), np.float32)
    a[:] = (0.25, 0.42, 0.70)
    a[150:] = (0.13, 0.27, 0.07)
    rs = np.random.default_rng(4)
    for y in range(150, h):
        k = max(1, (y - 146) // 7)
        a[y] *= np.repeat(0.75 + 0.5 * np.random.default_rng((y - 150) // max(3, k)).random(w // (k * 2) + 2), k * 2)[:w, None]
    a[34:58, 226:250] = (1.0, 0.95, 0.65)
    for x, t in ((40, 92), (92, 108), (262, 100)):
        a[t:150, x + 9:x + 17] = (0.12, 0.075, 0.03)
        a[t - 18:t + 16, x:x + 26] = (0.05, 0.14, 0.03)
    a[118:150, 158:172] = (0.17, 0.10, 0.045)  # a house with its door open
    a[104:150, 146:184] = np.where((np.arange(146, 184)[None, :, None] > 158) & (np.arange(146, 184)[None, :, None] < 168) & (np.arange(104, 150)[:, None, None] > 126), 0.004, a[104:150, 146:184] * 0 + (0.20, 0.13, 0.06))
    a[::2] *= 0.82
    e = group((0.55, -1.78, 0), PI)
    cart = steel(0.35)
    box((0.70, 0.52, 0.03), (0, 0, 0.72), cart, parent=e)
    box((0.70, 0.52, 0.03), (0, 0, 0.25), cart, parent=e)
    for x in (-0.33, 0.33):
        for y in (-0.24, 0.24):
            tube([(x, y, 0.03), (x, y, 0.72)], 0.012, cart, False, e)
    # The scanned set is 0.40 m wide; ward sets were larger
    tv = prop('television_02', (0.50, -1.80, 0.735), PI - 0.10, 0.56)
    k_ = 0.56 / 0.41
    scr = quad(0.262 * k_, 0.205 * k_, (-0.028 * k_, -0.169 * k_, 0.262 * k_), glow('game', (1, 1, 1), 7.5, picture('game', a)), (PI / 2, 0, 0), 14, tv)
    for v in scr.data.vertices:
        v.co.z += 0.012 * (1 - (v.co.x / (0.131 * k_)) ** 2 - 0.6 * (v.co.y / (0.102 * k_)) ** 2)
    area((0.52, -1.42, 1.02), (0.55, 0.4, 0.75), 0.34, 6.5, (0.62, 0.86, 1.0))
    prop('gaming_console', (0.55, -1.76, 0.265), PI, 0.10)
    pad_ = prop('gamepad', (0.50, -0.22, 0.700), 2.95, 0.024)
    pad_.rotation_euler[0] = 0.02
    blk = mat('controller', (0.030, 0.030, 0.033), 0.38, dirt=0.35)
    tube([(0.45, 0.0, 0.70), (0.72, -0.40, 0.69), (0.98, -0.75, 0.62), (1.08, -1.15, 0.35), (0.90, -1.45, 0.05), (0.62, -1.55, 0.28)], 0.0032, blk)
    # Fluids
    st, clear = steel(0.6), mat('line', (0.60, 0.62, 0.58), 0.15, dirt=0.05, coat=0.6)
    for x, y, hh in ((1.32, 0.82, 1.95), (-0.24, 0.42, 1.85)):
        tube([(x, y, 0.05), (x, y, hh)], 0.011, st, False)
        tube([(x - 0.13, y, hh - 0.03), (x - 0.11, y, hh), (x + 0.11, y, hh), (x + 0.13, y, hh - 0.03)], 0.006, st)
        for a5 in range(5):
            tube([(x, y, 0.09), (x + 0.26 * math.cos(a5 * 1.257), y + 0.26 * math.sin(a5 * 1.257), 0.05)], 0.011, st, False)
    for x, y, z, c in ((1.21, 0.80, 1.72, (0.62, 0.60, 0.50)), (1.43, 0.80, 1.72, (0.62, 0.55, 0.32)), (-0.35, 0.40, 1.62, (0.60, 0.62, 0.60))):
        bag = mat(f'bag{c}', c, 0.10, dirt=0.03, coat=1.0)
        b_ = quad(0.115, 0.21, (x, y - 0.002, z), bag, (PI / 2, 0, 0), 24)
        for v in b_.data.vertices:
            u_, v_ = v.co.x / 0.0575, v.co.y / 0.105
            v.co.z = 0.024 * max(0, (1 - u_ ** 4) * (1 - v_ ** 4)) ** 0.6 * (1.15 - 0.5 * v_) * (1 if v_ < 0.45 else 0.35)
            v.co.x *= 1 - 0.06 * (1 - abs(v_))
        b_.data.polygons.foreach_set('use_smooth', [True] * len(b_.data.polygons))
        b_.modifiers.new('t', 'SOLIDIFY').thickness = 0.004
        box((0.07, 0.0005, 0.075), (x, y - 0.0305, z - 0.02), mat('baglabel', (0.70, 0.70, 0.66), 0.7), bevel=0)
        cyl(0.007, 0.03, (x, y, z - 0.118), mat('port_', (0.35, 0.45, 0.5), 0.4))
        lathe([(0.008, 0.045), (0.011, 0.04), (0.011, 0.0), (0.004, -0.012)], (x, y - 0.012, z - 0.24), pane('drip', (0.85, 0.88, 0.88), 0.18))
        tube([(x, y, z - 0.12), (x, y - 0.02, 1.15), (x * 0.85 + 0.05, 0.35, 0.80), (0.78 if x > 0 else 0.30, 0.18, 0.690), (0.70 if x > 0 else 0.36, 0.05, 0.690)], 0.0028, clear)
    box((0.42, 0.60, 0.90), (2.24, -0.35, 0.45), mat('locker', (0.45, 0.46, 0.41), 0.4, dirt=0.5), bevel=0.008)
    for z in (0.22, 0.50, 0.77):
        box((0.012, 0.56, 0.255), (2.027, -0.35, z), mat('locker', (0.45, 0.46, 0.41), 0.4, dirt=0.5), bevel=0.004)
        tube([(2.018, -0.42, z), (1.998, -0.41, z), (1.998, -0.29, z), (2.018, -0.28, z)], 0.004, steel(0.6))
    box((0.24, 0.32, 0.24), (2.24, -0.35, 1.02), mat('monitorcase', (0.50, 0.50, 0.46), 0.45, dirt=0.3), bevel=0.012)
    quad(0.22, 0.13, (2.118, -0.35, 1.04), screen_text('flat', ['', '', '41', '', '- - - - - - -'], (0.15, 1.0, 0.35), 300, 180), (PI / 2, 0, -PI / 2))
    # The wall behind the set
    notice((1.62, -2.796, 1.62), PI, '1', 0.30, 0.24, 0.17, (0.62, 0.60, 0.52))
    door((-1.35, -2.77, 0), PI, 0.95, 2.05, (0.40, 0.40, 0.34), True)
    socket((1.25, -2.796, 0.33), PI)
    tube([(0.5, -2.0, 0.80), (0.75, -2.5, 0.30), (1.15, -2.72, 0.05), (1.25, -2.77, 0.30)], 0.0045, blk)
    for z in (0.18, 0.55):  # radiator pipes along the wall
        tube([(-0.7, -2.72, z), (0.35, -2.72, z)], 0.017, mat('radpipe', (0.42, 0.41, 0.36), 0.4, dirt=0.4), False)
    for q in range(11):
        box((0.075, 0.10, 0.62), (-0.62 + q * 0.092, -2.71, 0.42), mat('radpipe', (0.42, 0.41, 0.36), 0.4, dirt=0.4), bevel=0.03, seg=4)
    tube_light(0.2, -0.4, 2.7, 0.012)
    camera((-1.45, 1.22, 1.66), (0.62, -0.95, 0.74), 27, 4.5, 2.4, 0.012, 0.5)
    return dict(look='night', seed=1)


def shoes():
    # Soles painted, not modelled: tread, then what a distance of 388 km takes away
    from develop import cloud, step, blur
    hh, ww = 900, 340
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)

    def sole(seed, heel_hole):
        rs = np.random.default_rng(seed)
        y, x = yy / hh, (xx / ww - 0.5) * 2
        tread = 0.5 + 0.5 * np.sign(np.sin(y * 150 + 3 * np.abs(x)))
        v = np.repeat((0.030 + 0.030 * tread)[..., None], 3, 2) * (1 + 0.15 * cloud(hh, ww, 6, rs)[..., None])
        n = cloud(hh, ww, 24, rs) * 0.10 + cloud(hh, ww, 5, rs) * 0.03
        ball_d, heel_d = np.hypot(x / 0.72, (y - 0.27) / 0.165) + n, np.hypot(x / 0.66, (y - 0.86) / 0.105) + n
        for d, hole in ((ball_d, 0.62), (heel_d, 0.70 if heel_hole else 0.42)):
            smooth_ = step(1.35, 0.85, d)[..., None]
            v = v * (1 - smooth_) + smooth_ * np.array([0.125, 0.112, 0.098]) * (1 + 0.10 * cloud(hh, ww, 3, rs)[..., None])
            rag = d + 0.05 * cloud(hh, ww, 2.5, rs) + 0.07 * cloud(hh, ww, 11, rs)
            mid = step(hole + 0.30, hole + 0.02, rag)[..., None]
            v = v * (1 - mid) + mid * np.array([0.30, 0.255, 0.20]) * (1 + 0.28 * cloud(hh, ww, 1.6, rs)[..., None])
            inn = step(hole - 0.02, hole - 0.07, rag)[..., None]
            v = v * (1 - inn) + inn * np.array([0.016, 0.013, 0.011]) * (1 + 0.4 * cloud(hh, ww, 6, rs)[..., None])
        return np.clip(v, 0.002, 1).astype(np.float32)

    box((3, 3, 0.05), (0, 0, -0.026), mat('table', (0.30, 0.31, 0.30), 0.5, dirt=0.3), bevel=0)
    wp = mat('evidencepaper', (0.62, 0.61, 0.57), 0.9, bump=0.3, bscale=60, dirt=0.2, dscale=2)
    cloth(1.15, 0.82, (0, 0, 0.002), wp, (0, 0, 0.02), 0.0015, 1.2, 40, thick=0.001)
    import bmesh
    src = next(o for o in kit._figure('second') if 'shoe' in o.name)
    dust = mat('shoedust', (0.030, 0.027, 0.024), 0.55, bump=0.35, bscale=260, dirt=0.8, dirtc=(0.13, 0.11, 0.085), dscale=13, coat=0.1)
    for s, seed, hole in ((-1, 5, False), (1, 8, True)):
        bm = bmesh.new()
        bm.from_mesh(src.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x * s < 0], context='VERTS')
        left, parts = set(bm.verts), []
        while left:  # the model has a sock standing in it
            todo = [left.pop()]
            part = list(todo)
            while todo:
                for ed in todo.pop().link_edges:
                    for q in ed.verts:
                        if q in left:
                            left.remove(q)
                            todo.append(q)
                            part.append(q)
            parts.append(part)
        sock = max(parts, key=lambda p: max(v.co.z for v in p))
        if len(parts) > 1:
            bmesh.ops.delete(bm, geom=sock, context='VERTS')
        x0, x1 = min(v.co.x for v in bm.verts), max(v.co.x for v in bm.verts)
        y0, y1 = min(v.co.y for v in bm.verts), max(v.co.y for v in bm.verts)
        me = bpy.data.meshes.new('shoe')
        uv = bm.loops.layers.uv.active or bm.loops.layers.uv.new()
        bm.normal_update()
        for f in bm.faces:
            f.smooth = True
            f.material_index = 0
            if f.normal.z < -0.6 and f.calc_center_median().z < 0.03:
                f.material_index = 1
                f.smooth = False
                for lp in f.loops:
                    c = lp.vert.co
                    lp[uv].uv = ((c.x - x0) / (x1 - x0), (y1 - c.y) / (y1 - y0))
        for v in bm.verts:  # walked out of shape and creased over the toes
            t = (y1 - v.co.y) / (y1 - y0)
            up_ = min(1, max(0, (v.co.z - 0.02) / 0.05))
            v.co.z += 0.005 * math.sin(t * 9 + seed) * up_ - up_ * (0.006 * math.exp(-((t - 0.66) / 0.02) ** 2) + 0.005 * math.exp(-((t - 0.72) / 0.018) ** 2) + 0.004 * math.exp(-((t - 0.77) / 0.02) ** 2))
            v.co.x += 0.007 * s * math.sin(t * 5) * up_
            v.co -= Vector(((x0 + x1) / 2, (y0 + y1) / 2, 0.045))
        bm.to_mesh(me)
        bm.free()
        me.materials.append(dust)
        me.materials.append(mat(f'solemat{s}', (1, 1, 1), 0.75, image=picture(f'sole{s}', sole(seed, hole)), dirt=0.25, dscale=30, bump=0.9, bscale=260))
        o = bpy.data.objects.new('shoe', me)
        bpy.context.scene.collection.objects.link(o)
        flat = Matrix.Rotation(-PI / 2 - 0.10, 4, 'X') @ Matrix.Rotation(PI / 2 * s, 4, 'Z')
        low = min((flat @ v.co).z for v in me.vertices)
        o.matrix_world = Matrix.Translation((s * 0.175, 0.05, 0.004 - low)) @ Matrix.Rotation(-0.07 * s, 4, 'Z') @ flat
        u = o.modifiers.new('s', 'SUBSURF')
        u.render_levels = 1
    r = group((0.0, -0.20, 0.004))
    box((0.32, 0.028, 0.0015), (0, 0, 0), mat('scale', (0.70, 0.70, 0.67), 0.5, dirt=0.15), parent=r, bevel=0)
    blk = mat('evtext', (0.01, 0.01, 0.01), 0.5)
    for k in range(16):
        if k % 2:
            box((0.02, 0.009, 0.0004), (-0.15 + k * 0.02, 0.0085, 0.001), blk, parent=r, bevel=0)
        text(str(k), 0.008, (-0.158 + k * 0.02, -0.005, 0.001), blk, (0, 0, 0), 0.0001, parent=r)
    t = group((0.36, -0.13, 0.003), -0.12)
    box((0.085, 0.125, 0.001), (0, 0, 0), mat('evcard', (0.72, 0.58, 0.20), 0.8, dirt=0.25), parent=t, bevel=0)
    text('17-0306\n\nITEM 3\nSHOES, PR.', 0.0125, (0, 0.0, 0.0008), blk, (0, 0, 0), 0.0001, parent=t)
    area((-0.5, 0.5, 0.9), (0, 0, 0.05), 0.35, 5.5)
    camera((0.02, -0.92, 0.62), (0.02, 0.0, 0.055), 46, 11, 1.05, 0.01, 2.2, flash_at=(0.16, 0.14))
    return dict(look='digital', seed=17, ev=0.72)


def footprint(loc, rot, m, side, wetness, seed):
    """A wet shoe print, broken up where the sole did not touch and drying as the walk goes on. Toe to +Y."""
    st = 0.004
    x, y = np.meshgrid(np.arange(-0.06, 0.06, st), np.arange(-0.15, 0.16, st))
    x = x * side
    half = np.interp(y, [-0.145, -0.13, -0.09, -0.05, -0.01, 0.05, 0.10, 0.135, 0.150], [0.0, 0.026, 0.033, 0.030, 0.028, 0.044, 0.044, 0.028, 0.0])
    mid = np.interp(y, [-0.15, -0.05, 0.02, 0.10, 0.15], [0, 0.002, 0.004, 0.0, -0.008])
    on = np.abs(x - mid) < half
    on &= ~((y > -0.058) & (y < -0.030))  # the gap before the heel
    arch = (y > -0.03) & (y < 0.03) & (x < mid - 0.002)
    n = kit.rolling(x, y, seed, 0.06, 0.8, 5)
    on &= n > (-0.62 + 1.0 * (1 - wetness) + arch * 0.5)
    v, f = [], []
    for j, i in zip(*np.nonzero(on)):
        k = len(v)
        cx, cy = x[j, i] * side, y[j, i]
        q = [st * 0.5 * (1 + 0.25 * math.sin(k * 1.7 + a)) for a in range(4)]
        v += [(cx - q[0], cy - q[1], 0), (cx + q[1], cy - q[2], 0), (cx + q[2], cy + q[3], 0), (cx - q[3], cy + q[0], 0)]
        f.append((k, k + 1, k + 2, k + 3))
    return obj(kit._mesh('print', v, f), m, loc, (0, 0, rot))


def front_desk():
    sky(0.004, 0.005, 0.008, 0.3)
    st = mat('terrazzo', (0.36, 0.34, 0.29), 0.16, bump=0.05, bscale=420, dirt=0.4, dscale=0.8, coat=0.5)
    wd = mat('lobbywood', (0.16, 0.085, 0.04), 0.35, tile=(1.2, 3), proj='xz', groutw=0.008, brush=(2, 2, 26), dirt=0.25, coat=0.4)
    shell(-4.2, 4.2, -3.4, 5.0, 3.0, st, (mat('lobbywall', (0.42, 0.41, 0.35), 0.6, dirt=0.4), wd), acoustic())
    box((2.9, 0.75, 1.08), (0.3, 2.1, 0.54), wd, bevel=0.01)
    box((3.1, 0.92, 0.045), (0.3, 2.06, 1.10), mat('counter', (0.055, 0.055, 0.055), 0.14, dirt=0.25, coat=0.6))
    s = group((0.3, 4.95, 2.05))
    text('DEPARTMENT OF METAPHYSICAL SCIENCES', 0.165, (0, -0.02, 0.18), steel(0.75), parent=s, depth=0.008)
    text('ANNEX B', 0.13, (0, -0.02, -0.08), steel(0.75), parent=s, depth=0.008)
    box((1.05, 0.10, 0.30), (0.3, 2.06, 1.40), mat('signcase', (0.05, 0.05, 0.05), 0.4))
    quad(1.0, 0.25, (0.3, 2.005, 1.40), glow('signlit', (1.0, 0.96, 0.82), 0.16), (PI / 2, 0, 0))
    text('ALL VISITORS\nMUST SIGN IN', 0.080, (0.3, 2.0, 1.40), mat('evtext', (0.01, 0.01, 0.01), 0.5), depth=0.001)
    # Clipboard, chain, pen
    c = group((-0.78, 1.78, 1.126), 0.12)
    box((0.235, 0.33, 0.005), (0, 0, 0.002), mat('hardboard', (0.17, 0.085, 0.035), 0.5, dirt=0.3), parent=c)
    box((0.10, 0.03, 0.012), (0, 0.145, 0.011), steel(0.6), parent=c)
    p = paper((0, -0.01, 0.0065), m=mat('formpaper', (0.72, 0.71, 0.66), 0.85, tile=(0.5, 0.018), groutw=0.0015, grout=(0.25, 0.25, 0.25), dirt=0.1), curl=0.002)
    p.parent = c
    pts = [(-0.66, 1.92, 1.135), (-0.42, 1.86, 1.132), (-0.30, 1.70, 1.130), (-0.24, 1.60, 1.128), (-0.22, 1.59, 0.96), (-0.10, 1.62, 0.90), (0.06, 1.70, 1.0), (0.10, 1.78, 1.128)]
    for a, b in zip(pts, pts[1:]):
        for t in np.linspace(0, 1, 13):
            q = [a[i] + (b[i] - a[i]) * t for i in range(3)]
            ball(0.0034, q, steel(0.65), n=8)
    tube([(-0.86, 1.70, 1.140), (-0.73, 1.68, 1.140)], 0.0046, mat('penblack', (0.01, 0.01, 0.01), 0.25, coat=0.5), False)
    office_chair((0.75, 3.05, 0), 0.5)
    crt((1.35, 2.25, 1.02), PI - 0.2, None, 0.34) if False else box((0.40, 0.05, 0.30), (1.30, 2.32, 1.32), mat('lcd', (0.02, 0.02, 0.022), 0.35), (0, 0, PI - 0.25))
    wall_clock((-2.6, 4.985, 2.25), hh=3, mm=58, r=0.17)
    door((3.0, 4.96, 0), 0, 0.95, 2.1, (0.14, 0.08, 0.04), True, 'RECORDS')
    for k in range(3):
        plain_chair((-3.75, 0.2 + k * 0.62, 0), -PI / 2, (0.05, 0.08, 0.09))
    # Wet prints from the door to the counter
    wet = mat('footwetdry', (0.150, 0.152, 0.130), 0.03, dirt=0, coat=1)
    for k in range(9):
        sgn = 1 if k % 2 else -1
        x, y = 0.55 - k * 0.14 + sgn * 0.08, -2.7 + k * 0.52
        footprint((x, y, 0.0012), 0.25 + sgn * 0.08, wet, sgn, 1.0 - 0.055 * k, 300 + k)
    tube_light(0.3, 1.2, 3.0, 0.32, 'x')
    area((0.3, 3.9, 2.95), (0.3, 4.95, 1.9), 1.8, 14, (1, 0.90, 0.72), 0.1)
    tube_light(-2.6, 3.4, 3.0, 0.10, 'x')
    camera((-1.35, -2.65, 1.72), (0.14, 2.3, 1.08), 27, 5.6, 4.6, 0.004, 0)
    return dict(look='digital', note="10-14 '09", seed=58)


def room_14():
    kit.FOG.update(color=(0.006, 0.006, 0.0055), density=0.03)
    wall = mat('r14wall', (0.34, 0.33, 0.28), 0.75, bump=0.5, bscale=60, dirt=0.6, dirtc=(0.13, 0.11, 0.08), dscale=0.8, low=0.6)
    shell(-1.7, 1.7, -1.2, 4.4, 2.6, lino((0.15, 0.14, 0.12), (0.13, 0.12, 0.10), 0.4), wall, mat('r14ceil', (0.35, 0.34, 0.30), 0.9, dirt=0.6))
    oak = mat('oldoak', (0.13, 0.07, 0.032), 0.42, brush=(4, 40, 40), dirt=0.35, coat=0.35)
    box((1.45, 0.75, 0.045), (0.05, 3.0, 0.76), oak)
    for x in (-0.42, 0.52):
        box((0.40, 0.68, 0.72), (x, 3.0, 0.37), oak)
    leaf = mat('ledgerpage', (0.62, 0.55, 0.40), 0.9, tile=(0.5, 0.017), proj='xy', groutw=0.0016, grout=(0.26, 0.24, 0.24), dirt=0.3, dscale=9)
    b = group((0.02, 2.93, 0.785), 0.05)
    for s in (-1, 1):
        cloth(0.25, 0.37, (s * 0.127, 0, 0.022), leaf, wave=0.0008, sub=24, fn=lambda u, v, s=s: 0.020 * math.sin((u if s > 0 else 1 - u) * PI * 0.62), thick=0.016, parent=b)
    box((0.54, 0.40, 0.012), (0, 0, 0), mat('ledgercover', (0.10, 0.025, 0.02), 0.6, bump=0.4), parent=b)
    tube([(0.17, 2.84, 0.822), (0.31, 2.77, 0.832)], 0.0042, mat('penholder', (0.05, 0.02, 0.012), 0.4), False)
    ball(0.007, (0.165, 2.843, 0.821), mat('wetink', (0.002, 0.002, 0.006), 0.03, coat=1), (1.4, 1, 0.25))
    tr = steel(0.4)
    for z in (0.79, 0.86):
        tube([(-0.62, 2.86, z), (-0.36, 2.86, z), (-0.36, 3.20, z), (-0.62, 3.20, z), (-0.62, 2.86, z)], 0.0035, tr, False)
    for k in range(40):
        paper((-0.49 + R.uniform(-0.006, 0.006), 3.03 + R.uniform(-0.006, 0.006), 0.795 + k * 0.0016), (0, 0, R.uniform(-0.04, 0.04)), curl=0.002, sub=2)
    # Pushed back, as if someone has just stood up
    wood_chair((-0.22, 3.80, 0), 0.40)
    area((0.75, 3.35, 2.2), (-0.22, 3.80, 0.8), 0.3, 1.5, (1, 0.74, 0.44))
    lathe([(0.075, 0), (0.08, 0.02), (0.014, 0.035), (0.012, 0.36)], (0.58, 3.16, 0.785), mat('lampbrass', (0.42, 0.27, 0.09), 0.3, 1.0, dirt=0.4))
    ball(0.11, (0.50, 3.10, 1.16), mat('bankers', (0.02, 0.10, 0.05), 0.12, coat=1), (1.5, 0.75, 0.6))
    area((0.48, 3.06, 1.10), (0.10, 2.92, 0.78), 0.12, 5.0, (1, 0.76, 0.46), 0.05)
    point((0.4, 3.1, 1.35), 1.6, (1, 0.72, 0.42), 0.1)
    # The port: a steel ring very close to the lens, and the cut edge of the door
    ring = mat('port', (0.10, 0.10, 0.098), 0.5, 0.7, dirt=0.6)
    n = 96
    prof = [(2.4, 0.004), (0.098, 0.004), (0.096, 0.0), (0.080, 0.0), (0.076, 0.004), (0.074, 0.05), (0.074, 0.06), (2.4, 0.06)]
    lathe(prof, (0, -0.24, 1.55), ring, (-PI / 2, 0, 0), n)
    area((0.25, -0.75, 1.9), (0, -0.2, 1.55), 0.2, 0.9)
    camera((0, -0.335, 1.55), (0.06, 3.0, 1.02), 21, 5.6, 3.2)
    bpy.context.scene.camera.rotation_euler = ((Vector((0.03, 3.0, 1.10)) - Vector((0, -0.335, 1.55))).to_track_quat('-Z', 'Y')).to_euler()
    return dict(look='night', seed=140)


def annex_night():
    kit.FOG.update(color=(0.010, 0.012, 0.016), density=0.006)
    sky(0.024, 0.028, 0.040, 1.0)
    conc = lambda p: mat('annexconc' + p, (0.30, 0.29, 0.27), 0.85, tile=(3.6, 1.65), proj=p, groutw=0.03, grout=(0.10, 0.095, 0.09), bump=0.5, bscale=9, dirt=0.65, dirtc=(0.10, 0.09, 0.075), dscale=0.25)
    W, H, D = 50.4, 19.8, 14.0
    box((W, D, H), (0, 40 + D / 2, H / 2), conc('xz'), bevel=0)
    blk = mat('annexglass', (0.006, 0.007, 0.009), 0.06, dirt=0.15, coat=1)
    fr = mat('mullion', (0.12, 0.12, 0.12), 0.5, 0.5, dirt=0.4)
    fin = conc('yz')
    n = 0
    for fl in range(6):
        for c in range(14):
            x, z = -23.4 + c * 3.6, 1.95 + fl * 3.3
            if fl == 0 and c in (6, 7):
                continue
            lit = (fl, c) == (3, 9)
            if fl == 5 and c == 13:
                continue
            box((2.5, 0.10, 1.55), (x, 40.0, z), glow('onewindow', (1.0, 0.80, 0.50), 2.4) if lit else blk, bevel=0)
            box((0.06, 0.18, 1.55), (x, 39.93, z), fr)
            box((2.6, 0.32, 0.09), (x, 39.86, z - 0.81), fr)
            if lit:  # seen from the ground, against the lamp
                k = mat('shade', (0.004, 0.003, 0.002), 1.0, dirt=0)
                p_ = kit.bust('watcher', (x + 0.55, 39.925, z - 1.42), 0.0, 0.66, k)
                p_.scale = (1, 0.04, 1)
        box((W, 0.5, 0.22), (0, 39.85, fl * 3.3 + 3.35), fin, bevel=0)
    for c in range(15):
        box((0.30, 0.55, H), (-25.2 + c * 3.6, 39.8, H / 2), fin, bevel=0)
    # Entrance
    box((7.4, 3.4, 0.35), (0, 38.4, 3.25), fin)
    for x in (-3.2, 3.2):
        box((0.35, 0.35, 3.1), (x, 37.1, 1.55), fin)
    box((6.4, 0.1, 2.9), (0, 39.92, 1.45), blk, bevel=0)
    for x in (-3.1, -1.6, 0, 1.6, 3.1):
        box((0.08, 0.16, 2.9), (x, 39.86, 1.45), fr)
    text('ANNEX B', 0.42, (0, 36.68, 3.27), steel(0.7), depth=0.03)
    asp = mat('asphalt', (0.030, 0.030, 0.032), 0.75, bump=0.9, bscale=70, dirt=0.5, dscale=0.35, wet=1.0)
    quad(120, 80, (0, 10, 0), asp)
    ln = mat('bayline', (0.42, 0.42, 0.38), 0.8, dirt=0.75, dirtc=(0.04, 0.04, 0.04), dscale=6)
    for k in range(16):
        box((0.11, 5.2, 0.004), (-21 + k * 2.8, 23.5, 0.003), ln, bevel=0)
    pole = steel(0.25)
    for x, y, on in ((-13, 27, True), (12, 27, False), (22, 14, False)):
        cyl(0.09, 8.0, (x, y, 4.0), pole)
        tube([(x, y, 7.9), (x, y - 0.6, 8.25), (x, y - 1.8, 8.3)], 0.045, pole)
        box((0.28, 0.6, 0.12), (x, y - 1.9, 8.27), pole)
        if on:
            box((0.22, 0.5, 0.02), (x, y - 1.9, 8.20), glow('sodium', (1, 0.48, 0.10), 80), bevel=0)
            area((x, y - 1.9, 8.15), (x, y - 1.9, 0), 0.4, 900, (1, 0.50, 0.13))
    camera((-3.8, 1.5, 1.62), (2.6, 40, 7.9), 32, 4, 34, -0.008)
    return dict(look='night', note="07-01 '26", seed=26)


ORDER = ['opening-0', 'opening-1', 'opening-2', 'opening-3', 'opening-4', 'opening-5', 'corridor-empty', 'corridor-one', 'corridor-two', 'corridor-far', 'ward', 'canteen', 'doorway', 'terminal', 'tank', 'copier', 'booth',
         'ashwood-street', 'hall-1911', 'plot-1911', 'window-74', 'tape-deck', 'lift-shaft', 'room-4b2', 'stairwell', 'clock-0419', 'station-2005', 'eternal-bed', 'shoes', 'vault', 'front-desk', 'room-14', 'annex-night']


for part in ('liminal.py', 'rooms.py'):
    exec(compile(open(os.path.join(HERE, part), encoding='utf-8').read(), part, 'exec'))


# ---------- taking the picture ----------

def use_gpu():
    c = bpy.context.scene.cycles
    try:
        p = bpy.context.preferences.addons['cycles'].preferences
        for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'METAL'):
            try:
                p.compute_device_type = kind
            except TypeError:
                continue
            p.get_devices()
            found = [d for d in p.devices if d.type == kind]
            if found:
                for d in p.devices:
                    d.use = d.type == kind
                c.device = 'GPU'
                return f'{kind}: ' + ', '.join(d.name for d in found)
    except Exception as e:
        print('  graphics card not usable:', e)
    c.device = 'CPU'
    return 'processor only'


# How thick the air is, for the rooms where lamps should be seen to glow in it
HAZE = {**{f'opening-{k}': 0.0015 for k in range(6)}, 'corridor-empty': 0.008, 'corridor-one': 0.008, 'corridor-two': 0.008, 'canteen': 0.004, 'hall-1911': 0.010, 'vault': 0.013, 'hotel-corridor': 0.010,
        'annex-night': 0.005, 'estate-night': 0.0025, 'pool-columns': 0.004, 'room-14': 0.006, 'school-hall': 0.0012}


def shoot(name, scale, samples, out):
    kit.reset(sum(map(ord, name)))
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    info = globals()[name.replace('-', '_')]()
    if name in HAZE:
        kit.haze(HAZE[name])
    kit.bake_turns()
    device = use_gpu()
    w, h = info.get('size', (1500, 1000))
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = max(64, int(w * scale)), max(64, int(h * scale)), 100
    c = s.cycles
    c.samples, c.use_adaptive_sampling, c.adaptive_threshold = samples, True, 0.012
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.volume_bounces = 14, 9, 8, 12, 1
    c.sample_clamp_indirect, c.caustics_reflective, c.caustics_refractive, c.blur_glossy = 10.0, False, False, 0.4
    c.use_denoising = True
    try:
        c.denoiser = 'OPENIMAGEDENOISE'
    except TypeError:
        pass
    s.render.use_persistent_data = False
    tmp = os.path.join(tempfile.gettempdir(), f'darkroom-{os.getpid()}-{name}.exr')
    s.render.filepath = tmp
    im = s.render.image_settings
    im.file_format = 'OPEN_EXR'
    im.color_mode, im.color_depth = 'RGB', '16'
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(tmp)
    w, h = img.size
    px = np.empty(w * h * img.channels, np.float32)
    img.pixels.foreach_get(px)
    a = px.reshape(h, w, img.channels)[::-1, :, :3]
    r = develop(a, info['look'], info['seed'], info.get('note', ''), info.get('ev', 1.0), info.get('shake'), info.get('rough', 1.0))
    o = bpy.data.images.new('print', w, h)
    buf = np.ones((h, w, 4), np.float32)
    buf[..., :3] = r[::-1]
    o.pixels.foreach_set(buf.ravel())
    o.filepath_raw, o.file_format = os.path.join(out, name + '.jpg'), 'JPEG'
    try:
        o.save(quality=86)
    except TypeError:
        o.save()
    os.remove(tmp)
    return device


def main():
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    val = lambda k, d: args[args.index(k) + 1] if k in args else d
    scale, samples = float(val('--scale', 1)), int(val('--samples', 512))
    out = os.path.abspath(val('--out', os.path.join(ROOT, 'public', 'assets', 'exhibits')))
    os.makedirs(out, exist_ok=True)
    only = [n for n in val('--only', '').split(',') if n]
    log_path = os.path.join(out if '--out' in args else HERE, 'finished.json')
    done = json.load(open(log_path)) if os.path.exists(log_path) and '--again' not in args and not only else []
    todo = [n for n in (only or ORDER) if n not in done]
    failed, t0 = [], time.time()
    for i, n in enumerate(todo, 1):
        t = time.time()
        try:
            device = shoot(n, scale, samples, out)
            done.append(n)
            if not only:
                json.dump(done, open(log_path, 'w'))
            each = (time.time() - t0) / i
            print(f'PHOTO {i}/{len(todo)}  {n}  {time.time() - t:.0f}s  [{device}]  about {each * (len(todo) - i) / 60:.0f} min left', flush=True)
        except Exception:
            failed.append(n)
            print(f'PHOTO {i}/{len(todo)}  {n}  FAILED', flush=True)
            traceback.print_exc()
    print('ALL PHOTOS FINISHED' if not failed else 'NOT FINISHED: ' + ', '.join(failed), flush=True)
    sys.exit(1 if failed else 0)


main()
