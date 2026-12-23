"""The places that are on no floor plan. Read by scenes.py, whose helpers it uses. Nobody is in any of them."""


# ---------- shared ----------

def water(name, tint=(0.42, 0.80, 0.80), murk=0.30, deep=(0.02, 0.10, 0.11), ripple=0.35, scale=2.2):
    """Clear at the edge, coloured where it is deep. Lets light through to the floor."""
    if name in kit._mats:
        return kit._mats[name]
    m, nt = kit._new(name)
    N, L = nt.nodes, nt.links
    pos = N.new('ShaderNodeNewGeometry').outputs['Position']
    bn = N.new('ShaderNodeBump')
    bn.inputs['Strength'].default_value, bn.inputs['Distance'].default_value = ripple, 0.05
    a, b = kit._noise(nt, pos, scale, 3, 0.5), kit._noise(nt, pos, scale * 4.3, 2, 0.5)
    L.new(kit._math(nt, 'ADD', a, kit._math(nt, 'MULTIPLY', b, 0.25)), bn.inputs['Height'])
    fr, tr, gl, df = (N.new(k) for k in ('ShaderNodeFresnel', 'ShaderNodeBsdfTransparent', 'ShaderNodeBsdfGlossy', 'ShaderNodeBsdfDiffuse'))
    fr.inputs['IOR'].default_value = 1.33
    gl.inputs['Roughness'].default_value = 0.015
    tr.inputs[0].default_value, df.inputs[0].default_value = (*tint, 1), (*deep, 1)
    for n in (fr, gl):
        L.new(bn.outputs[0], n.inputs['Normal'])
    m1, m2 = N.new('ShaderNodeMixShader'), N.new('ShaderNodeMixShader')
    m1.inputs[0].default_value = murk
    L.new(tr.outputs[0], m1.inputs[1])
    L.new(df.outputs[0], m1.inputs[2])
    L.new(fr.outputs[0], m2.inputs[0])
    L.new(m1.outputs[0], m2.inputs[1])
    L.new(gl.outputs[0], m2.inputs[2])
    kit._finish(nt, m2.outputs[0])
    kit._mats[name] = m
    return m


def day(zenith=(0.10, 0.28, 0.72), horizon=(0.60, 0.76, 0.92), cloud=(0.95, 0.95, 0.97), cover=0.52, strength=1.0, scale=2.2, sun=3.5, sun_at=(-0.5, -0.4, 0.75), sun_c=(1, 0.95, 0.86), stretch=3.0):
    """A daytime sky with cloud, and the sun."""
    nt = bpy.context.scene.world.node_tree
    N, L = nt.nodes, nt.links
    bg = next(n for n in N if n.type == 'BACKGROUND')
    tc, sp, mp = N.new('ShaderNodeTexCoord'), N.new('ShaderNodeSeparateXYZ'), N.new('ShaderNodeMapping')
    L.new(tc.outputs['Generated'], sp.inputs[0])
    up = kit._ramp(nt, sp.outputs[2], 0.0, 0.55)
    base = kit._mix(nt, up, horizon, zenith)
    mp.inputs['Scale'].default_value = (1, 1, stretch)
    L.new(tc.outputs['Generated'], mp.inputs[0])
    n = kit._noise(nt, mp.outputs[0], scale, 12, 0.56)
    puff = kit._ramp(nt, n, cover, cover + 0.13)
    shade = kit._mix(nt, kit._ramp(nt, n, cover + 0.05, cover + 0.30), cloud, [v * 0.72 for v in cloud])
    fade = kit._math(nt, 'MULTIPLY', puff, kit._ramp(nt, sp.outputs[2], 0.015, 0.10))
    L.new(kit._mix(nt, fade, base, shade), bg.inputs[0])
    bg.inputs[1].default_value = strength
    if sun:
        l = bpy.data.lights.new('sun', 'SUN')
        l.energy, l.color, l.angle = sun, sun_c, 0.012
        o = bpy.data.objects.new('sun', l)
        bpy.context.scene.collection.objects.link(o)
        o.rotation_euler = (-Vector(sun_at)).to_track_quat('-Z', 'Y').to_euler()


def pooltile(proj='xy', c=(0.70, 0.71, 0.68), s=0.10, dirt=0.42, g=(0.34, 0.35, 0.33)):
    return mat(f'pool{proj}{c}{s}', c, 0.14, tile=(s, s), proj=proj, groutw=s * 0.05, grout=g, c2=[v * 0.965 for v in c], bump=0.10, bscale=9, dirt=dirt, dirtc=(0.40, 0.42, 0.36), dscale=0.8, coat=0.7)


def tiled_box(x0, x1, y0, y1, z0, z1, c=(0.70, 0.71, 0.68), s=0.10, **k):
    """A block faced with tiles on every side."""
    cx, cy, cz, w, d, h = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0
    o = box((w, d, h), (cx, cy, cz), pooltile('xy', c, s, **k), bevel=0)
    o.data.materials.append(pooltile('xz', c, s, **k))
    o.data.materials.append(pooltile('yz', c, s, **k))
    for p in o.data.polygons:
        p.material_index = 0 if abs(p.normal.z) > 0.5 else 1 if abs(p.normal.y) > 0.5 else 2
    return o


def arch_wall(y, w, h, r, spring, thick, c=(0.70, 0.71, 0.68), s=0.10, base=-1.5):
    """A tiled wall across the way with a round arch in it."""
    n = 48
    arc = [(r, base)] + [(r * math.cos(t), spring + r * math.sin(t)) for t in np.linspace(0, PI, n)] + [(-r, base)]
    rim = [(w / 2, base)]
    for t in np.linspace(0, PI, n):
        dx, dz = math.cos(t), math.sin(t)
        k = min(w / 2 / abs(dx) if abs(dx) > 1e-6 else 1e9, (h - spring) / dz if dz > 1e-6 else 1e9)
        rim.append((dx * k, spring + dz * k))
    rim.append((-w / 2, base))
    m = len(arc)
    v = [(x, y, z) for x, z in arc] + [(x, y, z) for x, z in rim] + [(x, y + thick, z) for x, z in arc]
    f = [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)]
    obj(kit._mesh('arch', v, f), pooltile('xz', c, s))
    # The underside of the arch, tiled along its own length
    run, uv, vv, ff = 0.0, [], [], []
    for i, (x, z) in enumerate(arc):
        run += math.dist(arc[i], arc[i - 1]) if i else 0
        vv += [(x, y, z), (x, y + thick, z)]
        uv += [(run, 0), (run, thick)]
        if i:
            ff.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    o = obj(kit._mesh('soffit', vv, ff, uv), pooltile('uv', c, s), smooth=True)
    return o


def grass_blades(n, spot, height, m, wide=0.004):
    """spot() gives (x, y, z) for each blade."""
    vs, fs = [], []
    for _ in range(n):
        x, y, z = spot()
        t, a, b = R.uniform(0, PI), R.gauss(0, 0.045), R.gauss(0, 0.045)
        h = height * R.uniform(0.45, 1.1)
        i, dx, dy = len(vs), wide * math.cos(t), wide * math.sin(t)
        vs += [(x - dx, y - dy, z - 0.01), (x + dx, y + dy, z - 0.01), (x + a * 0.4 + dx * 0.6, y + b * 0.4 + dy * 0.6, z + h * 0.6), (x + a * 0.4 - dx * 0.6, y + b * 0.4 - dy * 0.6, z + h * 0.6), (x + a, y + b, z + h)]
        fs += [(i, i + 1, i + 2, i + 3), (i + 3, i + 2, i + 4)]
    return obj(kit._mesh('blades', vs, fs), m)


# ---------- pools ----------

def pool_steps():
    kit.FOG.update(color=(0.002, 0.004, 0.005), density=0.045)
    W, H = 5.2, 3.3
    for s in (-1, 1):
        tiled_box(s * W / 2 if s > 0 else -W / 2 - 0.2, W / 2 + 0.2 if s > 0 else -W / 2, -4.6, 42, -2, H)
    tiled_box(-W / 2, W / 2, -4.6, 42, H, H + 0.2)
    tiled_box(-W / 2, W / 2, -4.8, -4.6, -2, H)
    tiled_box(-W / 2, W / 2, 1.9, 42, -1.8, -1.6, (0.30, 0.46, 0.47))
    for k in range(11):
        y = -1.6 + k * 0.32
        tiled_box(-1.25, 1.25, y, y + 0.32, -2, 0.55 - k * 0.165)
    for s in (-1, 1):
        tiled_box(-W / 2 if s < 0 else 1.25, -1.25 if s < 0 else W / 2, -4.6, -1.0, -2, 0.55)
    tiled_box(-1.25, 1.25, -4.6, -1.6, -2, 0.55)
    w = quad(W, 45, (0, 21.3, 0.0), water('poolwater', (0.45, 0.74, 0.75), 0.20, (0.018, 0.075, 0.085), 0.30, 1.7))
    for k in range(9):
        arch_wall(2.7 + k * 3.6, W, H, 1.92, 0.55, 0.55)
    ch = mat('chrome', (0.62, 0.63, 0.63), 0.10, 1.0, dirt=0.15, dscale=9)
    for s in (-1, 1):
        x = s * 0.62
        tube([(x, -1.75, 0.55), (x, -1.75, 1.18), (x, -1.70, 1.42), (x, -1.50, 1.46), (x, -1.20, 1.34), (x, 0.55, 0.42), (x, 0.80, 0.26), (x, 0.86, 0.05), (x, 0.86, -0.7)], 0.024, ch)
        lathe([(0.075, 0.0), (0.075, 0.006), (0.055, 0.016), (0.030, 0.020), (0.024, 0.035)], (x, -1.75, 0.55), ch)
        lathe([(0.075, 0.0), (0.075, 0.006), (0.055, 0.016), (0.030, 0.020), (0.024, 0.035)], (x, 0.86, -0.77), ch)
    # The only fitting is behind the camera
    area((0.0, -3.6, 3.15), (0, 3, 0.4), 0.9, 420, (0.90, 1.0, 0.98), 0.3)
    area((0.0, 6.2, 3.1), (0, 7.5, 0), 0.5, 60, (0.80, 1.0, 0.97), 0.3)
    camera((0.10, -3.05, 2.42), (0.0, 2.35, 0.02), 22, 7, 4.0, 0.006, 60)
    return dict(look='digital', size=(1000, 1500), note="08-02 '99", seed=61, ev=1.05)


def pool_columns():
    day((0.35, 0.50, 0.75), (0.80, 0.88, 0.95), strength=2.0, sun=9, sun_at=(-0.45, 0.25, 0.85), cover=0.7)
    W, D, H = 15.0, 34.0, 4.6
    c, blue = (0.72, 0.74, 0.71), (0.40, 0.66, 0.66)
    tiled_box(-W / 2, W / 2, -3, D, -0.6, -0.5, blue)
    for s in (-1, 1):
        x0 = W / 2 if s > 0 else -W / 2 - 0.4
        for k in range(8):  # doorways to more of the same
            y = -3 + k * 4.6
            tiled_box(x0, x0 + 0.4, y, y + 3.0, -0.6, H, c)
            tiled_box(x0, x0 + 0.4, y + 3.0, y + 4.6, 2.7, H, c)
        x1 = x0 + 0.4 if s > 0 else x0
        tiled_box(x1 + s * 5.0 - 0.1, x1 + s * 5.0 + 0.1, -3, D, -0.6, H, c)
        tiled_box(min(x1, x1 + s * 5), max(x1, x1 + s * 5), -3, D, -0.6, -0.5, blue)
    tiled_box(-W / 2, -1.5, D, D + 0.4, -0.6, H, c)
    tiled_box(1.5, W / 2, D, D + 0.4, -0.6, H, c)
    tiled_box(-1.5, 1.5, D, D + 0.4, 3.0, H, c)
    tiled_box(-4, 4, D + 8, D + 8.2, -0.6, H, c)
    # The ceiling, with round openings to a sky that is brighter than the hour
    n, seg = 0, 40
    for i in range(3):
        for j in range(7):
            cx, cy, hx, hy, r = -5.0 + i * 5.0, -0.3 + j * 5.0, 2.5, 2.5, 1.05
            v, f = [], []
            for k in range(seg):
                t = 2 * PI * k / seg
                dx, dy = math.cos(t), math.sin(t)
                q = min(hx / max(abs(dx), 1e-6), hy / max(abs(dy), 1e-6))
                v += [(cx + dx * r, cy + dy * r, H), (cx + dx * q, cy + dy * q, H), (cx + dx * r, cy + dy * r, H + 0.9)]
            for k in range(seg):
                a, b = 3 * k, 3 * ((k + 1) % seg)
                f += [(a, b, b + 1, a + 1), (a, a + 2, b + 2, b)]
            obj(kit._mesh('light', v, f), mat('poolceil', (0.72, 0.73, 0.70), 0.6, bump=0.2, dirt=0.2))
    for s in (-1, 1):
        box((5.0, D + 3, 0.1), (s * (W / 2 + 2.5), D / 2 - 1.5, H + 0.05), mat('poolceil', (0.72, 0.73, 0.70), 0.6, bump=0.2, dirt=0.2), bevel=0)
    for i in range(2):
        for j in range(7):
            x, y = -2.6 + i * 5.2, 2.2 + j * 5.0
            tiled_box(x - 0.35, x + 0.35, y - 0.35, y + 0.35, -0.6, H, c)
    # A round island, and steps that go up to the wall
    lathe([(1.7, -0.6), (1.7, 0.18), (1.66, 0.22), (0.001, 0.22)], (0.2, 9.8, 0), pooltile('xz', c), n=72)
    for k in range(6):
        tiled_box(-W / 2 + 1.86 - k * 0.34 if k < 5 else -W / 2, -W / 2 + 2.2 - k * 0.34, 7.9, 11.2, -0.5, 0.05 + k * 0.17, c)
    quad(26, D + 12, (0, D / 2, 0.0), water('daywater', (0.62, 0.92, 0.92), 0.10, (0.10, 0.36, 0.38), 0.20, 1.3))
    camera((-1.5, -2.3, 1.62), (0.5, 12, 1.02), 23, 8, 9, -0.006)
    return dict(look='digital', note="08-02 '99", seed=62, ev=0.95)


def sea_frame():
    if not kit.real_sky('autumn_field_puresky', 0.6, 0.75):
        day((0.035, 0.20, 0.72), (0.42, 0.72, 0.95), cover=0.50, strength=0.9, scale=1.7, sun=4.2, sun_at=(-0.75, -0.55, 0.62), stretch=4.5)
    quad(6000, 6000, (0, 2900, 0), water('sea', (0.20, 0.72, 0.72), 0.80, (0.010, 0.42, 0.44), 0.45, 0.35))
    c, g = (0.66, 0.63, 0.55), (0.12, 0.12, 0.12)
    f = dict(c=c, s=0.9, g=g, dirt=0.45)
    posts = [(-7.2, 4), (7.2, 4), (-7.2, 22), (7.2, 22)]
    for x, y in posts:
        tiled_box(x - 0.9, x + 0.9, y - 0.9, y + 0.9, -4, 9.9, **f)
    for y in (4, 22):
        tiled_box(-6.3, 6.3, y - 0.9, y + 0.9, 8.1, 9.9, **f)
    for x in (-7.2, 7.2):
        tiled_box(x - 0.9, x + 0.9, 4.9, 21.1, 8.1, 9.9, **f)
    # The same again, a long way out
    for k, (x, y) in enumerate(((58, 210), (-120, 420), (190, 640))):
        for px, py in posts:
            box((1.8, 1.8, 14), (x + px, y + py, 3), pooltile('xz', **f), bevel=0)
        for py in (4, 22):
            box((16.2, 1.8, 1.8), (x, y + py, 9), pooltile('xz', **f), bevel=0)
    algae = mat('algae', (0.045, 0.075, 0.035), 0.5, bump=1, bscale=9, dirt=0.4)
    for x, y in posts:
        box((1.83, 1.83, 0.45), (x, y, 0.08), algae, bevel=0.02)
    camera((-1.6, -8.5, 2.1), (1.5, 18, 5.6), 23, 9, 24, 0.045)
    return dict(look='digital', note="06-11 '02", seed=63, ev=0.92)


# ---------- the pink room ----------

def hill(x, y):
    """The height of the ground beyond the room."""
    far = max(0.0, y - 4.6)
    return far * 0.045 + 1.5 * math.exp(-((x - 7) / 9) ** 2 - ((y - 24) / 9) ** 2) + 4.5 * math.exp(-((x + 14) / 13) ** 2 - ((y - 46) / 13) ** 2) + 5.8 * math.exp(-((x - 20) / 15) ** 2 - ((y - 62) / 14) ** 2) + 0.30 * math.sin(x * 0.35 + 1) * math.sin(y * 0.22)


def mound(x, y):
    """Turf that has come in over the carpet."""
    e = 0.10 * math.sin(y * 3.1) + 0.06 * math.sin(y * 7.3 + 1)
    a = max(0.0, -x - 0.75 - e - 0.10 * (3.4 - y)) * 0.80 if y < 2.2 else 0.0
    b = max(0.0, x - 0.70 + e - 0.02 * y) * 0.62
    lim = min(1.0, max(0.0, (3.7 - y) / 1.0))
    return min(1.35, a * lim * min(1, max(0, (2.2 - y) / 0.9)) + b * lim) + (0.05 * math.sin(x * 9) * math.sin(y * 8) if a + b > 0.05 else 0)


def pink_room():
    if not kit.real_sky('kloofendal_48d_partly_cloudy_puresky', 2.2, 0.62):
        day((0.16, 0.40, 0.80), (0.66, 0.82, 0.95), cloud=(1.0, 0.94, 0.97), cover=0.55, strength=0.85, scale=2.6, sun=3.8, sun_at=(0.75, -0.35, 0.60), stretch=2.6)
    pink, white = mat('pinkwall', (0.72, 0.36, 0.36), 0.75, bump=0.2, bscale=120, dirt=0.2, dirtc=(0.50, 0.25, 0.24)), mat('pinktrim', (0.80, 0.68, 0.66), 0.45, dirt=0.2)
    shag = mat('shag', (0.72, 0.35, 0.37), 1.0, bump=1.0, bscale=70, dirt=0.25, sheen=0.5)
    quad(8.4, 8.0, (0, 0, 0.0), shag)
    grass_blades(90000, lambda: (R.uniform(-2.4, 2.4), R.uniform(-3.2, 3.9), 0.0), 0.030, mat('pile', (0.76, 0.40, 0.42), 0.95, dirt=0.3, dscale=3), 0.0022)
    # Three walls, no higher than the hills behind them
    H = 2.35
    def wall(x0, y0, x1, y1, holes):
        ln, a = math.dist((x0, y0), (x1, y1)), math.atan2(y1 - y0, x1 - x0)
        e = group((x0, y0, 0), a)
        xs = sorted({0.0, ln, *[h[0] for h in holes], *[h[1] for h in holes]})
        for p, q in zip(xs, xs[1:]):
            hs = [h for h in holes if h[0] <= p + 1e-6 and h[1] >= q - 1e-6]
            for z0, z1 in ([(0, hs[0][2]), (hs[0][3], H)] if hs else [(0, H)]):
                if z1 - z0 > 0.01:
                    box((q - p, 0.12, z1 - z0), ((p + q) / 2, 0.06, (z0 + z1) / 2), pink, bevel=0, parent=e)
        for p, q, z0, z1 in holes:
            if z0 < 0.1:
                continue
            for x, w in ((p, 0.08), (q, 0.08)):
                box((w, 0.17, z1 - z0 + 0.08), (x, 0.05, (z0 + z1) / 2), white, parent=e)
            for z in (z0, z1):
                box((q - p + 0.16, 0.19, 0.08), ((p + q) / 2, 0.05, z), white, parent=e)
            nx, nz = max(1, round((q - p) / 0.30)), 4
            for i in range(1, nx):
                box((0.022, 0.05, z1 - z0), (p + (q - p) * i / nx, 0.06, (z0 + z1) / 2), white, parent=e, bevel=0.002)
            for i in range(1, nz):
                box((q - p, 0.05, 0.022), ((p + q) / 2, 0.06, z0 + (z1 - z0) * i / nz), white, parent=e, bevel=0.002)
            quad(q - p, z1 - z0, ((p + q) / 2, 0.06, (z0 + z1) / 2), pane(), (PI / 2, 0, 0), parent=e)
        box((ln, 0.03, 0.12), (ln / 2, -0.015, 0.06), white, parent=e)
        box((ln, 0.16, 0.07), (ln / 2, 0.04, H + 0.03), white, parent=e)
        return e
    wall(-1.75, 4.0, 1.75, 4.0, [(0.18, 0.62, 0.75, 1.98), (1.27, 2.23, 0.0, 2.08), (2.88, 3.32, 0.75, 1.98)])
    wall(-3.7, 2.5, -1.75, 4.0, [(0.55, 1.95, 0.75, 1.98)])
    wall(1.75, 4.0, 3.7, 2.5, [(0.50, 1.90, 0.75, 1.98)])
    wall(-3.7, -3, -3.7, 2.5, [])
    wall(3.7, 2.5, 3.7, -3, [])
    pd = mat('pinkdoor', (0.62, 0.30, 0.29), 0.38, dirt=0.25, coat=0.2)
    e = group((0, 4.03, 0))
    box((0.94, 0.05, 2.06), (0, 0.02, 1.04), pd, parent=e)
    for x in (-0.22, 0.22):
        box((0.27, 0.02, 0.72), (x, -0.012, 0.52), pd, bevel=0.012, parent=e, seg=3)
        box((0.26, 0.03, 0.74), (x, -0.006, 1.50), white, parent=e)
        quad(0.21, 0.69, (x, -0.024, 1.50), mat('doorpane', (0.42, 0.55, 0.58), 0.08, coat=1), (PI / 2, 0, 0), parent=e)
    for x in (-0.52, 0.52):
        box((0.10, 0.10, 2.14), (x, -0.01, 1.07), white, parent=e)
    box((1.14, 0.10, 0.11), (0, -0.01, 2.13), white, parent=e)
    ball(0.028, (-0.40, -0.05, 1.0), mat('lampbrass', (0.42, 0.27, 0.09), 0.3, 1.0, dirt=0.4), parent=e)
    # Sofa
    sf = mat('sofa', (0.70, 0.35, 0.33), 0.9, bump=0.5, bscale=170, dirt=0.25, dscale=3, sheen=0.4)
    e = group((-2.15, 2.72, 0), 0.655)
    box((1.75, 0.80, 0.30), (0, 0, 0.24), sf, bevel=0.05, parent=e, seg=5)
    for x in (-0.40, 0.40):
        box((0.76, 0.66, 0.17), (x, -0.07, 0.46), sf, bevel=0.07, parent=e, seg=6)
        box((0.76, 0.22, 0.50), (x, 0.27, 0.72), sf, (-0.18, 0, 0), 0.09, e, 6)
        for u in (-0.18, 0.18):
            for z in (0.64, 0.82):
                ball(0.012, (x + u, 0.150 + (z - 0.6) * 0.17, z), sf, (1, 0.5, 1), parent=e)
    for x in (-0.92, 0.92):
        box((0.22, 0.84, 0.42), (x, -0.02, 0.36), sf, bevel=0.09, parent=e, seg=6)
        cyl(0.135, 0.86, (x, -0.02, 0.60), sf, (PI / 2, 0, 0), parent=e, bevel=0.05)
    # Turf, inside and out
    turf = mat('turf', (0.030, 0.034, 0.014), 0.95, bump=1.0, bscale=40, dirt=0.5, dirtc=(0.02, 0.05, 0.03), dscale=0.9)
    o = quad(7.3, 6.8, (0, 0.4, 0), turf, sub=150)
    for v in o.data.vertices:
        v.co.z = mound(v.co.x, v.co.y + 0.4) - 0.035
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    def inside():
        while True:
            x, y = R.uniform(-3.6, 3.6), R.uniform(-2.9, 3.6)
            z = mound(x, y)
            if z > 0.05:
                return x, y, z - 0.035
    lie = lambda x, y: mound(x, y) - 0.035
    grid_ = [(-3.6 + i * 0.36 + R.uniform(-0.05, 0.05), -2.9 + j * 0.36 + R.uniform(-0.05, 0.05)) for i in range(21) for j in range(19)]
    kit.turf([q for q in grid_ if mound(*q) > 0.05], 0.38, 0.17, 60, tint=(1.9, 1.95, 1.3), sat=0.95, ground=lie, pick=('mid', 'tall', 'large', 'small'))
    for q in range(9000):  # thinner where it is still coming in over the carpet
        x, y = R.uniform(-3.6, 3.6), R.uniform(-2.9, 3.6)
        if 0.012 < mound(x, y) < 0.10:
            scatter('grass_medium_01', [(x, y, max(0, lie(x, y)))], 0.10, (1.9, 1.95, 1.3))
    o = quad(130, 110, (0, 59.4, 0), turf, sub=260)
    for v in o.data.vertices:
        v.co.z = hill(v.co.x, v.co.y + 59.4) + 0.9 * min(1, max(0, (v.co.y + 55) / 5))
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    def outside():
        d = R.random() ** 1.9
        y = 5 + d * 55
        x = R.uniform(-1, 1) * (6 + d * 40)
        return x, y, hill(x, y) + 0.9 * min(1, max(0, (y - 4.4) / 5))
    far = lambda x, y: hill(x, y) + 0.9 * min(1, max(0, (y - 4.4) / 5))
    cells, y = [], 4.6
    while y < 60:
        st = 0.5 if y < 14 else 0.9
        x = -(5 + y * 0.75)
        while x < 5 + y * 0.75:
            cells.append((x + R.uniform(-0.1, 0.1), y + R.uniform(-0.1, 0.1)))
            x += st
        y += st
    kit.turf([q for q in cells if q[1] < 14], 0.52, 0.24, 70, 'grass_medium_02', (1.15, 1.10, 0.75), 0.9, far)
    kit.turf([q for q in cells if q[1] >= 14], 0.95, 0.28, 90, 'grass_medium_02', (1.15, 1.10, 0.75), 0.9, far)
    camera((0.10, -2.75, 1.74), (0.02, 4.0, 1.86), 22, 8, 6, 0.004)
    return dict(look='digital', size=(1000, 1500), note="05-19 '03", seed=64, ev=0.90)


# ---------- outside at night ----------

def lawn(at=(0, 30), size=(90, 90), c=(0.050, 0.115, 0.022), n=150000, spread=16, wide=0.55, h=0.055, clear=None):
    quad(size[0], size[1], (at[0], at[1], 0), mat('lawn', [v * 0.42 for v in c], 0.95, bump=1.0, bscale=60, dirt=0.4, dscale=0.5))
    def spot():
        d = R.random() ** 1.6 * spread
        return R.uniform(-1, 1) * (d * wide * 1.6 + 1.4), -3.2 + d, 0.0
    cells, y = [], -3.4
    while y < 34:
        reach = 2.6 + 0.95 * (y + 3.4)
        x = -reach
        while x < reach:
            if not (clear and clear(x, y)):
                cells.append((x + R.uniform(-0.06, 0.06), y + R.uniform(-0.06, 0.06)))
            x += 0.55
        y += 0.55
    if kit.turf(cells, 0.55, h * 1.25, 230, tint=(1.15, 1.2, 0.90), sat=0.9):
        return
    grass_blades(n, spot, h, mat('lawnblade', [v * 1.35 for v in c], 0.7, dirt=0.4, dscale=0.8), 0.0026)


def estate_night():
    sky(0.004, 0.0035, 0.004, 1.0)
    lawn((0, 45), (160, 110), (0.045, 0.105, 0.022), clear=lambda x, y: x > 5.0 and y > 6.8 or -3.4 < x and y > 21.5 or abs(x + 10.5 + (y - 40) * 0.10) < 1.5)
    rend = mat('render', (0.62, 0.62, 0.58), 0.85, bump=0.35, bscale=45, dirt=0.35, dirtc=(0.36, 0.35, 0.30), dscale=0.35, low=0.35)
    fr, dk = mat('blockframe', (0.02, 0.02, 0.022), 0.4), mat('blackglass', (0.004, 0.004, 0.006), 0.05, dirt=0.1, coat=1)
    def block(x, y, w=9.5, d=9.5, h=8.6):
        box((w, d, h), (x + w / 2, y + d / 2, h / 2), rend, bevel=0.02)
        box((w + 0.12, d + 0.12, 0.10), (x + w / 2, y + d / 2, h + 0.03), fr, bevel=0.01)
        kit.grid(w, h, (x + w / 2, y - 0.004, h / 2), rend, (PI / 2, 0, 0))
        kit.grid(d, h, (x - 0.004, y + d / 2, h / 2), rend, (PI / 2, 0, -PI / 2))
        base = mat('blockbase', (0.20, 0.195, 0.18), 0.9, bump=0.6, bscale=40, dirt=0.6)
        box((w + 0.07, d + 0.07, 0.42), (x + w / 2, y + d / 2, 0.19), base, bevel=0.012)
        gut = mat('downpipe', (0.17, 0.17, 0.165), 0.5, dirt=0.5)
        for px, py in ((x + 0.35, y - 0.07), (x - 0.07, y + d - 0.4)):
            tube([(px, py, h), (px, py, 0.12), (px - 0.02, py - 0.10, 0.05)], 0.045, gut, False)
            for q in range(5):
                box((0.12, 0.12, 0.03), (px, py + 0.02, 0.9 + q * 1.7), gut)
        run = mat('sillrun', (0.30, 0.29, 0.25), 0.9, dirt=0.3)
        for fl in range(3):
            for i, u in enumerate((1.5, 4.7, 7.7)):
                ww, hh = (0.55, 1.6) if (fl, i) == (0, 2) else (1.25, 1.35)
                z = 1.55 + fl * 2.65
                for face in (0, 1):
                    loc = (x + u, y - 0.0, z) if face == 0 else (x - 0.0, y + u, z)
                    e = group(loc, 0 if face == 0 else -PI / 2)
                    box((ww + 0.10, 0.10, hh + 0.10), (0, 0.03, 0), fr, parent=e)
                    box((ww, 0.06, hh), (0, 0.0, 0), dk, parent=e, bevel=0)
                    box((0.05, 0.12, hh), (0, 0.0, 0), fr, parent=e, bevel=0.002)
                    box((ww + 0.24, 0.16, 0.05), (0, -0.03, -hh / 2 - 0.05), rend, parent=e)
                    for q in range(7):  # rain has run off the sills for years
                        ln, wd = R.uniform(0.15, 0.95), R.uniform(0.006, 0.03)
                        qx = (R.choice((-1, 1)) * (ww / 2 + 0.09) + R.gauss(0, 0.035)) if q < 5 else R.uniform(-ww / 2, ww / 2)
                        o = quad(wd, ln, (qx, -0.0065, -hh / 2 - 0.08 - ln / 2), run, (PI / 2, 0, 0), 5, e)
                        for v in o.data.vertices:
                            v.co.x = v.co.x * (0.55 + 0.45 * v.co.y / (ln / 2)) + 0.004 * math.sin(v.co.y * 30)
    block(5.2, 7.0)
    for k in range(6):
        block(-3.2 - k * 1.3, 21 + k * 15.5)
    asph = mat('path', (0.055, 0.052, 0.050), 0.85, bump=0.8, bscale=80, dirt=0.4)
    e = group((-10.5, 40, 0.012), 0.10)
    box((2.6, 110, 0.02), (0, 0, 0), asph, parent=e, bevel=0)
    pole = steel(0.3)
    for k in range(6):
        x, y = -8.6 - k * 1.9, 13 + k * 15
        if not prop('street_lamp_01', (x, y, 0), 0.0, 5.6):
            cyl(0.05, 5.2, (x, y, 2.6), pole)
        tube([(x, y, 5.1), (x + 0.15, y, 5.4), (x + 0.75, y, 5.45)], 0.03, pole)
        box((0.55, 0.20, 0.09), (x + 0.95, y, 5.44), pole)
        box((0.46, 0.15, 0.02), (x + 0.95, y, 5.385), glow('sodium2', (1, 0.50, 0.12), 60), bevel=0)
        area((x + 0.95, y, 5.35), (x + 0.95, y, 0), 0.35, 210, (1, 0.52, 0.16))
    area((-9, -4, 9), (4, 16, 3), 2.0, 900, (0.95, 1.0, 0.92))
    camera((-1.6, -3.4, 1.62), (1.0, 20, 3.0), 30, 5.6, 14, -0.006, 60)
    return dict(look='night', note="11-06 '01", seed=65)


def garden_chair(loc, rot):
    """The white plastic chair that is everywhere."""
    e = group(loc, rot)
    p = mat('resin', (0.66, 0.66, 0.62), 0.42, bump=0.1, dirt=0.4, dirtc=(0.32, 0.33, 0.24), dscale=6)
    def slab(pts, w, t=0.012, m=p):
        cu = bpy.data.curves.new('slab', 'CURVE')
        cu.dimensions, cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = '3D', w / 2, t / 2, 3, 10
        s = cu.splines.new('NURBS')
        s.points.add(len(pts) - 1)
        for i, q in enumerate(pts):
            s.points[i].co = (*q, 1)
        s.use_endpoint_u, s.order_u = True, min(4, len(pts))
        cu.materials.append(m)
        o = bpy.data.objects.new('slab', cu)
        bpy.context.scene.collection.objects.link(o)
        o.parent = e
        return o
    # Seat and slatted back, bent from the same profile
    side = [(0.0, -0.22, 0.395), (0.0, -0.20, 0.42), (0.0, -0.05, 0.405), (0.0, 0.12, 0.395), (0.0, 0.20, 0.42), (0.0, 0.25, 0.60), (0.0, 0.30, 0.80)]
    for k in range(7):
        x = -0.186 + k * 0.062
        crest = 0.045 * (1 - (x / 0.22) ** 2)
        pts = [(x * (1 + 0.10 * (q[2] - 0.4)), q[1], q[2]) for q in side] + [(x * 1.06, 0.315, 0.83 + crest)]
        cu = bpy.data.curves.new('slat', 'CURVE')
        cu.dimensions, cu.resolution_u = '3D', 10
        s = cu.splines.new('NURBS')
        s.points.add(len(pts) - 1)
        for i, q in enumerate(pts):
            s.points[i].co = (*q, 1)
        s.use_endpoint_u, s.order_u = True, 4
        cu.extrude, cu.bevel_depth, cu.bevel_resolution = 0.021, 0.005, 2
        cu.twist_mode = 'Z_UP'
        cu.materials.append(p)
        for q in s.points:
            q.tilt = PI / 2
        o = bpy.data.objects.new('slat', cu)
        bpy.context.scene.collection.objects.link(o)
        o.parent = e
    box((0.42, 0.40, 0.010), (0, -0.01, 0.396), p, bevel=0.004, parent=e)
    tube([(-0.235, 0.26, 0.62), (-0.225, 0.30, 0.80), (-0.12, 0.325, 0.885), (0.12, 0.325, 0.885), (0.225, 0.30, 0.80), (0.235, 0.26, 0.62)], 0.017, p, parent=e)
    for s in (-1, 1):
        tube([(s * 0.285, -0.27, 0.0), (s * 0.262, -0.235, 0.36), (s * 0.262, -0.225, 0.60), (s * 0.268, -0.17, 0.655), (s * 0.268, 0.05, 0.660), (s * 0.245, 0.26, 0.655)], 0.020, p, parent=e)
        tube([(s * 0.262, -0.235, 0.36), (s * 0.225, -0.21, 0.40)], 0.018, p, False, e)
        tube([(s * 0.265, 0.34, 0.0), (s * 0.235, 0.24, 0.38), (s * 0.235, 0.26, 0.64)], 0.020, p, parent=e)
        box((0.045, 0.40, 0.012), (s * 0.268, -0.06, 0.668), p, bevel=0.005, parent=e, seg=3)
        for y in (-0.27, 0.34):
            ball(0.026, (s * (0.285 if y < 0 else 0.265), y, 0.008), p, (1, 1, 0.5), parent=e)
    return e


def balloon(loc, c, r=0.145, tilt=(0, 0, 0), dull=False):
    n = 40
    prof = []
    for i in range(n + 1):
        t = PI * i / n
        z = -math.cos(t)
        prof.append((max(1e-5, r * math.sin(t) * (1 + 0.10 * z)), r * 1.18 * z + (0.18 * r * (z + 1) if z < 0 else 0.18 * r) - 0.18 * r))
    m = kit._mats.get(f'latex{c}')
    if not m:
        m = mat(f'latex{c}', c, 0.13 if not dull else 0.45, dirt=0.05, coat=0.9 if not dull else 0.1)
        b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED')
        if 'Subsurface Weight' in b.inputs:
            b.inputs['Subsurface Weight'].default_value = 0.35
            b.inputs['Subsurface Radius'].default_value = (0.05, 0.05, 0.05)
    e = group(loc, tilt)
    lathe(prof, (0, 0, 0), m, n=48, parent=e)
    lathe([(0.004, 0.012), (0.006, 0.0), (0.013, -0.012), (0.011, -0.014)], (0, 0, -r * 1.36), m, n=20, parent=e)
    return e


def lawn_chair():
    sky(0.0055, 0.0065, 0.013, 1.0)
    on_drive = lambda x, y: abs(x - (-4.6 + 6.0 * max(0, (y + 3) / 48) ** 1.7)) < 1.45
    lawn((0, 45), (170, 110), (0.040, 0.125, 0.018), clear=on_drive)
    side = clapboard('siding', (0.40, 0.38, 0.34), 'xz')
    sidey = clapboard('siding', (0.40, 0.38, 0.34), 'yz')
    roof = mat('shingle', (0.055, 0.05, 0.045), 0.95, tile=(0.24, 0.16), proj='xy', offset=0.5, groutw=0.02, bump=0.8, dirt=0.4)
    lit, wf = glow('bluewindow', (0.05, 0.30, 1.0), 0.75), mat('winframe', (0.60, 0.60, 0.56), 0.6, dirt=0.3)
    def bungalow(x, y, rot, w=11, d=7.5, h=2.7):
        e = group((x, y, 0), rot)
        o = box((w, d, h), (0, 0, h / 2), side, bevel=0, parent=e)
        o.data.materials.append(sidey)
        for s in (-1, 1):
            box((w + 0.8, d * 0.60, 0.12), (0, s * d * 0.262, h + 0.98), roof, (s * -0.47, 0, 0), 0, e)
        for s in (-1, 1):
            g = obj(kit._mesh('gable', [(s * w / 2, -d / 2, h), (s * w / 2, d / 2, h), (s * w / 2, 0, h + d * 0.255)], [(0, 1, 2)]), side, parent=e)
        for u in (-4.0, 1.6, 3.7):
            quad(1.05, 1.15, (u, -d / 2 - 0.02, 1.62), lit, (PI / 2, 0, 0), parent=e)
            for a in (-0.55, 0, 0.55):
                box((0.07, 0.06, 1.3), (u + a, -d / 2 - 0.04, 1.62), wf, parent=e)
            for z in (1.0, 1.62, 2.24):
                box((1.2, 0.06, 0.07), (u, -d / 2 - 0.04, z), wf, parent=e)
        box((1.0, 0.06, 2.1), (-1.2, -d / 2 - 0.03, 1.05), mat('housedoor', (0.03, 0.025, 0.022), 0.5), parent=e)
        for u in (-4.0, 1.6, 3.7):
            area((x + u * math.cos(rot) + 4.4 * math.sin(rot), y + u * math.sin(rot) - 4.4 * math.cos(rot), 1.6), (x + u * math.cos(rot) + 7 * math.sin(rot), y + u * math.sin(rot) - 7 * math.cos(rot), 0), 1.0, 10, (0.10, 0.35, 1.0))
    trim = mat('housetrim', (0.42, 0.41, 0.37), 0.6, dirt=0.5)
    for bx, by, br in ((-13.5, 24, 0.30), (-4.5, 41, 0.10), (8.5, 30, -0.28)):
        e = group((bx, by, 0), br)
        tube([(-5.9, -4.42, 2.62), (5.9, -4.42, 2.62)], 0.055, trim, False, e)  # gutter, pipe, step, chimney, meter
        tube([(5.4, -4.40, 2.60), (5.4, -3.82, 2.40), (5.4, -3.82, 0.1)], 0.035, trim, False, e)
        box((11.1, 7.6, 0.36), (0, 0, 0.18), mat('blockbase', (0.20, 0.195, 0.18), 0.9, bump=0.6, bscale=40, dirt=0.6), parent=e)
        box((1.5, 0.9, 0.17), (-1.2, -4.2, 0.08), mat('conc', (0.30, 0.29, 0.27), 0.9, dirt=0.4), parent=e)
        box((0.7, 0.7, 1.5), (3.0, 0.9, 4.1), mat('chimney', (0.13, 0.065, 0.045), 0.9, tile=(0.21, 0.075), proj='xz', offset=0.5, dirt=0.4), parent=e)
        for u in (-1.75, -0.65):
            box((0.09, 0.09, 2.15), (u, -3.80, 1.08), trim, parent=e)
        box((1.2, 0.10, 0.10), (-1.2, -3.80, 2.18), trim, parent=e)
        for _ in range(26):
            q = R.uniform(-5.2, 5.2)
            if abs(q + 1.2) > 1.0:
                w = e.matrix_world if False else Matrix.Translation((bx, by, 0)) @ Matrix.Rotation(br, 4, 'Z')
                at = w @ Vector((q, -4.15 - R.uniform(0, 0.5), 0))
                scatter('shrub_01', [(at.x, at.y, 0)], R.uniform(0.6, 1.05))
    bungalow(-13.5, 24, 0.30)
    bungalow(-4.5, 41, 0.10)
    bungalow(8.5, 30, -0.28)
    conc = mat('drive', (0.36, 0.35, 0.32), 0.85, bump=0.6, bscale=60, dirt=0.4, tile=(6, 2.4), groutw=0.03, grout=(0.10, 0.10, 0.09))
    v, f = [], []
    for i in range(41):
        t = i / 40
        x, y, w = -4.6 + 6.0 * t ** 1.7, -3 + 48 * t, 1.35
        v += [(x - w, y, 0.022), (x + w, y, 0.022)]
        if i:
            f.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    obj(kit._mesh('drive', v, f), conc)
    if not prop('plastic_monobloc_chair_01', (0.72, 1.55, 0.0), 2.55, 0.82):
        garden_chair((0.72, 1.55, 0.0), 2.55)
    tie = (0.90, 1.44, 0.66)
    cols = [(0.02, 0.30, 0.05), (0.55, 0.015, 0.015), (0.62, 0.22, 0.01), (0.20, 0.04, 0.45), (0.015, 0.09, 0.50), (0.60, 0.012, 0.06)]
    ps = [(-0.30, 0.02, 1.02), (0.00, 0.14, 1.14), (0.20, -0.05, 0.92), (-0.38, -0.10, 0.78), (-0.12, -0.16, 0.80), (0.06, -0.20, 0.70)]
    cord = mat('ribbon', (0.70, 0.66, 0.55), 0.4)
    for c, (dx, dy, dz) in zip(cols, ps):
        p = (tie[0] + dx, tie[1] + dy, tie[2] + dz * 0.80)
        balloon(p, c, 0.150, (R.uniform(-0.15, 0.15), dx * 0.5, 0))
        tube([(p[0], p[1], p[2] - 0.20), (tie[0] + dx * 0.45 + 0.02, tie[1] + dy * 0.4, tie[2] + dz * 0.34), tie], 0.0016, cord)
    camera((-0.10, -2.30, 1.42), (0.05, 9, 1.05), 27, 5.6, 4.2, 0.16, 34, flash_at=(0.05, 0.10))
    return dict(look='night', note="07-04 '04", seed=66)


# ---------- inside, after hours ----------

def carpet_picture():
    """An original pattern: linked lozenges and a small star, in four colours."""
    n = 512
    yy, xx = np.mgrid[0:n, 0:n] / n
    u, v = np.abs(((xx * 2) % 1) - 0.5) * 2, np.abs(((yy * 2) % 1) - 0.5) * 2
    d = u + v
    a = np.empty((n, n, 3), np.float32)
    a[:] = (0.115, 0.018, 0.022)
    a[(d > 0.86) & (d < 1.14)] = (0.33, 0.20, 0.055)
    a[(d > 0.95) & (d < 1.05)] = (0.035, 0.045, 0.075)
    a[(d < 0.52) & (d > 0.40)] = (0.035, 0.045, 0.075)
    a[np.maximum(u, v) * 0.6 + d * 0.35 < 0.16] = (0.33, 0.20, 0.055)
    a[(np.hypot(1 - u, 1 - v) < 0.22)] = (0.33, 0.20, 0.055)
    a[(np.hypot(1 - u, 1 - v) < 0.13)] = (0.115, 0.018, 0.022)
    a *= np.random.default_rng(3).uniform(0.72, 1.2, (n, n, 1))
    return picture('carpet', a.astype(np.float32))


def hotel_corridor():
    W, H, L = 1.85, 2.42, 46.0
    paper_ = mat('hotelpaper', (0.44, 0.36, 0.22), 0.7, tile=(0.106, 9), proj='yz', groutw=0.034, grout=(0.36, 0.28, 0.16), c2=(0.42, 0.34, 0.205), dirt=0.35, dirtc=(0.26, 0.19, 0.10), dscale=0.8)
    paperx = mat('hotelpaperx', (0.44, 0.36, 0.22), 0.7, tile=(0.106, 9), proj='xz', groutw=0.034, grout=(0.36, 0.28, 0.16), c2=(0.42, 0.34, 0.205), dirt=0.35, dirtc=(0.26, 0.19, 0.10), dscale=0.8)
    ce = mat('hotelceiling', (0.58, 0.55, 0.47), 0.9, bump=0.8, bscale=190, dirt=0.4, dirtc=(0.36, 0.28, 0.15), dscale=0.8)
    cp = mat('hotelcarpet', (0.1, 0.02, 0.02), 1.0, image=carpet_picture(), bump=1.0, bscale=320, dirt=0.35, dscale=0.8, sheen=0.04)
    o = quad(W + 9, L + 6, (0, L / 2, 0), cp, sub=0)
    for lp, uv in zip(o.data.loops, o.data.uv_layers[0].data):
        c = o.data.vertices[lp.vertex_index].co
        uv.uv = (c.x / 0.92, c.y / 0.92)
    box((W + 9, L + 6, 0.1), (0, L / 2, H + 0.05), ce, bevel=0)
    # The right wall stops where the passage turns, and the turn shows another door
    box((0.1, L - 1.6 + 2, H), (W / 2 + 0.05, (L - 1.6) / 2 - 1, H / 2), paper_, bevel=0)
    box((0.1, L + 4, H), (-W / 2 - 0.05, L / 2, H / 2), paper_, bevel=0)
    box((9, 0.1, H), (3.4, L + 0.05, H / 2), paperx, bevel=0)
    box((7, 0.1, H), (W / 2 + 3.6, L - 1.65, H / 2), paperx, bevel=0)
    tr = mat('hoteltrim', (0.13, 0.055, 0.025), 0.35, brush=(20, 2, 20), dirt=0.3, coat=0.4)
    for s in (-1, 1):
        ln = L if s < 0 else L - 1.6
        box((0.018, ln, 0.13), (s * (W / 2 - 0.009), ln / 2 - 0.5, 0.065), tr)
        box((0.022, ln, 0.06), (s * (W / 2 - 0.011), ln / 2 - 0.5, 0.92), tr)
        box((0.05, ln, 0.07), (s * (W / 2 - 0.025), ln / 2 - 0.5, H - 0.035), tr)
    box((9, 0.02, 0.13), (3.4, L - 0.01, 0.065), tr)
    brass, dw = mat('lampbrass', (0.42, 0.27, 0.09), 0.3, 1.0, dirt=0.4), mat('hoteldoor', (0.16, 0.07, 0.03), 0.35, brush=(30, 30, 2.5), dirt=0.25, coat=0.4)
    shade = glow('sconce', (1.0, 0.66, 0.33), 5.0)
    def hdoor(x, y, s):
        e = group((x, y, 0), s * -PI / 2)  # opens onto the passage
        box((0.90, 0.05, 2.06), (0, 0.0, 1.03), dw, parent=e)
        for z, h in ((0.56, 0.66), (1.50, 0.86)):
            box((0.62, 0.014, h), (0, -0.030, z), dw, bevel=0.010, parent=e, seg=3)
        for u in (-0.50, 0.50):
            box((0.10, 0.11, 2.16), (u, -0.005, 1.08), tr, parent=e)
        box((1.10, 0.11, 0.10), (0, -0.005, 2.12), tr, parent=e)
        cyl(0.026, 0.05, (0.38, -0.055, 1.0), brass, (PI / 2, 0, 0), parent=e)
        box((0.05, 0.008, 0.15), (0.38, -0.030, 1.02), brass, parent=e)
        cyl(0.007, 0.012, (0, -0.040, 1.52), brass, (PI / 2, 0, 0), parent=e)
        box((0.20, 0.006, 0.105), (0, -0.040, 1.66), brass, parent=e)
        text('214', 0.078, (0, -0.0445, 1.66), mat('evtext', (0.01, 0.01, 0.01), 0.5), parent=e, depth=0.0006)
    k = 0
    y = 1.6
    while y < L - 3:
        for s in (-1, 1):
            hdoor(s * (W / 2 - 0.012), y + (0.0 if s < 0 else 0.0), s)
            z = 1.72
            e = group((s * (W / 2), y + 1.75, z), 0)
            box((0.02, 0.09, 0.20), (-s * 0.01, 0, -0.03), brass, parent=e)
            tube([(-s * 0.02, 0, -0.05), (-s * 0.09, 0, -0.07), (-s * 0.10, 0, 0.0)], 0.008, brass, parent=e)
            lathe([(0.075, 0.0), (0.045, 0.14)], (-s * 0.10, 0, 0.0), shade, n=28, parent=e)
            if y < 26:
                point((s * (W / 2 - 0.10), y + 1.75, z + 0.18), 3.2 if (k, s) != (2, 1) else 0.2, (1, 0.66, 0.36), 0.05)
        k, y = k + 1, y + 3.5
    # The far turn is lit from round the corner
    area((W / 2 + 2.5, L - 0.8, 2.2), (0, L - 0.8, 1.0), 0.8, 42, (1, 0.70, 0.42))
    camera((0.10, -0.55, 1.50), (-0.02, 14, 1.20), 25, 5.6, 6, -0.006, 5)
    return dict(look='digital', note="03-14 '98", seed=67)


def arcade():
    sky(0.003, 0.004, 0.010, 1.0)
    W, L, G = 9.0, 62.0, 4.1
    fl = mat('mallfloor', (0.44, 0.40, 0.33), 0.10, tile=(0.40, 0.40), groutw=0.005, grout=(0.20, 0.18, 0.15), c2=(0.40, 0.355, 0.29), dirt=0.3, dirtc=(0.24, 0.21, 0.16), dscale=0.5, coat=0.5)
    box((W + 0.4, L + 6, 0.1), (0, L / 2, -0.05), fl, bevel=0)
    teal = mat('floorband', (0.06, 0.20, 0.19), 0.12, tile=(0.40, 0.40), groutw=0.005, dirt=0.3, coat=0.5)
    for k in range(9):
        box((3.2, 3.2, 0.004), (0, 4 + k * 7.0, 0.001), teal, (0, 0, PI / 4), 0)
    plas = mat('mallwall', (0.56, 0.52, 0.45), 0.65, bump=0.2, dirt=0.3)
    shut = mat('shutter', (0.46, 0.46, 0.43), 0.38, 0.6, dirt=0.4, dscale=2, tile=(30, 0.075), proj='yz', groutw=0.016, grout=(0.06, 0.06, 0.06))
    tr, dark = steel(0.55), mat('mallglass', (0.006, 0.007, 0.009), 0.05, dirt=0.1, coat=1)
    signs = [glow(f'fascia{i}', c, 0.30) for i, c in enumerate([(1.0, 0.86, 0.62), (0.70, 0.90, 1.0), (1.0, 0.70, 0.62), (0.78, 1.0, 0.80)])]
    pastel = [mat(f'fasciaoff{i}', c, 0.35, dirt=0.3) for i, c in enumerate([(0.50, 0.20, 0.18), (0.14, 0.26, 0.36), (0.48, 0.40, 0.16)])]
    for s in (-1, 1):
        for fl_ in range(2):
            z0 = fl_ * G
            x = s * (W / 2 + (0.0 if fl_ == 0 else 0.6))
            for k in range(10):
                y = 0.2 + k * 6.2
                box((0.3, 0.6, G - 0.3), (x + s * 0.15, y, z0 + G / 2), plas, bevel=0.01)
                on = (k * 3 + (s > 0) + fl_ * 2) % 4 != 1
                box((0.10, 5.4, 0.62), (x + s * 0.10, y + 3.1, z0 + 3.0), signs[(k + fl_ + (s > 0)) % 4] if on else pastel[k % 3], bevel=0.01)
                box((0.14, 5.6, 0.06), (x + s * 0.08, y + 3.1, z0 + 2.66), tr)
                box((0.14, 5.6, 0.06), (x + s * 0.08, y + 3.1, z0 + 3.34), tr)
                box((0.05, 5.6, 2.64), (x + s * 0.22, y + 3.1, z0 + 1.32), shut if (k + fl_) % 3 else dark, bevel=0)
                if on and k < 6:
                    area((x - s * 0.02, y + 3.1, z0 + 3.0), (x - s * 3, y + 3.1, z0 + 1.2), 4.8, 9, (1, 0.90, 0.76), 0.5)
            box((0.5, L, 0.5), (x + s * 0.25, L / 2, z0 + G - 0.25), plas, bevel=0)
        # Gallery and its rail
        box((1.9, L, 0.32), (s * (W / 2 - 0.55), L / 2, G - 0.16), plas, bevel=0.02)
        rx = s * (W / 2 - 1.46)
        tube([(rx, 0, G + 1.02), (rx, L, G + 1.02)], 0.028, mat('mallrail', (0.05, 0.22, 0.20), 0.3, dirt=0.2, coat=0.4), False)
        for k in range(42):
            tube([(rx, 0.2 + k * 1.5, G), (rx, 0.2 + k * 1.5, G + 1.0)], 0.015, tr, False)
        box((0.012, L, 0.80), (rx, L / 2, G + 0.52), pane('mallpane', (0.86, 0.95, 0.93), 0.05), bevel=0)
        for k in range(30):
            box((0.5, 1.1, 0.02), (s * (W / 2 - 0.65), 1.2 + k * 2.1, G - 0.33), glow('downlight', (1, 0.95, 0.84), 5) if k % 5 != 3 else mat('deadtube', (0.32, 0.32, 0.29), 0.35, dirt=0.3), bevel=0)
    # Glazed roof with night above it
    for k in range(22):
        for s in (-1, 1):
            tube([(s * W / 2, k * 3, 2 * G), (s * W * 0.28, k * 3, 2 * G + 1.3), (0, k * 3, 2 * G + 1.9)], 0.045, tr)
    for x, z in ((-W * 0.28, 2 * G + 1.3), (0, 2 * G + 1.9), (W * 0.28, 2 * G + 1.3)):
        tube([(x, 0, z), (x, L, z)], 0.03, tr, False)
    # An escalator that is not moving
    e = group((-1.55, 12.5, 0))
    area((-1.4, 12.0, 7.6), (-1.4, 16, 2), 1.2, 120, (1, 0.95, 0.86))
    a = math.atan2(G, 8.0)
    ln = math.hypot(G, 8.0)
    for x in (-0.62, 0.62):
        box((0.06, ln + 0.8, 0.85), (x, 4, G / 2 + 0.55), pane('mallpane', (0.86, 0.95, 0.93), 0.05), (a, 0, 0), 0, e)
        tube([(x, -1.0, 0.72), (x, -1.15, 0.95), (x, -0.6, 1.02), (x, 0, 1.06), (x, 8, G + 1.06), (x, 8.8, G + 1.06)], 0.04, mat('rubberrail', (0.012, 0.012, 0.012), 0.45), False, e)
        box((0.16, ln, 0.35), (x, 4, G / 2 + 0.05), steel(0.5), (a, 0, 0), 0.01, e)
    for k in range(27):
        box((1.08, 0.31, 0.16), (0, 0.15 + k * 0.30, 0.02 + k * G / 27), mat('step_e', (0.16, 0.16, 0.16), 0.45, 0.6, tile=(0.012, 5), groutw=0.005, dirt=0.3), parent=e)
    wood = mat('benchslat', (0.24, 0.13, 0.06), 0.4, brush=(30, 3, 30), dirt=0.3, coat=0.3)
    pot, leaf = mat('planter', (0.40, 0.24, 0.17), 0.5, tile=(0.10, 0.10), proj='xz', groutw=0.008, grout=(0.24, 0.22, 0.19), bump=0.4, dirt=0.4), mat('plastic leaf', (0.025, 0.10, 0.03), 0.35, dirt=0.4, coat=0.2)
    for x, y in ((1.75, 5.6), (1.9, 14.5), (-2.0, 7.6), (1.9, 27), (1.9, 38)):
        box((1.3, 1.3, 0.55), (x, y, 0.275), pot, bevel=0.03)
        box((1.16, 1.16, 0.02), (x, y, 0.54), mat('bark', (0.06, 0.035, 0.02), 0.95, bump=1), bevel=0)
        tube([(x, y, 0.5), (x + 0.05, y, 1.4), (x, y + 0.04, 2.3)], 0.045, wood, taper=[1.3, 1, 0.8])
        for q in range(15):
            t, l, dz = q * 2.4, R.uniform(0.7, 1.1), R.uniform(0.0, 0.5)
            v, f = [], []
            for j in range(9):
                u = j / 8
                r_, z_ = l * u, 2.3 + dz * math.sin(u * 2.4) * 1.6 - 0.75 * u * u
                wv = 0.13 * math.sin(PI * min(1, u * 1.05 + 0.05)) * (1 if j % 2 else 0.72)
                cx, cy = x + r_ * math.cos(t), y + r_ * math.sin(t)
                v += [(cx - wv * math.sin(t), cy + wv * math.cos(t), z_ - 0.05), (cx, cy, z_), (cx + wv * math.sin(t), cy - wv * math.cos(t), z_ - 0.05)]
                if j:
                    f += [(3 * j - 3, 3 * j - 2, 3 * j + 1, 3 * j), (3 * j - 2, 3 * j - 1, 3 * j + 2, 3 * j + 1)]
            obj(kit._mesh('frond', v, f), leaf)
    for x, y, r in ((0.55, 7.6, PI / 2), (-1.9, 16.8, PI / 2)):
        g = group((x, y, 0), r)
        for k in range(5):
            box((1.7, 0.07, 0.03), (0, -0.18 + k * 0.09, 0.44), wood, parent=g)
        for u in (-0.7, 0.7):
            box((0.05, 0.42, 0.42), (u, 0, 0.21), steel(0.25), parent=g)
    box((W + 2, 0.2, 2 * G), (0, L + 1, G), dark, bevel=0)
    camera((-0.55, -0.6, 1.62), (0.35, 22, 2.35), 24, 7, 14, 0.004)
    return dict(look='digital', note="12-26 '99", seed=68)


def school_hall():
    W, D, H = 13.0, 22.0, 5.6
    parq = mat('parquet', (0.36, 0.20, 0.085), 0.20, tile=(0.36, 0.072), proj='yx', offset=0.5, groutw=0.0022, grout=(0.08, 0.045, 0.02), c2=(0.27, 0.145, 0.058), dirt=0.35, dirtc=(0.12, 0.07, 0.03), dscale=0.8, coat=0.75)
    up = mat('hallup', (0.52, 0.50, 0.41), 0.7, dirt=0.35, bump=0.2)
    brick = lambda p: mat('hallbrick' + p, (0.46, 0.44, 0.35), 0.45, tile=(0.225, 0.075), proj=p, offset=0.5, groutw=0.010, grout=(0.33, 0.31, 0.25), dirt=0.3, bump=0.3, coat=0.25)
    shell(-W / 2, W / 2, -2.5, D, H, parq, up, mat('hallacoustic', (0.50, 0.49, 0.43), 0.9, tile=(1.2, 0.6), groutw=0.03, grout=(0.25, 0.24, 0.21), dirt=0.5, dirtc=(0.30, 0.23, 0.13)), None)
    for s in (-1, 1):
        box((0.02, D + 2.5, 2.1), (s * (W / 2 - 0.01), D / 2 - 1.25, 1.05), brick('yz'), bevel=0)
        box((0.05, D + 2.5, 0.06), (s * (W / 2 - 0.025), D / 2 - 1.25, 2.12), mat('skirting', (0.035, 0.03, 0.028), 0.4, dirt=0.4))
        for k in range(5):
            y = 0.6 + k * 4.2
            box((0.06, 2.9, 1.7), (s * (W / 2 - 0.02), y + 1.2, 4.0), mat('blackglass', (0.004, 0.004, 0.006), 0.05, dirt=0.1, coat=1), bevel=0)
            for u in np.linspace(-0.25, 2.65, 5):
                box((0.09, 0.05, 1.75), (s * (W / 2 - 0.04), y + u, 4.0), mat('winframe', (0.60, 0.60, 0.56), 0.6, dirt=0.3))
            for z in (3.15, 4.85):
                box((0.09, 2.95, 0.05), (s * (W / 2 - 0.04), y + 1.2, z), mat('winframe', (0.60, 0.60, 0.56), 0.6, dirt=0.3))
    # Court lines in three colours
    for c, r_, off in (((0.62, 0.60, 0.52), 1.8, 0.0), ((0.52, 0.05, 0.04), 2.6, 0.003), ((0.04, 0.13, 0.42), 1.2, 0.006)):
        m = mat(f'line{c}', c, 0.35, dirt=0.4, dirtc=(0.30, 0.18, 0.08), dscale=9, coat=0.5)
        v, f = [], []
        for i in range(97):
            t = 2 * PI * i / 96
            v += [((r_ - 0.025) * math.cos(t), 8 + (r_ - 0.025) * math.sin(t), 0.002 + off), ((r_ + 0.025) * math.cos(t), 8 + (r_ + 0.025) * math.sin(t), 0.002 + off)]
            if i:
                f.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
        obj(kit._mesh('ring', v, f), m)
        x = 3.0 + r_
        for u in (-x, x):
            box((0.05, 17, 0.001), (u, 7.5, 0.002 + off), m, bevel=0)
        for y in (-0.8 + r_ * 0.3, 16 - r_ * 0.3, 8.0 + off):
            box((2 * x, 0.05, 0.001), (0, y, 0.0025 + off), m, bevel=0)
    # Stage with the curtain drawn
    st = mat('stagefront', (0.20, 0.105, 0.05), 0.4, tile=(0.12, 3), proj='xz', groutw=0.006, brush=(5, 5, 1), dirt=0.3, coat=0.3)
    box((9.2, 3.0, 1.0), (0, D - 1.5, 0.5), st, bevel=0.01)
    velvet = mat('velvet', (0.13, 0.010, 0.016), 0.95, bump=0.4, bscale=200, dirt=0.3, sheen=0.9)
    for s in (-1, 1):
        cloth(4.3, 3.7, (s * 2.12, D - 2.3, 2.86), velvet, (PI / 2, 0, 0), 0.10, 3.4, 150)
    cloth(9.0, 0.75, (0, D - 2.65, 4.55), velvet, (PI / 2, 0, 0), 0.07, 6.5, 160)
    for s in (-1, 1):
        box(((W - 9.0) / 2, 0.25, H), (s * (W / 2 - (W - 9.0) / 4), D - 2.75, H / 2), up, bevel=0)
    box((9.0, 0.25, H - 4.75), (0, D - 2.75, (H + 4.75) / 2), up, bevel=0)
    for k in range(4):
        box((1.3, 0.28, 0.02 + k * 0.25), (3.2, D - 4.1 + k * 0.28, (0.02 + k * 0.25) / 2 + 0.1), st)
    # Climbing bars folded to the wall, a hoop, one stack of small chairs
    beech = mat('beech', (0.45, 0.29, 0.14), 0.4, brush=(30, 3, 30), dirt=0.3, coat=0.3)
    for k in range(4):
        y = 2.2 + k * 1.0
        for u in (0, 0.94):
            box((0.10, 0.045, 2.6), (-W / 2 + 0.10, y + u, 1.35), beech)
        for j in range(15):
            tube([(-W / 2 + 0.14, y, 0.18 + j * 0.17), (-W / 2 + 0.14, y + 0.94, 0.18 + j * 0.17)], 0.018, beech, False)
    e = group((W / 2 - 0.55, 8, 0), 0)
    box((0.03, 1.8, 1.05), (0, 0, 3.45), mat('backboard', (0.62, 0.62, 0.58), 0.35, dirt=0.35), parent=e)
    for u, z, l, h in ((0, 3.33, 0.6, 0.04), (0, 3.78, 0.6, 0.04), (-0.30, 3.555, 0.04, 0.45), (0.30, 3.555, 0.04, 0.45)):
        box((0.004, l, h), (-0.018, u, z), mat('hoopred', (0.50, 0.06, 0.02), 0.4), parent=e, bevel=0)
    tube([(-0.25 + 0.225 * math.cos(t), 0.225 * math.sin(t), 3.05) for t in np.linspace(0, 2 * PI, 33)], 0.010, mat('hoopred', (0.50, 0.06, 0.02), 0.4), parent=e)
    for k in range(12):
        t = 2 * PI * k / 12
        tube([(-0.25 + 0.225 * math.cos(t), 0.225 * math.sin(t), 3.05), (-0.25 + 0.17 * math.cos(t + 0.26), 0.17 * math.sin(t + 0.26), 2.85), (-0.25 + 0.13 * math.cos(t), 0.13 * math.sin(t), 2.64)], 0.003, mat('net', (0.6, 0.6, 0.55), 0.8), False, e)
    for z in (3.1, 3.8):
        tube([(0.02, 0, z), (0.5, 0, z)], 0.03, steel(0.4), False, e)
    for k in range(9):
        c = plain_chair((-W / 2 + 1.3, 9.2, 0.12 * k), PI / 2 + 0.02 * k, (0.05, 0.13, 0.30))
        c.scale = (0.75,) * 3
    c = plain_chair((0.0, 8.0, 0.0), 0.0, (0.46, 0.13, 0.03))
    c.scale = (0.75,) * 3
    wall_clock((0.0, D - 2.90, 5.12), hh=4, mm=19, r=0.21)
    for i in range(4):
        for x in (-3.6, 0, 3.6):
            on = (i, x) in ((1, 0), (2, 3.6), (0, -3.6))
            tube_light(x, 1.5 + i * 5.2, H, 1.1 if on else 0.0, 'x', 1.5)
    camera((-0.75, -2.15, 1.55), (0.10, 12, 1.62), 28, 7, 10, 0.004, 14)
    return dict(look='digital', note="09-01 '00", seed=69, ev=0.78)


def play_area():
    W, D, H = 12, 17, 5.2
    shell(-W / 2, W / 2, -2.2, D, H, mat('playfloor', (0.09, 0.10, 0.13), 1.0, bump=1, bscale=240, dirt=0.4, sheen=0.3), mat('playwall', (0.42, 0.50, 0.50), 0.7, dirt=0.45, dirtc=(0.20, 0.21, 0.19), dscale=0.5), mat('playceil', (0.035, 0.035, 0.04), 0.9))
    vin = lambda n, c: mat('vinyl' + n, c, 0.32, bump=0.15, bscale=25, dirt=0.35, dscale=3, coat=0.35)
    red, yel, blu, grn = vin('r', (0.46, 0.03, 0.025)), vin('y', (0.60, 0.38, 0.03)), vin('b', (0.03, 0.11, 0.42)), vin('g', (0.04, 0.26, 0.07))
    cs = [red, yel, blu, grn]
    # The frame: padded posts, decks, netting
    for lv in range(2):
        z = 1.35 + lv * 1.45
        for i in range(4):
            box((1.9, 3.8, 0.12), (-3.9 + i * 1.95, 12.6, z), cs[(i + lv) % 4], bevel=0.04, seg=4)
    for i in range(5):
        for y in (10.6, 12.55, 14.5):
            cyl(0.075, 4.6, (-4.87 + i * 1.95, y, 2.3), cs[(i + int(y)) % 4], bevel=0.02)
    net = mat('playnet', (0.02, 0.02, 0.022), 0.8)
    for i in range(4):
        x0 = -4.87 + i * 1.95
        for lv in range(3):
            z0 = 0.05 + lv * 1.45
            if (i, lv) == (1, 0):
                continue
            for k in range(1, 13):
                u = k / 13
                tube([(x0 + 1.95 * u, 10.6, z0), (x0 + 1.95 * u, 10.6, z0 + 1.30)], 0.0032, net, False)
                if k < 9:
                    tube([(x0, 10.6, z0 + 1.30 * k / 9), (x0 + 1.95, 10.6, z0 + 1.30 * k / 9)], 0.0032, net, False)
    for i in range(4):
        cyl(0.055, 1.95, (-3.9 + i * 1.95, 10.6, 4.35), cs[(i + 2) % 4], (0, PI / 2, 0))
    # A slide that comes down out of the dark
    pts = [(2.6 + 1.15 * math.cos(t), 11.6 - 1.15 * math.sin(t), 3.9 - t * 0.42) for t in np.linspace(0, 7.2, 26)] + [(2.5, 9.9, 0.62), (2.2, 9.0, 0.50), (2.1, 8.4, 0.48)]
    n, v, f = 28, [], []
    for i, p in enumerate(pts):
        a, b = Vector(pts[max(0, i - 1)]), Vector(pts[min(len(pts) - 1, i + 1)])
        t = (b - a).normalized()
        sd = t.cross(Vector((0, 0, 1))).normalized()
        u = sd.cross(t)
        for k in range(n):
            q = Vector(p) + sd * 0.42 * math.cos(2 * PI * k / n) + u * 0.42 * math.sin(2 * PI * k / n)
            v.append(tuple(q))
        if i:
            f += [((i - 1) * n + k, (i - 1) * n + (k + 1) % n, i * n + (k + 1) % n, i * n + k) for k in range(n)]
    o = obj(kit._mesh('slide', v, f), vin('slide', (0.55, 0.20, 0.02)), smooth=True)
    o.modifiers.new('s', 'SUBSURF').render_levels = 2
    o.modifiers.new('t', 'SOLIDIFY').thickness = 0.02
    for i in (0, 6, 12, 18, 25, len(pts) - 1):
        a, b = Vector(pts[max(0, i - 1)]), Vector(pts[min(len(pts) - 1, i + 1)])
        lathe([(0.43, -0.03), (0.47, -0.03), (0.47, 0.03), (0.43, 0.03)], pts[i], vin('slide', (0.55, 0.20, 0.02)), (b - a).to_track_quat('Z', 'Y').to_euler())
    # Padding round the walls, laced to a rail, where children run into them
    pad_ = vin('pad', (0.10, 0.14, 0.22))
    for k in range(14):
        for x in (-W / 2 + 0.035, W / 2 - 0.035):
            if x > 0 and 5 < k < 9:
                continue
            box((0.07, 1.30, 1.25), (x, -1.5 + k * 1.33, 0.72), pad_, (0, R.uniform(-0.01, 0.01), 0), 0.03, seg=4)
    for k in range(9):
        box((1.30, 0.07, 1.25), (-5.33 + k * 1.333, D - 0.035, 0.72), pad_, bevel=0.03, seg=4)
    duct = steel(0.45)
    tube([(-4.2, -2, H - 0.45), (-4.2, D, H - 0.45)], 0.24, duct, False)
    for k in range(12):
        lathe([(0.24, -0.015), (0.262, -0.015), (0.262, 0.015), (0.24, 0.015)], (-4.2, -1 + k * 1.5, H - 0.45), duct, (PI / 2, 0, 0))
        box((W, 0.10, 0.22), (0, -1.6 + k * 1.6, H - 0.12), mat('joist', (0.03, 0.03, 0.034), 0.8, dirt=0.3))
    # The ball pit
    for x0, x1, y0, y1 in ((-4.2, 1.2, 4.2, 4.5), (-4.2, 1.2, 8.2, 8.5), (-4.5, -4.2, 4.2, 8.5), (1.2, 1.5, 4.2, 8.5)):
        box((x1 - x0, y1 - y0, 0.62), ((x0 + x1) / 2, (y0 + y1) / 2, 0.31), blu if x1 - x0 > 1 else yel, bevel=0.06, seg=5)
    bm = [vin('b%d' % i, c) for i, c in enumerate([(0.50, 0.025, 0.02), (0.60, 0.40, 0.03), (0.03, 0.12, 0.45), (0.04, 0.30, 0.07), (0.50, 0.12, 0.28)])]
    base = [ball(0.037, (0, 0, -9), m, n=16) for m in bm]
    for layer in range(4):
        for i in range(70):
            for j in range(52):
                x, y = -4.15 + i * 0.0755 + (j % 2) * 0.037 + R.uniform(-0.01, 0.01), 4.55 + j * 0.070 + R.uniform(-0.01, 0.01)
                dip = 0.50 * math.exp(-abs((x + 1.20 + 0.12 * (y - 5.6)) / 0.40) ** 4 - abs((y - 5.55) / 0.82) ** 4)  # about the length of a child
                z = 0.56 - dip - layer * 0.058 + 0.035 * math.sin(x * 2.1) * math.sin(y * 1.7) + R.uniform(-0.013, 0.013)
                if x < 1.17 and (layer == 0 or dip > 0.03 or R.random() < 0.6):
                    copy(R.choice(base), (x, y, z), (R.uniform(0, 3), R.uniform(0, 3), 0))
    for k in range(17):
        copy(R.choice(base), (R.uniform(-3.4, 3.6), R.uniform(0.6, 3.9), 0.037), (R.uniform(0, 3), 0, 0))
    # Foam shapes, and a rack with no shoes in it
    box((0.7, 0.7, 0.7), (3.3, 5.3, 0.35), red, (0, 0, 0.4), 0.04, seg=4)
    box((0.7, 0.7, 0.35), (3.35, 5.25, 0.88), grn, (0, 0, 0.75), 0.04, seg=4)
    cyl(0.30, 1.0, (4.5, 4.2, 0.30), yel, (PI / 2, 0, 0.6), bevel=0.04)
    rack = mat('rackply', (0.42, 0.28, 0.14), 0.45, brush=(3, 30, 30), dirt=0.3, coat=0.2)
    for z in (0.02, 0.36, 0.70, 1.04):
        box((0.34, 2.4, 0.02), (W / 2 - 0.19, 8.2, z + 0.05), rack)
    for k in range(9):
        box((0.34, 0.02, 1.04), (W / 2 - 0.19, 7.0 + k * 0.30, 0.57), rack)
    for x, y, on in ((-3.0, 2.0, 1), (2.4, 6.5, 1), (-2.5, 8.8, 0), (3.2, 1.0, 0), (-1.0, 12.5, 0)):
        lathe([(0.03, 0.42), (0.10, 0.30), (0.21, 0.02), (0.22, 0.0), (0.20, 0.0), (0.09, 0.28)], (x, y, H - 0.75), steel(0.4))
        tube([(x, y, H), (x, y, H - 0.35)], 0.01, net, False)
        if on:
            ball(0.07, (x, y, H - 0.62), glow('halide', (0.86, 1.0, 0.90), 90))
            area((x, y, H - 0.72), (x, y, 0), 0.30, 95 if x > 0 else 34, (0.86, 1.0, 0.90))
    camera((-1.75, 0.55, 2.35), (-0.35, 6.6, 0.95), 22, 6, 6, -0.010, 14)
    return dict(look='digital', note="02-17 '05", seed=70)


def party_room():
    W, D, H = 7.4, 11.0, 2.6
    pan = mat('panelling', (0.23, 0.125, 0.055), 0.42, tile=(0.20, 5), proj='yz', groutw=0.007, grout=(0.03, 0.015, 0.008), brush=(9, 9, 1.4), dirt=0.3, coat=0.25)
    panx = mat('panellingx', (0.23, 0.125, 0.055), 0.42, tile=(0.20, 5), proj='xz', groutw=0.007, grout=(0.03, 0.015, 0.008), brush=(9, 9, 1.4), dirt=0.3, coat=0.25)
    shell(-W / 2, W / 2, -2.0, D - 2, H, mat('partycarpet', (0.10, 0.085, 0.055), 1.0, bump=1, bscale=230, dirt=0.5, dscale=0.8, sheen=0.3), (pan, panx), acoustic())
    crepe = mat('papercloth', (0.66, 0.64, 0.58), 0.85, bump=0.25, bscale=30, dirt=0.12, dscale=2)
    L0, L1 = 0.0, 6.0
    fall = lambda u, v: -0.24 * max(0, abs(u - 0.5) - 0.385) / 0.115
    cloth(1.02, L1 - L0 + 0.1, (0, (L0 + L1) / 2, 0.755), crepe, wave=0.0015, freq=1.4, sub=90, fn=fall, thick=0.002)
    box((0.76, L1 - L0, 0.03), (0, (L0 + L1) / 2, 0.735), mat('formica', (0.50, 0.47, 0.38), 0.3, dirt=0.3))
    for y in (0.3, 2.1, 3.9, 5.7):
        for x in (-0.32, 0.32):
            tube([(x, y, 0), (x, y, 0.72)], 0.016, steel(0.45), False)
    pl, cup = mat('paperplate', (0.68, 0.68, 0.64), 0.75, dirt=0.06), [mat(f'partycup{i}', c, 0.35, dirt=0.1, coat=0.2) for i, c in enumerate([(0.50, 0.03, 0.03), (0.04, 0.14, 0.45), (0.58, 0.40, 0.04)])]
    hat = [mat(f'hat{i}', c, 0.4, dirt=0.1, tile=(0.03, 0.03), proj='xz', groutw=0.011, grout=(0.6, 0.6, 0.55)) for i, c in enumerate([(0.05, 0.22, 0.45), (0.50, 0.05, 0.16), (0.10, 0.32, 0.10)])]
    n = 0
    for k in range(8):
        for s in (-1, 1):
            y = 0.40 + k * 0.745
            x = s * 0.29
            lathe([(0.001, 0.003), (0.062, 0.003), (0.090, 0.014), (0.092, 0.013), (0.064, 0.0)], (x, y, 0.760), pl, n=40, key='paperplate')
            lathe([(0.024, 0), (0.036, 0.092), (0.0375, 0.093), (0.0345, 0.09), (0.023, 0.004), (0.001, 0.003)], (s * 0.17, y + 0.15, 0.760), cup[n % 3], n=28, key='partycup')
            lathe([(0.055, 0.0), (0.0, 0.17)], (x, y, 0.775), hat[(n // 2) % 3], n=28, key='hat')
            ball(0.012, (x, y, 0.945), hat[(n + 1) % 3], n=10)
            box((0.10, 0.10, 0.002), (s * 0.31, y - 0.14, 0.761), mat(f'napkin{n % 2}', [(0.60, 0.42, 0.06), (0.10, 0.30, 0.42)][n % 2], 0.9), (0, 0, R.uniform(-0.2, 0.2)), 0)
            c = plain_chair((s * R.uniform(0.70, 0.78), y, 0), s * PI / 2 + R.uniform(-0.05, 0.05), (0.30, 0.10, 0.04))
            n += 1
    # The cake. Nobody has cut it, and the candles have not burned down.
    ic, trimc = mat('icing', (0.70, 0.66, 0.60), 0.42, bump=0.35, bscale=40, dirt=0.08, coat=0.2), mat('icingpink', (0.62, 0.24, 0.30), 0.45, bump=0.3, bscale=60)
    cx, cy = 0.0, 1.55
    lathe([(0.001, 0.006), (0.20, 0.006), (0.205, 0.0)], (cx, cy, 0.760), mat('foilboard', (0.60, 0.60, 0.57), 0.25, 1.0, dirt=0.2), n=64)
    lathe([(0.150, 0.005), (0.153, 0.05), (0.152, 0.105), (0.145, 0.116), (0.001, 0.117)], (cx, cy, 0.763), ic, n=96)
    for z, r_, m_, nn in ((0.012, 0.156, trimc, 44), (0.114, 0.143, trimc, 40)):
        for k in range(nn):
            t = 2 * PI * k / nn
            ball(0.0125, (cx + r_ * math.cos(t), cy + r_ * math.sin(t), 0.763 + z), m_, (1, 1, 0.85), n=12)
    for k in range(8):
        t = 2 * PI * k / 8 + 0.2
        px, py = cx + 0.095 * math.cos(t), cy + 0.095 * math.sin(t)
        cyl(0.0032, 0.062, (px, py, 0.910), mat(f'candle{k % 3}', [(0.60, 0.12, 0.16), (0.12, 0.28, 0.55), (0.62, 0.50, 0.12)][k % 3], 0.5), n=12)
        tube([(px, py, 0.940), (px, py, 0.949)], 0.0006, mat('wick', (0.01, 0.01, 0.01), 0.9), False)
        ball(0.0042, (px, py, 0.958), glow('candleflame', (1, 0.60, 0.20), 130), (1, 1, 2.2), n=12)
    point((cx, cy, 0.985), 1.6, (1, 0.60, 0.25), 0.05)
    cols = [(0.55, 0.015, 0.015), (0.015, 0.09, 0.50), (0.62, 0.32, 0.01), (0.02, 0.30, 0.05), (0.55, 0.20, 0.32)]
    for k in range(17):
        x, y = R.uniform(-3.2, 3.2), R.uniform(0.6, 8.2)
        balloon((x, y, H - 0.185), cols[k % 5], 0.135, (R.uniform(-0.1, 0.1), R.uniform(-0.1, 0.1), 0))
        z1 = R.uniform(1.0, 1.5)
        tube([(x, y, H - 0.37), (x + 0.02, y, 1.9), (x - 0.03, y + 0.02, z1), (x + 0.02, y, z1 - 0.15)], 0.0012, mat('ribbon', (0.70, 0.66, 0.55), 0.4))
    for k in range(3):  # and three that have come down
        balloon((R.uniform(-2.9, 2.9), R.uniform(3, 7), 0.11), cols[k], 0.105, (1.4, 0.3 * k, k), True)
    for a, b, c in (((-3.7, 0.5), (0, 3.2), 0), ((0, 3.2), (3.7, 0.5), 1), ((-3.7, 6.5), (0, 3.2), 1), ((0, 3.2), (3.7, 6.5), 0)):  # paper streamers
        pts, m_ = 60, [mat('streamer0', (0.55, 0.05, 0.08), 0.8), mat('streamer1', (0.06, 0.16, 0.45), 0.8)][c]
        v, f = [], []
        for i in range(pts + 1):
            t = i / pts
            x, y, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, H - 0.06 - 0.38 * 4 * t * (1 - t)
            w = t * 30
            v += [(x, y + 0.026 * math.sin(w), z + 0.026 * math.cos(w)), (x, y - 0.026 * math.sin(w), z - 0.026 * math.cos(w))]
            if i:
                f.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
        obj(kit._mesh('streamer', v, f), m_)
    door((2.3, D - 2.03, 0), 0, 0.95, 2.05, (0.15, 0.08, 0.04), True)
    wall_clock((0, D - 2.02, 2.12), hh=4, mm=19, r=0.15)
    for x, y, on in ((-1.8, 1.4, 0.40), (1.8, 1.4, 0.0), (-1.8, 5.8, 0.0), (1.8, 5.8, 0.40)):
        tube_light(x, y, H, on)
    camera((-1.15, -1.75, 1.62), (0.18, 3.8, 0.88), 24, 5.6, 3.6, 0.008, 6)
    return dict(look='digital', note="10-09 '98", seed=71)


ORDER += ['pool-steps', 'pool-columns', 'sea-frame', 'pink-room', 'estate-night', 'lawn-chair', 'hotel-corridor', 'arcade', 'school-hall', 'play-area', 'party-room']
