"""Building blocks for the photographs: materials, furniture, people, lights.

Works in Blender 4.2 and later. Metres, Z up. Surfaces use the scans listed in scans.py if they have been
downloaded (fetch_scans.py) and are generated otherwise. People come from people.blend.
"""
import math
import os
import random
import bpy
import numpy as np
from mathutils import Vector, Matrix, Euler
from scans import COLOURED, DEPTH, GLOSS, MATERIALS, RELIEF

R = random.Random(412)
FOG = {'color': (0, 0, 0), 'density': 0.0}
_mats, _meshes = {}, {}
_scans, _people, _props = {}, {}, {}


def reset(seed=412):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    _meshes.clear()
    _scans.clear()
    _people.clear()
    _props.clear()
    R.seed(seed)
    FOG.update(color=(0, 0, 0), density=0.0)
    w = bpy.data.worlds.new('w')
    bpy.context.scene.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    sky(0, 0, 0, 0)


def sky(r, g, b, strength=1.0):
    n = bpy.context.scene.world.node_tree.nodes.get('Background') or next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == 'BACKGROUND')
    n.inputs[0].default_value = (r, g, b, 1)
    n.inputs[1].default_value = strength


# ---------- materials ----------

def _sock(coll, ident):
    return next(s for s in coll if s.identifier == ident)


def _mix(nt, fac, a, b):
    m = nt.nodes.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    f, sa, sb = (_sock(m.inputs, i) for i in ('Factor_Float', 'A_Color', 'B_Color'))
    for s, v in ((f, fac), (sa, a), (sb, b)):
        if isinstance(v, bpy.types.NodeSocket):
            nt.links.new(v, s)
        else:
            s.default_value = v if s is f else (*v[:3], 1)
    return _sock(m.outputs, 'Result_Color')


def _math(nt, op, a, b=0.0, clamp=False):
    m = nt.nodes.new('ShaderNodeMath')
    m.operation, m.use_clamp = op, clamp
    for s, v in ((m.inputs[0], a), (m.inputs[1], b)):
        if isinstance(v, bpy.types.NodeSocket):
            nt.links.new(v, s)
        else:
            s.default_value = v
    return m.outputs[0]


def _noise(nt, vec, scale, detail=6, rough=0.6):
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, n.inputs['Roughness'].default_value = scale, detail, rough
    nt.links.new(vec, n.inputs['Vector'])
    return n.outputs[0]


def _ramp(nt, v, lo, hi):
    m = nt.nodes.new('ShaderNodeMapRange')
    m.clamp = True
    nt.links.new(v, m.inputs[0])
    m.inputs[1].default_value, m.inputs[2].default_value = lo, hi
    return m.outputs[0]


def _finish(nt, shader, disp=None):
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    if FOG['density']:
        cam, lp = nt.nodes.new('ShaderNodeCameraData'), nt.nodes.new('ShaderNodeLightPath')
        t = _math(nt, 'EXPONENT', _math(nt, 'MULTIPLY', cam.outputs['View Distance'], -FOG['density']))
        f = _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', 1.0, t), lp.outputs['Is Camera Ray'])
        em, mx = nt.nodes.new('ShaderNodeEmission'), nt.nodes.new('ShaderNodeMixShader')
        em.inputs[0].default_value = (*FOG['color'], 1)
        nt.links.new(f, mx.inputs[0])
        nt.links.new(shader, mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        shader = mx.outputs[0]
    nt.links.new(shader, out.inputs[0])


def _new(name):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    m.node_tree.nodes.clear()
    return m, m.node_tree


SCANNED = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scanned')


def _load_scan(slug):
    """The pictures of one scanned surface and their averages, or None if it has not been downloaded."""
    if slug not in _scans:
        ims = {}
        for part in ('diff', 'rough', 'disp'):
            f = os.path.join(SCANNED, slug, part + '.jpg')
            if os.path.exists(f):
                ims[part] = bpy.data.images.load(f)
                ims[part].colorspace_settings.name = 'sRGB' if part == 'diff' else 'Non-Color'
        mean = {}
        for part, im in ims.items():
            px = np.empty(im.size[0] * im.size[1] * im.channels, np.float32)
            im.pixels.foreach_get(px)
            px = px.reshape(-1, im.channels)[::37, :3]
            if part == 'diff':  # as light, not as stored
                px = np.where(px <= 0.04045, px / 12.92, ((px + 0.055) / 1.055) ** 2.4)
            mean[part] = np.maximum(px.mean(0), 0.01)
            if part == 'disp':
                mean['spread'] = max(float(px[:, 0].std()), 0.02)
        _scans[slug] = (ims, mean)
    return _scans[slug] if 'diff' in _scans[slug][0] else None


def _scan(name):
    k = max((k for k in MATERIALS if name.startswith(k)), key=len, default=None)
    return MATERIALS[k] if k and _load_scan(MATERIALS[k][0]) else None


def _scan_nodes(nt, pos, slug, width):
    """One scanned surface, laid twice at two sizes and blended by large soft patches, so that it does not repeat.
    Returns its colour as a ratio to its own average, and its roughness and height."""
    N, L = nt.nodes, nt.links
    ims, mean = _load_scan(slug)
    pick = _ramp(nt, _noise(nt, pos, 1.1 / width, 4, 0.6), 0.46, 0.54)
    got = {}
    for turn, (scale, off) in enumerate(((1.0, (0, 0, 0)), (0.79, (3.37, 7.91, 5.23)))):
        mp = N.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (scale / width,) * 3
        mp.inputs['Location'].default_value = off
        L.new(pos, mp.inputs[0])
        for part, im in ims.items():
            tx = N.new('ShaderNodeTexImage')
            tx.image, tx.projection, tx.projection_blend = im, 'BOX', 0.2
            L.new(mp.outputs[0], tx.inputs[0])
            got[part] = _mix(nt, pick, got[part], tx.outputs[0]) if turn else tx.outputs[0]
    k = N.new('ShaderNodeVectorMath')
    k.operation = 'MULTIPLY'
    if slug in COLOURED:
        L.new(got['diff'], k.inputs[0])
        k.inputs[1].default_value = tuple(float(1 / v) for v in mean['diff'])
    else:
        bw = N.new('ShaderNodeRGBToBW')
        L.new(got['diff'], bw.inputs[0])
        L.new(bw.outputs[0], k.inputs[0])
        k.inputs[1].default_value = (float(1 / (mean['diff'] @ np.array([0.2126, 0.7152, 0.0722]))),) * 3
    if 'disp' in got:  # light does not reach the bottom of cracks and pits
        lvl = _math(nt, 'DIVIDE', _math(nt, 'SUBTRACT', got['disp'], float(mean['disp'][0])), mean['spread'])
        cav = _math(nt, 'MINIMUM', 1.12, _math(nt, 'MAXIMUM', 0.45, _math(nt, 'ADD', 1.0, _math(nt, 'MULTIPLY', lvl, 0.13))))
        sc = N.new('ShaderNodeVectorMath')
        sc.operation = 'SCALE'
        L.new(k.outputs[0], sc.inputs[0])
        L.new(cav, sc.inputs['Scale'])
        k = sc
    return k.outputs[0], got.get('rough'), got.get('disp'), float(mean['rough'].mean()) if 'rough' in mean else 0.5


def mat(name, c=(0.5, 0.5, 0.5), rough=0.6, metal=0.0, bump=0.0, bscale=60, dirt=0.35, dirtc=None, dscale=1.6, low=0.0,
        tile=None, grout=(0.10, 0.095, 0.08), groutw=0.012, proj='xy', offset=0.0, c2=None, brush=None, sheen=0.0, coat=0.0, wet=0.0, image=None):
    """tile=(w, h) lays tiles or boards in the plane given by proj. low>0 adds dirt rising from the floor.
    brush=(x, y, z) stretches the pattern, for wood grain or drawn metal. wet>0 leaves shiny patches."""
    if name in _mats:
        return _mats[name]
    m, nt = _new(name)
    N, L = nt.nodes, nt.links
    pos = N.new('ShaderNodeNewGeometry').outputs['Position']
    vec = pos
    if brush:
        mp = N.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = brush
        L.new(pos, mp.inputs[0])
        vec = mp.outputs[0]
    base, height = c, None
    if image:
        tx, uv = N.new('ShaderNodeTexImage'), N.new('ShaderNodeTexCoord')
        tx.image = image
        L.new(uv.outputs['UV'], tx.inputs[0])
        base = tx.outputs[0]
    if brush:
        g = _noise(nt, vec, 1.0, 8, 0.65)
        base = _mix(nt, _ramp(nt, g, 0.3, 0.7), base, c2 or [v * 0.55 for v in c])
        height = g
    if tile:
        sp, cb, bk = N.new('ShaderNodeSeparateXYZ'), N.new('ShaderNodeCombineXYZ'), N.new('ShaderNodeTexBrick')
        L.new(N.new('ShaderNodeTexCoord').outputs['UV'] if proj == 'uv' else pos, sp.inputs[0])
        axis = (0, 1) if proj == 'uv' else ('xyz'.index(proj[0]), 'xyz'.index(proj[1]))
        L.new(sp.outputs[axis[0]], cb.inputs[0])
        L.new(sp.outputs[axis[1]], cb.inputs[1])
        L.new(cb.outputs[0], bk.inputs['Vector'])
        bk.offset = offset
        bk.inputs['Scale'].default_value = 1
        bk.inputs['Mortar Size'].default_value = groutw / 2
        bk.inputs['Mortar Smooth'].default_value = 0.3
        bk.inputs['Brick Width'].default_value, bk.inputs['Row Height'].default_value = tile
        a, b = c, c2 or [v * 0.88 for v in c]
        if brush:
            L.new(base, bk.inputs['Color1'])
            L.new(_mix(nt, 0.35, base, (0.02, 0.015, 0.01)), bk.inputs['Color2'])
        else:
            bk.inputs['Color1'].default_value, bk.inputs['Color2'].default_value = (*a, 1), (*b, 1)
        bk.inputs['Mortar'].default_value = (*grout, 1)
        base = bk.outputs['Color']
        inv = _math(nt, 'SUBTRACT', 1.0, bk.outputs['Fac'])
        height = inv if height is None else _math(nt, 'ADD', inv, _math(nt, 'MULTIPLY', height, 0.15))
    scan = _scan(name)
    if scan:
        strength = scan[2]
        ratio, got_r, got_h, mean_r = _scan_nodes(nt, pos, scan[0], scan[1])
        ratio = _mix(nt, strength if strength < 0.35 else max(strength, 0.55), (1, 1, 1), ratio)
        if len(scan) > 3 and _load_scan(scan[3]):  # damage, in patches
            r2, rr2, h2, m2 = _scan_nodes(nt, pos, scan[3], scan[4])
            n2 = _noise(nt, pos, 0.55, 7, 0.62)
            t = 0.66 - 0.28 * scan[5]
            patch = _ramp(nt, n2, t, t + 0.035)
            ratio = _mix(nt, patch, ratio, r2)
            got_r = _mix(nt, patch, got_r, rr2) if got_r and rr2 else got_r
            got_h = _mix(nt, patch, got_h, h2) if got_h and h2 else got_h
        mul = N.new('ShaderNodeVectorMath')
        mul.operation = 'MULTIPLY'
        if isinstance(base, bpy.types.NodeSocket):
            L.new(base, mul.inputs[0])
        else:
            mul.inputs[0].default_value = base
        L.new(ratio, mul.inputs[1])
        base = mul.outputs[0]
        dirt *= 0.6
    big = _noise(nt, pos, dscale, 9, 0.68)
    fine = _noise(nt, pos, bscale, 5, 0.6)
    if dirt:
        amt = _ramp(nt, big, 0.44, 0.78)
        if low:
            sp = N.new('ShaderNodeSeparateXYZ')
            L.new(pos, sp.inputs[0])
            rise = _ramp(nt, _math(nt, 'ADD', sp.outputs[2], _math(nt, 'MULTIPLY', big, -low)), low * 0.6, -low * 0.5)
            amt = _math(nt, 'ADD', amt, rise, True)
        base = _mix(nt, _math(nt, 'MULTIPLY', amt, dirt, True), base, dirtc or [v * 0.28 for v in c])
    p = N.new('ShaderNodeBsdfPrincipled')
    if isinstance(base, bpy.types.NodeSocket):
        L.new(base, p.inputs['Base Color'])
    else:
        p.inputs['Base Color'].default_value = (*base, 1)
    p.inputs['Metallic'].default_value = metal
    rr = _math(nt, 'ADD', rough - 0.10, _math(nt, 'MULTIPLY', big, 0.22), True)
    if wet:
        rr = _math(nt, 'MULTIPLY', rr, _math(nt, 'SUBTRACT', 1.0, _math(nt, 'MULTIPLY', _ramp(nt, big, 0.56 - wet * 0.2, 0.60 - wet * 0.2), 0.88)))
    if scan and got_r:
        rr = _math(nt, 'ADD', rr, _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', got_r, mean_r), strength), True)
    L.new(rr, p.inputs['Roughness'])
    if sheen and 'Sheen Weight' in p.inputs:
        p.inputs['Sheen Weight'].default_value = sheen
    if coat and 'Coat Weight' in p.inputs:
        p.inputs['Coat Weight'].default_value = coat
    gk = max((k for k in GLOSS if name.startswith(k)), key=len, default=None)
    if gk:
        film, sharp, pool = GLOSS[gk]
        # Polish is worn thin where people walk and where it was never done well
        worn = _math(nt, 'MULTIPLY', _ramp(nt, _noise(nt, pos, 1.3, 6, 0.6), 0.30, 0.62), film)
        cw, cr = worn, _math(nt, 'ADD', sharp, _math(nt, 'MULTIPLY', _noise(nt, pos, 7.0, 6, 0.65), sharp * 0.9))
        if pool:
            n3 = _noise(nt, pos, 0.62, 5, 0.52)
            if scan and got_h:  # water lies in the low places
                n3 = _math(nt, 'SUBTRACT', n3, _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', got_h, 0.5), 0.10))
            t = 0.70 - 0.36 * pool
            damp, water = _ramp(nt, n3, t - 0.07, t + 0.01), _ramp(nt, n3, t, t + 0.018)
            src = p.inputs['Base Color']
            col = src.links[0].from_socket if src.links else c
            L.new(_mix(nt, _math(nt, 'MULTIPLY', damp, 0.62), col, (0.010, 0.010, 0.009)), src)
            cw = _math(nt, 'ADD', worn, water, True)
            cr = _math(nt, 'ADD', _math(nt, 'MULTIPLY', cr, _math(nt, 'SUBTRACT', 1.0, water)), 0.012)
            lie = N.new('ShaderNodeMix')  # the water lies level whatever is under it
            lie.data_type = 'VECTOR'
            up = [i for i in lie.inputs if i.type == 'VECTOR']
            L.new(water, lie.inputs[0])
            L.new(N.new('ShaderNodeNewGeometry').outputs['Normal'], up[0])
            up[1].default_value = (0, 0, 1)
            L.new(next(q for q in lie.outputs if q.type == 'VECTOR'), p.inputs['Coat Normal'])
        L.new(cw, p.inputs['Coat Weight'])
        p.inputs['Coat IOR'].default_value = 1.72
        L.new(cr, p.inputs['Coat Roughness'])
    if bump or height is not None:
        bn = N.new('ShaderNodeBump')
        bn.inputs['Distance'].default_value = 0.004
        bn.inputs['Strength'].default_value = min(1.0, max(bump, 0.3 if height is not None else 0))
        L.new(fine if height is None else _math(nt, 'ADD', height, _math(nt, 'MULTIPLY', fine, bump * 0.5)), bn.inputs['Height'])
        L.new(bn.outputs[0], p.inputs['Normal'])
    if scan and got_h:
        b2 = N.new('ShaderNodeBump')
        rk = max((k for k in RELIEF if name.startswith(k)), key=len, default=None)
        b2.inputs['Distance'].default_value, b2.inputs['Strength'].default_value = RELIEF[rk] if rk else DEPTH * max(strength, 0.5), 1.0
        L.new(got_h, b2.inputs['Height'])
        if bump or height is not None:
            L.new(bn.outputs[0], b2.inputs['Normal'])
        L.new(b2.outputs[0], p.inputs['Normal'])
        if rk:
            m['relief'] = RELIEF[rk]
    _finish(nt, p.outputs[0])
    _mats[name] = m
    return m


def carved(m):
    """The same material with its relief as geometry instead of shading."""
    if not m.get('relief'):
        return None
    k = m.name + '|carved'
    if k not in _mats:
        c = m.copy()
        nt = c.node_tree
        p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        b = p.inputs['Normal'].links[0].from_node  # the shading of the relief, no longer wanted
        hgt = b.inputs['Height'].links[0].from_socket
        under = b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].links else None
        for l in list(p.inputs['Normal'].links):
            nt.links.remove(l)
        if under:
            nt.links.new(under, p.inputs['Normal'])
        d = nt.nodes.new('ShaderNodeDisplacement')
        d.inputs['Midlevel'].default_value, d.inputs['Scale'].default_value = 1.0, m['relief']  # only ever inwards, so that skirtings still fit
        nt.links.new(hgt, d.inputs['Height'])
        out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.inputs[0].links)
        nt.links.new(d.outputs[0], out.inputs['Displacement'])
        c.displacement_method = 'BOTH'
        _mats[k] = c
    return _mats[k]


def surface(o, px=1.5):
    """Cuts the relief of its material into a flat or uneven sheet, as finely as the camera can see."""
    m = carved(o.data.materials[0])
    if m:
        o.data.materials[0] = m
        s = o.modifiers.new('fine', 'SUBSURF')
        s.subdivision_type, s.use_adaptive_subdivision, s.adaptive_space, s.adaptive_pixel_size = 'SIMPLE', True, 'PIXEL', px
    return o


def grid(w, h, loc, m, rot=(0, 0, 0), cell=0.5, parent=None):
    """A sheet like quad(), in squares of about one size, with the relief of its material cut in."""
    nx, ny = max(1, round(w / cell)), max(1, round(h / cell))
    v = [((i / nx - 0.5) * w, (j / ny - 0.5) * h, 0) for j in range(ny + 1) for i in range(nx + 1)]
    f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    return surface(obj(_mesh('sheet', v, f, [(q[0] / w + 0.5, q[1] / h + 0.5) for q in v]), m, loc, rot, parent=parent))


def terrain(x0, x1, y0, y1, step, height, m, keep=None):
    """Uneven ground. height(x, y) takes and gives numpy arrays; keep(x, y) leaves out the squares where it is False."""
    xs, ys = np.arange(x0, x1 + step / 2, step), np.arange(y0, y1 + step / 2, step)
    gx, gy = np.meshgrid(xs, ys)
    n = len(xs)
    v = np.stack([gx.ravel(), gy.ravel(), height(gx, gy).ravel()], 1)
    i = (np.arange(len(ys) - 1)[:, None] * n + np.arange(n - 1)[None]).ravel()
    if keep is not None:
        i = i[keep(v[i, 0] + step / 2, v[i, 1] + step / 2)]
    f = np.stack([i, i + 1, i + n + 1, i + n], 1)
    me = bpy.data.meshes.new('terrain')
    me.from_pydata(v.tolist(), [], f.tolist())
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.update()
    return surface(obj(me, m))


def rolling(x, y, seed, size, rough=0.55, octaves=6):
    """Even unevenness between about -1 and 1, for ground; size is the width of the largest humps."""
    r = np.random.default_rng(seed)
    out, amp, tot = np.zeros(np.shape(x)), 1.0, 0.0
    for o in range(octaves):
        for _ in range(4):
            a, f = r.uniform(0, 6.283), 2 * math.pi / size * 2 ** o * r.uniform(0.7, 1.3)
            out += amp * np.sin((x * math.cos(a) + y * math.sin(a)) * f + r.uniform(0, 6.283) + 1.3 * np.sin((y * math.cos(a) - x * math.sin(a)) * f * 0.6 + r.uniform(0, 6.283)))
        tot, amp = tot + amp, amp * rough
    return out / (2 * tot)


def glow(name, c, strength, image=None):
    if name in _mats:
        return _mats[name]
    m, nt = _new(name)
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value, e.inputs[1].default_value = (*c, 1), strength
    if image:
        tx, uv = nt.nodes.new('ShaderNodeTexImage'), nt.nodes.new('ShaderNodeTexCoord')
        tx.image = image
        nt.links.new(uv.outputs['UV'], tx.inputs[0])
        nt.links.new(tx.outputs[0], e.inputs[0])
    _finish(nt, e.outputs[0])
    _mats[name] = m
    return m


def glass(name='glass', c=(0.9, 0.95, 0.93), rough=0.02):
    if name in _mats:
        return _mats[name]
    m, nt = _new(name)
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = (*c, 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Transmission Weight'].default_value = 1
    p.inputs['IOR'].default_value = 1.45
    _finish(nt, p.outputs[0])
    _mats[name] = m
    return m


def pane(name='pane_clear', c=(0.96, 0.98, 0.97), show=0.0):
    """Thin glass: clear, with reflections, and no shadow. show adds dust, so that a broken edge can be seen."""
    if name in _mats:
        return _mats[name]
    m, nt = _new(name)
    tr, gl, fr, mx = (nt.nodes.new(k) for k in ('ShaderNodeBsdfTransparent', 'ShaderNodeBsdfGlossy', 'ShaderNodeFresnel', 'ShaderNodeMixShader'))
    tr.inputs[0].default_value = (*c, 1)
    gl.inputs['Roughness'].default_value = 0.02
    nt.links.new(_math(nt, 'MULTIPLY', fr.outputs[0], 1.0, True), mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(gl.outputs[0], mx.inputs[2])
    out = mx.outputs[0]
    if show:
        df, m2 = nt.nodes.new('ShaderNodeBsdfDiffuse'), nt.nodes.new('ShaderNodeMixShader')
        df.inputs[0].default_value = (0.75, 0.82, 0.78, 1)
        m2.inputs[0].default_value = show
        nt.links.new(out, m2.inputs[1])
        nt.links.new(df.outputs[0], m2.inputs[2])
        out = m2.outputs[0]
    _finish(nt, out)
    _mats[name] = m
    return m


def picture(name, arr):
    """A numpy array (h, w, 3), top row first, as a Blender image."""
    h, w = arr.shape[:2]
    im = bpy.data.images.new(name, w, h)
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = arr[::-1]
    im.pixels.foreach_set(px.ravel())
    im.pack()
    return im


# ---------- shapes ----------

def obj(mesh, m=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), smooth=False, parent=None):
    o = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler, o.scale = loc, rot, scale
    if m is not None:
        if not mesh.materials:
            mesh.materials.append(m)
        elif mesh.materials[0] != m:
            o.material_slots[0].link = 'OBJECT'
            o.material_slots[0].material = m
    if smooth:
        mesh.polygons.foreach_set('use_smooth', [True] * len(mesh.polygons))
    if parent:
        o.parent = parent
    return o


def _mesh(name, verts, faces, uvs=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    if uvs:
        lay = me.uv_layers.new()
        for lp in me.loops:
            lay.data[lp.index].uv = uvs[lp.vertex_index]
    me.update()
    return me


def box(size, loc, m, rot=(0, 0, 0), bevel=0.004, parent=None, seg=2):
    """Centred on loc."""
    x, y, z = (s / 2 for s in size)
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = obj(_mesh('box', v, f), m, loc, rot, parent=parent)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments = min(bevel, min(size) * 0.45), seg
        o.data.polygons.foreach_set('use_smooth', [True] * 6)
        w = o.modifiers.new('n', 'WEIGHTED_NORMAL')
        w.keep_sharp = True
    return o


def quad(w, h, loc, m, rot=(0, 0, 0), sub=0, parent=None):
    """A flat sheet in XY, facing +Z, with UVs."""
    n = sub + 1
    v = [((i / n - 0.5) * w, (j / n - 0.5) * h, 0) for j in range(n + 1) for i in range(n + 1)]
    f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    uv = [(i / n, j / n) for j in range(n + 1) for i in range(n + 1)]
    return obj(_mesh('quad', v, f, uv), m, loc, rot, parent=parent)


def lathe(profile, loc, m, rot=(0, 0, 0), n=40, scale=(1, 1, 1), parent=None, key=None):
    """Turns (radius, z) points about Z. Use key to share the shape between copies."""
    if key and key in _meshes:
        return obj(_meshes[key], m, loc, rot, scale, parent=parent)
    v = [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for r, z in profile for k in range(n)]
    f = [(a * n + k, a * n + (k + 1) % n, (a + 1) * n + (k + 1) % n, (a + 1) * n + k) for a in range(len(profile) - 1) for k in range(n)]
    me = _mesh('lathe', v, f)
    if key:
        _meshes[key] = me
    return obj(me, m, loc, rot, scale, smooth=True, parent=parent)


def cyl(r, h, loc, m, rot=(0, 0, 0), n=32, parent=None, bevel=0.0):
    b = min(bevel or r * 0.06, h * 0.3)
    return lathe([(1e-6, -h / 2), (r - b, -h / 2), (r, -h / 2 + b), (r, h / 2 - b), (r - b, h / 2), (1e-6, h / 2)], loc, m, rot, n, parent=parent)


def ball(r, loc, m, scale=(1, 1, 1), n=24, parent=None, rot=(0, 0, 0)):
    return lathe([(max(1e-6, r * math.sin(math.pi * i / n)), -r * math.cos(math.pi * i / n)) for i in range(n + 1)], loc, m, rot, n, scale, parent=parent)


def tube(points, r, m, smooth=True, parent=None, taper=None):
    """A pipe, wire or strap through the points."""
    cu = bpy.data.curves.new('tube', 'CURVE')
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u, cu.use_fill_caps = '3D', r, 3, 6, True
    s = cu.splines.new('NURBS' if smooth else 'POLY')
    s.points.add(len(points) - 1)
    for i, p in enumerate(points):
        s.points[i].co = (*p, 1)
        if taper:
            s.points[i].radius = taper[i]
    if smooth:
        s.use_endpoint_u, s.order_u = True, min(4, len(points))
    cu.materials.append(m)
    o = bpy.data.objects.new('tube', cu)
    bpy.context.scene.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


FONTS = {'serif': 'timesbd.ttf', 'type': 'cour.ttf', 'typebold': 'courbd.ttf', 'sans': 'arial.ttf', 'bold': 'arialbd.ttf', 'narrow': 'ARIALN.TTF', 'hand': 'segoepr.ttf', 'slab': 'rockb.ttf', 'ocr': 'OCRAEXT.TTF', 'stencil': 'STENCIL.TTF', 'gothic': 'framd.ttf', 'sign': 'bahnschrift.ttf'}


def text(s, size, loc, m, rot=(math.pi / 2, 0, 0), depth=0.0008, align='CENTER', parent=None, font='sans', spacing=1.0):
    """Lettering in one of the typefaces of Windows, or in Blender's own if it is not there."""
    cu = bpy.data.curves.new('text', 'FONT')
    f = os.path.join(os.environ.get('WINDIR', ''), 'Fonts', FONTS.get(font, ''))
    if os.path.isfile(f):
        cu.font = bpy.data.fonts.load(f, check_existing=True)
    cu.space_character = spacing
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = s, size, depth, align, 'CENTER'
    cu.materials.append(m)
    o = bpy.data.objects.new('text', cu)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    if parent:
        o.parent = parent
    return o


def cloth(w, h, loc, m, rot=(0, 0, 0), wave=0.02, freq=5.0, sub=60, fn=None, thick=0.004, parent=None):
    """A sheet or curtain with folds. fn(u, v) adds height, u and v running 0 to 1."""
    o = quad(w, h, loc, m, rot, sub, parent)
    p1, p2 = R.uniform(0, 9), R.uniform(0, 9)
    for v in o.data.vertices:
        u, t = min(max(v.co.x / w + 0.5, 0), 1), min(max(v.co.y / h + 0.5, 0), 1)
        z = wave * (math.sin(u * freq * 6.28 + p1 + 1.7 * math.sin(t * 4 + p2)) * 0.6 + math.sin((u * 1.7 + t * 1.1) * freq * 3.1 + p2) * 0.4 + 0.5 * math.sin(t * freq * 7 + u * 3 + p1))
        v.co.z += z + (fn(u, t) if fn else 0)
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    s = o.modifiers.new('t', 'SOLIDIFY')
    s.thickness = thick
    return o


def copy(o, loc, rot=None, scale=None):
    c = o.copy()
    bpy.context.scene.collection.objects.link(c)
    c.location = loc
    if rot is not None:
        c.rotation_euler = rot
    if scale is not None:
        c.scale = scale
    return c


def group(loc=(0, 0, 0), rot=0.0):
    e = bpy.data.objects.new('g', None)
    bpy.context.scene.collection.objects.link(e)
    e.location, e.rotation_euler = loc, (0, 0, rot) if isinstance(rot, (int, float)) else rot
    return e


def clone(root, loc, rot=0.0):
    """Copies a group and everything in it, sharing the shapes."""
    e = group(loc, rot)
    for ch in list(root.children):
        c = ch.copy()
        bpy.context.scene.collection.objects.link(c)
        c.parent = e
        for g in ch.children:
            d = g.copy()
            bpy.context.scene.collection.objects.link(d)
            d.parent = c
    return e


# ---------- light and camera ----------

def area(loc, target, size, power, c=(1, 1, 1), size_y=None):
    l = bpy.data.lights.new('area', 'AREA')
    l.energy, l.color, l.size = power, c, size
    if size_y:
        l.shape, l.size_y = 'RECTANGLE', size_y
    o = bpy.data.objects.new('area', l)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def point(loc, power, c=(1, 0.75, 0.45), r=0.03):
    l = bpy.data.lights.new('point', 'POINT')
    l.energy, l.color, l.shadow_soft_size = power, c, r
    o = bpy.data.objects.new('point', l)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    return o


def camera(loc, target, lens=35, fstop=8, focus=None, roll=0.0, flash=0.0, flash_c=(1, 0.97, 0.92), flash_at=(0.16, 0.11)):
    cd = bpy.data.cameras.new('cam')
    cd.lens, cd.clip_start, cd.clip_end = lens, 0.02, 2000
    o = bpy.data.objects.new('cam', cd)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    q = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y')
    o.rotation_euler = (q @ Euler((0, 0, roll)).to_quaternion()).to_euler()
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    cd.dof.focus_distance = focus or (Vector(target) - Vector(loc)).length
    bpy.context.scene.camera = o
    if flash:
        p = Vector(loc) + q @ Vector((flash_at[0], flash_at[1], -0.03))
        area(p, target, 0.07, flash, flash_c, 0.045)
    return o


# ---------- people ----------

PEOPLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'people.blend')


def _figure(who):
    """The finished meshes of one person, from people.blend (made by bake_people.py)."""
    if who not in _people:
        with bpy.data.libraries.load(PEOPLE, link=False) as (src, dst):
            dst.collections = [n for n in src.collections if n == 'person ' + who]
        _people[who] = list(dst.collections[0].objects)
        tall = max(o.get('height', 0) for o in _people[who])
        for o in _people[who]:
            o['height'] = tall
            for m in o.data.materials:
                for n in (m.node_tree.nodes if m and ('strand' in o.name or 'short' in o.name or 'bob' in o.name) else ()):
                    if n.type == 'BSDF_PRINCIPLED' and 'Specular IOR Level' in n.inputs:
                        n.inputs['Specular IOR Level'].default_value = 0.15  # dry hair
    return _people[who]


# Hair grown on the head itself: strands, length on top and at the sides, how dark (0 to 1), share of grey, how far the hairline has gone back
HAIR = {
    'watcher': dict(n=80000, top=0.044, side=0.019, dark=0.93, grey=0.07, back=0.009, stubble=14000),
    'doorway': dict(n=45000, top=0.040, side=0.018, dark=0.72, grey=0.03, back=0.002, stubble=5000),
    'clerk': dict(n=52000, top=0.036, side=0.022, dark=0.72, grey=0.45, back=0.018, stubble=3000),
}


def _hair_material(name, dark, grey):
    if name in _mats:
        return _mats[name]
    m, nt = _new(name)
    h = nt.nodes.new('ShaderNodeBsdfHairPrincipled')
    h.parametrization = 'MELANIN'
    info = nt.nodes.new('ShaderNodeHairInfo')
    pale = _math(nt, 'LESS_THAN', info.outputs['Random'], grey)
    for k, v in (('Melanin Redness', 0.24), ('Roughness', 0.38), ('Radial Roughness', 0.55), ('Random Color', 0.35), ('Random Roughness', 0.3), ('Coat', 0.0)):
        if k in h.inputs:
            h.inputs[k].default_value = v
    nt.links.new(_math(nt, 'SUBTRACT', dark, _math(nt, 'MULTIPLY', pale, dark * 0.86)), h.inputs['Melanin'])
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(h.outputs[0], out.inputs[0])
    _mats[name] = m
    return m


def _curves(name, pts, radius, m):
    """pts: (strands, points, 3)."""
    n, k = pts.shape[:2]
    hc = bpy.data.hair_curves.new(name)
    hc.add_curves([k] * n)
    hc.attributes['position'].data.foreach_set('vector', pts.astype(np.float32).ravel())
    r = hc.attributes.get('radius') or hc.attributes.new('radius', 'FLOAT', 'POINT')
    r.data.foreach_set('value', radius.astype(np.float32).ravel())
    hc.materials.append(m)
    return hc


def _grow(who):
    """The hair of one person as points (strands, points, 3) with their thickness, and the stubble likewise."""
    from mathutils.bvhtree import BVHTree
    d, rs = HAIR[who], np.random.default_rng(sum(map(ord, who)))
    me = next(o for o in _figure(who) if o.name.split(':')[1].split('.')[0] == 'body').data
    H = _figure(who)[0]['height']
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    me.calc_loop_triangles()
    tri = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get('vertices', tri)
    tri = tri.reshape(-1, 3)
    tri = tri[co[tri].mean(1)[:, 2] > H - 0.27]
    skull = co[co[:, 2] > H - 0.10]
    c = np.array([(skull[:, 0].min() + skull[:, 0].max()) / 2, (skull[:, 1].min() + skull[:, 1].max()) / 2, H - 0.105], np.float32)
    a, b, e = co[tri[:, 0]], co[tri[:, 1]], co[tri[:, 2]]
    nr = np.cross(b - a, e - a)
    ar = np.linalg.norm(nr, axis=1)
    nr /= ar[:, None] + 1e-12
    tree = BVHTree.FromPolygons(co.tolist(), tri.tolist())
    dist = lambda q: (np.degrees(np.arctan2(np.abs(q[:, 0] - c[0]), -(q[:, 1] - c[1]))))  # 0 at the face, 180 at the nape

    def seeds(count, wanted):
        k = rs.choice(len(tri), count * 9, p=ar / ar.sum())
        u, v = rs.random((2, len(k)))
        f = u + v > 1
        u[f], v[f] = 1 - u[f], 1 - v[f]
        q = a[k] + (b[k] - a[k]) * u[:, None] + (e[k] - a[k]) * v[:, None]
        ok = rs.random(len(k)) < wanted(q, nr[k])
        return q[ok][:count], nr[k][ok][:count]

    r = d['back']
    az = [0, 18, 34, 48, 58, 66, 73, 80, 88, 94, 104, 114, 124, 138, 160, 180]
    hz = [0.050 - r, 0.046 - r, 0.040 - r * 1.3, 0.046 - r * 0.8, 0.062, 0.084, 0.108, 0.133, 0.136, 0.094, 0.088, 0.100, 0.136, 0.168, 0.184, 0.188]  # below the crown

    def on_scalp(q, n):
        ang = dist(q)
        edge = H - np.interp(ang, az, hz) + rs.normal(0, 0.0035, len(q)) + 0.0035 * np.sin(ang * 0.9 + 9 * np.sign(q[:, 0])) + 0.002 * np.sin(ang * 2.7)
        w = np.clip((q[:, 2] - edge) / 0.013, 0, 1)
        ear = (np.abs(q[:, 0] - c[0]) > 0.082) & (q[:, 2] < H - 0.080)
        return np.where(ear, 0, w ** 0.8)

    p, n = seeds(d['n'], on_scalp)
    N = len(p)
    up = np.clip((n[:, 2] - 0.30) / 0.45, 0, 1)[:, None]  # 1 on top of the head, 0 at the sides
    part = c[0] + 0.034 + 0.004 * np.sin(p[:, 1:2] * 95) + rs.normal(0, 0.0045, (N, 1))
    side = np.tanh((p[:, 0:1] - part) / 0.006)  # combed over from a parting
    top_d = np.concatenate([side * 0.95, np.full((N, 1), 0.42), np.zeros((N, 1))], 1)
    side_d = np.concatenate([np.zeros((N, 1)), np.full((N, 1), 0.42), np.full((N, 1), -1.0)], 1)
    dr = top_d * up + side_d * (1 - up)
    # Hairs lie together in small locks, each with a will of its own
    lock = np.floor(p * 150 + 0.35 * np.sin(p[:, [1, 2, 0]] * 210))
    h1 = np.abs(np.sin(lock @ np.array([12.9898, 78.233, 37.719])) * 43758.5453) % 1
    h2, h3 = (h1 * 17.31) % 1, (h1 * 41.77) % 1
    dr = dr + (np.stack([h1, h2, h3], 1) - 0.5) * 0.60 + rs.normal(0, 0.16, dr.shape)
    L = (d['side'] + (d['top'] - d['side']) * up[:, 0]) * (0.78 + 0.35 * h2) * rs.uniform(0.72, 1.08, N)
    nape = np.clip((H - 0.120 - p[:, 2]) / 0.055, 0, 1) * (p[:, 1] > c[1])
    L = L * (1 - 0.62 * nape) * np.where((dist(p) < 92) & (p[:, 2] < H - 0.095), 0.38, 1.0)  # clipped at the nape and before the ear
    K = 7
    out = np.empty((N, K, 3), np.float32)
    out[:, 0] = p - n * 0.0006
    lift = (0.0028 + 0.0055 * up[:, 0]) * (0.55 + 0.9 * h3) * rs.uniform(0.6, 1.3, N)
    cur, nn = p.copy(), n.copy()
    for j in range(1, K):
        t = j / (K - 1)
        dr2 = dr - nn * (dr * nn).sum(1)[:, None]
        dr2 /= np.linalg.norm(dr2, axis=1)[:, None] + 1e-9
        q = cur + dr2 * (L / (K - 1))[:, None]
        for i in range(N):
            hit = tree.find_nearest(q[i])
            q[i], nn[i] = hit[0], hit[1]
        cur = q
        prof = min(1.0, 2.6 * t) * (1 - 0.45 * t * t)
        out[:, j] = q + nn * (lift * prof)[:, None] + rs.normal(0, 0.0005 * t, (N, 3))
    rad = np.full((N, K), 0.000042) * np.linspace(1.0, 0.35, K)[None] * rs.uniform(0.75, 1.15, (N, 1))

    # A day's beard
    def on_jaw(q, n_):
        ang = dist(q)
        z = H - q[:, 2]
        w = np.clip((z - np.interp(ang, [0, 30, 60, 80, 100], [0.176, 0.170, 0.160, 0.135, 0.150])) / 0.018, 0, 1) * np.clip((0.262 - z) / 0.02, 0, 1) * (ang < 94)
        lips = np.exp(-((q[:, 0] - c[0]) / 0.027) ** 4 - ((z - 0.186) / 0.0085) ** 4)
        return w * (1 - np.clip(lips * 1.3, 0, 1))

    p2, n2 = seeds(d['stubble'], on_jaw)
    d2 = n2 * 0.6 + np.array([0, 0.1, -0.9]) + rs.normal(0, 0.35, p2.shape)
    d2 /= np.linalg.norm(d2, axis=1)[:, None]
    l2 = rs.uniform(0.0004, 0.0013, len(p2))[:, None]
    beard = np.stack([p2 - n2 * 0.0003, p2 + d2 * l2 * 0.5, p2 + d2 * l2], 1)
    return out, rad, beard, np.full(beard.shape[:2], 0.000036)


def _skin(m):
    """Pores, fine creases and an uneven shine, laid over a skin that is too smooth."""
    if m.get('worked') or not m.node_tree:
        return
    m['worked'] = 1
    todo, trees = [m.node_tree], set()
    while todo:
        nt = todo.pop()
        if nt in trees:
            continue
        trees.add(nt)
        todo += [n.node_tree for n in nt.nodes if n.type == 'GROUP' and n.node_tree]
        for p in [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED']:
            co = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
            v = nt.nodes.new('ShaderNodeTexVoronoi')
            v.inputs['Scale'].default_value = 950
            nt.links.new(co, v.inputs['Vector'])
            pores = _ramp(nt, v.outputs['Distance'], 0.05, 0.42)
            hgt = _math(nt, 'ADD', _math(nt, 'MULTIPLY', pores, 0.6), _math(nt, 'MULTIPLY', _noise(nt, co, 420, 6, 0.7), 0.9))
            b = nt.nodes.new('ShaderNodeBump')
            b.inputs['Distance'].default_value, b.inputs['Strength'].default_value = 0.0006, 0.55
            nt.links.new(hgt, b.inputs['Height'])
            s = p.inputs['Normal']
            if s.links:
                nt.links.new(s.links[0].from_socket, b.inputs['Normal'])
            nt.links.new(b.outputs[0], s)
            r = p.inputs['Roughness']
            if not r.links:
                nt.links.new(_math(nt, 'ADD', 0.40, _math(nt, 'MULTIPLY', _noise(nt, co, 34, 5, 0.6), 0.28)), r)
            c = p.inputs['Base Color']
            if c.links:  # blotches
                hs = nt.nodes.new('ShaderNodeHueSaturation')
                src = c.links[0].from_socket
                nt.links.new(src, hs.inputs['Color'])
                nt.links.new(_math(nt, 'ADD', 0.62, _math(nt, 'MULTIPLY', _noise(nt, co, 26, 6, 0.65), 0.50)), hs.inputs['Saturation'])
                nt.links.new(_math(nt, 'ADD', 0.74, _math(nt, 'MULTIPLY', _noise(nt, co, 60, 7, 0.7), 0.46)), hs.inputs['Value'])
                nt.links.new(hs.outputs[0], c)


_grown = {}


def human(who, loc, face=0.0, tuck=0.0, tilt=0.0, turn=0.0, only_head=False, parent=None):
    """A person as built, standing on loc and looking along -Y. tuck lowers the chin; tilt and turn move the head."""
    e = group(loc, face)
    if parent:
        e.parent = parent
    h = _figure(who)[0]['height']

    def bent(v):
        neck = np.array([0.0, 0.012, h * 0.855], np.float32)
        w = np.clip((v[:, 2] - h * 0.825) / (h * 0.055), 0, 1)
        w = np.where((np.abs(v[:, 0]) < 0.13) | (v[:, 2] > h * 0.885), w * w * (3 - 2 * w), 0)  # not the shoulders
        m = np.array(Euler((tuck, tilt, turn)).to_matrix(), np.float32)
        v = v * (1 - w[:, None]) + ((v - neck) @ m.T + neck) * w[:, None]
        if only_head:
            v = v - np.array([0, 0, h * 0.93], np.float32)
        return v

    if who in HAIR:
        if who not in _grown:
            _grown[who] = _grow(who)
        pts, rad, beard, rad2 = _grown[who]
        for nm, q, r_, m_ in (('hair', pts, rad, _hair_material('hair' + who, HAIR[who]['dark'], HAIR[who]['grey'])), ('beard', beard, rad2, _hair_material('beard' + who, 0.75, HAIR[who]['grey']))):
            o = bpy.data.objects.new(nm, _curves(nm, bent(q.reshape(-1, 3).astype(np.float32)).reshape(q.shape), r_, m_))
            bpy.context.scene.collection.objects.link(o)
            o.parent = e
    for src in _figure(who):
        part = src.name.split(':')[1]
        if who in HAIR and part.startswith(('short0', 'strands')):
            continue
        if part.startswith('body'):
            for m in src.data.materials:
                _skin(m)
        me = src.data.copy()
        v = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get('co', v)
        v = bent(v.reshape(-1, 3))
        me.vertices.foreach_set('co', v.ravel())
        me.update()
        if only_head:
            import bmesh
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.delete(bm, geom=[q for q in bm.verts if q.co.z < -h * 0.16], context='VERTS')
            bm.to_mesh(me)
            bm.free()
        o = bpy.data.objects.new(src.name, me)
        bpy.context.scene.collection.objects.link(o)
        o.parent = e
    return e


def _placed(o):
    """Where an object stands in its own file; Blender has not worked this out for unlinked objects."""
    m = o.matrix_basis.copy()
    while o.parent:
        m = o.parent.matrix_basis @ o.matrix_parent_inverse @ m
        o = o.parent
    return m


def _fogged(m):
    """Lays the scene's fog over a material that was not made here."""
    if not FOG['density'] or m.get('fogged') or not m.node_tree:
        return
    nt = m.node_tree
    out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.inputs[0].links), None)
    if out:
        src = out.inputs[0].links[0].from_socket
        nt.nodes.remove(out)
        _finish(nt, src)
        m['fogged'] = 1


def _tinted(m, tint, sat):
    """A copy of a scanned object's material in another colour, keeping its wear."""
    k = f'{m.name}|{tint}|{sat}'
    if k not in _mats:
        c = m.copy()
        nt = c.node_tree
        # The scanned plants keep their shader in a group, with the colour coming in from outside
        for s in [n.inputs['Base Color'] for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'] + [i for n in nt.nodes if n.type == 'GROUP' for i in n.inputs if i.name in ('Diffuse', 'Diffuse Dead')]:
            if s.links:
                src = s.links[0].from_socket
                hs = nt.nodes.new('ShaderNodeHueSaturation')
                hs.inputs['Saturation'].default_value = sat
                nt.links.new(src, hs.inputs['Color'])
                mu = nt.nodes.new('ShaderNodeVectorMath')
                mu.operation = 'MULTIPLY'
                nt.links.new(hs.outputs[0], mu.inputs[0])
                mu.inputs[1].default_value = tint
                nt.links.new(mu.outputs[0], s)
        _mats[k] = c
    return _mats[k]


def prop(slug, loc, rot=0.0, height=None, hide=None, tint=None, sat=0.0, only=None, scale=None, above=None):
    """A scanned object from the scanned folder, standing on loc; None if it has not been downloaded.
    only(name) and hide(name) choose among its parts; tint and sat give it another colour."""
    f = os.path.join(SCANNED, slug, slug + '.blend')
    if not os.path.exists(f):
        return None
    if slug not in _props:
        with bpy.data.libraries.load(f, link=False) as (src, dst):
            dst.objects = list(src.objects)
        _props[slug] = [o for o in dst.objects if o and o.type == 'MESH' and any(o.data.materials) and not o.name.lower().endswith(('_lod1', '_lod2', '_lod3'))]
        for o in _props[slug]:
            for m in o.data.materials:
                if m:
                    _fogged(m)
    e = group(loc, rot)
    obs = [o for o in _props[slug] if (not hide or not hide(o.name)) and (not only or only(o.name))]
    pts = np.array([_placed(o) @ Vector(c) for o in obs for c in o.bound_box])
    lo, hi = pts.min(0), pts.max(0)
    k = scale or (height / (hi[2] - lo[2]) if height else 1.0)
    mid = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]))
    for src in obs:
        o = bpy.data.objects.new(src.name, src.data)
        bpy.context.scene.collection.objects.link(o)
        for m in src.modifiers:
            if m.type == 'SUBSURF':
                o.modifiers.new('s', 'SUBSURF').render_levels = m.render_levels
        if tint:
            for i, sl in enumerate(o.material_slots):
                if sl.material:
                    m = _tinted(sl.material, tint, sat)
                    sl.link = 'OBJECT'
                    sl.material = m
        if above is not None:  # leaves off what the object stands on
            import bmesh
            o.data = o.data.copy()
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.delete(bm, geom=[q for q in bm.verts if q.co.z < above], context='VERTS')
            bm.to_mesh(o.data)
            bm.free()
        o.parent = e
        o.matrix_local = Matrix.Scale(k, 4) @ Matrix.Translation(-mid) @ _placed(src)
    return e


def scatter(slug, spots, height, tint=None, sat=1.0):
    """Copies of the plants in a scanned set, one per spot (x, y, z). False if it has not been downloaded.
    tint and sat give them another colour, for dead or frosted grass."""
    f = os.path.join(SCANNED, slug, slug + '.blend')
    if not os.path.exists(f):
        return False
    if slug not in _props:
        with bpy.data.libraries.load(f, link=False) as (src, dst):
            dst.objects = list(src.objects)
        _props[slug] = [o for o in dst.objects if o and o.type == 'MESH' and any(o.data.materials) and 'sphere' not in o.data.materials[0].name and len(o.data.vertices) > 8 and not o.name.lower().endswith(('_lod1', '_lod2', '_lod3'))]
        for o in _props[slug]:
            for m in o.data.materials:
                if m:
                    _fogged(m)
    obs = []
    for o in _props[slug]:
        z = [v.co.z for v in o.data.vertices]
        me = o.data
        if tint:
            me = o.data.copy()
            for i, m in enumerate(me.materials):
                if m:
                    me.materials[i] = _tinted(m, tint, sat)
        obs.append((me, max(z)))
    tall = float(np.median([t for _, t in obs]))
    for x, y, z in spots:
        me, _ = R.choice(obs)
        o = bpy.data.objects.new('plant', me)
        bpy.context.scene.collection.objects.link(o)
        o.location, o.rotation_euler, o.scale = (x, y, z), (R.gauss(0, 0.08), R.gauss(0, 0.08), R.uniform(0, 6.283)), (height / max(tall, 0.01) * R.uniform(0.7, 1.3),) * 3
    return True


def _patch(slug, size, count, height, tint, sat, pick, seed):
    """One square of grass as a single mesh, from many scanned plants, so that a whole field of it can be laid."""
    k = f'patch{slug}{size}{count}{height}{tint}{sat}{seed}'
    if k in _meshes:
        return _meshes[k]
    if slug + '|small' not in _props:
        with bpy.data.libraries.load(os.path.join(SCANNED, slug, slug + '.blend'), link=False) as (src, dst):
            low = [n for n in src.objects if n.endswith('_LOD1')]
            dst.objects = [n for n in (low or src.objects) if not any(w in n for w in ('geonodes', 'geometry', '_geo'))]
        got = []
        for o in dst.objects:
            if o and o.type == 'MESH' and any(o.data.materials):
                me = o.data
                v, lv = np.empty(len(me.vertices) * 3, np.float32), np.empty(len(me.loops), np.int32)
                ls, uv = np.empty(len(me.polygons), np.int32), np.empty(len(me.loops) * 2, np.float32)
                me.vertices.foreach_get('co', v)
                me.loops.foreach_get('vertex_index', lv)
                me.polygons.foreach_get('loop_start', ls)
                me.uv_layers.active.data.foreach_get('uv', uv)
                got.append((o.name, v.reshape(-1, 3), lv, ls, uv.reshape(-1, 2), me.materials[0]))
        _props[slug + '|small'] = got
    got = [g for g in _props[slug + '|small'] if not pick or any(w in g[0] for w in pick)] or _props[slug + '|small']
    tall = max(float(np.median([g[1][:, 2].max() for g in got])), 0.01)
    rs, V, LV, LS, UV, nv, nl = np.random.default_rng(seed), [], [], [], [], 0, 0
    for _ in range(count):
        _, v, lv, ls, uv, m = got[rs.integers(len(got))]
        a, s = rs.uniform(0, 6.283), height / tall * rs.uniform(0.65, 1.35)
        rot = np.array([[math.cos(a), -math.sin(a), rs.normal(0, 0.12)], [math.sin(a), math.cos(a), rs.normal(0, 0.12)], [0, 0, 1]], np.float32)
        V.append(v @ rot.T * s + np.array([rs.uniform(-0.5, 0.5) * size, rs.uniform(-0.5, 0.5) * size, -0.004], np.float32))
        LV.append(lv + nv)
        LS.append(ls + nl)
        UV.append(uv)
        nv, nl = nv + len(v), nl + len(lv)
    me = bpy.data.meshes.new('turfpatch')
    me.vertices.add(nv)
    me.vertices.foreach_set('co', np.concatenate(V).ravel())
    me.loops.add(nl)
    me.loops.foreach_set('vertex_index', np.concatenate(LV))
    LS = np.concatenate(LS)
    me.polygons.add(len(LS))
    me.polygons.foreach_set('loop_start', LS)
    me.uv_layers.new().data.foreach_set('uv', np.concatenate(UV).ravel())
    me.update(calc_edges=True)
    _fogged(m)
    me.materials.append(_tinted(m, tint, sat) if tint else m)
    _meshes[k] = me
    return me


def turf(cells, size=0.6, height=0.08, count=110, slug='grass_medium_01', tint=None, sat=1.0, ground=None, pick=('tiny', 'small', 'mid', 'large')):
    """Lays scanned grass over the ground, close enough that no earth shows. cells is a list of (x, y); ground(x, y) gives its height."""
    if not os.path.exists(os.path.join(SCANNED, slug, slug + '.blend')):
        return False
    ps = [_patch(slug, size * 1.12, count, height, tint, sat, pick, s) for s in range(5)]
    g = ground or (lambda x, y: 0.0)
    for x, y in cells:
        o = bpy.data.objects.new('turf', R.choice(ps))
        bpy.context.scene.collection.objects.link(o)
        n = Vector((g(x - 0.12, y) - g(x + 0.12, y), g(x, y - 0.12) - g(x, y + 0.12), 0.24)).normalized() if ground else Vector((0, 0, 1))
        k = R.uniform(0.85, 1.2)
        o.matrix_world = Matrix.Translation((x, y, g(x, y))) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(R.randrange(4) * math.pi / 2, 4, 'Z') @ Matrix.Diagonal((1, 1, k, 1))
    return True


def real_sky(slug, turn=0.0, strength=1.0):
    """A photographed sky all round, sun included. False if it has not been downloaded."""
    f = os.path.join(SCANNED, slug, slug + '.exr')
    if not os.path.exists(f):
        return False
    nt = bpy.context.scene.world.node_tree
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    tc, mp, tx = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeMapping'), nt.nodes.new('ShaderNodeTexEnvironment')
    mp.inputs['Rotation'].default_value = (0, 0, turn)
    tx.image = bpy.data.images.load(f, check_existing=True)
    nt.links.new(tc.outputs['Generated'], mp.inputs[0])
    nt.links.new(mp.outputs[0], tx.inputs[0])
    nt.links.new(tx.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = strength
    return True


# ---------- furniture ----------

def steel(shade=0.5, name=None):
    return mat(name or f'steel{shade}', (shade,) * 3, 0.32, 0.9, dirt=0.4, dscale=6)


def office_chair(loc, rot=0.0, c=(0.06, 0.07, 0.09)):
    e = group(loc, rot)
    f, s = mat(f'seat{c}', c, 0.92, bump=0.6, bscale=240, dirt=0.3, dscale=8), mat('plastic', (0.02, 0.02, 0.022), 0.5, dirt=0.2)
    box((0.48, 0.46, 0.09), (0, 0, 0.47), f, bevel=0.035, parent=e, seg=4)
    box((0.42, 0.075, 0.44), (0, 0.24, 0.83), f, (-0.13, 0, 0), 0.035, e, 4)
    tube([(0, 0.12, 0.44), (0, 0.29, 0.46), (0, 0.31, 0.72)], 0.016, s, parent=e)
    cyl(0.026, 0.32, (0, 0, 0.28), steel(0.4), parent=e)
    for i in range(5):
        a = i * 2 * math.pi / 5 + 0.3
        tube([(0, 0, 0.13), (0.3 * math.cos(a), 0.3 * math.sin(a), 0.085)], 0.019, s, False, e)
        ball(0.03, (0.3 * math.cos(a), 0.3 * math.sin(a), 0.031), s, parent=e, n=12)
    return e


def plain_chair(loc, rot=0.0, seat=(0.16, 0.09, 0.05), root=None):
    """Bent-tube institutional chair."""
    e = root or group(loc, rot)
    w, s = mat(f'ply{seat}', seat, 0.4, brush=(3, 50, 50), dirt=0.3, coat=0.2), steel(0.45)
    box((0.40, 0.39, 0.014), (0, -0.01, 0.45), w, (0.04, 0, 0), 0.006, e)
    box((0.40, 0.014, 0.20), (0, 0.205, 0.77), w, (-0.16, 0, 0), 0.006, e)
    for x in (-0.19, 0.19):
        tube([(x, -0.2, 0), (x, -0.185, 0.43)], 0.011, s, False, e)
        tube([(x, 0.215, 0), (x, 0.18, 0.44), (x, 0.22, 0.86)], 0.011, s, False, e)
        tube([(x, -0.19, 0.435), (x, 0.18, 0.435)], 0.010, s, False, e)
    return e


def wood_chair(loc, rot=0.0):
    e = group(loc, rot)
    w = mat('oakchair', (0.13, 0.065, 0.03), 0.45, brush=(6, 6, 60), dirt=0.3, coat=0.2)
    box((0.42, 0.40, 0.025), (0, 0, 0.45), w, bevel=0.008, parent=e)
    for x in (-0.18, 0.18):
        box((0.035, 0.035, 0.45), (x, -0.17, 0.225), w, parent=e)
        box((0.035, 0.035, 0.95), (x, 0.19, 0.475), w, (-0.06, 0, 0), parent=e)
    for z in (0.62, 0.76, 0.90):
        box((0.35, 0.016, 0.06), (0, 0.205 + (z - 0.6) * 0.06, z), w, parent=e)
    for y in (-0.17, 0.18):
        box((0.33, 0.02, 0.025), (0, y, 0.22), w, parent=e)
    return e


def haze(density, x0=-40, x1=40, y0=-6, y1=130, z0=-2, z1=12, lean=0.55):
    """Real air with dust in it, so that lamps glow and light from a window can be seen on its way in."""
    m = bpy.data.materials.new('haze')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    v, out = nt.nodes.new('ShaderNodeVolumeScatter'), nt.nodes.new('ShaderNodeOutputMaterial')
    v.inputs['Density'].default_value, v.inputs['Anisotropy'].default_value = density, lean
    v.inputs['Color'].default_value = (0.95, 0.95, 0.92, 1)
    nt.links.new(v.outputs[0], out.inputs['Volume'])
    vs = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    return obj(_mesh('haze', vs, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]), m)


def pillow(parent, loc, rot, m, w=0.62, d=0.40, h=0.15, seed=1):
    """A stuffed pillow with drawn corners, creases and the hollow a head has left."""
    nx, ny = 90, 60
    rs = np.random.default_rng(seed)
    u, v = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, ny))
    pinch = 1 - 0.07 * (np.abs(u) ** 6 + 0) * (1 - np.abs(v) ** 2) - 0.0
    x, y = u * w / 2 * (1 - 0.06 * (1 - v ** 2) * np.abs(u) ** 5) , v * d / 2 * (1 - 0.09 * (1 - u ** 2) * np.abs(v) ** 5) * pinch
    fat = np.clip(1 - np.abs(u) ** 3.2, 0, 1) ** 0.55 * np.clip(1 - np.abs(v) ** 2.8, 0, 1) ** 0.55
    edge = np.clip(np.maximum(np.abs(u), np.abs(v)), 0, 1) ** 4
    a = np.arctan2(v * d, u * w)
    crease = edge * (np.sin(a * 17 + 2 * rolling(x, y, seed, 0.3)) * 0.5 + np.sin(a * 29 + 1.0) * 0.3)
    top = h * 0.62 * fat * (1 - 0.42 * np.exp(-((u + rs.normal(0, 0.12)) / 0.42) ** 2 - ((v + rs.normal(0, 0.1)) / 0.5) ** 2)) + 0.010 * crease * fat ** 0.5 + 0.0055 * rolling(x, y, seed + 3, 0.16) * fat ** 0.5
    low = -h * 0.38 * fat
    vs, fs = [], []
    for z, flip in ((top, False), (low, True)):
        k = len(vs)
        vs += np.stack([x, y, z + h * 0.38], -1).reshape(-1, 3).tolist()
        for j in range(ny - 1):
            for i in range(nx - 1):
                q = (k + j * nx + i, k + j * nx + i + 1, k + (j + 1) * nx + i + 1, k + (j + 1) * nx + i)
                fs.append(q[::-1] if flip else q)
    o = obj(_mesh('pillow', vs, fs), m, loc, (0, 0, rot), smooth=True, parent=parent)
    return o


def bedding(kind, parent, sheet, wool, tick, at=(0, 0, 0), scale=(1, 1, 1), only=None):
    """Mattress, sheet, blanket and pillow as they came to rest in bake_bedding.py."""
    f = os.path.join(os.path.dirname(SCANNED), f'bedding_{kind}.blend')
    if f not in _props:
        with bpy.data.libraries.load(f, link=False) as (src, dst):
            dst.objects = list(src.objects)
        _props[f] = [o for o in dst.objects if o]
    flip = -1 if R.random() < 0.5 else 1
    for src in _props[f]:
        part = src.name.split('.')[0]
        if part not in ('undersheet', 'blanket') and not part.startswith('Cube') and part != 'mattress' or only and part not in only:
            continue
        o = bpy.data.objects.new(part, src.data.copy())
        bpy.context.scene.collection.objects.link(o)
        o.data.materials.clear()
        o.data.materials.append({'blanket': wool, 'undersheet': sheet}.get(part, tick))
        o.data.transform(Matrix.Translation(at) @ Matrix.Diagonal((flip * scale[0], scale[1], scale[2], 1)))
        if flip < 0:
            o.data.flip_normals()
        if part in ('blanket', 'undersheet'):
            t = o.modifiers.new('t', 'SOLIDIFY')
            t.thickness, t.offset = 0.007 if part == 'blanket' else 0.0012, 1
        s = o.modifiers.new('s', 'SUBSURF')
        s.levels = s.render_levels = 1
        o.parent = parent
    pillow(parent, (at[0] + R.uniform(-0.02, 0.02), at[1] + 0.73 * scale[1], at[2] + 0.612 * scale[2]), R.uniform(-0.10, 0.10), sheet, 0.62 * scale[0], 0.40 * scale[1], 0.15, R.randrange(99))


def foam_wall(w, h, loc, rot, m, tile=0.60, wedge=0.075, deep=0.05, gap=0.004):
    """Acoustic foam: square tiles of wedges, turned by quarter turns and glued up by hand. Faces -Y before rotation, standing on loc."""
    e = group(loc, rot)
    n = round(tile / wedge)
    for k in range(4):  # a few tiles, each slightly crushed in its own way
        key = f'foam{tile}{wedge}{deep}{k}'
        if key not in _meshes:
            sub = 14
            c = np.linspace(-tile / 2 + gap, tile / 2 - gap, n * sub + 1)
            x, y = np.meshgrid(c, c)
            t = ((x + tile / 2) / wedge) % 1.0
            t2 = ((y + tile / 2) / wedge) % 1.0
            z = deep * (0.18 + 0.82 * np.minimum(1 - np.abs(2 * t - 1), 1 - np.abs(2 * t2 - 1)) ** 0.85)
            z = z * (0.93 + 0.10 * rolling(x, y, 40 + k, 0.5)) + 0.0012 * rolling(x, y, 50 + k, 0.03)
            N = len(c)
            v = np.stack([x, y, z], -1).reshape(-1, 3).tolist()
            f = [(j * N + i, j * N + i + 1, (j + 1) * N + i + 1, (j + 1) * N + i) for j in range(N - 1) for i in range(N - 1)]
            b = len(v)
            rim = [i for i in range(N)] + [j * N + N - 1 for j in range(1, N)] + [(N - 1) * N + i for i in range(N - 2, -1, -1)] + [j * N for j in range(N - 2, 0, -1)]
            v += [(v[i][0], v[i][1], 0) for i in rim]
            f += [(rim[i], b + i, b + (i + 1) % len(rim), rim[(i + 1) % len(rim)]) for i in range(len(rim))]
            _meshes[key] = _mesh('foam', v, f)
    for i in range(math.ceil(w / tile)):
        for j in range(math.ceil(h / tile)):
            me = _meshes[f'foam{tile}{wedge}{deep}{R.randrange(4)}']
            if not me.materials:
                me.materials.append(m)
            o = bpy.data.objects.new('foam', me)
            bpy.context.scene.collection.objects.link(o)
            o.parent = e
            o.rotation_euler = (math.pi / 2 + R.gauss(0, 0.004), R.randrange(4) * math.pi / 2 + R.gauss(0, 0.005), 0)
            o.location = (-w / 2 + (i + 0.5) * tile + R.gauss(0, 0.0015), 0, (j + 0.5) * tile + R.gauss(0, 0.0015))
    return e


def bust(who, loc, face, floor, m=None):
    """A person cut off below floor (a height above their own feet), for a window; loc is where the feet would be."""
    import bmesh
    e = human(who, loc, face)
    for o in list(e.children):
        if o.type != 'MESH':
            if m:
                o.data.materials.clear()
                o.data.materials.append(m)
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < floor], context='VERTS')
        bm.to_mesh(o.data)
        bm.free()
        if m:
            for i in range(len(o.data.materials)):
                o.data.materials[i] = m
    return e


def hanging_coat(loc, rot, m, size=1.0, sag=0.0):
    """An overcoat on a peg, seen from behind: gathered at the loop, falling in folds, its sleeves hanging."""
    e = group(loc, rot)
    prof = [(0.00, 0.016, 0.016), (-0.03, 0.034, 0.030), (-0.08, 0.050, 0.045), (-0.16, 0.068, 0.060), (-0.30, 0.090, 0.075), (-0.50, 0.112, 0.090), (-0.75, 0.138, 0.105), (-0.95, 0.158, 0.115), (-1.12, 0.170, 0.12)]
    n, st = 96, 60
    zs = np.linspace(0, -1.12, st)
    pz = [-p[0] for p in prof]
    a1, a2, tw = R.uniform(0, 6), R.uniform(0, 6), R.uniform(-0.03, 0.03)
    v, f = [], []
    for z in zs:
        wx, wy = np.interp(-z, pz, [p[1] for p in prof]), np.interp(-z, pz, [p[2] for p in prof])
        fold = min(1, -z / 0.35) ** 0.8
        for q in range(n):
            t = 2 * math.pi * q / n
            r = 1 + fold * (0.10 * math.sin(7 * t + a1 + z * 1.6) + 0.06 * math.sin(12 * t + a2 - z * 2.2) + 0.03 * math.sin(21 * t + a1))
            v.append((size * (wx * math.cos(t) * r + tw * z), size * (wy * math.sin(t) * r), size * z * (1 + 0.012 * math.sin(3 * t + a2))))
    f = [(i * n + q, (i + 1) * n + q, (i + 1) * n + (q + 1) % n, i * n + (q + 1) % n) for i in range(st - 1) for q in range(n)]
    obj(_mesh('coat', v, f), m, smooth=True, parent=e)
    for s in (-1, 1):
        k = R.uniform(-0.02, 0.03)
        p = [(s * 0.045, -0.035, -0.10), (s * 0.085, -0.075, -0.24), (s * 0.120, -0.100 + k, -0.42), (s * (0.125 + k), -0.110 + k, -0.62), (s * (0.120 + 2 * k), -0.100 + k, -0.74 + k)]
        tube([tuple(size * c for c in q) for q in p], 0.052 * size, m, parent=e, taper=[0.9, 1.15, 1.0, 0.92, 0.88])
    return e


def bed(loc, rot=0.0, straps=True, folded=True, blanket=(0.17, 0.18, 0.15), dent=0.0, sheet_c=(0.62, 0.61, 0.56), kind=None):
    """Iron ward bed, scanned, with bedding from bake_bedding.py. Head at +Y. kind: made, slept or thrown."""
    e = group(loc, rot)
    sheet = mat(f'sheet{sheet_c}', sheet_c, 0.92, bump=0.35, bscale=200, dirt=0.35, dirtc=(0.34, 0.29, 0.19), dscale=2.6)
    wool = mat(f'wool{blanket}', blanket, 0.97, bump=0.9, bscale=170, dirt=0.3, sheen=0.4)
    fr = prop('old_bed_frame', (0, 0, 0), 0.0, tint=(1.05, 1.05, 1.02), sat=0.8)
    if fr is None:
        raise SystemExit('old_bed_frame is missing: run fetch_scans.py')
    fr.parent = e
    kind = kind or ('slept' if dent else ('made' if folded else 'thrown'))
    tick = mat('ticking', (0.50, 0.49, 0.44), 0.9, bump=0.4, bscale=150, dirt=0.6, dirtc=(0.30, 0.22, 0.12), dscale=3)
    bedding(kind, e, sheet, wool, tick, (0, 0, 0.022))
    if straps:
        lea = mat('leather', (0.085, 0.045, 0.022), 0.5, bump=0.6, bscale=120, dirt=0.4)
        br = mat('buckle', (0.5, 0.42, 0.25), 0.3, 1.0, dirt=0.4)
        for y in (0.30, -0.62):
            for s in (-1, 1):
                x = s * 0.45
                pts = [(x, y, 0.42), (x * 1.10, y, 0.61), (x * 0.90, y + 0.02, 0.685), (x * 0.52, y + 0.05 * s, 0.674), (x * 0.30, y + 0.10 * s, 0.668)] if R.random() < 0.7 else [(x, y, 0.42), (x * 1.09, y, 0.40), (x * 1.12, y + 0.02, 0.24), (x * 1.08, y + 0.03, 0.12)]
                cu = bpy.data.curves.new('strap', 'CURVE')
                cu.dimensions, cu.extrude, cu.bevel_depth, cu.resolution_u = '3D', 0.019, 0.002, 8
                sp = cu.splines.new('NURBS')
                sp.points.add(len(pts) - 1)
                for i, q in enumerate(pts):
                    sp.points[i].co = (*q, 1)
                    sp.points[i].tilt = math.pi / 2
                sp.use_endpoint_u, sp.order_u = True, 4
                cu.materials.append(lea)
                so = bpy.data.objects.new('strap', cu)
                bpy.context.scene.collection.objects.link(so)
                so.parent = e
                qx, qy, qz = pts[-2]
                box((0.035, 0.05, 0.006), (qx, qy, qz + 0.006), br, parent=e, bevel=0.002)
    return e


def door(loc, rot, w=0.92, h=2.08, c=(0.24, 0.20, 0.15), window=True, plate=None, ajar=0.0, dark=(0.005, 0.005, 0.006)):
    e = group(loc, rot)
    leaf = group((-w / 2, 0, 0), ajar)
    leaf.parent = e
    m, fr, s = mat(f'door{c}', c, 0.42, dirt=0.4, bump=0.1, low=0.4), mat('doorframe', (0.20, 0.20, 0.19), 0.45, dirt=0.4), steel(0.55)
    box((w, 0.045, h), (w / 2, 0, h / 2), m, parent=leaf)
    if window:
        box((0.20, 0.052, 0.72), (w * 0.72, 0, 1.48), mat('pane', dark, 0.06, dirt=0.15, coat=1), parent=leaf)
        for a in ((0.23, 0.02, 0.0, 1.85), (0.23, 0.02, 0.0, 1.11)):
            box((a[0], 0.058, a[1]), (w * 0.72, 0, a[3]), m, parent=leaf)
    box((0.10, 0.056, 0.26), (w * 0.92, 0, 1.02), s, parent=leaf)
    tube([(w * 0.92, -0.03, 1.06), (w * 0.92, -0.075, 1.06), (w * 0.80, -0.075, 1.06)], 0.010, s, parent=leaf)
    box((w - 0.06, 0.05, 0.22), (w / 2, 0, 0.13), s, parent=leaf)
    for x in (-w / 2 - 0.035, w / 2 + 0.035):
        box((0.07, 0.13, h + 0.07), (x, 0, h / 2 + 0.035), fr, parent=e)
    box((w + 0.14, 0.13, 0.07), (0, 0, h + 0.035), fr, parent=e)
    if plate:
        box((0.24, 0.012, 0.09), (0.0, -0.032, 1.62), mat('signplate', (0.03, 0.03, 0.035), 0.4, dirt=0.2), parent=e)
        text(plate, 0.055, (0, -0.040, 1.62), mat('signtext', (0.75, 0.75, 0.7), 0.6, dirt=0.2), parent=e)
    return e


def wall_clock(loc, rot=(0, 0, 0), hh=4, mm=19, r=0.165, old=False):
    """Faces -Y before rotation."""
    e = group(loc, rot)
    rim = mat('oldrim', (0.10, 0.05, 0.025), 0.35, brush=(8, 8, 60), coat=0.4) if old else mat('rim', (0.03, 0.03, 0.03), 0.3)
    dial = mat('dial_old' if old else 'dial', (0.72, 0.68, 0.56) if old else (0.78, 0.78, 0.73), 0.5, dirt=0.4, dirtc=(0.42, 0.34, 0.2), dscale=9)
    ink = mat('dialink', (0.01, 0.01, 0.01), 0.5, dirt=0)
    lathe([(r * 0.9, 0.0), (r, 0.0), (r * 1.07, 0.014), (r * 1.09, 0.034), (r * 1.05, 0.05), (r * 0.97, 0.054), (r * 0.955, 0.036)], (0, 0, 0), rim, (math.pi / 2, 0, 0), 72, parent=e)
    cyl(r * 0.965, 0.012, (0, -0.022, 0), dial, (math.pi / 2, 0, 0), 72, e)
    for i in range(60):
        a, big = i * math.pi / 30, i % 5 == 0
        box((r * (0.026 if big else 0.010), 0.001, r * (0.085 if big else 0.05)), (math.sin(a) * r * 0.89, -0.0287, math.cos(a) * r * 0.89), ink, (0, a, 0), 0, e)
    rom = ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']
    for i in range(12):
        a = i * math.pi / 6
        text(rom[i] if old else str(i or 12), r * (0.17 if old else 0.215), (math.sin(a) * r * 0.70, -0.0287, math.cos(a) * r * 0.70), ink, parent=e, depth=0.0003)
    for ang, ln, wd, y in (((hh % 12 + mm / 60) * math.pi / 6, 0.52, 0.045, 0.032), (mm * math.pi / 30, 0.80, 0.030, 0.035)):
        box((r * wd, 0.0014, r * (ln + 0.14)), (math.sin(ang) * r * (ln - 0.14) / 2, -y, math.cos(ang) * r * (ln - 0.14) / 2), ink, (0, ang, 0), 0.0004, e)
    cyl(r * 0.05, 0.012, (0, -0.035, 0), ink, (math.pi / 2, 0, 0), parent=e)
    lathe([(1e-6, 0.050), (r * 0.5, 0.0485), (r * 0.95, 0.041)], (0, 0, 0), pane(), (math.pi / 2, 0, 0), 72, parent=e)
    return e


def typed(k, c=(0.72, 0.71, 0.66), rows=46):
    """A typed sheet: lines of words too small to read from where the camera stands."""
    name = f'typed{k}{c}'
    if name in _mats:
        return _mats[name]
    rs = np.random.default_rng(700 + k)
    h, w = 1120, 866
    a = np.full((h, w), 1.0, np.float32)
    def line(y, x0, x1, tall=9, dark=0.30):
        x = x0
        while x < x1:
            for _ in range(rs.integers(2, 11)):  # letters
                if x > x1:
                    break
                top = y - (rs.random() < 0.3) * 4
                a[int(top):y + tall, int(x):int(x) + 2] *= dark + 0.2 * rs.random()
                if rs.random() < 0.6:
                    r = rs.integers(y, y + tall)
                    a[r:r + 2, int(x):int(x) + 6] *= dark + 0.2
                x += 9
            x += 9
    line(74, 90, 90 + rs.integers(180, 330))
    line(94, 90, 90 + rs.integers(120, 260))
    line(74, 600, 770)
    y = 150
    line(y, 250, 600, 11, 0.2)
    y += 48
    while y < h - 120 and (y - 198) / 20 < rows:
        n = rs.integers(2, 7)
        for i in range(n):
            if y > h - 110:
                break
            line(y, 90 + (36 if i == 0 else 0), 780 if i < n - 1 else rs.integers(200, 640))
            y += 20
        y += 18
    if k % 3 == 0:  # a stamp
        s = a[40:120, 380:560]
        s[4:8] *= 0.6
        s[-8:-4] *= 0.6
    im = picture(name, (np.clip(a[..., None], 0, 1) * np.array(c)).astype(np.float32) ** (1 / 2.2))
    return mat(name, (1, 1, 1), 0.85, image=im, dirt=0.10, dirtc=[v * 0.7 for v in c], dscale=6)


def paper(loc, rot=(0, 0, 0), w=0.216, h=0.279, m=None, curl=0.012, sub=8):
    o = quad(w, h, loc, m or typed(R.randrange(6)), rot, sub)
    a, k = R.uniform(0, 6.28), R.uniform(-0.3, 1.0) * curl
    for v in o.data.vertices:
        t = (v.co.x * math.cos(a) / w + v.co.y * math.sin(a) / h)
        v.co.z += k * 4 * t * t
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    return o


def crt(loc, rot=0.0, screen=None, size=0.36, c=(0.46, 0.42, 0.33)):
    """A cathode ray monitor, screen facing -Y."""
    e = group(loc, rot)
    p = mat(f'crt{c}', c, 0.5, bump=0.35, bscale=420, dirt=0.35, dscale=5)
    s = size
    box((s, 0.10 * s / 0.36, s * 0.86), (0, 0, s * 0.53), p, bevel=0.018, parent=e, seg=4)
    box((s * 0.86, s * 0.75, s * 0.72), (0, s * 0.45, s * 0.52), p, bevel=0.04, parent=e, seg=4)
    box((s * 0.6, s * 0.6, s * 0.10), (0, s * 0.2, s * 0.05), p, bevel=0.015, parent=e)
    box((s * 0.86, 0.02, s * 0.66), (0, -0.052 * s / 0.36, s * 0.56), mat('crtframe', (0.02, 0.02, 0.02), 0.5), bevel=0.012, parent=e)
    q = quad(s * 0.78, s * 0.585, (0, -0.066 * s / 0.36, s * 0.56), screen, (math.pi / 2, 0, 0), 12, e)
    for v in q.data.vertices:
        v.co.z += 0.012 * (1 - (v.co.x / (s * 0.39)) ** 2 - 0.6 * (v.co.y / (s * 0.29)) ** 2)
    q.data.polygons.foreach_set('use_smooth', [True] * len(q.data.polygons))
    for i in range(3):
        cyl(0.007, 0.012, (s * (0.30 + i * 0.05), -0.052 * s / 0.36, s * 0.16), mat('knob', (0.05, 0.05, 0.05), 0.4), (math.pi / 2, 0, 0), parent=e)
    return e


def bake_turns():
    """Turns the points of every turned object instead of the object. The scans are laid on by the direction a surface faces,
    and on a turned object that direction is taken before the turn, which smears them."""
    bpy.context.view_layer.update()
    n = 0
    for o in list(bpy.context.scene.objects):
        if o.type != 'MESH' or o.data.users > 1 or o.data.shape_keys:
            continue
        w = o.matrix_world.copy()
        q, sc = w.to_quaternion(), w.to_scale()
        if q.angle < 0.02 or max(abs(v - 1) for v in sc) > 0.02:
            continue
        o.parent = None
        o.data.transform(w)
        o.matrix_world = Matrix.Identity(4)
        n += 1
    return n
