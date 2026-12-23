"""Rooms and objects named in the documents that had no photograph. Read by scenes.py, whose helpers it uses."""


def ghost(o):
    """Seen only in glass."""
    st = [o]
    while st:
        q = st.pop()
        st += list(q.children)
        q.visible_camera = q.visible_shadow = q.visible_diffuse = False


def fitted(w, h, d, loc, m, rot=0.0, doors=2, drawer=0.0, knob=None, plinth=0.09, shut=True):
    """A cupboard, front facing -Y, standing on loc (middle of its back edge)."""
    e = group(loc, rot)
    box((w, d - 0.02, h - plinth), (0, -d / 2 + 0.01, plinth + (h - plinth) / 2), m, bevel=0.002, parent=e)
    if plinth:
        box((w, d - 0.07, plinth), (0, -d / 2 + 0.03, plinth / 2), mat('plinth', (0.05, 0.045, 0.04), 0.7, dirt=0.5), parent=e, bevel=0)
    dw = w / doors
    for k in range(doors):
        x = -w / 2 + (k + 0.5) * dw
        top = h - drawer
        box((dw - 0.005, 0.018, top - plinth - 0.006), (x, -d + 0.003 + R.uniform(-0.001, 0.001), plinth + (top - plinth) / 2), m, (0, R.uniform(-0.002, 0.002), 0), 0.003, e)
        if drawer:
            box((dw - 0.005, 0.018, drawer - 0.006), (x, -d + 0.003, h - drawer / 2), m, bevel=0.003, parent=e)
        if knob:
            for z in ((top - 0.07 if h < 1.2 else plinth + 0.09), h - drawer / 2) if drawer else ((top - 0.07 if h < 1.2 else plinth + 0.09),):
                kx = x if drawer and z > top else x + (dw / 2 - 0.05) * (1 if k % 2 == 0 else -1)
                ball(0.014, (kx, -d - 0.018, z), knob, n=16, parent=e)
    return e


def brickwork(w, h, loc, seed=5, c=(0.30, 0.13, 0.085), rot=0.0, gaps=None):
    """Bricks laid one at a time, not very well, facing -Y. gaps(x, z) leaves some out."""
    e, rs = group(loc, rot), random.Random(seed)
    ms = [mat(f'conc brick{k}', [v * f for v in c], 0.92, bump=1.0, bscale=55, dirt=0.4, dirtc=(0.30, 0.27, 0.23), dscale=7) for k, f in enumerate((0.75, 1.0, 1.2, 0.9))]
    mortar = mat('conc mortar', (0.40, 0.385, 0.35), 0.95, bump=1.0, bscale=90, dirt=0.4, dscale=5)
    if not gaps:
        box((w, 0.08, h), (0, 0.062, h / 2), mortar, parent=e, bevel=0)
    bw, bh, j = 0.215, 0.065, 0.011
    row = 0
    z = 0.0
    while z + bh <= h + 0.02:
        x = -w / 2 - (0.113 if row % 2 else 0)
        while x < w / 2:
            a, b = max(x, -w / 2), min(x + bw, w / 2)
            if b - a > 0.03 and not (gaps and gaps((a + b) / 2, z + bh / 2)):
                box((b - a, 0.10, bh), ((a + b) / 2, 0.05 + rs.uniform(-0.004, 0.004), z + bh / 2), rs.choice(ms), (rs.uniform(-0.012, 0.012), rs.uniform(-0.008, 0.008), rs.uniform(-0.012, 0.012)), 0.004, e)
                if not gaps:  # squeezed out between the courses and never struck off
                    for _ in range(3):
                        q = rs.uniform(a, b)
                        ball(rs.uniform(0.006, 0.012), (q, 0.004, z + bh + 0.004), mortar, (rs.uniform(1.2, 3.2), 0.55, 0.62), n=10, parent=e)
            x += bw + j
        z, row = z + bh + j, row + 1
    return e


# ---------- the survey ----------

def waiting(turned, note, seed):
    W, D, H = 7.4, 9.6, 2.7
    wall = mat('officewall wait', (0.50, 0.50, 0.40), 0.6, bump=0.25, bscale=110, dirt=0.18, dirtc=(0.28, 0.24, 0.15), dscale=0.8)
    low = mat('dado', (0.16, 0.23, 0.20), 0.34, bump=0.12, bscale=90, dirt=0.4, dirtc=(0.06, 0.07, 0.055), dscale=1.1, low=0.3, coat=0.2)
    shell(-W / 2, W / 2, -1.6, D, H, lino((0.34, 0.31, 0.24), (0.29, 0.265, 0.205), 0.2), wall, acoustic(), low, 1.05)
    box((W, 0.004, 1.05), (0, D - 0.002, 0.525), low, bevel=0)
    ceiling_life(-W / 2, W / 2, -1.5, D, H, 7, 13, 3)
    wood = mat('hoteltrim', (0.13, 0.055, 0.025), 0.35, brush=(20, 2, 20), dirt=0.3, coat=0.4)
    # The hatch, with its shutter down
    box((2.7, 0.05, 1.10), (-0.6, D - 0.02, 1.62), mat('shutter wait', (0.42, 0.42, 0.38), 0.4, 0.5, dirt=0.4, dscale=2, tile=(30, 0.06), proj='xz', groutw=0.012, grout=(0.07, 0.07, 0.07)), bevel=0)
    for x in (-1.99, 0.79):
        box((0.08, 0.12, 1.26), (x, D - 0.05, 1.62), wood)
    for z in (1.03, 2.21):
        box((2.86, 0.12, 0.08), (-0.6, D - 0.05, z), wood)
    box((2.95, 0.42, 0.04), (-0.6, D - 0.20, 1.06), wood, bevel=0.01)
    box((0.62, 0.10, 0.26), (-0.6, D - 0.10, 2.42), mat('signcase', (0.05, 0.05, 0.05), 0.4))
    text('412', 0.19, (-0.6, D - 0.156, 2.42), glow('led', (1.0, 0.07, 0.02), 3.2), depth=0.002, font='typebold')
    door((2.35, D - 0.03, 0), 0, 0.95, 2.08, (0.17, 0.13, 0.09), True)
    wall_clock((1.32, D - 0.005, 2.28), hh=4, mm=19, r=0.15)
    socket((1.62, D - 0.002, 1.2), 0, 'switch')
    # Rows of chairs fixed to a bar
    seat = [(0.36, 0.13, 0.035), (0.10, 0.17, 0.20)]
    iron = steel(0.3)
    for j in range(4):
        for i in range(7):
            x, y = -2.05 + i * 0.60 + (0.65 if i > 3 else 0), 2.0 + j * 1.55
            kit._meshes.setdefault(f'waitchair{j % 2}', None)
            if kit._meshes[f'waitchair{j % 2}'] is None:
                kit._meshes[f'waitchair{j % 2}'] = plain_chair((0, 0, -60 - j), 0, seat[0])
            c = clone(kit._meshes[f'waitchair{j % 2}'], (x + R.uniform(-0.015, 0.015), y + R.uniform(-0.02, 0.02), 0), (PI if not turned else 0) + R.uniform(-0.03, 0.03))
    # A low table with things to read, a plant, a bin
    box((1.05, 0.52, 0.03), (-0.55, 0.72, 0.42), wood, bevel=0.008)
    for x in (-1.0, -0.1):
        for y in (0.52, 0.92):
            box((0.035, 0.035, 0.42), (x, y, 0.21), wood)
    for k in range(11):  # forms, squared up once and since disturbed
        paper((-0.80 + R.gauss(0, 0.02), 0.72 + R.gauss(0, 0.012), 0.437 + k * 0.0011), (0, 0, R.gauss(0, 0.05)), curl=0.003, m=typed(k % 6))
    for k in range(3):
        paper((-0.42 + k * 0.10 + R.uniform(-0.03, 0.03), 0.70 + R.uniform(-0.05, 0.05), 0.4375 + k * 0.0016), (0, 0, R.uniform(-0.5, 0.5)), curl=0.006, m=typed(k + 1))
    tube([(-0.30, 0.60, 0.446), (-0.17, 0.65, 0.446)], 0.0042, mat('penblack', (0.01, 0.01, 0.01), 0.25, coat=0.5), False)
    lathe([(0.055, 0), (0.062, 0.022), (0.056, 0.024), (0.048, 0.006), (0.001, 0.006)], (-0.16, 0.84, 0.435), mat('ashtray', (0.10, 0.055, 0.02), 0.12, dirt=0.4, coat=0.8), n=40)
    prop('potted_plant_02', (-3.15, 8.9, 0), 0.6, 1.15)
    prop('metal_trash_can', (3.25, 6.9, 0), 0.4, 0.42, only=lambda n: n in ('metal_trash_can',), tint=(0.5, 0.5, 0.48))
    notice((-2.7, D - 0.004, 1.62), 0, 'TAKE A\nNUMBER', 0.24, 0.30, 0.040, tilt=0.012)
    for k in range(5):
        paper((W / 2 - 0.004, 2.0 + k * 0.33, 1.62 + R.uniform(-0.05, 0.05)), (PI / 2, R.uniform(-0.03, 0.03), -PI / 2), curl=0.02, m=typed(k % 6))
    # The ticket machine by the door
    box((0.16, 0.14, 0.26), (3.62, 0.9, 1.18), mat('extinguisher', (0.34, 0.03, 0.02), 0.3, coat=0.4), bevel=0.02)
    box((0.004, 0.045, 0.09), (3.535, 0.9, 1.03), mat('ticket', (0.68, 0.66, 0.58), 0.8))
    for i, (x, y) in enumerate(((-1.85, 0.9), (1.85, 0.9), (-1.85, 4.0), (1.85, 4.0), (-1.85, 7.1), (1.85, 7.1))):
        tube_light(x, y, H, 0.0 if i in ((3, 4) if not turned else (0, 3, 5)) else 0.62)
    camera((0.62, -1.35, 1.60), (-0.12, 6.2, 0.98), 23, 7, 5, 0.007, 7)
    return dict(look='digital', note=note, seed=seed, ev=0.92)


def waiting_room():
    return waiting(False, "05-02 '98", 172)


def waiting_turned():
    return waiting(True, "03-08 '04", 173)


def kitchen():
    W, D, H = 3.5, 4.3, 2.45
    check = mat('lino check', (0.46, 0.44, 0.36), 0.22, tile=(0.30, 0.30), groutw=0.002, grout=(0.12, 0.11, 0.09), c2=(0.16, 0.12, 0.075), dirt=0.4, dirtc=(0.16, 0.12, 0.07), dscale=1.1, coat=0.35)
    wall = mat('officewall kit', (0.56, 0.48, 0.29), 0.5, bump=0.2, bscale=110, dirt=0.20, dirtc=(0.32, 0.23, 0.10), dscale=0.9, low=0.2)
    shell(-W / 2, W / 2, -1.5, D, H, check, wall, mat('plaster', (0.58, 0.56, 0.48), 0.9, bump=0.4, bscale=30, dirt=0.4, dirtc=(0.34, 0.26, 0.13), dscale=0.8))
    lam = mat('panelling kit', (0.36, 0.21, 0.09), 0.38, brush=(22, 22, 1.6), dirt=0.25, coat=0.35)
    kn = mat('lampbrass', (0.42, 0.27, 0.09), 0.3, 1.0, dirt=0.4)
    top = mat('formica kit', (0.44, 0.40, 0.29), 0.28, dirt=0.35, dirtc=(0.22, 0.16, 0.08), dscale=3, coat=0.4)
    enam = mat('enamelwhite', (0.66, 0.65, 0.58), 0.2, dirt=0.35, dirtc=(0.30, 0.21, 0.09), dscale=3, coat=0.7)
    blk, st = mat('hob', (0.015, 0.015, 0.016), 0.45, dirt=0.3), steel(0.6)
    fitted(1.10, 0.86, 0.60, (-1.18, D, 0), lam, 0, 2, 0.16, kn)
    fitted(1.10, 0.86, 0.60, (0.52, D, 0), lam, 0, 2, 0.16, kn)
    fitted(0.62, 0.86, 0.60, (1.42, D, 0), lam, 0, 1, 0.16, kn)
    box((1.12, 0.63, 0.035), (-1.18, D - 0.315, 0.878), top, bevel=0.008)
    box((1.78, 0.63, 0.035), (0.86, D - 0.315, 0.878), top, bevel=0.008)
    box((W, 0.012, 0.42), (0, D - 0.006, 1.10), mat('basetile kit', (0.55, 0.53, 0.44), 0.2, tile=(0.108, 0.108), proj='xz', groutw=0.004, grout=(0.20, 0.17, 0.11), dirt=0.15, dirtc=(0.30, 0.20, 0.09), coat=0.6), bevel=0)
    for x, w, n in ((-1.18, 1.10, 2), (0.52, 1.10, 2), (1.42, 0.62, 1)):
        fitted(w, 0.70, 0.32, (x, D, 1.52), lam, 0, n, 0, kn, 0.0)
    # Cooker, with something on it
    c = group((-0.33, D, 0))
    box((0.56, 0.60, 0.88), (0, -0.31, 0.45), enam, bevel=0.012, parent=c)
    box((0.46, 0.014, 0.40), (0, -0.617, 0.42), enam, bevel=0.01, parent=c)
    box((0.32, 0.012, 0.20), (0, -0.626, 0.44), mat('darkglass', (0.002, 0.002, 0.003), 0.015, dirt=0.0, coat=1.0), bevel=0.004, parent=c)
    tube([(-0.19, -0.625, 0.655), (-0.19, -0.665, 0.66), (0.19, -0.665, 0.66), (0.19, -0.625, 0.655)], 0.009, st, parent=c)
    for k in range(5):
        cyl(0.019, 0.025, (-0.20 + k * 0.10, -0.625, 0.80), blk, (PI / 2, 0, 0), parent=c)
    box((0.56, 0.03, 0.40), (0, -0.02, 1.06), enam, bevel=0.01, parent=c)
    for x in (-0.13, 0.13):
        for y in (-0.44, -0.18):
            for a in range(4):
                t = a * PI / 2
                tube([(x + 0.03 * math.cos(t), y + 0.03 * math.sin(t), 0.905), (x + 0.10 * math.cos(t), y + 0.10 * math.sin(t), 0.905)], 0.005, blk, False, c)
            cyl(0.032, 0.012, (x, y, 0.895), blk, parent=c)
    flame = glow('gasflame', (0.05, 0.16, 1.0), 26)
    for a in range(18):  # the ring at the front left is alight
        t = a * PI / 9
        ball(0.0045, (-0.13 + 0.042 * math.cos(t), -0.44 + 0.042 * math.sin(t), 0.909), flame, (1, 1, 2.2), n=8, parent=c)
    ket = mat('kettle', (0.50, 0.50, 0.48), 0.16, 1.0, dirt=0.4, dscale=9)
    k_ = group((-0.46, D - 0.44, 0.912))
    lathe([(0.001, 0), (0.095, 0), (0.102, 0.02), (0.088, 0.10), (0.050, 0.145), (0.046, 0.150), (0.020, 0.160), (0.001, 0.162)], (0, 0, 0), ket, n=56, parent=k_)
    ball(0.013, (0, 0, 0.172), blk, parent=k_)
    tube([(0.082, 0, 0.06), (0.125, 0, 0.095), (0.150, 0, 0.145)], 0.013, ket, parent=k_, taper=[1.3, 1, 0.8])
    tube([(-0.075, 0, 0.115), (-0.075, 0, 0.20), (0, 0, 0.235), (0.070, 0, 0.20), (0.070, 0, 0.118)], 0.008, blk, parent=k_)
    # Sink under where a window would be; the frame is there, and wall behind it
    lathe([(0.17, 0.0), (0.175, 0.004), (0.165, 0.004), (0.150, -0.02)], (0.75, D - 0.31, 0.896), st, n=48, scale=(1.35, 1, 1))
    ball(0.16, (0.75, D - 0.31, 0.895), mat('sinkdark', (0.10, 0.10, 0.10), 0.3, 0.8, dirt=0.4), (1.34, 0.98, 0.02))
    tube([(0.75, D - 0.07, 0.896), (0.75, D - 0.07, 1.13), (0.75, D - 0.13, 1.18), (0.75, D - 0.26, 1.15), (0.75, D - 0.27, 1.10)], 0.011, st)
    for x in (0.65, 0.85):
        cyl(0.018, 0.05, (x, D - 0.07, 0.92), st)
    china = mat('china', (0.72, 0.71, 0.65), 0.12, dirt=0.12, coat=0.9)
    for k in range(4):  # washed and left to drain
        cyl(0.115, 0.010, (1.18 + k * 0.032, D - 0.30, 1.012), china, (0, PI / 2 - 0.22, 0), 48)
    for x, r_ in ((1.52, 0.055), (1.66, 0.045)):
        lathe([(0.001, 0), (r_, 0), (r_, 0.14), (r_ * 0.96, 0.15), (0.001, 0.165)], (x, D - 0.13, 0.896), mat('canister', (0.40, 0.12, 0.05), 0.35, dirt=0.3, coat=0.4))
    # A table laid for three
    box((1.15, 0.78, 0.028), (0.10, 1.70, 0.745), top, bevel=0.012)
    tube([(-0.475, 1.31, 0.742), (0.675, 1.31, 0.742)], 0.010, st, False)
    for x in (-0.42, 0.62):
        for y in (1.37, 2.03):
            tube([(x, y, 0), (x, y, 0.73)], 0.014, st, False)
    soup = mat('soup', (0.30, 0.10, 0.02), 0.10, dirt=0.1, coat=0.8)
    spoon = steel(0.7)
    for x, y, r_ in ((-0.22, 1.46, 0), (0.42, 1.46, 0), (0.10, 1.95, PI)):
        g = group((x, y, 0.760), r_)
        lathe([(0.001, 0.004), (0.045, 0.004), (0.082, 0.042), (0.085, 0.042), (0.05, 0.0), (0.001, 0.0)], (0, 0, 0), china, n=48, parent=g, key='bowl')
        lathe([(0.001, 0.030), (0.071, 0.030)], (0, 0, 0), soup, n=48, parent=g, key='soupin')
        ball(0.017, (0.125, 0.045, 0.003), spoon, (0.8, 1.25, 0.25), n=16, parent=g)
        tube([(0.125, 0.030, 0.004), (0.125, -0.085, 0.006)], 0.0028, spoon, False, g)
        lathe([(0.026, 0), (0.030, 0.09), (0.0315, 0.091), (0.028, 0.088), (0.024, 0.004), (0.001, 0.003)], (-0.12, 0.10, 0), glass('tumbler', (0.92, 0.95, 0.93), 0.03), n=32, parent=g, key='tumbler')
    plain_chair((-0.30, 0.98, 0), PI, (0.20, 0.10, 0.045))
    plain_chair((0.48, 1.08, 0), PI + 0.06, (0.20, 0.10, 0.045))
    plain_chair((0.10, 2.42, 0), 0.0, (0.20, 0.10, 0.045))
    # Refrigerator
    f = group((-1.42, 2.55, 0), PI / 2)
    box((0.60, 0.60, 1.52), (0, 0, 0.80), enam, bevel=0.035, parent=f, seg=5)
    box((0.60, 0.012, 0.004), (0, -0.302, 1.14), blk, parent=f, bevel=0)
    tube([(-0.24, -0.305, 0.80), (-0.24, -0.345, 0.82), (-0.24, -0.345, 1.05), (-0.24, -0.305, 1.07)], 0.010, st, parent=f)
    paper((0.08, -0.306, 1.30), (PI / 2, 0.05, 0), 0.10, 0.14, typed(2)).parent = f
    wall_clock((-0.33, D - 0.005, 1.86), hh=4, mm=19, r=0.12)
    tube([(0.10, 1.70, H), (0.10, 1.70, 1.76)], 0.004, blk, False)
    lathe([(0.02, 0.14), (0.06, 0.12), (0.185, 0.0), (0.180, 0.0), (0.05, 0.11)], (0.10, 1.70, 1.62), mat('lampshade', (0.50, 0.17, 0.04), 0.35, dirt=0.3, coat=0.4), n=56)
    ball(0.032, (0.10, 1.70, 1.675), glow('kitbulb', (1.0, 0.72, 0.40), 70))
    area((0.10, 1.70, 1.64), (0.10, 1.70, 0), 0.22, 17, (1.0, 0.74, 0.44))
    area((0.10, 1.7, 1.80), (0.10, 1.70, 3), 0.25, 1.2, (1.0, 0.66, 0.36))
    camera((0.95, -1.28, 1.60), (-0.28, 3.0, 0.98), 24, 6.3, 3.4, -0.008, 7)
    return dict(look='digital', note="02-18 '99", seed=174, ev=0.90)


def bedroom():
    W, D, H = 3.5, 4.0, 2.42
    wp = lambda p: mat('wallpaper bed' + p, (0.42, 0.39, 0.32), 0.75, tile=(0.13, 9), proj=p, groutw=0.012, grout=(0.33, 0.24, 0.20), c2=(0.405, 0.375, 0.305), dirt=0.35, dirtc=(0.26, 0.21, 0.13), dscale=0.8)
    shell(-W / 2, W / 2, -1.4, D + 3.2, H, mat('carpet bed', (0.16, 0.11, 0.075), 1.0, bump=1, bscale=230, dirt=0.4, dscale=0.8, sheen=0.3), (wp('yz'), wp('xz')), mat('plaster', (0.55, 0.53, 0.46), 0.9, bump=0.4, bscale=30, dirt=0.4, dirtc=(0.32, 0.25, 0.13), dscale=0.8), skirt=False)
    trim = mat('hoteltrim', (0.13, 0.055, 0.025), 0.35, brush=(20, 2, 20), dirt=0.3, coat=0.4)
    for s in (-1, 1):
        box((0.018, D + 1.4, 0.11), (s * (W / 2 - 0.009), (D - 1.4) / 2, 0.055), trim)
    # A doorway in the far wall, open, onto nothing that is lit
    dx, dw, dh = 0.92, 0.80, 2.02
    for a, b, z0, z1 in ((-W / 2, dx - dw / 2, 0, H), (dx + dw / 2, W / 2, 0, H), (dx - dw / 2, dx + dw / 2, dh, H)):
        box((b - a, 0.10, z1 - z0), ((a + b) / 2, D + 0.05, (z0 + z1) / 2), wp('xz'), bevel=0)
    for x in (dx - dw / 2 - 0.04, dx + dw / 2 + 0.04):
        box((0.08, 0.13, dh + 0.08), (x, D - 0.03, dh / 2 + 0.04), trim)
    box((dw + 0.16, 0.13, 0.08), (dx, D - 0.03, dh + 0.04), trim)
    leaf = group((dx + dw / 2, D - 0.07, 0), -PI / 2 + 0.22)
    pd = mat('hoteldoor', (0.16, 0.07, 0.03), 0.35, brush=(30, 30, 2.5), dirt=0.25, coat=0.4)
    box((dw, 0.04, dh), (-dw / 2, 0, dh / 2), pd, parent=leaf)
    for z, h in ((0.56, 0.62), (1.46, 0.84)):
        for s in (-1, 1):
            box((0.56, 0.012, h), (-dw / 2, s * 0.022, z), pd, bevel=0.008, parent=leaf, seg=3)
    for s in (-1, 1):
        ball(0.026, (-dw + 0.07, s * 0.055, 1.0), mat('lampbrass', (0.42, 0.27, 0.09), 0.3, 1.0, dirt=0.4), parent=leaf)
    for x0, x1 in ((-W / 2, dx - dw / 2 - 0.08), (dx + dw / 2 + 0.08, W / 2)):
        box((x1 - x0, 0.018, 0.11), ((x0 + x1) / 2, D - 0.009, 0.055), trim)
    bed((-0.98, 2.55, 0), 0.0, False, False, (0.24, 0.10, 0.075), 0.03, (0.60, 0.56, 0.47), 'slept')
    # Bedside: a lamp that is on, a glass of water, a clock, spectacles folded
    n = group((-0.05, 3.62, 0))
    box((0.42, 0.36, 0.55), (0, 0, 0.29), trim, bevel=0.008, parent=n)
    box((0.36, 0.014, 0.16), (0, -0.185, 0.44), trim, bevel=0.004, parent=n)
    ball(0.012, (0, -0.205, 0.44), mat('lampbrass', (0.42, 0.27, 0.09), 0.3, 1.0, dirt=0.4), parent=n)
    lathe([(0.001, 0), (0.062, 0), (0.066, 0.012), (0.030, 0.03), (0.045, 0.09), (0.050, 0.14), (0.018, 0.20), (0.010, 0.25)], (0.05, 0.05, 0.566), mat('lampceramic', (0.10, 0.20, 0.16), 0.16, dirt=0.3, coat=0.8), n=48, parent=n)
    lathe([(0.135, 0.0), (0.085, 0.19)], (0.05, 0.05, 0.77), glow('bedshade', (1.0, 0.62, 0.30), 4.2), n=56, parent=n)
    lathe([(0.026, 0), (0.030, 0.10), (0.0315, 0.101), (0.028, 0.098), (0.024, 0.004), (0.001, 0.003)], (-0.13, -0.08, 0.566), glass('tumbler', (0.92, 0.95, 0.93), 0.03), n=32, parent=n)
    point((0.0, 3.67, 1.40), 9, (1.0, 0.62, 0.32), 0.06)
    # Slippers side by side, facing out
    sl = mat('wool slipper', (0.13, 0.05, 0.035), 0.95, bump=0.9, bscale=170, dirt=0.4, sheen=0.3)
    for x in (-0.36, -0.245):
        ball(0.048, (x, 2.02, 0.022), sl, (0.9, 2.65, 0.42), n=32)
        ball(0.044, (x, 1.955, 0.040), sl, (0.98, 1.35, 0.72), n=32)
    # Wardrobe with one door not quite shut, a chair with clothes laid out
    w = group((W / 2 - 0.30, 1.55, 0), -PI / 2)
    pan = mat('panelling w', (0.20, 0.10, 0.045), 0.38, brush=(9, 9, 1.4), dirt=0.3, coat=0.35)
    box((1.15, 0.54, 1.95), (0, 0.0, 1.0), pan, bevel=0.008, parent=w)
    box((1.22, 0.60, 0.05), (0, 0, 2.0), pan, bevel=0.012, parent=w)
    box((0.54, 0.02, 1.74), (-0.285, -0.283, 1.03), pan, bevel=0.004, parent=w)
    box((0.012, 0.006, 1.72), (0.010, -0.272, 1.03), mat('ductdark', (0.0008, 0.0008, 0.0008), 1.0, dirt=0), parent=w, bevel=0)
    box((0.54, 0.02, 1.74), (0.290, -0.310, 1.03), pan, (0, 0, 0.10), 0.004, w)
    for x in (-0.05, 0.07):
        ball(0.014, (x, -0.31 if x < 0 else -0.345, 1.02), mat('lampbrass', (0.42, 0.27, 0.09), 0.3, 1.0, dirt=0.4), parent=w)
    # A framed print whose glass gives back only the lamp
    box((0.46, 0.02, 0.36), (-0.98, D - 0.012, 1.55), trim)
    box((0.40, 0.006, 0.30), (-0.98, D - 0.024, 1.55), mat('oldprint', (0.20, 0.17, 0.11), 0.10, dirt=0.6, dirtc=(0.07, 0.06, 0.04), dscale=5, coat=1), bevel=0)
    quad(1.5, 0.75, (0.62, 1.45, 0.008), mat('wool rug', (0.20, 0.13, 0.08), 1.0, tile=(0.10, 5), groutw=0.05, grout=(0.11, 0.035, 0.03), bump=1, bscale=200, dirt=0.4), (0, 0, 0.05))
    socket((0.30, D - 0.002, 1.18), 0, 'switch')
    camera((0.62, -1.22, 1.52), (-0.10, 3.4, 0.98), 25, 5.6, 4.2, 0.012)
    return dict(look='digital', note="01-30 '03", seed=175, ev=0.86)


# ---------- the buildings ----------

def room_15():
    W, H = 2.2, 2.6
    wall = mat('corridorwall', (0.44, 0.43, 0.36), 0.62, bump=0.35, bscale=110, dirt=0.45, dirtc=(0.18, 0.16, 0.11), dscale=0.7)
    shell(-W / 2, W / 2, -2.4, 4.6, H, lino((0.22, 0.21, 0.175), (0.18, 0.172, 0.145), 0.35), wall, mat('plaster', (0.50, 0.49, 0.43), 0.9, bump=0.4, bscale=30, dirt=0.6, dirtc=(0.26, 0.20, 0.11), dscale=0.6), mat('dado', (0.115, 0.15, 0.125), 0.34, bump=0.12, bscale=90, dirt=0.45, dirtc=(0.045, 0.05, 0.04), dscale=1.1, low=0.3, coat=0.2), 1.15)
    fr = mat('doorframe', (0.20, 0.20, 0.19), 0.45, dirt=0.4)
    dw, dh = 1.02, 2.07
    brickwork(dw, dh, (0, 4.515, 0.005), 15)
    for x in (-dw / 2 - 0.05, dw / 2 + 0.05):
        box((0.10, 0.17, dh + 0.10), (x, 4.54, dh / 2 + 0.05), fr)
    box((dw + 0.20, 0.17, 0.10), (0, 4.54, dh + 0.05), fr)
    box((0.12, 0.012, 0.09), (0, 4.448, dh + 0.17), mat('signplate', (0.03, 0.03, 0.035), 0.4, dirt=0.2))
    text('15', 0.062, (0, 4.440, dh + 0.17), mat('signtext', (0.75, 0.75, 0.7), 0.6, dirt=0.2))
    for z in (0.42, 1.65):  # hinges left on the frame
        box((0.035, 0.02, 0.09), (-dw / 2 - 0.012, 4.452, z), steel(0.35))
    # What the bricklayer left
    dust = mat('conc spill', (0.44, 0.42, 0.37), 0.95, bump=1.0, bscale=60, dirt=0.4, dscale=6)
    for k in range(260):
        r = abs(R.gauss(0, 0.42))
        x, y = R.gauss(0, 0.42), 4.42 - r
        if abs(x) < 1.0:
            ball(R.uniform(0.003, 0.012), (x, y, 0.002), dust, (R.uniform(0.8, 1.6), R.uniform(0.8, 1.6), 0.45), n=8)
    b = random.Random(3)
    ms = [kit._mats[f'conc brick{k}'] for k in range(4)]
    for k in range(17):
        box((0.215, 0.10, 0.065), (0.80 + b.uniform(-0.015, 0.015), 3.55 + (k % 3) * 0.112, 0.034 + (k // 3) * 0.0665), b.choice(ms), (0, 0, b.uniform(-0.06, 0.06)), 0.004)
    for x, y, r in ((0.35, 3.75, 0.7), (0.52, 3.32, 2.1)):
        box((0.215, 0.10, 0.065), (x, y, 0.034), ms[1], (0, 0, r), 0.004)
    st = steel(0.4)
    lathe([(0.105, 0.0), (0.14, 0.24), (0.146, 0.245), (0.136, 0.24), (0.100, 0.01), (0.001, 0.01)], (-0.55, 3.80, 0), st, n=48)
    lathe([(0.001, 0.13), (0.122, 0.125)], (-0.55, 3.80, 0), dust, n=48)
    tube([(-0.695, 3.80, 0.235), (-0.70, 3.72, 0.12), (-0.55, 3.655, 0.06), (-0.41, 3.72, 0.12), (-0.405, 3.80, 0.235)], 0.0035, st)
    t = group((-0.28, 3.42, 0.012), 0.8)  # the trowel
    obj(kit._mesh('trowel', [(-0.055, 0, 0), (0.055, 0, 0), (0.0, 0.24, 0.0), (-0.055, 0, 0.002), (0.055, 0, 0.002), (0, 0.24, 0.002)], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)]), st, parent=t)
    tube([(0, 0.02, 0.005), (0, -0.03, 0.03), (0, -0.05, 0.03)], 0.005, st, parent=t)
    cyl(0.014, 0.11, (0, -0.105, 0.03), mat('oakchair', (0.13, 0.065, 0.03), 0.45, dirt=0.3), (PI / 2, 0, 0), parent=t, bevel=0.004)
    for k in range(2):  # sacks
        m = mat('cardboard sack', (0.38, 0.32, 0.23), 0.85, bump=0.5, bscale=40, dirt=0.5, dirtc=(0.44, 0.42, 0.37), dscale=5)
        g = group((-0.74 + 0.03 * k, 3.05 + k * 0.04, 0.066 + k * 0.122), 0.05 - 0.16 * k)
        o = box((0.42, 0.66, 0.125), (0, 0, 0), m, bevel=0.050, parent=g, seg=7)  # paper sacks, full and sat flat
        for y in (-0.335, 0.335):
            box((0.36, 0.030, 0.012), (0, y, 0.004), m, (0.25 if y < 0 else -0.25, 0, 0), 0.003, g)
        text('MASONRY\nCEMENT', 0.062, (0, 0, 0.0630), mat('evtext', (0.01, 0.01, 0.01), 0.5), (0, 0, PI / 2), 0.0002, parent=g, font='bold')
    door((-W / 2 + 0.02, 1.7, 0), PI / 2, 0.92, 2.08, (0.20, 0.17, 0.12), True, '13')
    door((W / 2 - 0.02, 1.7, 0), -PI / 2, 0.92, 2.08, (0.20, 0.17, 0.12), True, '14')
    con = mat('conduit', (0.42, 0.42, 0.39), 0.5, dirt=0.5)
    tube([(-W / 2 + 0.05, -2.4, H - 0.07), (-W / 2 + 0.05, 4.55, H - 0.07), ], 0.021, con, False)
    tube([(-0.62, 4.57, H), (-0.62, 4.57, 1.2)], 0.010, con, False)  # still goes to a switch for the room
    socket((-0.62 - 0.12, 4.595, 1.18), 0, 'switch')
    tube([(0, 1.0, H), (0, 1.0, H - 0.25)], 0.006, st, False)
    lathe([(0.02, 0.16), (0.045, 0.13), (0.16, 0.02), (0.165, 0.0), (0.155, 0.004), (0.04, 0.11)], (0, 1.0, H - 0.40), mat('enamel', (0.05, 0.11, 0.08), 0.3, dirt=0.3, coat=0.4))
    ball(0.032, (0, 1.0, H - 0.36), glow('bulb15', (1, 0.80, 0.50), 9))
    camera((0.16, -1.55, 1.52), (-0.02, 4.4, 1.02), 32, 8, 5.4, -0.010, 85, flash_at=(0.22, 0.12))
    return dict(look='bw', seed=176)


def jail_block():
    sky(0.55, 0.62, 0.70, 1.0)
    L, H = 26.0, 5.4
    conc = mat('stairconc jail', (0.34, 0.33, 0.29), 0.8, bump=0.6, bscale=30, dirt=0.5, dirtc=(0.12, 0.10, 0.075), dscale=0.9)
    wall = mat('stairwall jail', (0.46, 0.47, 0.38), 0.6, bump=0.3, bscale=70, dirt=0.5, dirtc=(0.20, 0.17, 0.10), dscale=0.5, low=0.4)
    paint = mat('jailpaint', (0.27, 0.32, 0.27), 0.38, dirt=0.5, dirtc=(0.12, 0.07, 0.035), dscale=7, coat=0.2)
    x0, xw = -1.6, 2.1  # front of the cells, outer wall
    box((9, L + 4, 0.1), (0, L / 2 - 1, -0.05), mat('vaultfloor jail', (0.24, 0.235, 0.21), 0.35, bump=0.3, bscale=40, dirt=0.5, wet=0.3), bevel=0)
    box((9, L + 4, 0.1), (0, L / 2 - 1, H + 0.05), conc, bevel=0)
    box((8, 0.2, H), (0, L + 0.1, H / 2), wall, bevel=0)
    box((8, 0.2, H), (0, -2.8, H / 2), wall, bevel=0)
    # Outer wall with tall barred windows
    wins = [2.0 + k * 4.0 for k in range(6)]
    y = -2.8
    for wy in wins + [L + 2.0]:
        a, b = y, wy - 0.65
        box((0.3, b - a, H), (xw + 0.15, (a + b) / 2, H / 2), wall, bevel=0)
        if wy < L:
            box((0.3, 1.3, 1.7), (xw + 0.15, wy, 0.85), wall, bevel=0)
            box((0.3, 1.3, H - 4.6), (xw + 0.15, wy, (H + 4.6) / 2), wall, bevel=0)
            quad(1.3, 2.9, (xw + 0.24, wy, 3.15), mat('frosted', (0.62, 0.66, 0.62), 0.5, dirt=0.5, dirtc=(0.30, 0.27, 0.18), dscale=2), (PI / 2, 0, -PI / 2)) if False else None
            for z in (2.4, 3.15, 3.9):
                box((0.05, 1.3, 0.04), (xw + 0.2, wy, z), paint)
            for q in range(-4, 5):
                tube([(xw + 0.08, wy + q * 0.14, 1.7), (xw + 0.08, wy + q * 0.14, 4.6)], 0.011, paint, False)
            area((xw + 0.35, wy, 3.2), (-1.6, wy, 0.8), 1.25, 75, (0.86, 0.94, 1.0), 2.8)
        y = wy + 0.65
    # Two tiers of cells
    bar = cyl(0.0125, 2.2, (0, 0, -40), paint, n=14)
    cw, cd = 2.0, 2.5
    tick = mat('ticking', (0.50, 0.49, 0.44), 0.9, bump=0.4, bscale=150, dirt=0.6, dirtc=(0.30, 0.22, 0.12), dscale=3)
    china = mat('jailchina', (0.58, 0.57, 0.50), 0.2, dirt=0.6, dirtc=(0.22, 0.14, 0.06), dscale=8, coat=0.7)
    for tier in range(2):
        z = tier * 2.6
        box((cd + 0.2, L + 2, 0.18), (x0 - cd / 2, L / 2, z + 2.42), conc, bevel=0)
        if tier:
            box((0.95, L + 2, 0.10), (x0 + 0.42, L / 2, z - 0.09), conc, bevel=0.01)
            for k in range(14):
                tube([(x0 + 0.86, k * 2.0, z), (x0 + 0.86, k * 2.0, z + 1.05)], 0.016, paint, False)
            for h in (0.55, 1.05):
                tube([(x0 + 0.86, -1, z + h), (x0 + 0.86, L, z + h)], 0.016, paint, False)
        box((0.15, L + 2, 2.5), (x0 - cd - 0.05, L / 2, z + 1.2), wall, bevel=0)
        for k in range(14):
            cy = -1.0 + k * cw
            box((cd, 0.12, 2.35), (x0 - cd / 2, cy, z + 1.17), wall, bevel=0)
            box((0.10, 0.16, 2.35), (x0, cy, z + 1.17), paint)
            is_open = (tier, k) in ((0, 1), (0, 3), (0, 6), (1, 2), (1, 5))
            for q in range(1, 17):
                u = q * cw / 17
                in_door = 0.95 < u < 1.80
                if in_door and is_open:
                    continue
                copy(bar, (x0, cy + u, z + 1.12))
            for h in (0.10, 0.80, 1.50, 2.18):
                if is_open and h < 2.0:
                    box((0.012, 0.92, 0.05), (x0, cy + 0.47, z + h), paint)
                else:
                    box((0.012, cw, 0.05), (x0, cy + cw / 2, z + h), paint)
            if is_open:  # the door has been swung out against the corridor
                a = 0.35 + 0.25 * (k % 3)
                for q in range(8):
                    d_ = 0.05 + q * 0.115
                    copy(bar, (x0 + 0.03 + d_ * math.sin(a), cy + 1.80 - d_ * math.cos(a), z + 1.12))
                for h in (0.10, 0.80, 1.50, 2.18):
                    box((0.012, 0.88, 0.05), (x0 + 0.03 + 0.44 * math.sin(a), cy + 1.80 - 0.44 * math.cos(a), z + h), paint, (0, 0, a))
            if tier == 0 or k < 5:
                box((1.85, 0.68, 0.04), (x0 - cd + 1.0, cy + cw - 0.44, z + 0.48), paint)
                if k % 3 != 1:
                    box((1.75, 0.62, 0.09), (x0 - cd + 1.0, cy + cw - 0.44, z + 0.55), tick, (0, R.uniform(-0.01, 0.01), 0), 0.04, seg=4)
                lathe([(0.12, 0), (0.10, 0.2), (0.17, 0.37), (0.185, 0.39), (0.15, 0.39), (0.08, 0.22)], (x0 - cd + 0.32, cy + 0.42, z), china, n=28, key='pan')
    for k in range(4):
        for t in range(2):
            pass
    e = group((0.95, 5.2, 0), 0.15)  # a dressings trolley, left by the contractor
    for z in (0.35, 0.82):
        box((0.75, 0.45, 0.02), (0, 0, z), steel(0.6), parent=e)
    for x in (-0.35, 0.35):
        for y in (-0.2, 0.2):
            tube([(x, y, 0.05), (x, y, 0.95)], 0.010, steel(0.6), False, e)
            ball(0.03, (x, y, 0.03), mat('rubber', (0.02, 0.02, 0.02), 0.7), parent=e, n=12)
    lathe([(0.11, 0), (0.13, 0.05), (0.135, 0.05), (0.115, -0.003)], (0.12, 0, 0.836), china, scale=(1.4, 0.8, 1), parent=e)
    for k in range(6):
        lathe([(0.001, 0), (0.020, 0), (0.020, 0.055), (0.011, 0.065), (0.011, 0.078), (0.001, 0.079)], (-0.28 + k * 0.05, 0.06 + 0.03 * (k % 2), 0.832), mat('amberglass', (0.10, 0.035, 0.008), 0.1, dirt=0.2, coat=1), n=20, parent=e)
    camera((0.75, -2.25, 1.62), (-0.55, 9.0, 1.75), 25, 8, 7, 0.006)
    return dict(look='color70', seed=177)


def vigil_room():
    W, D, H = 5.0, 5.0, 2.7
    wall = mat('wardwall vig', (0.50, 0.50, 0.43), 0.6, bump=0.3, bscale=80, dirt=0.5, dirtc=(0.24, 0.20, 0.12), dscale=0.8, low=0.25)
    ceil = mat('acoustic vig', (0.58, 0.58, 0.53), 0.9, tile=(0.5, 0.5), groutw=0.014, grout=(0.20, 0.20, 0.18), bump=0.7, bscale=150, dirt=0.4, dirtc=(0.36, 0.29, 0.18), dscale=0.6)
    shell(-2.5, 2.5, 0, 5.0, H, lino((0.30, 0.29, 0.24), (0.265, 0.257, 0.215), 0.3), wall, ceil)
    # Counted by touch: a mark in the middle of every tile within reach of the chair
    mk = mat('touched', (0.045, 0.016, 0.010), 0.8, dirt=0)
    rs = random.Random(4)
    for i in range(10):
        for j in range(10):
            if (j * 10 + i) < 74:
                for _ in range(rs.randrange(2, 6)):
                    x, y = -2.25 + i * 0.5 + rs.gauss(0, 0.05), 4.75 - j * 0.5 + rs.gauss(0, 0.05)
                    ball(rs.uniform(0.007, 0.014), (x, y, H - 0.0006), mk, (1, rs.uniform(1, 2.4), 0.05), n=10, rot=(0, 0, rs.uniform(0, 3)))
    fr = mat('grille', (0.50, 0.50, 0.46), 0.45, dirt=0.5, dirtc=(0.12, 0.11, 0.09), dscale=14)
    v = group((1.85, 4.99, 2.30))
    box((0.55, 0.02, 0.36), (0, 0, 0), fr, parent=v)
    box((0.47, 0.006, 0.28), (0, -0.011, 0), mat('ductdark', (0.012, 0.012, 0.011), 0.9), parent=v, bevel=0)
    for q in range(8):
        box((0.47, 0.03, 0.0015), (0, -0.016, -0.125 + q * 0.036), fr, (0.7, 0, 0), 0, v)
    # Five beds pushed to one side, so that the corner is clear
    wool = (0.17, 0.18, 0.15)
    for k in range(5):
        bed((-1.92 + (k % 3) * 1.02 if k < 3 else -1.95 + (k - 3) * 1.02, 3.75 if k < 3 else 1.35, 0), R.uniform(-0.04, 0.04), False, k in (1, 3), wool, 0.03 if k in (0, 4) else 0, kind={0: 'slept', 1: 'made', 2: 'thrown', 3: 'made', 4: 'slept'}[k])
    c = plain_chair((1.62, 3.90, 0), 0.35, (0.16, 0.09, 0.05))
    box((0.55, 0.04, 0.40), (-2.48 + 0.02, 0, 0), fr) if False else None
    h = group((2.498, 2.6, 1.05), -PI / 2)  # the hatch the meals came through
    box((0.62, 0.03, 0.42), (0, 0, 0), mat('panel', (0.36, 0.36, 0.33), 0.45, 0.3, dirt=0.4), parent=h)
    box((0.70, 0.16, 0.03), (0, -0.08, -0.22), steel(0.5), parent=h)
    lathe([(0.001, 0.004), (0.075, 0.004), (0.118, 0.018), (0.121, 0.017), (0.08, 0.0), (0.001, 0.0)], (0.05, -0.09, -0.203), mat('china', (0.72, 0.71, 0.65), 0.12, dirt=0.12, coat=0.9), n=48, parent=h, scale=(0.7, 0.7, 1))
    for k in range(14):  # playing cards
        box((0.063, 0.089, 0.0006), (0.55 + R.gauss(0, 0.28), 1.5 + R.gauss(0, 0.28), 0.001 + k * 0.0004), mat('card', (0.70, 0.69, 0.62), 0.4, dirt=0.2), (0, 0, R.uniform(0, 3)), 0)
    for x, y in ((-1.25, 1.25), (1.25, 1.25), (-1.25, 3.75), (1.25, 3.75)):
        tube_light(x, y, H, 0.75, 'x', 1.2)
    camera((-0.55, 0.10, 1.86), (0.62, 4.6, 1.42), 20, 8, 4, 0.0)
    return dict(look='bw', seed=178)


def workshop():
    W, H = 4.2, 2.6
    conc = mat('vaultwall ws', (0.36, 0.35, 0.31), 0.85, bump=0.6, dirt=0.5, dscale=0.8)
    shell(-2.4, 2.4, -2.4, 3.2, H, mat('vaultfloor ws', (0.24, 0.23, 0.20), 0.4, bump=0.3, bscale=40, dirt=0.6, wet=0.15), conc, mat('conc', (0.30, 0.29, 0.26), 0.9, bump=0.7, bscale=30, dirt=0.6), skirt=False)
    wood = mat('desktop ws', (0.26, 0.17, 0.09), 0.6, brush=(3, 40, 40), dirt=0.6, dirtc=(0.05, 0.035, 0.02), dscale=4)
    box((4.1, 0.72, 0.06), (0.1, 2.80, 0.86), wood, bevel=0.006)
    for x in (-1.85, -0.5, 0.85, 2.05):
        box((0.09, 0.09, 0.83), (x, 2.52, 0.415), wood)
        box((0.09, 0.09, 0.83), (x, 3.08, 0.415), wood)
    box((4.0, 0.60, 0.03), (0.1, 2.80, 0.25), wood)
    # Pegboard, drilled, with the outline of each tool painted on it
    hb = mat('ply pegboard', (0.33, 0.22, 0.12), 0.65, tile=(0.0254, 0.0254), proj='xz', groutw=0.0, dirt=0.35, dscale=2)
    box((3.4, 0.012, 1.02), (0, 3.17, 1.52), hb, bevel=0.002)
    hole = quad(0.0062, 0.0062, (0, 0, -50), mat('peg', (0.012, 0.009, 0.006), 0.9, dirt=0), (PI / 2, 0, 0))
    v, f = [], []
    for i in range(66):
        for j in range(19):
            x, z = -1.65 + i * 0.0508, 1.05 + j * 0.0508
            n = len(v)
            v += [(x + 0.0034 * math.cos(t * PI / 3), 3.1634, z + 0.0034 * math.sin(t * PI / 3)) for t in range(6)]
            f.append(tuple(range(n, n + 6)))
    obj(kit._mesh('holes', v, f), mat('peg', (0.012, 0.009, 0.006), 0.9, dirt=0))
    ink, st, hd = mat('toolshadow', (0.50, 0.48, 0.40), 0.7, dirt=0.3), steel(0.45), mat('toolhandle', (0.30, 0.07, 0.03), 0.4, dirt=0.4, coat=0.3)
    y0 = 3.15
    def spanner(x, z, k, there):
        ln = 0.13 + 0.03 * k
        g = group((x, y0 if there else 3.162, z))
        m = st if there else ink
        t = 0.007 if there else 0.0006
        box((0.016 + 0.002 * k, t, ln), (0, 0, 0), m, parent=g, bevel=0.0002)
        for s in (-1, 1):
            tube([(0.020 * math.cos(a), 0, s * ln / 2 + s * 0.012 + s * 0.020 * math.sin(a)) for a in np.linspace(-0.6, PI + 0.6, 9)][::1], (0.0055 + 0.0006 * k) if there else 0.0052, m, parent=g) if there else cyl(0.022, 0.0006, (0, 0, s * (ln / 2 + 0.012)), m, (PI / 2, 0, 0), parent=g)
    for k in range(8):
        spanner(-1.5 + k * 0.085, 1.72 - 0.012 * k, k, k not in (3, 5))
    for k in range(6):  # screwdrivers
        x = -0.72 + k * 0.095
        there = k not in (1, 4)
        if there:
            tube([(x, y0, 1.46), (x, y0, 1.66)], 0.0032, st, False)
            cyl(0.013, 0.095, (x, y0, 1.71), hd, n=10, bevel=0.003)
        else:
            box((0.006, 0.0006, 0.20), (x, 3.162, 1.56), ink, bevel=0)
            box((0.026, 0.0006, 0.095), (x, 3.162, 1.71), ink, bevel=0)
    for k, there in enumerate((True, False, True)):  # hammers
        x = 0.05 + k * 0.22
        if there:
            tube([(x, y0, 1.38), (x, y0, 1.68)], 0.012, wood, False)
            box((0.115, 0.026, 0.028), (x, y0, 1.70), st, bevel=0.005)
            tube([(x - 0.05, y0, 1.70), (x - 0.085, y0, 1.68)], 0.010, st, False)
        else:
            box((0.024, 0.0006, 0.30), (x, 3.162, 1.53), ink, bevel=0)
            box((0.13, 0.0006, 0.030), (x, 3.162, 1.70), ink, bevel=0)
    for k in range(2):  # a saw, and one that is out
        z = 1.80 - k * 0.24
        pts = [(0.75, z - 0.05), (1.28, z + 0.005), (1.28, z + 0.05), (0.75, z + 0.06)]
        m = st if k == 0 else ink
        yy = y0 if k == 0 else 3.1622
        obj(kit._mesh('saw', [(x, yy, zz) for x, zz in pts], [(0, 1, 2, 3)]), m)
        box((0.13, 0.02 if k == 0 else 0.0006, 0.13), (0.69, yy, z), wood if k == 0 else ink, bevel=0.0002 if k else 0.012)
    # On the bench
    g = group((-1.30, 2.66, 0.89), 0.12)  # vice
    box((0.15, 0.20, 0.05), (0, 0.02, 0.025), mat('vice', (0.07, 0.11, 0.09), 0.5, 0.4, dirt=0.6), parent=g)
    box((0.12, 0.12, 0.11), (0, 0.05, 0.10), kit._mats['vice'], bevel=0.015, parent=g)
    box((0.14, 0.05, 0.09), (0, -0.09, 0.12), kit._mats['vice'], bevel=0.012, parent=g)
    tube([(0, -0.10, 0.09), (0, -0.24, 0.09)], 0.012, st, False, g)
    tube([(-0.10, -0.235, 0.09), (0.10, -0.235, 0.09)], 0.006, st, False, g)
    b = group((-0.25, 2.80, 0.89), 0.06)  # a chassis under repair
    box((0.42, 0.26, 0.09), (0, 0, 0.045), mat('panel', (0.36, 0.36, 0.33), 0.45, 0.3, dirt=0.4), parent=b)
    for k in range(5):
        cyl(0.016, 0.055, (-0.14 + k * 0.07, 0.05, 0.118), glass('valve', (0.9, 0.95, 0.93), 0.03) if k % 2 else steel(0.6), parent=b)
    for k in range(9):
        tube([(-0.18 + k * 0.04, -0.12, 0.09), (-0.16 + k * 0.04, -0.17, 0.05), (-0.10 + k * 0.04, -0.22 - 0.01 * (k % 3), 0.003)], 0.0018, mat(f'wire{k % 3}', [(0.35, 0.03, 0.02), (0.02, 0.02, 0.02), (0.45, 0.35, 0.05)][k % 3], 0.5), parent=b)
    tube([(0.28, 2.62, 0.90), (0.42, 2.58, 0.915)], 0.010, hd, False)
    tube([(0.42, 2.58, 0.915), (0.52, 2.55, 0.91)], 0.004, st, False)
    tube([(0.28, 2.62, 0.90), (0.15, 2.70, 0.90), (0.35, 2.95, 0.90), (0.6, 3.1, 0.92)], 0.003, mat('rubber', (0.02, 0.02, 0.02), 0.7))
    for k in range(7):
        lathe([(0.001, 0), (0.036, 0), (0.036, 0.075), (0.033, 0.075), (0.033, 0.01)], (0.95 + (k % 4) * 0.082, 3.02 - (k // 4) * 0.085, 0.89), mat(f'tin{k % 3}', [(0.30, 0.10, 0.05), (0.34, 0.32, 0.26), (0.10, 0.16, 0.14)][k % 3], 0.4, 0.4, dirt=0.6), n=28)
    prop('cardboard_box_01', (1.55, 2.8, 0.265), 0.2, 0.26)
    prop('cardboard_box_01', (-1.2, 2.8, 0.265), 1.2, 0.24)
    prop('tool_cart', (-1.95, 0.95, 0), 1.45, 0.95)
    # The stool stands clear of the bench, at the end where nobody works
    s = group((1.28, 1.82, 0), 0.5)
    lathe([(0.001, 0.035), (0.150, 0.035), (0.165, 0.022), (0.160, 0.0), (0.001, 0.0)], (0, 0, 0.62), wood, n=48, parent=s)
    for k in range(4):
        t = PI / 4 + k * PI / 2
        tube([(0.09 * math.cos(t), 0.09 * math.sin(t), 0.63), (0.185 * math.cos(t), 0.185 * math.sin(t), 0.0)], 0.013, wood, False, s)
        t2 = t + PI / 2
        tube([(0.152 * math.cos(t), 0.152 * math.sin(t), 0.22), (0.152 * math.cos(t2), 0.152 * math.sin(t2), 0.22)], 0.009, wood, False, s)
    ch = mat('chalk', (0.62, 0.62, 0.58), 0.95, dirt=0)  # nine positions chalked on the floor
    for n_ in range(9):
        px, py = 0.86 + n_ * 0.0525, 1.92 - n_ * 0.0125
        for t in np.arange(0, 6.28, 0.9):
            a = [(px + 0.19 * math.cos(q), py + 0.19 * math.sin(q), 0.0012) for q in np.linspace(t, t + 0.35, 5)]
            tube(a, 0.0022, ch) if n_ in (0, 4, 8) else None
    con = mat('conduit', (0.42, 0.42, 0.39), 0.5, dirt=0.5)
    pipe = mat('pipe', (0.30, 0.17, 0.09), 0.5, 0.5, dirt=0.7, dirtc=(0.07, 0.10, 0.075), dscale=5)
    tube([(-2.4, 3.0, 2.42), (2.4, 3.0, 2.42)], 0.055, pipe, False)
    tube([(-2.4, 3.08, 2.26), (2.4, 3.08, 2.26)], 0.025, con, False)
    f_ = group((2.36, 1.2, 1.95), -PI / 2)  # the fan that was turned off
    box((0.62, 0.04, 0.62), (0, 0, 0), mat('panel', (0.36, 0.36, 0.33), 0.45, 0.3, dirt=0.4), parent=f_)
    cyl(0.25, 0.05, (0, -0.012, 0), mat('ductdark', (0.012, 0.012, 0.011), 0.9), (PI / 2, 0, 0), 48, f_)
    for k in range(5):
        b_ = group((0, -0.045, 0), (0, k * 1.2566, 0))
        b_.parent = f_
        o = cloth(0.16, 0.19, (0.02, 0, 0.125), steel(0.35), (PI / 2, 0, 0.45), 0.0, 1, 16, parent=b_, fn=lambda u, v: 0.03 * (u - 0.5) ** 2, thick=0.002)
        for vt in o.data.vertices:  # a petal, narrow at the hub
            t_ = min(1, max(0, (vt.co.y + 0.095) / 0.19))
            vt.co.x *= 0.35 + 0.65 * math.sin(0.25 + 2.2 * t_)
    for r_ in (0.08, 0.16, 0.245):
        tube([(r_ * math.cos(a), -0.075, r_ * math.sin(a)) for a in np.linspace(0, 6.2832, 41)], 0.003, steel(0.5), parent=f_)
    tube([(-0.3, 1.9, H), (-0.3, 1.9, 1.95)], 0.004, con, False)
    lathe([(0.02, 0.16), (0.045, 0.13), (0.22, 0.02), (0.225, 0.0), (0.215, 0.004), (0.04, 0.11)], (-0.3, 1.9, 1.80), mat('enamel', (0.05, 0.11, 0.08), 0.3, dirt=0.3, coat=0.4))
    ball(0.034, (-0.3, 1.9, 1.84), glow('wsbulb', (1, 0.78, 0.48), 45))
    area((-0.3, 1.9, 1.82), (-0.3, 1.9, 0), 0.25, 24, (1, 0.80, 0.52))
    area((1.8, -1.5, 2.3), (0.6, 2.8, 0.9), 0.4, 6, (1, 0.9, 0.8))
    camera((-0.95, -1.75, 1.78), (0.42, 2.6, 0.92), 25, 5.6, 4, 0.004)
    return dict(look='bw', seed=179, shake=None, rough=1.6)


def mirror_room():
    W, D, H = 2.6, 3.4, 2.5
    wall = mat('officewall mir', (0.40, 0.39, 0.33), 0.75, bump=0.3, bscale=120, dirt=0.22, dscale=0.8)
    shell(-W / 2, W / 2, -2.4, 1.6, H, lino((0.17, 0.165, 0.14), (0.145, 0.14, 0.12), 0.4), wall, acoustic())
    fr = mat('hoteltrim', (0.13, 0.055, 0.025), 0.35, brush=(20, 2, 20), dirt=0.3, coat=0.4)
    m, nt = kit._new('mirror')
    b = nt.nodes.new('ShaderNodeBsdfGlossy')
    b.inputs['Color'].default_value, b.inputs['Roughness'].default_value = (0.72, 0.76, 0.71, 1), 0.035
    kit._finish(nt, b.outputs[0])
    kit._mats['mirror'] = m
    quad(0.62, 0.92, (0, 1.578, 1.32), m, (PI / 2, 0, 0))
    for x in (-0.335, 0.335):
        box((0.055, 0.035, 1.03), (x, 1.582, 1.32), fr)
    for z in (0.83, 1.81):
        box((0.725, 0.035, 0.055), (0, 1.582, z), fr)
    cyl(0.004, 0.004, (0.43, 1.598, 1.42), mat('peg', (0.012, 0.009, 0.006), 0.9, dirt=0), (PI / 2, 0, 0), n=16)
    # The chair is turned away from the glass; the glass has somebody in it
    c = wood_chair((0.02, 0.92, 0), PI + 0.02)
    who = human('clerk', (0.0, 0.86, -0.42), PI, tuck=0.10)
    dim = mat('sitter', (0.016, 0.013, 0.011), 0.9, dirt=0)
    for o in who.children_recursive:  # the lamp is behind him
        if getattr(o.data, 'materials', None):
            o.data = o.data.copy()
            for i in range(len(o.data.materials)):
                o.data.materials[i] = dim
    ghost(who)
    # The lamp behind the sitter
    tube([(-0.72, -0.55, 0.0), (-0.72, -0.55, 1.42)], 0.011, steel(0.35), False)
    lathe([(0.001, 0), (0.13, 0), (0.135, 0.012), (0.02, 0.035)], (-0.72, -0.55, 0), steel(0.3))
    lathe([(0.10, 0.0), (0.055, 0.13)], (-0.72, -0.55, 1.40), mat('lampshade dark', (0.05, 0.06, 0.05), 0.5, dirt=0.3), n=48)
    ball(0.028, (-0.72, -0.55, 1.44), glow('b25', (1, 0.62, 0.30), 60))
    area((-0.72, -0.55, 1.41), (-0.72, -0.55, 0), 0.15, 3.2, (1, 0.66, 0.34))
    point((-0.72, -0.55, 1.58), 1.6, (1, 0.66, 0.34), 0.05).visible_glossy = False
    tube([(-0.72, -0.45, 0.012), (-1.0, 0.2, 0.006), (-1.2, 0.9, 0.006), (-1.28, 1.0, 0.30)], 0.0035, mat('rubber', (0.02, 0.02, 0.02), 0.7))
    socket((-W / 2, 1.0, 0.33), PI / 2)
    mk = mat('tapemark', (0.55, 0.50, 0.34), 0.6, dirt=0.4)
    for x, y, a in ((-0.24, 0.73, 0), (0.26, 0.73, 0), (-0.24, 1.13, 0), (0.26, 1.13, 0)):
        box((0.10, 0.018, 0.0006), (x, y, 0.001), mk, bevel=0)
        box((0.018, 0.10, 0.0006), (x + (0.045 if x > 0 else -0.045), y, 0.0012), mk, bevel=0)
    notice((-0.86, 1.596, 1.55), 0, 'KEEP YOUR EYES\nON YOUR EYES', 0.24, 0.17, 0.020, tilt=0.015)
    box((0.40, 0.30, 0.02), (0.98, 1.36, 0.70), fr)
    for x in (0.82, 1.14):
        for y in (1.24, 1.48):
            box((0.025, 0.025, 0.70), (x, y, 0.35), fr)
    lathe([(0.026, 0), (0.030, 0.10), (0.0315, 0.101), (0.028, 0.098), (0.024, 0.004), (0.001, 0.003)], (0.90, 1.36, 0.71), glass('tumbler', (0.92, 0.95, 0.93), 0.03), n=32)
    paper((1.05, 1.36, 0.712), (0, 0, 0.2), curl=0.004)
    camera((0.62, -1.70, 1.50), (-0.02, 1.5, 1.12), 34, 5.6, 3.2, 0.006, 2.2)
    return dict(look='print90', seed=180)


def helmet_room():
    W, D, H = 3.4, 4.0, 2.5
    wall = mat('officewall hel', (0.40, 0.42, 0.37), 0.7, bump=0.3, bscale=120, dirt=0.2, dscale=0.8)
    shell(-1.7, 1.7, -2.4, 2.0, H, lino((0.29, 0.28, 0.24), (0.25, 0.243, 0.21), 0.28), wall, acoustic())
    vin = mat('vinyl chair', (0.09, 0.055, 0.035), 0.4, bump=0.3, bscale=40, dirt=0.4, dscale=5, coat=0.3)
    st, blk = steel(0.5), mat('deckblack', (0.02, 0.02, 0.021), 0.42, dirt=0.3)
    c = group((0.05, 0.55, 0), 0.12)
    box((0.56, 0.54, 0.13), (0, 0, 0.47), vin, bevel=0.05, parent=c, seg=6)
    box((0.54, 0.13, 0.74), (0, 0.31, 0.86), vin, (-0.16, 0, 0), 0.05, c, 6)
    for x in (-0.33, 0.33):
        box((0.09, 0.44, 0.06), (x, 0.02, 0.70), vin, bevel=0.025, parent=c, seg=5)
        tube([(x, -0.16, 0.68), (x, -0.16, 0.44), (x * 0.6, -0.12, 0.40)], 0.013, st, parent=c)
        tube([(x, 0.20, 0.68), (x, 0.22, 0.44), (x * 0.6, 0.18, 0.40)], 0.013, st, parent=c)
    cyl(0.045, 0.34, (0, 0.02, 0.23), st, parent=c)
    lathe([(0.001, 0.03), (0.10, 0.03), (0.30, 0.012), (0.305, 0.0), (0.001, 0.0)], (0, 0.02, 0), st, n=56, parent=c)
    box((0.42, 0.18, 0.02), (0, -0.42, 0.20), st, (0.3, 0, 0), parent=c)
    tube([(0, -0.24, 0.42), (0, -0.40, 0.20)], 0.014, st, False, c)
    # The helmet: a yellow shell with a ring of coils and their leads, hung over the seat
    hx, hy, hz = 0.02, 0.76, 1.52
    h = group((hx, hy, hz), (0.10, 0.03, 0.1))
    she = mat('helmet', (0.40, 0.30, 0.09), 0.3, bump=0.1, dirt=0.5, dirtc=(0.18, 0.11, 0.03), dscale=9, coat=0.4)
    lathe([(0.128, -0.02), (0.135, -0.02), (0.138, 0.0), (0.130, 0.07), (0.098, 0.128), (0.05, 0.155), (0.001, 0.162), (0.001, 0.156), (0.05, 0.149), (0.094, 0.122), (0.124, 0.068), (0.130, 0.0)], (0, 0, 0), she, n=72, scale=(0.92, 1.12, 1), parent=h)
    box((0.17, 0.05, 0.006), (0, -0.155, 0.0), she, (0.25, 0, 0), 0.002, h)
    cop = mat('copper', (0.42, 0.17, 0.06), 0.3, 1.0, dirt=0.3, tile=(5, 0.0025), proj='xz', groutw=0.0008)
    for k in range(8):
        a = PI * (0.12 + 0.76 * (k % 4) / 3) + (PI if k > 3 else 0)
        x, y, z = 0.128 * math.cos(a), 0.152 * math.sin(a), 0.045
        g = group((x, y, z), (0, 0.0, a))
        g.parent = h
        cyl(0.021, 0.028, (0.012, 0, 0), cop, (0, PI / 2, 0), parent=g)
        for d in (-0.004, 0.028):
            cyl(0.026, 0.004, (d, 0, 0), blk, (0, PI / 2, 0), parent=g)
        tube([(0.03, 0, 0.0), (0.05, 0, 0.05), (0.01 - 0.10, 0.02 * (k % 3 - 1), 0.15), (-0.128, 0, 0.17)], 0.0022, mat(f'wire{k % 3}', [(0.35, 0.03, 0.02), (0.02, 0.02, 0.02), (0.45, 0.35, 0.05)][k % 3], 0.5), parent=g)
    tube([(hx, hy, hz + 0.16), (hx + 0.02, hy + 0.1, hz + 0.50), (0.10, 1.3, 2.30), (0.6, 1.75, 2.28), (1.05, 1.75, 1.55)], 0.012, blk)
    tube([(hx - 0.11, hy, hz - 0.01), (hx - 0.10, hy - 0.02, hz - 0.17), (hx - 0.03, hy - 0.04, hz - 0.24)], 0.004, vin)
    tube([(hx + 0.11, hy, hz - 0.01), (hx + 0.12, hy - 0.02, hz - 0.15), (hx + 0.09, hy - 0.05, hz - 0.21)], 0.004, vin)
    tube([(-0.55, 1.0, 0), (-0.55, 1.0, 1.95), (-0.30, 0.95, 2.02), (hx, hy, 1.98), (hx, hy, hz + 0.16)], 0.014, st)
    # The rack that drives it
    e = group((1.10, 1.62, 0), -0.28)
    box((0.56, 0.55, 1.62), (0, 0, 0.83), mat('panel', (0.36, 0.36, 0.33), 0.45, 0.3, dirt=0.4), bevel=0.008, parent=e)
    face = mat('deckface', (0.44, 0.44, 0.41), 0.34, 0.85, brush=(2, 90, 90), dirt=0.35)
    for k in range(5):
        z = 0.32 + k * 0.27
        box((0.49, 0.012, 0.25), (0, -0.279, z), face if k % 2 == 0 else blk, bevel=0.002, parent=e)
        for q in range(6):
            cyl(0.013, 0.02, (-0.19 + q * 0.055, -0.29, z - 0.05), blk if k % 2 == 0 else face, (PI / 2, 0, 0), parent=e)
        for x in (-0.225, 0.225):
            tube([(x, -0.285, z - 0.09), (x, -0.32, z - 0.085), (x, -0.32, z + 0.085), (x, -0.285, z + 0.09)], 0.005, steel(0.6), parent=e)
        if k in (2, 4):
            box((0.11, 0.008, 0.07), (0.15, -0.288, z + 0.035), mat('vu', (0.62, 0.52, 0.30), 0.3, dirt=0.3, dscale=14), parent=e)
            box((0.0014, 0.001, 0.05), (0.13, -0.2935, z + 0.033), blk, (0, -0.7, 0), 0, e)
        for q in range(3):
            ball(0.005, (-0.20 + q * 0.04, -0.288, z + 0.06), mat('lampoff', (0.12, 0.02, 0.015), 0.2, coat=1), n=10, parent=e)
    box((0.62, 0.42, 0.025), (-1.35, 0.55, 0.74), mat('formica', (0.50, 0.47, 0.38), 0.3, dirt=0.3))
    for y in (0.38, 0.72):
        tube([(-1.12, y, 0), (-1.12, y, 0.73)], 0.013, st, False)
    prop('clipboard', (-1.35, 0.55, 0.755), 1.4, 0.03)
    lathe([(0.001, 0), (0.036, 0), (0.036, 0.09), (0.033, 0.09), (0.033, 0.01)], (-1.50, 0.70, 0.753), mat('tin1', (0.34, 0.32, 0.26), 0.4, 0.4, dirt=0.6), n=28)
    d = door((-0.86, 1.97, 0), 0, 0.90, 2.05, (0.24, 0.20, 0.15), False)
    box((0.10, 0.07, 0.035), (-0.50, 1.90, 1.30), st)  # the bolt is still across
    tube([(-0.62, 1.895, 1.30), (-0.38, 1.895, 1.30)], 0.009, steel(0.7), False)
    notice((-0.10, 1.996, 1.62), 0, 'NO ENTRY\nWHEN LAMP IS LIT', 0.24, 0.13, 0.019, (0.50, 0.035, 0.025), (0.75, 0.74, 0.70), 'bold', False)
    ball(0.045, (-0.10, 1.97, 1.86), mat('lampoff', (0.12, 0.02, 0.015), 0.2, coat=1), (1, 0.8, 1))
    tube_light(0.4, 0.2, H, 0.035, 'x')
    camera((-0.95, -1.75, 1.60), (0.22, 0.95, 1.02), 30, 6.3, 2.8, 0.010, 42, flash_at=(0.20, 0.13))
    return dict(look='print90', seed=181)


# ---------- laboratories and offices ----------

def ganzfeld():
    W, D, H = 3.0, 3.4, 2.5
    pad = mat('foamwall', (0.070, 0.062, 0.050), 0.97, bump=0.6, bscale=420, dirt=0.5, dirtc=(0.12, 0.095, 0.06), dscale=2.2, sheen=0.15)
    shell(-1.5, 1.5, -1.9, 1.5, H, mat('carpet gz', (0.10, 0.075, 0.055), 1.0, bump=1, bscale=230, dirt=0.4, dscale=0.8, sheen=0.3), pad, acoustic())
    kit.foam_wall(3.0, 2.5, (0, 1.5, 0), 0, pad)
    kit.foam_wall(3.4, 2.5, (1.5, -0.2, 0), -PI / 2, pad)
    kit.foam_wall(3.4, 2.5, (-1.5, -0.2, 0), PI / 2, pad)
    vin, st = mat('vinyl rec', (0.16, 0.085, 0.04), 0.4, bump=0.3, bscale=40, dirt=0.4, dscale=5, coat=0.3), steel(0.45)
    c = group((-0.10, 0.45, 0), 0.32)
    for k in range(3):  # seat, in ribs
        box((0.58, 0.19, 0.13), (0, -0.22 + k * 0.185, 0.42 - 0.012 * k), vin, (0.06, 0, 0), 0.055, c, 7)
    for k in range(5):  # back, leaning well over
        box((0.58, 0.175, 0.13), (0, 0.30 + k * 0.135, 0.46 + k * 0.115), vin, (0.70, 0, 0), 0.055, c, 7)
    for k in range(3):  # leg rest
        box((0.52, 0.17, 0.11), (0, -0.42 - k * 0.155, 0.37 - k * 0.045), vin, (0.28, 0, 0), 0.05, c, 7)
    g = group((0, 0.80, 0.98), (0.72, 0, 0))
    g.parent = c
    pillow(g, (0, 0, 0), 0.0, mat('sheetgz', (0.60, 0.59, 0.54), 0.92, bump=0.35, bscale=200, dirt=0.2), 0.42, 0.26, 0.10, 6)
    for x in (-0.36, 0.36):
        box((0.10, 0.58, 0.07), (x, 0.02, 0.60), vin, (0.05, 0, 0), 0.03, c, 5)
        box((0.035, 0.40, 0.42), (x, 0.03, 0.36), mat('hoteltrim', (0.13, 0.055, 0.025), 0.35, brush=(20, 2, 20), dirt=0.3, coat=0.4), parent=c)
        box((0.05, 0.85, 0.05), (x * 0.8, 0.0, 0.03), st, parent=c)
        box((0.05, 0.05, 0.30), (x * 0.8, 0.05, 0.17), st, parent=c)
    # Headphones left on the arm, their lead to the wall
    hp = mat('deckblack', (0.02, 0.02, 0.021), 0.42, dirt=0.3)
    g = group((0.36, -0.10, 0.655), (0, 0, 0.1))
    g.parent = c
    tube([(0.085 * math.cos(a), 0.02, 0.05 + 0.095 * math.sin(a)) for a in np.linspace(0, PI, 17)], 0.006, st, parent=g)
    for s in (-1, 1):
        cyl(0.038, 0.026, (s * 0.080, 0.02, 0.035), hp, (0, PI / 2, 0), parent=g, bevel=0.006)
        lathe([(0.024, 0.0), (0.040, 0.003), (0.042, 0.012), (0.036, 0.019), (0.024, 0.015)], (s * 0.066, 0.02, 0.035), vin, (0, -s * PI / 2, 0), n=36, parent=g)
    tube([(0.22, 0.45, 0.62), (0.45, 0.30, 0.30), (0.62, 0.25, 0.02), (0.95, 0.75, 0.012), (1.30, 1.35, 0.03), (1.38, 1.40, 0.4)], 0.0035, hp)
    # Side table: two half spheres, cotton, a roll of tape, a bell push
    wd = mat('desktop gz', (0.28, 0.18, 0.09), 0.45, brush=(3, 40, 40), dirt=0.4, dscale=4, coat=0.2)
    t = group((0.78, -0.12, 0), 0.1)
    box((0.42, 0.36, 0.025), (0, 0, 0.55), wd, parent=t)
    for x in (-0.18, 0.18):
        for y in (-0.15, 0.15):
            tube([(x, y, 0), (x * 0.93, y * 0.93, 0.54)], 0.011, st, False, t)
    pp = mat('halfball', (0.74, 0.72, 0.64), 0.35, dirt=0.15, dscale=20)
    for x, y, tip in ((-0.09, -0.07, 0.0), (-0.035, -0.095, 0.5)):
        lathe([(0.0195, 0.0), (0.0188, 0.006), (0.0150, 0.0125), (0.0085, 0.0175), (0.001, 0.0195)], (x, y, 0.5635), pp, (tip, 0, 0), n=40, parent=t)
    lathe([(0.018, 0), (0.033, 0), (0.033, 0.018), (0.018, 0.018), (0.018, 0)], (0.09, -0.08, 0.563), mat('sellotape', (0.55, 0.50, 0.34), 0.25, coat=0.5), n=40, parent=t)
    for k in range(6):
        ball(0.016, (0.05 + R.gauss(0, 0.022), 0.05 + R.gauss(0, 0.022), 0.575), mat('wool cotton', (0.72, 0.71, 0.66), 1.0, bump=1, bscale=300, dirt=0.1), (1, 1, 0.8), n=16, parent=t)
    paper((-0.10, 0.08, 0.565), (0, 0, 0.3), 0.15, 0.10, typed(3), 0.002).parent = t
    # A red flood lamp on a stand, and one speaker
    tube([(-1.05, 1.05, 0), (-1.05, 1.05, 1.86)], 0.012, st, False)
    for k in range(3):
        a = k * 2.094
        tube([(-1.05, 1.05, 0.22), (-1.05 + 0.26 * math.cos(a), 1.05 + 0.26 * math.sin(a), 0.01)], 0.009, st, False)
    l = group((-1.02, 1.00, 1.86), (-0.95, 0, 0.55))
    lathe([(0.03, 0.17), (0.055, 0.15), (0.115, 0.0), (0.110, 0.0), (0.05, 0.14)], (0, 0, 0), mat('lampcan', (0.10, 0.10, 0.10), 0.4, 0.8, dirt=0.4), (PI, 0, 0), n=56, parent=l)
    lathe([(0.001, 0.0), (0.105, 0.0)], (0, 0, -0.012), glow('redflood', (1.0, 0.045, 0.012), 34), n=48, parent=l)
    area((-0.92, 0.82, 1.92), (-0.05, 0.75, 0.80), 0.2, 62, (1.0, 0.055, 0.016))
    area((0.9, -1.5, 2.2), (0, 0.6, 0.6), 0.3, 2.6, (1.0, 0.70, 0.46))
    camera((1.02, -1.55, 1.56), (-0.10, 0.62, 0.70), 27, 5.6, 2.3, -0.012, 1.4)
    return dict(look='color70', seed=182, ev=0.85)


def stone_blocks():
    vw = mat('vaultwall b2', (0.33, 0.32, 0.28), 0.85, bump=0.6, dirt=0.5, dscale=0.8)
    shell(-1.7, 1.7, -2.6, 4.0, 2.5, mat('vaultfloor b2', (0.24, 0.235, 0.21), 0.4, bump=0.3, bscale=40, dirt=0.5, wet=0.2), vw, mat('conc', (0.30, 0.29, 0.26), 0.9, bump=0.7, bscale=30, dirt=0.6), skirt=False)
    st = steel(0.3)
    stone = [mat(f'annexconc stone{k}', c, 0.95, bump=1.4, bscale=22, dirt=0.7, dirtc=(0.22, 0.12, 0.05), dscale=5) for k, c in enumerate([(0.40, 0.36, 0.28), (0.34, 0.31, 0.25), (0.44, 0.39, 0.30)])]
    tag, ink = mat('tagcard', (0.62, 0.55, 0.38), 0.85, dirt=0.4, dscale=9), mat('evtext', (0.01, 0.01, 0.01), 0.5)
    rs = random.Random(17)

    def block(w, d, h, loc, m, rot, seed, parent=None):
        """Split stone: a box with broken arrises and one sawn face."""
        o = box((w, d, h), loc, m, (0, 0, rot), 0.018, parent, 3)
        o.modifiers.new('sub', 'SUBSURF').subdivision_type = 'SIMPLE'
        o.modifiers['sub'].render_levels = 5
        tx = bpy.data.textures.new(f'chip{seed}', 'CLOUDS')
        tx.noise_scale, tx.noise_depth = 0.07 + 0.03 * (seed % 3), 5
        dm = o.modifiers.new('chip', 'DISPLACE')
        dm.texture, dm.strength, dm.mid_level, dm.texture_coords = tx, 0.045, 0.55, 'GLOBAL'
        return o
    n = 1
    for lv in range(4):
        z = 0.12 + lv * 0.55
        box((3.2, 0.52, 0.05), (0, 3.62, z), mat('desktop shelf', (0.22, 0.15, 0.085), 0.7, brush=(3, 40, 40), dirt=0.6, dirtc=(0.05, 0.035, 0.02), dscale=4), bevel=0.004)
        for k in range(7):
            w, h = rs.uniform(0.27, 0.37), rs.uniform(0.22, 0.32)
            x = -1.36 + k * 0.452
            if n > 27 or n == 17:
                n += 1
                if n != 18:
                    continue
            else:
                block(w, 0.30, h, (x, 3.60 + rs.uniform(-0.03, 0.03), z + 0.025 + h / 2), stone[n % 3], rs.uniform(-0.10, 0.10), n)
                n += 1
            g = group((x + rs.uniform(-0.05, 0.05), 3.345, z + 0.005), (0.06, rs.uniform(-0.06, 0.06), 0))
            box((0.085, 0.0015, 0.050), (0, 0, -0.028), tag, parent=g, bevel=0)
            text(f'A-{n - 1}', 0.026, (0, -0.0016, -0.028), ink, parent=g, depth=0.0002, font='typebold')
    for x in (-1.58, 0, 1.58):
        box((0.05, 0.05, 2.0), (x, 3.38, 1.0), st)
    # A-17 on the table, under the transducer arm
    tb = mat('desktop b2', (0.24, 0.16, 0.085), 0.55, brush=(3, 40, 40), dirt=0.5, dscale=4)
    box((1.75, 0.80, 0.05), (0.12, 1.35, 0.76), tb, bevel=0.006)
    for x in (-0.66, 0.90):
        for y in (1.03, 1.67):
            box((0.07, 0.07, 0.74), (x, y, 0.37), tb)
    felt = mat('wool felt', (0.05, 0.065, 0.055), 1.0, bump=0.9, bscale=170, dirt=0.3)
    box((0.62, 0.46, 0.012), (-0.12, 1.33, 0.792), felt, bevel=0.004)
    block(0.44, 0.31, 0.25, (-0.12, 1.36, 0.925), stone[2], 0.16, 40)
    sawn = quad(0.37, 0.18, (-0.095, 1.193, 0.925), mat('conc sawn', (0.44, 0.42, 0.36), 0.7, bump=0.3, bscale=90, dirt=0.4, dscale=8), (PI / 2, 0, 0.16))
    m2 = steel(0.6)
    box((0.09, 0.09, 0.02), (-0.52, 1.10, 0.795), st, bevel=0.004)
    tube([(-0.52, 1.10, 0.80), (-0.52, 1.10, 1.06)], 0.009, m2, False)
    tube([(-0.56, 1.10, 0.965), (-0.02, 1.09, 0.965)], 0.006, m2, False)
    box((0.045, 0.03, 0.035), (-0.05, 1.095, 0.962), mat('deckblack', (0.02, 0.02, 0.021), 0.42, dirt=0.3), bevel=0.004)
    tube([(-0.05, 1.11, 0.955), (-0.045, 1.165, 0.945)], 0.0018, m2, False)
    tube([(-0.07, 1.09, 0.97), (-0.25, 1.02, 0.99), (-0.40, 0.98, 0.81), (0.10, 1.02, 0.79), (0.42, 1.18, 0.80), (0.52, 1.25, 0.86)], 0.0025, mat('rubber', (0.02, 0.02, 0.02), 0.7))
    # Meter, log and pencil
    e = group((0.66, 1.42, 0.785), -0.22)
    box((0.30, 0.22, 0.20), (0, 0, 0.10), mat('panel', (0.36, 0.36, 0.33), 0.45, 0.3, dirt=0.4), bevel=0.008, parent=e)
    box((0.13, 0.008, 0.085), (-0.05, -0.113, 0.125), mat('vu', (0.62, 0.52, 0.30), 0.3, dirt=0.3, dscale=14), parent=e)
    box((0.0014, 0.001, 0.058), (-0.042, -0.118, 0.124), mat('deckblack', (0.02, 0.02, 0.021), 0.42, dirt=0.3), (0, 0.45, 0), 0, e)
    for k in range(3):
        cyl(0.016, 0.022, (0.085, -0.118, 0.04 + k * 0.055), mat('deckblack', (0.02, 0.02, 0.021), 0.42, dirt=0.3), (PI / 2, 0, 0), parent=e)
    paper((0.36, 1.10, 0.788), (0, 0, 0.18), curl=0.004)
    paper((0.37, 1.09, 0.7895), (0, 0, 0.10), curl=0.008)
    tube([(0.30, 1.02, 0.797), (0.45, 1.06, 0.797)], 0.0036, mat('pencil', (0.50, 0.30, 0.03), 0.4), False)
    box((0.105, 0.0015, 0.062), (0.12, 1.155, 0.815), tag, (0.25, 0, 0.16), 0)
    text('A-17', 0.032, (0.1203, 1.1535, 0.8155), ink, (PI / 2 + 0.25, 0, 0.16), 0.0002, font='typebold')
    tube([(0.1, 0.9, 2.5), (0.1, 0.9, 1.95)], 0.004, st, False)
    lathe([(0.02, 0.16), (0.045, 0.13), (0.20, 0.02), (0.205, 0.0), (0.195, 0.004), (0.04, 0.11)], (0.1, 1.2, 1.88), mat('enamel', (0.05, 0.11, 0.08), 0.3, dirt=0.3, coat=0.4))
    area((0.1, 1.2, 1.90), (0.1, 1.3, 0), 0.24, 3.2, (1, 0.80, 0.52))
    camera((-0.62, -0.55, 1.50), (0.06, 1.95, 0.92), 30, 6.3, 2.05, 0.006, 15, flash_at=(0.22, 0.12))
    return dict(look='bw', seed=183)


def cassettes():
    tb = mat('formica cas', (0.38, 0.36, 0.30), 0.35, dirt=0.4, dirtc=(0.18, 0.14, 0.08), dscale=3, coat=0.2)
    box((2.4, 1.5, 0.04), (0, 0, -0.02), tb)
    quad(6, 6, (0, 0, -0.75), lino())
    box((6, 0.1, 3), (0, 2.6, 0.7), mat('officewall cas', (0.36, 0.35, 0.30), 0.7, dirt=0.3), bevel=0)
    lead = mat('leadsheet', (0.17, 0.175, 0.18), 0.55, 0.75, bump=0.5, bscale=35, dirt=0.55, dirtc=(0.34, 0.34, 0.33), dscale=7)
    e = group((-0.04, 0.08, 0), 0.20)
    W, D, H = 0.52, 0.36, 0.115
    for x, y, w, d in ((0, -D / 2, W + 0.02, 0.012), (0, D / 2, W + 0.02, 0.012), (-W / 2, 0, 0.012, D), (W / 2, 0, 0.012, D)):
        o = box((w, d, H), (x, y, H / 2), lead, bevel=0.004, parent=e, seg=3)
    box((W, D, 0.01), (0, 0, 0.006), lead, parent=e)
    shell_, lab, blk = mat('casshell', (0.045, 0.045, 0.047), 0.38, dirt=0.25), mat('caslabel', (0.64, 0.61, 0.50), 0.8, dirt=0.25, dscale=12), mat('evtext', (0.01, 0.01, 0.01), 0.5)
    cased = glass('casebox', (0.93, 0.95, 0.94), 0.05)
    no = 871
    for r in range(3):  # on edge, spines up
        for k in range(17):
            x, y = -W / 2 + 0.030 + k * 0.0272, -D / 2 + 0.068 + r * 0.113
            if (r, k) == (0, 12):
                no += 1
                continue
            t = R.uniform(-0.05, 0.05)
            box((0.0155, 0.106, 0.067), (x, y, 0.046 + 0.004), lab if R.random() < 0.9 else shell_, (0, t, 0), 0.0012, e)
            text(f'B-{no:04d}', 0.0098, (x + t * 0.034, y, 0.0846), blk, (0, t, PI / 2), 0.0001, parent=e, font='typebold')
            no += 1
    # The lid beside it, with its seal cut
    l = group((0.62, 0.34, 0.0), -0.35)
    box((W + 0.03, D + 0.03, 0.012), (0, 0, 0.018), lead, (0.03, 0, 0), 0.004, l, 3)
    # One cassette out of its place
    def cassette(loc, rot, name):
        c = group(loc, rot)
        box((0.1004, 0.0638, 0.0087), (0, 0, 0.0058), shell_, bevel=0.0016, parent=c, seg=3)
        box((0.090, 0.040, 0.0004), (0, 0.0060, 0.0104), lab, parent=c, bevel=0)
        box((0.044, 0.0125, 0.0006), (0, 0.0005, 0.0106), mat('caswindow', (0.02, 0.012, 0.008), 0.08, dirt=0.1, coat=1), parent=c, bevel=0)
        for x in (-0.0212, 0.0212):
            lathe([(0.0032, 0.0), (0.0055, 0.0), (0.0055, 0.0012), (0.0032, 0.0012)], (x, 0.0005, 0.0100), mat('hub', (0.66, 0.65, 0.60), 0.4), n=24, parent=c)
            for t in range(6):
                box((0.0011, 0.0011, 0.0012), (x + 0.0030 * math.cos(t * PI / 3), 0.0005 + 0.0030 * math.sin(t * PI / 3), 0.0108), mat('hub', (0.66, 0.65, 0.60), 0.4), parent=c, bevel=0)
        obj(kit._mesh('trap', [(-0.030, -0.0315, 0.0104), (0.030, -0.0315, 0.0104), (0.027, -0.0185, 0.0115), (-0.027, -0.0185, 0.0115)], [(0, 1, 2, 3)]), shell_, parent=c)
        for x in (-0.028, -0.018, 0.018, 0.028):
            cyl(0.0016, 0.0006, (x, -0.026, 0.0113), blk, parent=c, n=14)
        for q, z in enumerate((0.0205, 0.0150)):
            box((0.080, 0.0004, 0.0001), (0, z, 0.0107), blk, parent=c, bevel=0)
        text(name, 0.0072, (-0.018, 0.0222, 0.0107), blk, (0, 0, 0), 0.0001, parent=c, font='typebold')
        text('MAR 89', 0.0055, (0.030, 0.0165, 0.0107), blk, (0, 0, 0), 0.0001, parent=c, font='typebold')
        return c
    cassette((0.255, -0.275, 0.0), 0.33, 'B-0883')
    # The seal, its wire, cutters, the witness sheet
    ball(0.013, (-0.10, -0.29, 0.005), lead, (1, 1, 0.42))
    text('0883', 0.0055, (-0.10, -0.29, 0.0108), blk, (0, 0, 0.6), 0.0002)
    tube([(-0.112, -0.29, 0.005), (-0.15, -0.27, 0.004), (-0.185, -0.30, 0.016), (-0.155, -0.33, 0.003), (-0.13, -0.315, 0.004)], 0.0007, steel(0.6))
    paper((-0.50, -0.20, 0.001), (0, 0, 0.25), curl=0.004, m=typed(3, (0.66, 0.62, 0.50)))
    tube([(-0.56, -0.29, 0.007), (-0.43, -0.245, 0.007)], 0.0042, mat('penblack', (0.01, 0.01, 0.01), 0.25, coat=0.5), False)
    area((-0.9, 0.9, 1.6), (0, 0, 0), 0.7, 5, (1, 0.93, 0.80))
    camera((0.16, -0.86, 0.66), (0.045, -0.02, 0.02), 40, 8, 0.96, -0.02, 3.4, flash_at=(-0.16, 0.12))
    return dict(look='print90', seed=184)


def screen_dark():
    wall = mat('officewall crt', (0.40, 0.39, 0.34), 0.7, bump=0.3, bscale=120, dirt=0.25)
    shell(-2.6, 2.2, -4.6, 1.2, 2.6, lino((0.22, 0.215, 0.19), (0.19, 0.185, 0.165)), wall, acoustic())
    prop('metal_office_desk', (0, 0.70, 0), 0, 0.7525, tint=(0.95, 0.90, 0.78), sat=0.4)
    tube_ = mat('deadscreen', (0.0035, 0.0042, 0.0040), 0.035, dirt=0.06, dirtc=(0.02, 0.02, 0.02), dscale=6, coat=1.0)
    crt((-0.02, 0.84, 0.755), 0.05, tube_, 0.47)
    keyboard((-0.02, 0.44, 0.755), 0.02)
    cup = mat('papercup', (0.62, 0.60, 0.55), 0.8, dirt=0.2)
    lathe([(0.026, 0), (0.037, 0.093), (0.0385, 0.095), (0.0355, 0.092), (0.025, 0.004), (0.001, 0.003)], (0.47, 0.58, 0.753), cup)
    for k in range(6):
        paper((-0.56 + R.uniform(-0.02, 0.02), 0.62 + R.uniform(-0.02, 0.02), 0.756 + k * 0.0012), (0, 0, 0.1 + R.uniform(-0.1, 0.1)), curl=0.004)
    prop('stationery_supplies', (0.72, 0.92, 0.755), 0.3, 0.10, only=lambda n: 'cup' in n)
    box((0.10, 0.0012, 0.030), (-0.13, 0.7765, 1.215), mat('noteyellow', (0.62, 0.52, 0.16), 0.8, dirt=0.2), (0.02, 0.05, 0.05), 0) if False else None
    paper((-0.95, 1.194, 1.45), (PI / 2, 0.03, 0), curl=0.01)
    paper((-0.70, 1.194, 1.47), (PI / 2, -0.04, 0), curl=0.01)
    socket((1.25, 1.196, 1.20), 0, 'switch')
    # What the glass gives back: the room behind, the chair, and someone standing past it
    office_chair((0.10, -0.75, 0), PI + 0.15)
    d = door((-0.9, -4.55, 0), PI, 0.95, 2.08, (0.20, 0.17, 0.12), False)
    box((0.9, 0.02, 2.0), (0.75, -4.54, 1.3), glow('hallglass', (0.80, 1.0, 0.84), 0.9), bevel=0)
    area((0.75, -4.3, 1.6), (0, 0, 1.0), 0.9, 10, (0.82, 1.0, 0.86), 1.8)
    dim = mat('sitter', (0.016, 0.013, 0.011), 0.9, dirt=0)
    who = human('clerk', (0.42, -2.55, 0), PI, tuck=0.05)
    for o in who.children_recursive:
        if getattr(o.data, 'materials', None):
            o.data = o.data.copy()
            for i in range(len(o.data.materials)):
                o.data.materials[i] = dim
    ghost(who)
    camera((0.20, -0.42, 1.20), (-0.02, 0.76, 1.00), 38, 4.0, 2.2, 0.012)
    area((-1.6, 0.2, 2.4), (0, 0.7, 0.8), 0.5, 1.6, (0.85, 1.0, 0.90))
    return dict(look='digital', note="11-19 '04", seed=185, ev=0.80)


def office_floor():
    W, L, H = 13.0, 25.0, 2.75
    wall = mat('officewall off', (0.46, 0.45, 0.38), 0.65, bump=0.3, bscale=120, dirt=0.22, dscale=0.8)
    cp = mat('carpet off', (0.10, 0.105, 0.10), 1.0, tile=(0.5, 0.5), groutw=0.002, grout=(0.05, 0.05, 0.05), c2=(0.092, 0.097, 0.094), bump=1, bscale=230, dirt=0.45, dscale=0.8, sheen=0.3)
    shell(-W / 2, W / 2, -2.4, L, H, cp, wall, acoustic())
    ceiling_life(-W / 2, W / 2, -2.4, L, H, 22, 9, 6)
    col = mat('officewall col', (0.46, 0.45, 0.38), 0.6, bump=0.3, bscale=120, dirt=0.3)
    for x in (-3.05, 3.05):
        for y in (4.9, 11.9, 18.9):
            box((0.42, 0.42, H), (x, y, H / 2), col, bevel=0.012)
    prints = mat('dent', (0.045, 0.047, 0.045), 1.0, dirt=0)
    fold = [mat(f'folder{k}', c, 0.8, dirt=0.3, dscale=5) for k, c in enumerate([(0.46, 0.35, 0.18), (0.42, 0.40, 0.32), (0.30, 0.13, 0.08)])]
    n = 0
    for r in range(7):
        for c in range(6):
            x = -5.1 + c * 2.04
            y = 1.7 + r * 3.35
            n += 1
            if (r, c) == (6, 5):
                continue
            if (r, c) == (0, 3):  # the desk that was taken away
                for dx in (-0.70, 0.70):
                    for dy in (-0.30, 0.30):
                        box((0.07, 0.07, 0.002), (x + dx, y + dy, 0.001), prints, bevel=0)
                quad(1.5, 0.76, (x, y, 0.0012), mat('carpet clean', (0.145, 0.150, 0.140), 1.0, bump=1, bscale=230, dirt=0.2, sheen=0.3))
                paper((x + 0.35, y - 0.12, 0.004), (0, 0, 0.9), curl=0.006)
                tube([(x - 0.1, y + 0.42, 0.012), (x + 0.1, y + 0.2, 0.008), (x - 0.12, y + 0.05, 0.008)], 0.004, mat('cablegrey', (0.20, 0.20, 0.19), 0.6))
                box((0.10, 0.10, 0.05), (x - 0.1, y + 0.45, 0.025), steel(0.4))
                continue
            prop('metal_office_desk', (x, y, 0), 0 + R.uniform(-0.008, 0.008), 0.7525, tint=(0.95, 0.92, 0.80), sat=0.45)
            office_chair((x + R.uniform(-0.05, 0.05), y - 0.72, 0), PI + R.uniform(-0.10, 0.10), (0.10, 0.075, 0.045))
            tel = group((x + 0.52, y + 0.10, 0.755), R.uniform(-0.2, 0.2))
            tb = mat('telbody', (0.035, 0.034, 0.032), 0.35, dirt=0.3, coat=0.3)
            box((0.20, 0.21, 0.06), (0, 0, 0.03), tb, (0.10, 0, 0), 0.012, tel, 3)
            box((0.055, 0.21, 0.04), (-0.075, 0, 0.082), tb, bevel=0.016, parent=tel, seg=4)
            box((0.075, 0.085, 0.004), (0.035, -0.01, 0.063), mat('telkeys', (0.50, 0.50, 0.46), 0.5, tile=(0.019, 0.019), groutw=0.006, grout=(0.03, 0.03, 0.03)), (0.10, 0, 0), 0, tel)
            for q in range(R.randrange(3, 9)):
                box((0.235, 0.30, 0.012), (x - 0.42 + R.uniform(-0.01, 0.01), y + 0.05, 0.765 + q * 0.0135), R.choice(fold), (0, 0, R.uniform(-0.06, 0.06)), 0.002)
            paper((x + 0.02 + R.uniform(-0.05, 0.05), y - 0.10, 0.757), (0, 0, R.uniform(-0.1, 0.1)), curl=0.002)
            box((0.17, 0.05, 0.045), (x + 0.10, y + 0.30, 0.777), mat('nameplate', (0.10, 0.05, 0.025), 0.4, dirt=0.3))
    for k in range(5):  # cabinets along the left wall
        fitted(0.46, 1.32, 0.60, (-W / 2 + 0.02, 7.0 + k * 0.48, 0), mat('cabinet off', (0.30, 0.31, 0.27), 0.45, 0.3, dirt=0.4), PI / 2, 1, 0, None, 0.02)
        for z in (0.30, 0.62, 0.94, 1.24):
            box((0.006, 0.44, 0.004), (-W / 2 + 0.632, 7.0 + k * 0.48, z - 0.12), mat('slot', (0.01, 0.01, 0.01), 0.6), bevel=0)
            box((0.02, 0.10, 0.02), (-W / 2 + 0.64, 7.0 + k * 0.48, z), steel(0.6))
    wall_clock((0.0, L - 0.005, 2.25), hh=4, mm=19, r=0.17)
    for x in (-4.4, 4.4):
        door((x, L - 0.03, 0), 0, 0.95, 2.08, (0.20, 0.17, 0.12), True)
    for i in range(3):
        for j in range(7):
            x, y = -4.1 + i * 4.1, 0.6 + j * 3.6
            tube_light(x, y, H, 0.0 if (i, j) in ((2, 1), (0, 3), (1, 5), (2, 4)) else 0.55)
    camera((0.10, -1.95, 1.62), (0.55, 9.5, 0.62), 25, 8, 6, 0.005, 20)
    return dict(look='print90', seed=186)


def clinic():
    W, L, H = 5.6, 12.0, 2.65
    wall = mat('corridorwall cl', (0.50, 0.49, 0.41), 0.62, bump=0.35, bscale=110, dirt=0.2, dirtc=(0.25, 0.22, 0.15), dscale=0.7)
    low = mat('dado', (0.115, 0.15, 0.125), 0.34, bump=0.12, bscale=90, dirt=0.45, dirtc=(0.045, 0.05, 0.04), dscale=1.1, low=0.3, coat=0.2)
    shell(-W / 2, W / 2, -2.0, L, H, lino(), wall, acoustic(), low, 1.1)
    ceiling_life(-W / 2, W / 2, -2, L, H, 6, 21, 2)
    st, white = steel(0.6), mat('ftable', (0.60, 0.59, 0.54), 0.45, bump=0.2, bscale=300, dirt=0.25, dscale=4)
    scr = mat('curtain screen', (0.36, 0.46, 0.44), 0.9, dirt=0.25, dscale=2)
    for k in range(3):  # stations with folding screens between them
        y = 2.2 + k * 3.0
        box((1.52, 0.74, 0.035), (-1.55, y, 0.73), white, bevel=0.012)
        for x in (-2.2, -0.9):
            for s in (-0.28, 0.28):
                tube([(x, y + s, 0), (x, y + s, 0.71)], 0.012, st, False)
            tube([(x, y - 0.28, 0.05), (x, y + 0.28, 0.05)], 0.010, st, False)
        for q in range(3):
            u = -2.62 + q * 0.66
            a = (0.10, -0.12, 0.10)[q]
            g = group((u + 0.33, y + 1.42 + 0.03 * q, 0), a)
            for x in (-0.32, 0.32):
                tube([(x, 0, 0.02), (x, 0, 1.72)], 0.011, st, False, g)
            for z in (0.30, 1.70):
                tube([(-0.32, 0, z), (0.32, 0, z)], 0.009, st, False, g)
            cloth(0.62, 1.36, (0, 0, 1.0), scr, (PI / 2, 0, 0), 0.012, 4.5, 60, parent=g)
        plain_chair((-0.62, y - 0.62, 0), 0.9, (0.36, 0.13, 0.035))
        office_chair((-2.1, y + 0.72, 0), 0.3)
        box((0.215, 0.275, 0.05), (-2.05, y, 0.775), mat('glovebox', (0.30, 0.44, 0.52), 0.6, dirt=0.2), (0, 0, 0.2))
        sb = group((-1.05, y + 0.20, 0.748), 0.15)
        box((0.17, 0.13, 0.20), (0, 0, 0.10), mat('sharps', (0.52, 0.035, 0.02), 0.35, dirt=0.2, coat=0.3), bevel=0.014, parent=sb)
        box((0.175, 0.135, 0.03), (0, 0, 0.205), mat('sharpslid', (0.66, 0.65, 0.60), 0.4), bevel=0.008, parent=sb)
        # Racks of tubes. There are more of these than of anything else.
        for rk in range(3 if k == 0 else 2):
            t = group((-1.72 + rk * 0.27, y - 0.17, 0.748), R.uniform(-0.12, 0.12))
            for z in (0.012, 0.050):
                box((0.235, 0.10, 0.004), (0, 0, z), mat('rack', (0.55, 0.55, 0.50), 0.4, dirt=0.2), parent=t)
            for x in (-0.115, 0.115):
                box((0.004, 0.10, 0.06), (x, 0, 0.032), mat('rack', (0.55, 0.55, 0.50), 0.4, dirt=0.2), parent=t)
            for i in range(10):
                for j in range(4):
                    if R.random() < 0.94:
                        px, py = -0.099 + i * 0.022, -0.033 + j * 0.022
                        cyl(0.0060, 0.056, (px, py, 0.042), mat('bloodtube', (0.055, 0.004, 0.004), 0.12, dirt=0, coat=1), n=12, parent=t)
                        cyl(0.0078, 0.018, (px, py, 0.080), mat('tubecap', (0.16, 0.06, 0.30), 0.45), n=14, parent=t, bevel=0.001)
        paper((-1.30, y - 0.20, 0.7495), (0, 0, 0.1), curl=0.003)
    for k in range(9):  # chairs for those waiting, opposite
        plain_chair((2.42, -0.2 + k * 0.64, 0), -PI / 2 + R.uniform(-0.04, 0.04), (0.36, 0.13, 0.035))
    prop('cardboard_box_01', (2.25, 6.6, 0), 0.3, 0.30)
    prop('cardboard_box_01', (2.22, 6.62, 0.30), 0.1, 0.28)
    prop('metal_trash_can', (-0.25, 3.45, 0), 0.4, 0.42, only=lambda n: n in ('metal_trash_can',), tint=(0.5, 0.5, 0.48))
    c = group((2.15, 7.6, 0), -0.1)  # picnic box used for the samples
    box((0.62, 0.40, 0.34), (0, 0, 0.17), mat('cooler', (0.42, 0.05, 0.03), 0.4, dirt=0.3, coat=0.2), bevel=0.03, parent=c, seg=4)
    box((0.64, 0.42, 0.07), (0, 0, 0.38), mat('coolerlid', (0.66, 0.65, 0.60), 0.4, dirt=0.3), bevel=0.025, parent=c, seg=4)
    for k in range(5):
        box((0.05, 0.60, 0.0012), (1.35, -0.6 + k * 1.75, 0.001), mat('tapeyellow', (0.55, 0.42, 0.03), 0.5, dirt=0.4), (0, 0, PI / 2), 0)
    notice((W / 2 - 0.004, 1.0, 1.72), -PI / 2, '1. FORM\n2. FIRST TUBE\n3. SECOND TUBE\n4. INJECTION', 0.42, 0.52, 0.048, tilt=0.01)
    notice((W / 2 - 0.004, 2.6, 1.72), -PI / 2, 'WAIT TO\nBE CALLED', 0.40, 0.28, 0.055, tilt=-0.015)
    door((0.9, L - 0.03, 0), 0, 0.95, 2.08, (0.17, 0.13, 0.09), True)
    wall_clock((-0.4, L - 0.005, 2.15), hh=4, mm=19, r=0.15)
    for x in (-1.3, 1.3):
        for j in range(4):
            tube_light(x, 0.2 + j * 3.1, H, 0.0 if (x, j) in ((1.3, 1), (-1.3, 3)) else 0.55)
    camera((1.05, -1.70, 1.60), (-0.62, 3.6, 0.92), 26, 7, 4.2, -0.006, 6)
    return dict(look='digital', note="11-13 '09", seed=187, ev=0.95)


def detention_room():
    W, D, H = 3.2, 4.2, 2.6
    blk_ = lambda p: mat('hallbrick det' + p, (0.50, 0.49, 0.42), 0.45, tile=(0.40, 0.20), proj=p, offset=0.5, groutw=0.012, grout=(0.38, 0.37, 0.32), dirt=0.25, dirtc=(0.25, 0.21, 0.13), bump=0.3, low=0.2)
    shell(-W / 2, W / 2, -1.4, D, H, lino((0.26, 0.27, 0.25), (0.23, 0.24, 0.222), 0.24), (blk_('yz'), blk_('xz')), mat('plaster', (0.55, 0.54, 0.48), 0.9, bump=0.4, bscale=30, dirt=0.3, dirtc=(0.30, 0.21, 0.11), dscale=0.5))
    fr, pad = mat('detframe', (0.30, 0.31, 0.27), 0.45, dirt=0.4, coat=0.2), mat('vinyl mattress', (0.07, 0.11, 0.17), 0.4, bump=0.2, bscale=30, dirt=0.3, coat=0.2)
    wool, sh = mat('wool det', (0.20, 0.20, 0.17), 0.97, bump=0.9, bscale=170, dirt=0.3, sheen=0.4), mat('sheetdet', (0.62, 0.61, 0.56), 0.92, bump=0.35, bscale=200, dirt=0.2)
    def bunk(x, y, w, ln, z):
        box((w, ln, 0.05), (x, y, z), fr, bevel=0.006)
        for a in (-1, 1):
            for b in (-1, 1):
                box((0.045, 0.045, z), (x + a * (w / 2 - 0.03), y + b * (ln / 2 - 0.03), z / 2), fr)
        box((w - 0.04, ln - 0.05, 0.10), (x, y, z + 0.075), pad, bevel=0.04, seg=5)
        cloth(w + 0.03, ln * 0.62, (x, y - ln * 0.17, z + 0.132), wool, wave=0.0025, freq=1.6, sub=70, fn=lambda u, v: -0.10 * max(0, abs(u - 0.5) - 0.465) / 0.035, thick=0.006)
        cloth(w + 0.01, 0.20, (x, y + ln * 0.20, z + 0.142), sh, wave=0.0025, freq=1.6, sub=40, fn=lambda u, v: -0.06 * max(0, abs(u - 0.5) - 0.465) / 0.035, thick=0.006)
        g = group((x, y + ln / 2 - 0.24, z + 0.125))
        pillow(g, (0, 0, 0.05), 0.02, sh, min(0.60, w - 0.10), 0.36, 0.12, int(ln * 10))
    bunk(-1.13, 2.95, 0.80, 2.00, 0.42)
    bunk(1.20, 3.32, 0.66, 1.32, 0.34)
    # High window, wired glass, a lamp outside
    box((1.0, 0.10, 0.36), (0.15, D + 0.01, 2.14), glow('detwindow', (0.68, 0.82, 1.0), 0.8), bevel=0)
    for z in (1.93, 2.34):
        box((1.12, 0.10, 0.05), (0.15, D - 0.03, z), fr)
    for x in (-0.38, 0.68):
        box((0.05, 0.10, 0.44), (x, D - 0.03, 2.135), fr)
    for q in range(5):
        tube([(-0.18 + q * 0.165, D - 0.055, 1.95), (-0.18 + q * 0.165, D - 0.055, 2.33)], 0.008, steel(0.3), False)
    # Drawings at a child's height, a line of marks where somebody has been measured
    rs = np.random.default_rng(77)
    def drawing(k):
        a = np.ones((360, 480, 3), np.float32) * np.array([0.74, 0.73, 0.68], np.float32)
        cr = [(0.55, 0.06, 0.05), (0.05, 0.12, 0.50), (0.08, 0.33, 0.10), (0.05, 0.04, 0.04), (0.60, 0.40, 0.03)]
        def stroke(x0, y0, x1, y1, c, w=3):
            n = int(max(abs(x1 - x0), abs(y1 - y0))) + 2
            j = rs.normal(0, 1.0, 2) * 2
            for t in np.linspace(0, 1, n * 2):
                x, y = x0 + (x1 - x0) * t + 2.2 * math.sin(t * 7 + j[0]), y0 + (y1 - y0) * t + 2.2 * math.sin(t * 6 + j[1])
                xi, yi = int(x), int(y)
                if 2 < xi < 476 and 2 < yi < 356:
                    p = a[yi - w // 2:yi + w // 2 + 1, xi - w // 2:xi + w // 2 + 1]
                    keep = rs.random(p.shape[:2])[..., None] < 0.72
                    p[:] = np.where(keep, np.array(cr[c]) * 0.8 + p * 0.2, p)
        if k == 0:  # a house with four windows
            for s_ in ((130, 300, 130, 160), (130, 160, 330, 160), (330, 160, 330, 300), (330, 300, 130, 300), (130, 160, 230, 80), (230, 80, 330, 160)):
                stroke(*s_, 0)
            for x in (155, 270):
                for y in (180, 240):
                    for s_ in ((x, y, x + 35, y), (x + 35, y, x + 35, y + 35), (x + 35, y + 35, x, y + 35), (x, y + 35, x, y), (x + 17, y, x + 17, y + 35)):
                        stroke(*s_, 1)
            for i in range(60):
                x = 20 + i * 7.4
                stroke(x, 322 + rs.normal(0, 3), x + 3, 300 + rs.normal(0, 5), 2)
        else:  # people in a row, all the same height but one
            for i in range(5):
                x, h = 70 + i * 78, (120 if i == 1 else 190)
                y1 = 320
                c = (0, 1, 2, 3, 4)[i] if i != 4 else 3
                for t in np.linspace(0, 6.28, 14)[:-1]:
                    stroke(x + 17 * math.cos(t), y1 - h + 17 * math.sin(t), x + 17 * math.cos(t + 0.48), y1 - h + 17 * math.sin(t + 0.48), c)
                for s_ in ((x, y1 - h + 18, x, y1 - 50), (x, y1 - 50, x - 16, y1), (x, y1 - 50, x + 16, y1), (x - 24, y1 - h + 55, x + 24, y1 - h + 55)):
                    stroke(*s_, c)
        im = picture(f'drawing{k}', a ** (1 / 2.2))
        return mat(f'drawing{k}', (1, 1, 1), 0.9, image=im, dirt=0.1)
    for k, (x, z, t) in enumerate(((0.98, 1.16, 0.03), (1.35, 1.10, -0.05))):
        paper((x, D - 0.004, z), (PI / 2, t, 0), 0.30, 0.225, drawing(k), 0.02)
        for dx in (-0.14, 0.14):
            box((0.045, 0.0006, 0.016), (x + dx, D - 0.009, z + 0.105), mat('sellotape', (0.55, 0.50, 0.34), 0.25, coat=0.5), (0, 0.7 if dx > 0 else -0.7, 0), 0)
    pen = mat('penmark', (0.03, 0.03, 0.06), 0.7, dirt=0)
    for k, z in enumerate((1.092, 1.104, 1.119, 1.131, 1.146, 1.158, 1.171)):
        box((0.0008, 0.055 + 0.006 * (k % 3), 0.0016), (W / 2 - 0.0008, 2.30, z), pen, bevel=0)
    box((0.42, 0.42, 0.022), (0.20, 3.86, 0.56), mat('formica', (0.50, 0.47, 0.38), 0.3, dirt=0.3))
    for x in (0.03, 0.37):
        for y in (3.69, 4.03):
            tube([(x, y, 0), (x, y, 0.55)], 0.011, steel(0.5), False)
    for k, c in enumerate([(0.55, 0.06, 0.05), (0.05, 0.12, 0.50), (0.08, 0.33, 0.10), (0.60, 0.40, 0.03)]):
        cyl(0.0042, 0.075, (0.14 + 0.03 * k, 3.80 + 0.02 * (k % 2), 0.5755), mat(f'crayon{k}', c, 0.6), (PI / 2, 0, 0.5 * k), n=14)
    lathe([(0.026, 0), (0.037, 0.093), (0.0385, 0.095), (0.0355, 0.092), (0.025, 0.004), (0.001, 0.003)], (0.30, 3.95, 0.571), mat('papercup', (0.62, 0.60, 0.55), 0.8, dirt=0.2))
    sho = mat('shoeleather sm', (0.10, 0.018, 0.015), 0.35, dirt=0.4, coat=0.3)
    for x in (0.905, 0.985):  # small shoes, side by side
        ball(0.030, (x, 2.55, 0.022), sho, (0.95, 2.3, 0.62), n=28)
        ball(0.026, (x, 2.595, 0.040), sho, (0.95, 1.1, 0.75), n=24)
    lathe([(0.12, 0), (0.10, 0.2), (0.17, 0.37), (0.185, 0.39), (0.15, 0.39), (0.08, 0.22)], (-1.30, 0.95, 0), mat('enamelwhite', (0.66, 0.65, 0.58), 0.2, dirt=0.35, dirtc=(0.30, 0.21, 0.09), dscale=3, coat=0.7), n=40)
    prop('security_camera_01', (W / 2 - 0.12, D - 0.15, 2.36), 0.8, 0.14)
    ball(0.10, (0, 1.9, H - 0.02), glow('bulkhead', (0.95, 1.0, 0.86), 26), (1.3, 1.3, 0.55))
    camera((-0.12, -1.22, 1.58), (0.14, 3.3, 0.90), 25, 7, 4, 0.004, 5)
    return dict(look='digital', note="01-22 '04", seed=188, ev=0.88)


def incinerator():
    W, H = 5.6, 3.0
    wall = mat('hallbrick inc', (0.21, 0.125, 0.09), 0.9, tile=(0.226, 0.076), proj='xz', offset=0.5, groutw=0.011, grout=(0.26, 0.24, 0.20), dirt=0.6, dirtc=(0.035, 0.03, 0.025), dscale=0.8, bump=0.6)
    conc = mat('vaultwall inc', (0.33, 0.32, 0.28), 0.85, bump=0.6, dirt=0.6, dirtc=(0.06, 0.05, 0.04), dscale=0.7)
    shell(-2.9, 2.7, -2.4, 3.4, H, mat('vaultfloor inc', (0.20, 0.195, 0.175), 0.5, bump=0.3, bscale=40, dirt=0.7, dirtc=(0.03, 0.028, 0.025)), conc, mat('conc', (0.30, 0.29, 0.26), 0.9, bump=0.7, bscale=30, dirt=0.6), skirt=False)
    # Brick front with an iron door
    box((2.3, 1.1, H), (-1.35, 2.85, H / 2), wall, bevel=0.01)
    iron = mat('castiron', (0.055, 0.052, 0.050), 0.6, 0.55, bump=0.6, bscale=60, dirt=0.6, dirtc=(0.17, 0.075, 0.03), dscale=8)
    box((1.16, 0.06, 1.02), (-1.35, 2.285, 1.16), iron, bevel=0.012)
    hole = mat('soot', (0.004, 0.004, 0.004), 1.0, dirt=0)
    box((0.80, 0.03, 0.66), (-1.35, 2.262, 1.20), hole, bevel=0)
    e = group((-1.76, 2.24, 1.20), -1.95)  # standing open
    box((0.84, 0.05, 0.70), (0.42, 0, 0), iron, bevel=0.012, parent=e)
    for z in (-0.22, 0.22):
        box((0.80, 0.02, 0.05), (0.40, -0.03, z), iron, bevel=0.006, parent=e)
        cyl(0.022, 0.12, (0.0, 0, z), iron, parent=e)
    tube([(0.74, -0.03, -0.10), (0.74, -0.09, -0.08), (0.74, -0.09, 0.08), (0.74, -0.03, 0.10)], 0.012, steel(0.4), parent=e)
    for k in range(9):  # fire bars, and what is on them
        box((0.028, 0.03, 0.05), (-1.68 + k * 0.083, 2.235, 0.905), iron)
    ember = glow('ember', (1.0, 0.13, 0.015), 1.3)
    for k in range(70):
        ball(R.uniform(0.008, 0.026), (-1.35 + R.gauss(0, 0.16), 2.235 + R.uniform(-0.005, 0.012), 0.935 + abs(R.gauss(0, 0.030))), ember if R.random() < 0.40 else hole, (1.3, 0.7, 0.7), n=8)
    box((0.62, 0.03, 0.24), (-1.35, 2.285, 0.42), iron, bevel=0.01)  # ash door
    cyl(0.17, 1.0, (-1.35, 2.85, H - 0.2), iron, n=40)
    ash = mat('ash', (0.34, 0.335, 0.32), 1.0, bump=1, bscale=50, dirt=0.4, dscale=9)
    terrain(1.5, 0.9, (-1.35, 1.85, -0.004), lambda x, y: 0.075 * math.exp(-((x) ** 2 / 0.16 + (y - 0.20) ** 2 / 0.06)), ash, 60) if False else None
    for k in range(700):
        a, d_ = R.uniform(0, 6.28), abs(R.gauss(0, 0.32))
        x, y = -1.35 + d_ * 1.3 * math.cos(a), 2.22 - abs(d_ * math.sin(a))
        ball(R.uniform(0.003, 0.012), (x, y, 0.002), ash, (1.4, 1.2, 0.5), n=6)
    lathe([(0.001, 0.075), (0.10, 0.055), (0.20, 0.018), (0.27, 0.0)], (-1.35, 2.12, 0.0), ash, n=48, scale=(1.2, 0.55, 1))
    prop('rusted_spade_01', (-0.10, 2.20, 0.02), 0.3, 1.05)
    # Thirty-one boxes and eighteen, stacked in two lots
    crd = [mat(f'cardboard inc{k}', c, 0.88, bump=0.3, bscale=60, dirt=0.35, dirtc=(0.17, 0.11, 0.06), dscale=5) for k, c in enumerate([(0.40, 0.28, 0.16), (0.36, 0.25, 0.14), (0.43, 0.31, 0.18)])]
    lab, tp, ink = mat('caslabel', (0.64, 0.61, 0.50), 0.8, dirt=0.25, dscale=12), mat('gumtape', (0.30, 0.19, 0.085), 0.5, dirt=0.2), mat('evtext', (0.01, 0.01, 0.01), 0.5)
    def carton(x, y, z, rot, n, tag_):
        g = group((x, y, z), rot)
        w, d, h = 0.40, 0.31, 0.262
        box((w, d, h), (0, 0, h / 2), crd[n % 3], bevel=0.006, parent=g, seg=2)
        box((w + 0.012, d + 0.012, 0.055), (0, 0, h - 0.026), crd[(n + 1) % 3], (0, R.uniform(-0.008, 0.008), 0), 0.005, g, 2)
        for q in (-1, 1):
            box((0.02, 0.002, 0.10), (q * 0.05, -d / 2 - 0.0062, h - 0.04), tp, parent=g, bevel=0) if n % 4 == 0 else None
        box((0.13, 0.0015, 0.075), (0.02, -d / 2 - 0.0008, h * 0.40), lab, (0, R.uniform(-0.03, 0.03), 0), 0, g)
        text(tag_, 0.030, (0.02, -d / 2 - 0.0018, h * 0.45), ink, parent=g, depth=0.0002, font='typebold')
        text(f'{n + 1}', 0.026, (0.02, -d / 2 - 0.0018, h * 0.32), ink, parent=g, depth=0.0002, font='typebold')
    n = 0
    for lv in range(4):  # 9 + 8 + 8 + 6
        for q in range((9, 8, 8, 6)[lv]):
            carton(0.80 + (q % 4 if q < 8 else 1.6) * 0.435 + R.uniform(-0.015, 0.015), (2.35 if q < 4 else 2.70) - (0.85 if q == 8 else 0) + R.uniform(-0.015, 0.015), lv * 0.264, R.uniform(-0.04, 0.04), n, 'O.N.R.')
            n += 1
    n = 0
    for lv in range(4):  # 6 + 5 + 4 + 3
        for q in range((6, 5, 4, 3)[lv]):
            carton(1.62 + (q % 3) * 0.435 - 0.35 + R.uniform(-0.015, 0.015), (0.62 if q < 3 else 0.96) + R.uniform(-0.015, 0.015), lv * 0.264, R.uniform(-0.05, 0.05), n, 'WARD 4B')
            n += 1
    con = mat('pipe inc', (0.24, 0.13, 0.07), 0.5, 0.5, dirt=0.7, dirtc=(0.07, 0.10, 0.075), dscale=5)
    tube([(-2.9, 2.0, 2.72), (2.7, 2.0, 2.72)], 0.05, con, False)
    tube([(0.2, 3.3, 0), (0.2, 3.3, H)], 0.04, con, False)
    ball(0.034, (0.55, 1.2, 2.42), glow('incbulb', (1, 0.76, 0.45), 60))
    tube([(0.55, 1.2, H), (0.55, 1.2, 2.45)], 0.004, iron, False)
    point((0.55, 1.2, 2.32), 26, (1, 0.76, 0.45), 0.04)
    point((-1.35, 2.02, 1.02), 3.2, (1.0, 0.25, 0.05), 0.12)
    camera((-0.10, -1.95, 1.58), (0.10, 2.2, 0.90), 26, 6.3, 4.0, 0.010, 17)
    return dict(look='color70', seed=189)


def numbers_desk():
    wall = mat('officewall num', (0.38, 0.38, 0.34), 0.7, bump=0.3, bscale=120, dirt=0.2)
    shell(-2.2, 2.2, -2.6, 1.3, 2.6, lino((0.20, 0.195, 0.17), (0.17, 0.165, 0.145)), wall, acoustic())
    top = mat('formica num', (0.30, 0.27, 0.21), 0.38, dirt=0.4, dirtc=(0.12, 0.09, 0.05), dscale=3, coat=0.2)
    box((2.3, 0.80, 0.045), (0, 0.85, 0.735), top, bevel=0.008)
    for x in (-1.05, 1.05):
        box((0.05, 0.70, 0.71), (x, 0.87, 0.355), mat('panel', (0.36, 0.36, 0.33), 0.45, 0.3, dirt=0.4))
    blk, face, st = mat('deckblack', (0.02, 0.02, 0.021), 0.42, dirt=0.3), mat('rxface', (0.085, 0.092, 0.090), 0.42, 0.3, dirt=0.35, dscale=6), steel(0.6)
    wh = mat('rxtext', (0.55, 0.55, 0.50), 0.6)
    # The receiver
    e = group((-0.18, 0.98, 0.758), 0.04)
    box((0.52, 0.42, 0.245), (0, 0, 0.135), mat('rxcase', (0.13, 0.135, 0.13), 0.5, 0.3, dirt=0.4), bevel=0.008, parent=e)
    box((0.515, 0.012, 0.238), (0, -0.214, 0.135), face, bevel=0.004, parent=e)
    for x in (-0.245, 0.245):
        tube([(x, -0.215, 0.05), (x, -0.262, 0.055), (x, -0.262, 0.215), (x, -0.215, 0.22)], 0.006, st, parent=e)
    box((0.17, 0.004, 0.050), (0.03, -0.221, 0.205), mat('rxwin', (0.02, 0.004, 0.002), 0.08, coat=1), parent=e)
    text('4119.0', 0.038, (0.03, -0.2235, 0.205), glow('rxled', (1.0, 0.16, 0.03), 9), parent=e, depth=0.0004, font='ocr')
    def knob(x, z, r_, name, a=0.5):
        lathe([(r_, 0), (r_ * 0.97, 0.018), (r_ * 0.86, 0.021), (0.001, 0.021)], (x, -0.221, z), blk, (PI / 2, 0, 0), n=48, parent=e)
        box((0.0022, 0.002, r_ * 0.6), (x + r_ * 0.55 * math.sin(a), -0.2428, z + r_ * 0.55 * math.cos(a)), wh, (0, a, 0), 0, e)
        text(name, 0.0085, (x, -0.2205, z - r_ - 0.011), wh, parent=e, depth=0.0002)
    knob(0.03, 0.105, 0.042, 'TUNING', 0.9)
    lathe([(0.009, 0), (0.008, 0.012), (0.001, 0.013)], (0.052, -0.243, 0.118), st, (PI / 2, 0, 0), n=24, parent=e)
    for k, (x, z, n) in enumerate(((-0.20, 0.075, 'AF GAIN'), (-0.135, 0.075, 'RF GAIN'), (-0.20, 0.150, 'BFO'), (-0.135, 0.150, 'NOTCH'), (0.145, 0.075, 'MODE'), (0.205, 0.075, 'AGC'))):
        knob(x, z, 0.017, n, k * 1.1 - 2)
    box((0.085, 0.004, 0.048), (0.178, -0.221, 0.165), glow('smeter', (1.0, 0.70, 0.34), 0.30), parent=e)
    box((0.0011, 0.001, 0.036), (0.186, -0.2235, 0.163), blk, (0, 0.42, 0), 0, e)
    for k in range(9):
        a = -0.75 + k * 0.1875
        box((0.0009, 0.001, 0.005), (0.176 + 0.042 * math.sin(a), -0.2235, 0.143 + 0.040 * math.cos(a)), blk, (0, a, 0), 0, e)
    for k in range(10):
        cyl(0.0035, 0.004, (-0.21 + k * 0.012, -0.2215, 0.205), mat('grillhole', (0.004, 0.004, 0.004), 0.9), (PI / 2, 0, 0), n=10, parent=e)
        cyl(0.0035, 0.004, (-0.21 + k * 0.012, -0.2215, 0.217), mat('grillhole', (0.004, 0.004, 0.004), 0.9), (PI / 2, 0, 0), n=10, parent=e)
    # Reel recorder beside it, a telephone, the log and the headphones
    t = group((0.52, 1.00, 0.758), -0.16)
    box((0.42, 0.40, 0.16), (0, 0, 0.08), mat('rxcase', (0.13, 0.135, 0.13), 0.5, 0.3, dirt=0.4), bevel=0.01, parent=t)
    for x in (-0.095, 0.095):
        cyl(0.088, 0.004, (x, 0.05, 0.172), glass('reelclear', (0.85, 0.85, 0.80), 0.1), n=64, parent=t)
        lathe([(0.030, 0), (0.030, 0.008), (0.062 if x < 0 else 0.048, 0.008), (0.062 if x < 0 else 0.048, 0)], (x, 0.05, 0.176), mat('tapebrown', (0.035, 0.016, 0.009), 0.25, coat=0.4), n=64, parent=t)
        cyl(0.013, 0.022, (x, 0.05, 0.182), st, parent=t)
    for k in range(5):
        box((0.030, 0.045, 0.012), (-0.10 + k * 0.040, -0.145, 0.165), blk if k != 3 else mat('recred', (0.40, 0.02, 0.015), 0.4), bevel=0.003, parent=t)
    paper((-0.12, 0.56, 0.7585), (0, 0, 0.06), curl=0.002, m=typed(1))
    pg = group((-0.12, 0.56, 0.7605), 0.06)
    pen = mat('penblue', (0.012, 0.018, 0.16), 0.6)
    pg.location.z = 0.7640
    for k, ln in enumerate(('00399   7/2/08   02:14', '00400   1/19/09   23:40', '00401   6/30/09   05:31', '00402   10/14/09   03:58')):
        text(ln, 0.0135, (0, 0.085 - k * 0.030, 0.0008), pen, (0, 0, 0), 0.0004, parent=pg, font='hand')
    tube([(0.02, 0.44, 0.764), (0.13, 0.51, 0.764)], 0.0042, mat('penblack', (0.01, 0.01, 0.01), 0.25, coat=0.5), False)
    hp = group((-0.66, 0.66, 0.760), 0.5)
    tube([(0.085 * math.cos(a), 0.10 * math.sin(a), 0.014 + 0.02 * math.sin(a)) for a in np.linspace(0, PI, 21)], 0.007, blk, parent=hp)
    for q in (-1, 1):
        lathe([(0.001, 0), (0.040, 0.0), (0.043, 0.014), (0.036, 0.026), (0.020, 0.018), (0.001, 0.017)], (q * 0.085, -0.02, 0.0), mat('vinyl pad', (0.018, 0.016, 0.015), 0.5), n=40, parent=hp)
    tube([(-0.62, 0.64, 0.77), (-0.45, 0.70, 0.762), (-0.52, 0.80, 0.762), (-0.42, 0.78, 0.80)], 0.0025, blk)
    ph = group((-0.80, 1.00, 0.758), 0.3)
    tb = mat('telbody', (0.035, 0.034, 0.032), 0.35, dirt=0.3, coat=0.3)
    box((0.20, 0.21, 0.06), (0, 0, 0.03), tb, (0.10, 0, 0), 0.012, ph, 3)
    box((0.055, 0.21, 0.04), (-0.075, 0, 0.082), tb, bevel=0.016, parent=ph, seg=4)
    box((0.075, 0.085, 0.004), (0.035, -0.01, 0.063), mat('telkeys', (0.50, 0.50, 0.46), 0.5, tile=(0.019, 0.019), groutw=0.006, grout=(0.03, 0.03, 0.03)), (0.10, 0, 0), 0, ph)
    lathe([(0.026, 0), (0.037, 0.093), (0.0385, 0.095), (0.0355, 0.092), (0.025, 0.004), (0.001, 0.003)], (0.33, 0.66, 0.758), mat('papercup', (0.62, 0.60, 0.55), 0.8, dirt=0.2))
    wall_clock((0.42, 1.295, 1.44), hh=3, mm=58, r=0.12)
    for k in range(4):
        paper((-0.72 + k * 0.245, 1.294, 1.50 + R.uniform(-0.02, 0.02)), (PI / 2, R.uniform(-0.04, 0.04), 0), curl=0.015, m=typed(k))
    lp = mat('enamel', (0.05, 0.11, 0.08), 0.3, dirt=0.3, coat=0.4)
    tube([(-0.98, 1.12, 0.758), (-0.98, 1.10, 1.18), (-0.52, 0.86, 1.36)], 0.007, st)
    lathe([(0.02, 0.09), (0.045, 0.08), (0.085, 0.0), (0.080, 0.0), (0.04, 0.072)], (-0.50, 0.85, 1.28), lp, (0.12, -0.25, 0), n=48)
    area((-0.495, 0.845, 1.285), (-0.22, 0.80, 0.76), 0.10, 3.0, (1, 0.77, 0.47))
    area((1.6, -1.8, 2.3), (0, 0.8, 0.8), 0.4, 1.3, (0.80, 0.92, 1.0))
    office_chair((0.85, -0.35, 0), 0.9)
    camera((0.40, -0.72, 1.46), (-0.08, 0.90, 0.935), 31, 5, 1.55, -0.008, 0.8)
    return dict(look='digital', note="10-14 '09", seed=190, ev=0.88)


def buoy():
    day(zenith=(0.36, 0.40, 0.44), horizon=(0.62, 0.65, 0.66), cloud=(0.50, 0.53, 0.56), cover=0.95, strength=0.80, scale=1.6, sun=0.0)
    me = bpy.data.meshes.new('sea')
    me.from_pydata([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], [], [(0, 1, 2, 3)])
    sea = bpy.data.objects.new('sea', me)
    bpy.context.scene.collection.objects.link(sea)
    oc = sea.modifiers.new('ocean', 'OCEAN')
    oc.geometry_mode, oc.repeat_x, oc.repeat_y = 'GENERATE', 9, 12
    oc.resolution = oc.viewport_resolution = 20
    oc.spatial_size, oc.size, oc.depth = 70, 1.0, 4800
    oc.wave_scale, oc.wind_velocity, oc.choppiness, oc.wave_scale_min, oc.random_seed, oc.time = 1.35, 11.5, 1.15, 0.01, 9, 3.4
    sea.location = (-315, -30, 0)
    m, nt = kit._new('seawater')
    N, L = nt.nodes, nt.links
    p = N.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value, p.inputs['Roughness'].default_value, p.inputs['IOR'].default_value = (0.016, 0.026, 0.028, 1), 0.12, 1.33
    pos = N.new('ShaderNodeNewGeometry').outputs['Position']
    bn = N.new('ShaderNodeBump')
    bn.inputs['Strength'].default_value, bn.inputs['Distance'].default_value = 0.30, 0.05
    L.new(kit._noise(nt, pos, 5.5, 6, 0.62), bn.inputs['Height'])
    L.new(bn.outputs[0], p.inputs['Normal'])
    kit._finish(nt, p.outputs[0])
    kit._mats['seawater'] = m
    sea.data.materials.append(m)
    for f in sea.data.polygons:
        f.use_smooth = True
    yel = mat('buoypaint', (0.47, 0.27, 0.018), 0.45, bump=0.3, bscale=30, dirt=0.6, dirtc=(0.20, 0.09, 0.03), dscale=2.4, coat=0.2)
    dark, st = mat('buoyfoul', (0.035, 0.040, 0.026), 0.8, bump=1, bscale=25, dirt=0.6), steel(0.35)
    b = group((0.4, 15.5, 0.42), (0.10, 0.13, 0.5))
    lathe([(0.001, -0.75), (1.0, -0.75), (1.22, -0.55), (1.24, -0.12)], (0, 0, 0), dark, n=72, parent=b)
    lathe([(1.24, -0.12), (1.25, 0.12), (1.18, 0.26), (0.55, 0.30), (0.001, 0.30)], (0, 0, 0), yel, n=72, parent=b)
    for k in range(4):
        t = PI / 4 + k * PI / 2
        tube([(0.78 * math.cos(t), 0.78 * math.sin(t), 0.28), (0.30 * math.cos(t), 0.30 * math.sin(t), 2.75)], 0.035, yel, False, b)
        t2 = t + PI / 2
        for z, r_ in ((1.05, 0.63), (1.90, 0.465)):
            tube([(r_ * math.cos(t), r_ * math.sin(t), z), (r_ * math.cos(t2), r_ * math.sin(t2), z)], 0.020, yel, False, b)
        tube([(1.08 * math.cos(t), 1.08 * math.sin(t), 0.24), (1.08 * math.cos(t), 1.08 * math.sin(t), 0.42), (1.08 * math.cos(t + 0.2), 1.08 * math.sin(t + 0.2), 0.42), (1.08 * math.cos(t + 0.2), 1.08 * math.sin(t + 0.2), 0.24)], 0.018, st, parent=b)
    cyl(0.33, 0.05, (0, 0, 2.77), yel, n=40, parent=b)
    pan = mat('solarcell', (0.012, 0.016, 0.040), 0.12, tile=(0.08, 0.08), groutw=0.004, grout=(0.25, 0.26, 0.28), proj='xz', coat=1)
    for k in range(4):
        g = group((0, 0, 1.38), k * PI / 2 - 0.62)
        g.parent = b
        box((0.62, 0.03, 0.46), (0, -0.66, 0), pan, (-0.32, 0, 0), 0.004, g)
    cyl(0.055, 0.24, (0, 0, 2.92), st, parent=b)
    lathe([(0.001, 0.20), (0.055, 0.19), (0.075, 0.12), (0.075, 0.0), (0.001, 0.0)], (0, 0, 3.04), glass('lantern', (0.95, 0.75, 0.35), 0.05), n=32, parent=b)
    tube([(0.18, 0.05, 2.79), (0.18, 0.05, 3.85)], 0.010, st, False, b)
    tube([(-0.20, -0.02, 2.79), (-0.20, -0.02, 3.35)], 0.012, st, False, b)
    for k in range(3):
        t = k * 2.094
        tube([(-0.20, -0.02, 3.35), (-0.20 + 0.10 * math.cos(t), -0.02 + 0.10 * math.sin(t), 3.35)], 0.004, st, False, b)
        ball(0.024, (-0.20 + 0.10 * math.cos(t), -0.02 + 0.10 * math.sin(t), 3.35), mat('deckblack', (0.02, 0.02, 0.021), 0.42, dirt=0.3), n=16, parent=b)
    ink = mat('buoyink', (0.012, 0.012, 0.012), 0.6, dirt=0.3)
    sg = group((0, 0, 1.98), -0.62)
    sg.parent = b
    box((0.74, 0.02, 0.46), (0, -0.50, 0), yel, (-0.17, 0, 0), 0.004, sg)
    text('09', 0.40, (0, -0.516, 0), ink, (PI / 2 - 0.17, 0, 0), 0.002, parent=sg, font='bold')
    kit.FOG.update(color=(0.52, 0.56, 0.58), density=0.010)
    camera((-1.6, 2.5, 2.7), (0.9, 15.5, 1.55), 46, 8, 13, 0.035)
    return dict(look='digital', note='', seed=191, ev=0.95)


def laptop_room():
    W, D, H = 3.3, 3.8, 2.44
    wall = mat('officewall lap', (0.42, 0.49, 0.54), 0.7, bump=0.25, bscale=120, dirt=0.15, dirtc=(0.30, 0.32, 0.31), dscale=0.8)
    cp = mat('carpet lap', (0.33, 0.28, 0.21), 1.0, bump=1, bscale=230, dirt=0.4, dirtc=(0.20, 0.15, 0.10), dscale=0.9, sheen=0.3)
    shell(-W / 2, W / 2, -1.4, D, H, cp, wall, mat('plaster', (0.60, 0.59, 0.55), 0.9, bump=0.4, bscale=30, dirt=0.25, dscale=0.6), skirt=False)
    white = mat('trimwhite', (0.62, 0.61, 0.57), 0.4, dirt=0.3, dirtc=(0.30, 0.25, 0.16), dscale=3)
    for s in (-1, 1):
        box((0.015, D + 1.4, 0.09), (s * (W / 2 - 0.008), (D - 1.4) / 2, 0.045), white)
    box((W, 0.015, 0.09), (0, D - 0.008, 0.045), white)
    # Window, blind half down, garden outside too bright to see
    wx, wz = 0.55, 1.42
    for x in (wx - 0.62, wx + 0.62):
        box((0.07, 0.05, 1.24), (x, D - 0.02, wz), white)
    for z in (wz - 0.62, wz + 0.62):
        box((1.31, 0.06, 0.07), (wx, D - 0.025, z), white)
    box((1.18, 0.02, 1.18), (wx, D - 0.002, wz), glow('lapwin', (0.86, 0.94, 1.0), 2.8), bevel=0)
    sl = mat('blind', (0.58, 0.57, 0.52), 0.5, dirt=0.3)
    for k in range(27):
        z = wz + 0.56 - k * 0.028
        box((1.16, 0.026, 0.0012), (wx, D - 0.045, z), sl, (0.62, 0.006 * math.sin(k), 0), 0)
    area((wx, D - 0.12, wz - 0.1), (-0.1, 1.2, 0), 1.1, 42, (0.86, 0.94, 1.0), 1.1)
    # Where furniture and posters were
    pale = mat('officewall pale', (0.47, 0.55, 0.60), 0.7, bump=0.25, bscale=120, dirt=0.08)
    for y, z, w, h in ((2.75, 1.45, 0.59, 0.84), (1.85, 1.52, 0.42, 0.59)):
        box((0.0012, w, h), (-W / 2 + 0.0006, y, z), pale, bevel=0)
        for a in (-1, 1):
            for b_ in (-1, 1):
                box((0.0008, 0.018, 0.013), (-W / 2 + 0.0016, y + a * (w / 2 - 0.02), z + b_ * (h / 2 - 0.02)), mat('bluetac', (0.20, 0.34, 0.46), 0.9), (0.3 * a, 0, 0), 0)
    dent = mat('carpet dent', (0.24, 0.20, 0.15), 1.0, bump=1, bscale=230, dirt=0.3)
    for x, y in ((-1.52, 1.55), (-0.62, 1.55), (-1.52, 3.55), (-0.62, 3.55)):
        cyl(0.034, 0.0016, (x, y, 0.0008), dent, n=28)
    # A desk stood here
    for x in (0.10, 1.20):
        for y in (2.10, 2.62):
            cyl(0.022, 0.0016, (x, y, 0.0008), dent, n=24)
    burn = [mat(f'carpet burn{k}', c, 1.0, bump=1, bscale=230, dirt=0.5, dscale=9) for k, c in enumerate([(0.235, 0.175, 0.115), (0.165, 0.110, 0.066), (0.275, 0.22, 0.155)])]
    for k, (x, y, r_) in enumerate(((0.36, 2.28, 0.075), (0.60, 2.42, 0.075), (0.47, 2.02, 0.074), (0.80, 2.16, 0.075))):
        lathe([(r_ - 0.013, 0.0007), (r_ - 0.006, 0.0011), (r_ + 0.004, 0.0011), (r_ + 0.012, 0.0007)], (x, y, 0), burn[1], n=64)
        lathe([(0.001, 0.0005), (r_ - 0.013, 0.0006)], (x, y, 0), burn[2], n=64)
        lathe([(r_ + 0.012, 0.0006), (r_ + 0.026, 0.0004)], (x, y, 0), burn[0], n=64)
    # The laptop, open, off
    blk = mat('lapblack', (0.022, 0.022, 0.024), 0.35, dirt=0.45, dirtc=(0.12, 0.11, 0.10), dscale=9, coat=0.2)
    e = group((-0.28, 1.72, 0.004), 0.42)
    box((0.385, 0.255, 0.026), (0, 0, 0.014), blk, bevel=0.007, parent=e, seg=4)
    ks = mat('lapkeys', (0.030, 0.030, 0.032), 0.45, dirt=0.3)
    for j in range(6):
        for i in range(15):
            box((0.0205, 0.0165, 0.003), (-0.160 + i * 0.0229, 0.092 - j * 0.0205, 0.0285), ks, bevel=0.0012, parent=e)
    box((0.085, 0.050, 0.0008), (-0.02, -0.080, 0.0275), mat('lappad', (0.05, 0.05, 0.052), 0.25), parent=e)
    l = group((0, 0.124, 0.030), (-0.36, 0, 0))
    l.parent = e
    box((0.385, 0.011, 0.262), (0, 0, 0.131), blk, bevel=0.006, parent=l, seg=4)
    box((0.350, 0.0016, 0.205), (0, -0.0062, 0.138), mat('deadscreen', (0.0035, 0.0042, 0.0040), 0.035, dirt=0.06, dirtc=(0.02, 0.02, 0.02), dscale=6, coat=1.0), parent=l, bevel=0)
    for x, y, c, r_ in ((-0.15, -0.095, (0.42, 0.10, 0.06), 0.1), (-0.115, -0.100, (0.10, 0.34, 0.16), -0.2), (0.155, -0.098, (0.45, 0.38, 0.07), 0.3)):  # stickers, picked at
        cyl(0.0125, 0.0004, (x, y, 0.0274), mat(f'stk{r_}', c, 0.5, dirt=0.4), n=20, parent=e)
    box((0.115, 0.050, 0.030), (0.30, 1.72, 0.016), blk, (0, 0, 0.8), 0.006)
    cable = mat('rubber', (0.02, 0.02, 0.02), 0.7)
    tube([(-0.09, 1.86, 0.018), (0.02, 1.98, 0.006), (0.14, 1.86, 0.006), (0.26, 1.69, 0.014)], 0.0028, cable)
    tube([(0.34, 1.76, 0.014), (0.52, 1.80, 0.006), (0.44, 1.98, 0.006), (0.85, 2.75, 0.006), (1.22, 3.45, 0.006), (1.36, 3.72, 0.008), (1.40, D - 0.03, 0.05), (1.385, D - 0.02, 0.28)], 0.0034, cable)
    socket((1.38, D - 0.002, 0.30), 0)
    prop('cardboard_box_01', (1.28, 1.20, 0), 0.4, 0.34)
    tag_ = mat('tagcard', (0.62, 0.55, 0.38), 0.85, dirt=0.4, dscale=9)
    box((0.105, 0.0012, 0.070), (-0.52, 1.46, 0.036), mat('evcard', (0.62, 0.50, 0.05), 0.6, dirt=0.2), (-0.30, 0, 0.42), 0)
    text('2', 0.052, (-0.5195, 1.4588, 0.0365), mat('evtext', (0.01, 0.01, 0.01), 0.5), (PI / 2 - 0.30, 0, 0.42), 0.0003, font='bold')
    camera((-0.42, -0.62, 1.52), (0.08, 2.25, 0.42), 28, 6.3, 2.6, 0.014, 5)
    return dict(look='digital', note='', seed=192, ev=0.95)


def cupboard():
    hotel_corridor()
    for o in list(bpy.data.objects):  # the other photograph's flash
        if o.type == 'LIGHT' and o.data.type == 'AREA' and (o.location - bpy.context.scene.camera.location).length < 0.5:
            o.hide_render = True
    y0, y1, W, H = -2.96, -2.04, 1.26, 2.12  # front and back of the cupboard
    wall = mat('corridorwall', (0.50, 0.49, 0.41), 0.62, bump=0.35, bscale=110, dirt=0.25, dirtc=(0.25, 0.22, 0.15), dscale=0.7)
    low = mat('dado', (0.115, 0.15, 0.125), 0.34, bump=0.12, bscale=90, dirt=0.45, dirtc=(0.045, 0.05, 0.04), dscale=1.1, low=0.3, coat=0.2)
    inn = mat('plaster cup', (0.40, 0.385, 0.33), 0.9, bump=0.4, bscale=30, dirt=0.6, dirtc=(0.16, 0.12, 0.07), dscale=1.2)
    fr = mat('doorframe', (0.20, 0.20, 0.19), 0.45, dirt=0.4)
    CH = 2.6
    # Service corridor in front of it
    box((9, 4.4, 0.1), (0, y0 - 2.2, -0.045), lino(), bevel=0)
    box((9, 4.4, 0.1), (0, y0 - 2.2, CH + 0.05), acoustic(), bevel=0)
    for a, b in ((-4.5, -W / 2), (W / 2, 4.5)):
        box((b - a, 0.10, CH), ((a + b) / 2, y0 - 0.05, CH / 2), wall, bevel=0)
        box((b - a, 0.006, 1.1), ((a + b) / 2, y0 - 0.103, 0.55), low, bevel=0)
        box((b - a, 0.012, 0.035), ((a + b) / 2, y0 - 0.106, 1.115), fr)
        box((b - a, 0.016, 0.10), ((a + b) / 2, y0 - 0.108, 0.05), mat('skirting', (0.035, 0.032, 0.028), 0.5, dirt=0.4))
    box((W, 0.10, CH - H), (0, y0 - 0.05, (CH + H) / 2), wall, bevel=0)
    for x in (-W / 2 - 0.03, W / 2 + 0.03):
        box((0.07, 0.15, H + 0.06), (x, y0 - 0.06, H / 2 + 0.03), fr)
    box((W + 0.13, 0.15, 0.07), (0, y0 - 0.06, H + 0.03), fr)
    # Inside
    box((W, y1 - y0 + 0.2, 0.012), (0, (y0 + y1) / 2 - 0.08, 0.004), mat('vaultfloor cup', (0.20, 0.195, 0.17), 0.5, bump=0.3, bscale=40, dirt=0.7), bevel=0)
    for s in (-1, 1):
        box((0.06, y1 - y0, 2.6), (s * (W / 2 + 0.03), (y0 + y1) / 2, 1.3), inn, bevel=0)
    box((W, y1 - y0, 0.05), (0, (y0 + y1) / 2, H + 0.10), inn, bevel=0)
    gw, gh, gx = 0.80, 1.96, 0.10  # the painted door at the back
    for a, b in ((-1.2, gx - gw / 2), (gx + gw / 2, 1.2)):
        box((b - a, 0.05, 2.6), ((a + b) / 2, y1, 1.3), inn, bevel=0)
    box((gw, 0.05, 2.6 - gh), (gx, y1, (2.6 + gh) / 2), inn, bevel=0)
    lf = group((gx + gw / 2, y1 + 0.03, 0), -1.32)
    box((gw, 0.035, gh), (-gw / 2, 0, gh / 2 + 0.01), inn, parent=lf)
    # Shelves either side, not across
    wd = mat('desktop cup', (0.24, 0.16, 0.085), 0.65, brush=(40, 3, 40), dirt=0.6, dscale=4)
    cols = [(0.07, 0.11, 0.16), (0.30, 0.22, 0.08), (0.46, 0.45, 0.40), (0.42, 0.40, 0.33), (0.16, 0.06, 0.035)]
    for z in (0.95, 1.32, 1.69):
        box((0.24, 0.80, 0.022), (-W / 2 + 0.12, (y0 + y1) / 2, z), wd)
        for k in range(7):
            m = mat(f'bottle{(k + int(z * 10)) % 5}', cols[(k + int(z * 10)) % 5], 0.35, dirt=0.4, dscale=9, coat=0.3)
            r_, h = R.uniform(0.032, 0.046), R.uniform(0.17, 0.26)
            bx, by = -W / 2 + 0.12 + R.uniform(-0.05, 0.05), y0 + 0.13 + k * 0.105
            lathe([(0.001, 0), (r_, 0), (r_, h * 0.72), (r_ * 0.38, h * 0.88), (r_ * 0.38, h), (0.001, h)], (bx, by, z + 0.011), m, n=28)
            lathe([(r_ * 0.44, 0), (r_ * 0.44, h * 0.11), (0.001, h * 0.11)], (bx, by, z + 0.011 + h * 0.92), mat(f'cap{k % 3}', [(0.40, 0.38, 0.33), (0.03, 0.03, 0.03), (0.28, 0.05, 0.03)][k % 3], 0.5, dirt=0.4), n=20)
            lathe([(r_ + 0.0006, h * 0.14), (r_ + 0.0006, h * 0.58)], (bx, by, z + 0.011), mat(f'bottlelabel{k % 3}', [(0.52, 0.50, 0.42), (0.40, 0.34, 0.20), (0.24, 0.29, 0.30)][k % 3], 0.8, dirt=0.5, dscale=14), n=28)
    for k in range(2):  # brooms
        x = W / 2 - 0.07 - k * 0.07
        tube([(x, y0 + 0.30 + k * 0.22, 0.12), (W / 2 - 0.02, y0 + 0.36 + k * 0.24, 1.62)], 0.012, wd, False)
        box((0.07, 0.24, 0.13), (x - 0.01, y0 + 0.30 + k * 0.22, 0.08), mat('bristle', (0.22, 0.14, 0.06), 1.0, bump=1, bscale=300), bevel=0.012)
    g = group((-W / 2 + 0.25, y0 + 0.28, 0.012))
    lathe([(0.12, 0.0), (0.155, 0.27), (0.162, 0.275), (0.150, 0.27), (0.115, 0.01), (0.001, 0.01)], (0, 0, 0), steel(0.45), n=48, parent=g)
    lathe([(0.001, 0.17), (0.138, 0.17)], (0, 0, 0), mat('mopwater', (0.05, 0.045, 0.035), 0.05, coat=1), n=48, parent=g)
    tube([(0.04, 0.03, 0.10), (-0.10, 0.44, 1.42)], 0.012, wd, False, g)
    # The outer door, folded back, with its number
    od = group((W / 2 + 0.05, y0 - 0.13, 0), 0.10)
    pd = mat('doorleaf cup', (0.20, 0.17, 0.12), 0.45, brush=(30, 30, 3), dirt=0.35)
    box((W * 0.98, 0.04, H - 0.02), (W / 2, 0, H / 2 + 0.005), pd, parent=od)
    box((0.20, 0.004, 0.10), (W / 2, -0.023, 1.58), mat('signplate', (0.03, 0.03, 0.035), 0.4, dirt=0.2), parent=od)
    text('9', 0.066, (W / 2, -0.026, 1.58), mat('signtext', (0.75, 0.75, 0.7), 0.6, dirt=0.2), parent=od)
    tube_light(-1.0, y0 - 1.3, CH, 0.42, 'x')
    camera((-0.10, y0 - 1.95, 1.56), (0.14, -1.0, 1.16), 26, 7, 2.6, 0.008, 5)
    return dict(look='digital', note="03-14 '98", seed=193, ev=0.92)


def training_room():
    W, D, H = 4.6, 5.2, 2.6
    wall = mat('officewall tr', (0.46, 0.45, 0.39), 0.65, bump=0.3, bscale=120, dirt=0.18, dscale=0.8)
    shell(-W / 2, W / 2, -1.6, D, H, mat('carpet tr', (0.085, 0.095, 0.11), 1.0, tile=(0.5, 0.5), groutw=0.002, grout=(0.05, 0.05, 0.05), c2=(0.078, 0.088, 0.10), bump=1, bscale=230, dirt=0.45, dscale=0.8, sheen=0.3), wall, acoustic())
    ceiling_life(-W / 2, W / 2, -1.6, D, H, 5, 8, 1)
    st, blk = steel(0.35), mat('deckblack', (0.02, 0.02, 0.021), 0.42, dirt=0.3)
    c = group((-0.12, 4.15, 0), 0.03)  # television on its trolley
    for x in (-0.38, 0.38):
        for y in (-0.26, 0.26):
            box((0.035, 0.035, 1.18), (x, y, 0.66), blk, parent=c)
            ball(0.036, (x, y, 0.036), mat('rubber', (0.02, 0.02, 0.02), 0.7), n=16, parent=c)
    for z in (0.22, 0.74, 1.24):
        box((0.84, 0.58, 0.025), (0, 0, z), mat('desktop tr', (0.16, 0.10, 0.055), 0.45, brush=(3, 40, 40), dirt=0.3), parent=c)
    blue = glow('bluescreen', (0.012, 0.045, 1.0), 1.5)
    s = group((0, -0.02, 1.253))
    s.parent = c
    box((0.70, 0.40, 0.56), (0, 0.06, 0.28), blk, bevel=0.02, parent=s, seg=4)
    box((0.60, 0.22, 0.46), (0, 0.32, 0.27), blk, bevel=0.05, parent=s, seg=4)
    obj_ = ball(1.0, (0, -0.136, 0.315), blue, (0.285, 0.016, 0.212), n=64, parent=s)
    for v_ in obj_.data.vertices:  # squarer than a ball, as a tube is
        x, z = v_.co.x, v_.co.z
        k_ = max(abs(x), abs(z))
        r_ = math.hypot(x, z)
        if r_ > 1e-6:
            f_ = 1 + 0.36 * (r_ / k_ - 1) * 2.0
            v_.co.x, v_.co.z = x * f_, z * f_
    box((0.62, 0.012, 0.030), (0, -0.140, 0.040), mat('tvgrille', (0.035, 0.035, 0.036), 0.6), parent=s)
    ball(0.004, (0.27, -0.147, 0.040), glow('tvled', (1, 0.05, 0.02), 8), n=10, parent=s)
    v = group((0, -0.04, 0.755))
    v.parent = c
    box((0.43, 0.34, 0.095), (0, 0, 0.048), blk, bevel=0.005, parent=v)
    box((0.19, 0.004, 0.030), (-0.05, -0.171, 0.065), mat('tapeslot', (0.006, 0.006, 0.006), 0.3), parent=v)
    text('PLAY  8:31', 0.018, (0.12, -0.1735, 0.032), glow('vcrled', (0.10, 0.9, 0.75), 5), parent=v, depth=0.0003, font='ocr')
    tube([(0.35, 4.45, 1.3), (0.45, 4.5, 0.7), (0.65, 4.7, 0.02), (1.2, 5.1, 0.02), (1.25, D - 0.02, 0.28)], 0.004, blk)
    socket((1.25, D - 0.002, 0.32), 0)
    area((-0.12, 3.92, 1.56), (-0.12, 1.0, 0.6), 0.55, 15, (0.10, 0.17, 1.0), 0.42)
    plain_chair((-0.10, 1.95, 0), PI + 0.02, (0.12, 0.10, 0.08))
    for k in range(6):  # the others are stacked
        plain_chair((1.82, 4.55, k * 0.085), -PI / 2 + R.uniform(-0.02, 0.02), (0.12, 0.10, 0.08))
    box((1.7, 0.012, 1.05), (-1.15, D - 0.008, 1.52), mat('whiteboard', (0.66, 0.67, 0.66), 0.12, dirt=0.35, dirtc=(0.42, 0.45, 0.47), dscale=2, coat=0.6), bevel=0)
    for z in (0.985, 2.055):
        box((1.75, 0.03, 0.03), (-1.15, D - 0.018, z), steel(0.7))
    d = door((1.50, D - 0.03, 0), 0, 0.92, 2.08, (0.20, 0.17, 0.12), False)
    area((-1.8, -1.2, 2.4), (0, 2.5, 0.8), 0.5, 5.5, (1.0, 0.92, 0.80))
    camera((0.62, -1.30, 1.58), (-0.05, 3.6, 0.98), 27, 5, 3.6, -0.008)
    return dict(look='digital', note='', seed=194, ev=0.85)


def survey_stair():
    W, H = 1.55, 2.55
    n, run, rise = 240, 0.29, 0.172
    conc = mat('stairconc sv', (0.33, 0.32, 0.28), 0.8, bump=0.6, bscale=30, dirt=0.5, dirtc=(0.12, 0.10, 0.075), dscale=0.9)
    wall = mat('stairwall sv', (0.42, 0.42, 0.35), 0.6, bump=0.3, bscale=70, dirt=0.5, dscale=0.5, low=0.0)
    ang = math.atan2(rise, run)
    ln = n * math.hypot(rise, run)
    y0 = 1.25
    box((W, 2.6, 0.2), (0, y0 - 1.3, -0.1), conc, bevel=0)
    for k in range(n):
        box((W, run + 0.02, 0.30), (0, y0 + (k + 0.5) * run, -(k + 1) * rise - 0.15), conc, bevel=0.007 if k < 40 else 0)
        if k < 60:
            box((W, 0.045, 0.004), (0, y0 + k * run + 0.026, -k * rise - (rise if k else 0) + 0.002 if False else -(k + 1) * rise + 0.002), mat('nosing', (0.12, 0.115, 0.10), 0.5, dirt=0.4), bevel=0)
    mid = (0, y0 + n * run / 2, -n * rise / 2)
    for s in (-1, 1):
        box((0.2, ln + 6, H * 2.2), (s * (W / 2 + 0.1), mid[1], mid[2] + 0.9), wall, (-ang, 0, 0), 0)
        box((0.2, 5, 5), (s * (W / 2 + 0.1), -0.6, 1.0), wall, bevel=0)
    top = H * 1.02
    box((W + 0.4, ln + 1, 0.2), (0, mid[1] + 0.2, mid[2] + top / math.cos(ang) + 0.05), conc, (-ang, 0, 0), 0)
    box((W + 0.4, 3.2, 0.2), (0, y0 - 1.55, top + 0.10), conc, bevel=0)
    rail = mat('handrail', (0.13, 0.065, 0.03), 0.3, dirt=0.3, coat=0.5)
    for s in (-1, 1):
        x = s * (W / 2 - 0.075)
        tube([(x, y0 - 0.3, 0.92), (x, y0 + 0.1, 0.92 - rise * 0.6), (x, y0 + n * run, -n * rise + 0.92)], 0.022, rail, False)
        for k in range(0, 100, 5):
            tube([(x, y0 + k * run + 0.2, -k * rise + 0.79), (s * W / 2, y0 + k * run + 0.2, -k * rise + 0.74)], 0.007, steel(0.35), False)
    lamp, cage = glow('svlamp', (1.0, 0.86, 0.60), 24), steel(0.3)
    for k in range(23):
        y = y0 + 0.9 + k * 10 * run
        z = 2.02 - (y - y0) * rise / run
        x = W / 2 - 0.05
        cyl(0.065, 0.04, (x + 0.03, y, z), cage, (0, PI / 2, 0))
        ball(0.050, (x - 0.02, y, z), lamp if k not in (4,) else mat('lampoff2', (0.30, 0.29, 0.26), 0.3), (1.3, 1, 1), n=20)
        if k < 6:
            for a in range(4):
                t = a * PI / 4
                tube([(x + 0.02, y + 0.060 * math.cos(t), z + 0.060 * math.sin(t)), (x - 0.095, y + 0.030 * math.cos(t), z + 0.030 * math.sin(t)), (x - 0.095, y - 0.030 * math.cos(t), z - 0.030 * math.sin(t)), (x + 0.02, y - 0.060 * math.cos(t), z - 0.060 * math.sin(t))], 0.0025, cage)
        if k != 4 and k < 14:
            point((x - 0.10, y, z), 9, (1.0, 0.86, 0.60), 0.05)
    tube([(W / 2 - 0.02, -1, 2.16), (W / 2 - 0.02, y0, 2.16), (W / 2 - 0.02, y0 + n * run, 2.16 - n * rise)], 0.012, mat('conduit', (0.42, 0.42, 0.39), 0.5, dirt=0.5), False)
    # The door frame the photograph was taken from, and a cloth tape running down out of sight
    fr = mat('doorframe', (0.20, 0.20, 0.19), 0.45, dirt=0.4)
    for s in (-1, 1):
        box((0.10, 0.12, 2.12), (s * 0.60, 0.10, 1.06), fr)
        box((W / 2 - 0.55, 0.10, 2.6), (s * (W / 2 + 0.65) / 2 * 1.0, 0.10, 1.3), wall, bevel=0)
    box((1.5, 0.12, 0.10), (0, 0.10, 2.12), fr)
    box((1.6, 0.10, 0.5), (0, 0.10, 2.42), wall, bevel=0)
    tp = mat('surveytape', (0.55, 0.42, 0.05), 0.6, dirt=0.3)
    pts = [(-0.30, 0.55, 0.004), (-0.28, y0, 0.004)]
    for k in range(70):
        pts += [(-0.28 + 0.02 * math.sin(k * 0.6), y0 + k * run + 0.03, -k * rise + 0.002 if k == 0 else -k * rise + 0.004), (-0.28 + 0.02 * math.sin(k * 0.6 + 0.4), y0 + (k + 1) * run, -(k + 1) * rise + 0.006)]
    tube(pts, 0.0045, tp, False)
    lathe([(0.001, 0), (0.085, 0), (0.085, 0.035), (0.001, 0.035)], (-0.33, 0.62, 0.0), mat('leather tape', (0.13, 0.055, 0.025), 0.45, dirt=0.4), n=48)
    kit.FOG.update(color=(0.05, 0.045, 0.035), density=0.006)
    camera((0.04, -0.72, 1.62), (0.02, 7.0, -2.3), 24, 5.6, 4, 0.010, 6)
    return dict(look='print90', seed=195)


def car_park():
    W, L, H = 33.0, 46.0, 2.55
    conc = mat('conc cp', (0.33, 0.325, 0.295), 0.85, bump=0.6, bscale=30, dirt=0.5, dirtc=(0.13, 0.115, 0.09), dscale=0.5)
    fl = mat('vaultfloor cp', (0.20, 0.197, 0.185), 0.42, bump=0.3, bscale=40, dirt=0.55, dirtc=(0.05, 0.047, 0.042), dscale=0.35, wet=0.22)
    box((W, L, 0.1), (0, L / 2 - 4, -0.05), fl, bevel=0)
    box((W, L, 0.2), (0, L / 2 - 4, H + 0.1), conc, bevel=0)
    for x in (-W / 2, W / 2):
        box((0.2, L, H), (x, L / 2 - 4, H / 2), conc, bevel=0)
    for y in (-4, L - 4):
        box((W, 0.2, H), (0, y, H / 2), conc, bevel=0)
    for k in range(8):  # beams
        box((W, 0.45, 0.32), (0, -1.6 + k * 5.2, H - 0.16), conc, bevel=0.01)
    paint, ylw = mat('roadwhite', (0.55, 0.54, 0.49), 0.6, dirt=0.6, dirtc=(0.20, 0.19, 0.17), dscale=6), mat('colyellow', (0.42, 0.30, 0.03), 0.5, dirt=0.5, dscale=4)
    blkp = mat('colblack', (0.02, 0.02, 0.02), 0.5, dirt=0.4, dirtc=(0.12, 0.11, 0.10), dscale=6)
    for x in (-9.6, -2.6, 4.4, 11.4):
        for k in range(8):
            y = -1.6 + k * 5.2
            box((0.42, 0.62, H), (x, y, H / 2), conc, bevel=0.015)
            for q in range(5):
                box((0.428, 0.628, 0.17), (x, y, 0.25 + q * 0.17), ylw if q % 2 == 0 else blkp, bevel=0.012)
    # Bays along the far side of the lane: numbered, except where one is only floor
    bw = 2.60
    no = 24
    for k in range(-3, 6):
        x = k * bw + 0.55
        missing = no == 27
        if no != 28:
            pass
        if not (missing or no == 28) or no == 28:
            pass
        # line on the left of the bay; the two that would have bounded bay 27 belong to its neighbours
        box((0.10, 4.8, 0.0016), (x - bw / 2, 11.6, 0.0008), paint, bevel=0)
        if not missing:
            text(str(no), 0.62, (x, 9.75, 0.0018), paint, (0, 0, 0), 0.0003, font='stencil')
            box((1.75, 0.15, 0.10), (x, 13.55, 0.05), mat('conc stop', (0.40, 0.39, 0.35), 0.9, bump=0.8, bscale=40, dirt=0.5), bevel=0.02)
            for q in range(5):  # oil
                ball(R.uniform(0.03, 0.16), (x + R.gauss(0, 0.22), 12.4 + R.gauss(0, 0.35), 0.0002), mat('oil', (0.025, 0.024, 0.022), 0.25, coat=0.4), (R.uniform(0.7, 1.3), R.uniform(0.7, 1.3), 0.006), n=20)
        no += 1
    box((W, 0.2, H), (0, 14.4, H / 2), conc, bevel=0)
    for k in range(-3, 6):
        x = k * bw + 0.55
        if k == 0:
            continue
        box((0.40, 0.006, 0.16), (x, 14.295, 1.55), mat('signplate', (0.03, 0.03, 0.035), 0.4, dirt=0.2))
        text('RESERVED', 0.055, (x, 14.290, 1.55), mat('signtext', (0.75, 0.75, 0.7), 0.6, dirt=0.2))
    x = 0.55  # the bay with no number has its plate
    box((0.40, 0.006, 0.16), (x, 14.295, 1.55), mat('signplate', (0.03, 0.03, 0.035), 0.4, dirt=0.2))
    text('T. ORME', 0.060, (x, 14.290, 1.55), mat('signtext', (0.75, 0.75, 0.7), 0.6, dirt=0.2)) if False else text('RESERVED', 0.055, (x, 14.290, 1.55), mat('signtext', (0.75, 0.75, 0.7), 0.6, dirt=0.2))
    pipe = mat('pipe cp', (0.35, 0.05, 0.03), 0.45, 0.2, dirt=0.5, dscale=5)
    tube([(-W / 2, 6.4, H - 0.42), (W / 2, 6.4, H - 0.42)], 0.05, pipe, False)
    for k in range(9):
        tube([(-13 + k * 3.2, 6.4, H - 0.42), (-13 + k * 3.2, 6.4, H - 0.54)], 0.014, pipe, False)
    on = glow('cptube', (0.86, 1.0, 0.80), 17)
    off = mat('deadtube', (0.32, 0.32, 0.29), 0.35, dirt=0.3)
    for j, y in enumerate((1.0, 6.2, 11.4)):
        for i in range(-2, 4):
            lit = (i, j) not in ((-1, 1), (2, 2), (-2, 2), (1, 0), (3, 1))
            box((1.25, 0.075, 0.05), (i * 5.2 - 2.0, y, H - 0.37), on if lit else off, bevel=0.015)
            box((1.30, 0.14, 0.04), (i * 5.2 - 2.0, y, H - 0.33), mat('panel', (0.36, 0.36, 0.33), 0.45, 0.3, dirt=0.4))
            if lit:
                area((i * 5.2 - 2.0, y, H - 0.41), (i * 5.2 - 2.0, y, 0), 1.2, 15, (0.86, 1.0, 0.80), 0.10)
    camera((-1.35, 0.9, 1.58), (0.75, 11.5, 0.60), 26, 7, 9, 0.008, 9)
    return dict(look='digital', note="06-08 '07", seed=196, ev=0.90)


def sublevel_4():
    W, H, L = 2.9, 2.9, 44.0
    wall = mat('stairwall s4', (0.40, 0.41, 0.34), 0.6, bump=0.4, bscale=60, dirt=0.6, dirtc=(0.13, 0.10, 0.06), dscale=0.6, low=0.5)
    fl = mat('vaultfloor s4', (0.19, 0.185, 0.165), 0.35, bump=0.3, bscale=40, dirt=0.6, dirtc=(0.05, 0.045, 0.035), dscale=0.6, wet=0.4)
    shell(-W / 2, W / 2, -2.5, L, H, fl, wall, mat('conc', (0.30, 0.29, 0.26), 0.9, bump=0.7, bscale=30, dirt=0.6), skirt=False)
    lag = mat('sheet lagging', (0.44, 0.43, 0.37), 0.85, bump=0.6, bscale=40, dirt=0.6, dirtc=(0.18, 0.13, 0.07), dscale=2)
    rust = mat('pipe s4', (0.25, 0.12, 0.06), 0.6, 0.4, dirt=0.7, dirtc=(0.07, 0.09, 0.07), dscale=5)
    grn, band = mat('pipegreen', (0.06, 0.14, 0.09), 0.4, dirt=0.5, dscale=4, coat=0.3), steel(0.45)
    for x, z, r_, m in ((-1.18, 2.52, 0.165, lag), (-0.78, 2.66, 0.085, rust), (-0.55, 2.68, 0.05, grn), (1.20, 2.55, 0.13, lag), (0.92, 2.70, 0.055, rust), (-1.30, 0.42, 0.075, rust), (-1.32, 0.66, 0.040, grn)):
        tube([(x, -2.5, z), (x, L, z)], r_, m, False)
        for k in range(int(L / 2.6)):
            y = -1.2 + k * 2.6 + 0.3 * x
            cyl(r_ + 0.007, 0.035 if m is lag else 0.05, (x, y, z), band if m is lag else m, (PI / 2, 0, 0), n=36)
            if m is not lag and k % 3 == 1:
                cyl(r_ * 1.55, 0.03, (x, y + 0.4, z), m, (PI / 2, 0, 0), n=36)
                cyl(r_ * 1.55, 0.03, (x, y + 0.435, z), m, (PI / 2, 0, 0), n=36)
    for k in range(16):
        y = 0.2 + k * 2.6
        box((W, 0.05, 0.05), (0, y, 2.36), band)
        for x in (-W / 2 + 0.02, W / 2 - 0.02):
            tube([(x * 0.8, y, 2.36), (x * 0.8, y, H)], 0.007, band, False)
    for y, x, r_ in ((3.0, -1.30, 0.16), (7.6, -1.30, 0.16), (15.2, -1.30, 0.16)):  # valves
        w_ = group((-1.12, y, 0.42), (0, PI / 2, 0))
        tube([(r_ * math.cos(a), r_ * math.sin(a), 0) for a in np.linspace(0, 6.2832, 33)], 0.011, mat('valvered', (0.32, 0.03, 0.02), 0.45, dirt=0.5, dscale=8), parent=w_)
        for q in range(4):
            tube([(0, 0, 0), (r_ * math.cos(q * PI / 2), r_ * math.sin(q * PI / 2), 0)], 0.007, mat('valvered', (0.32, 0.03, 0.02), 0.45, dirt=0.5, dscale=8), False, w_)
        tube([(-1.28, y, 0.42), (-1.10, y, 0.42)], 0.012, band, False)
    for y in (4.4, 13.0, 23.0):
        door((W / 2 - 0.02, y, 0), -PI / 2, 0.95, 2.06, (0.13, 0.16, 0.14), False)
    door((0.0, L - 0.05, 0), 0, 1.4, 2.10, (0.13, 0.16, 0.14), False)
    prop('power_box_01', (W / 2 - 0.13, 2.75, 1.25), -PI / 2, 0.62)
    notice((W / 2 - 0.004, 1.05, 1.60), -PI / 2, 'FREE\nHEARING CHECK\nANNUAL\nSUBLEVEL 4 STAFF ONLY', 0.36, 0.46, 0.038, tilt=0.02)
    for k in range(3):  # overalls on pegs
        hanging_coat((W / 2 - 0.03, 6.0 + k * 0.42, 1.72), -PI / 2) if False else None
    lit, dead = glow('s4lamp', (1.0, 0.80, 0.50), 22), mat('lampoff2', (0.30, 0.29, 0.26), 0.3)
    for k in range(9):
        y = 1.4 + k * 5.0
        on = k not in (1, 4, 5)
        cyl(0.09, 0.05, (0.15, y, H - 0.03), band, n=32)
        ball(0.075, (0.15, y, H - 0.12), lit if on else dead, (1, 1, 1.25), n=24)
        if on:
            point((0.15, y, H - 0.24), 27, (1.0, 0.80, 0.50), 0.07)
    kit.FOG.update(color=(0.05, 0.043, 0.032), density=0.012)
    camera((0.34, -1.70, 1.55), (-0.10, 14, 1.18), 26, 5.6, 6, -0.012, 8)
    return dict(look='print90', seed=197)


def tether_room():
    W, D, H = 4.2, 4.0, 2.7
    wall = mat('officewall teth', (0.50, 0.50, 0.46), 0.7, bump=0.3, bscale=120, dirt=0.25, dscale=0.8)
    shell(-W / 2, W / 2, -0.4, D, H, lino((0.34, 0.33, 0.29), (0.30, 0.292, 0.255), 0.26), wall, acoustic())
    prop('metal_office_desk', (0.45, 3.35, 0), 0, 0.7525, tint=(0.95, 0.90, 0.78), sat=0.4)
    crt((0.45, 3.46, 0.755), 0.02, screen_text('tethscr', ['EXI-019  PHASE 3', '', 'READY', '> '], (0.18, 1.0, 0.35)), 0.47)
    keyboard((0.45, 3.06, 0.755), 0.0, True)
    office_chair((0.42, 2.45, 0), PI + 0.35)
    # The other table: a jug, glasses, plates of sandwiches under film, fruit
    tb = mat('formica', (0.50, 0.47, 0.38), 0.3, dirt=0.3)
    box((1.25, 0.65, 0.03), (-1.30, 2.55, 0.735), tb, bevel=0.01)
    for x in (-1.85, -0.75):
        for y in (2.30, 2.80):
            tube([(x, y, 0), (x, y, 0.72)], 0.013, steel(0.6), False)
    gl = glass('jug', (0.93, 0.96, 0.95), 0.02)
    lathe([(0.060, 0), (0.075, 0.06), (0.070, 0.16), (0.055, 0.21), (0.062, 0.24)], (-1.62, 2.60, 0.752), gl, n=48)
    lathe([(0.001, 0.003), (0.070, 0.01), (0.071, 0.10), (0.066, 0.17), (0.001, 0.17)], (-1.62, 2.60, 0.752), glass('jugwater', (0.86, 0.94, 0.94), 0.0), n=48)
    for k in range(4):
        lathe([(0.028, 0), (0.032, 0.10), (0.0335, 0.101), (0.030, 0.098), (0.026, 0.004), (0.001, 0.003)], (-1.42 + k * 0.085, 2.72, 0.752), gl, n=28)
    china, brd = mat('china', (0.72, 0.71, 0.65), 0.12, dirt=0.12, coat=0.9), mat('bread', (0.58, 0.47, 0.30), 0.95, bump=0.6, bscale=90, dirt=0.3, dscale=14)
    for k in range(3):
        x, y = -1.50 + k * 0.29, 2.42
        lathe([(0.001, 0.004), (0.070, 0.004), (0.118, 0.018), (0.121, 0.017), (0.075, 0.0), (0.001, 0.0)], (x, y, 0.752), china, n=48)
        for q in range(3):
            box((0.095, 0.055, 0.032), (x - 0.03 + q * 0.033, y, 0.785), brd, (0, 0.35, 0.8), 0.006, seg=3)
    # Taped line on the floor, and the hose the staff use afterwards
    for p0, p1 in (((-0.55, 1.75), (-0.55, 3.98)), ((-0.55, 1.75), (2.08, 1.75))):
        box((abs(p1[0] - p0[0]) + 0.05, abs(p1[1] - p0[1]) + 0.05, 0.0012), ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0.0008), mat('tapeyellow', (0.55, 0.42, 0.03), 0.5, dirt=0.4), bevel=0)
    door((-1.35, D - 0.03, 0), 0, 0.92, 2.08, (0.20, 0.17, 0.12), True)
    wall_clock((0.45, D - 0.005, 2.15), hh=4, mm=19, r=0.15)
    prop('metal_trash_can', (1.65, 3.60, 0), 0.4, 0.42, only=lambda n: n in ('metal_trash_can',), tint=(0.5, 0.5, 0.48))
    for x in (-1.0, 1.0):
        tube_light(x, 2.0, H, 0.55)
    camera((1.35, -0.22, 2.52), (-0.18, 2.95, 0.72), 18, 11, 4, 0.0)
    return dict(look='cctv', size=(1280, 960), note='T-ROOM 3|04/16/98 02:41:07', seed=203)


ORDER += ['waiting-room', 'waiting-turned', 'kitchen', 'bedroom', 'room-15', 'jail-block', 'vigil-room', 'workshop', 'mirror-room', 'helmet-room', 'ganzfeld', 'stone-blocks', 'cassettes', 'screen-dark', 'office-floor', 'clinic', 'detention-room', 'incinerator', 'numbers-desk', 'buoy', 'laptop-room', 'cupboard', 'training-room', 'survey-stair', 'car-park', 'sublevel-4', 'tether-room']
