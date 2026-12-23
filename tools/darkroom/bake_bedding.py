"""Lets bedding fall onto a mattress and saves how it comes to rest, as bedding.blend. Needed once.
  blender -b --factory-startup -P bake_bedding.py
Head of the bed at +Y, mattress top at 0.62 m, as on the scanned bed frame."""
import math
import os
import random
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
R = random.Random(4)
S = bpy.context.scene
TOP = 0.62


def noise3(p, seed, scale):
    r = np.random.default_rng(seed)
    out = np.zeros(len(p))
    for _ in range(10):
        k = r.normal(0, scale, 3)
        out += np.sin(p @ k + r.uniform(0, 6.28))
    return out / 10


def mesh_ob(name, v, f):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, q)) for q in v], [], f)
    me.update()
    o = bpy.data.objects.new(name, me)
    S.collection.objects.link(o)
    return o


def mattress(dent):
    """A mattress that has been lain on for years: rounded, sunk in the middle, its seam showing."""
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.name = 'mattress'
    o.scale = (0.86, 1.90, 0.15)
    bpy.ops.object.transform_apply(scale=True)
    b = o.modifiers.new('b', 'BEVEL')
    b.width, b.segments = 0.035, 4
    bpy.ops.object.modifier_apply(modifier='b')
    m = o.modifiers.new('r', 'REMESH')
    m.mode, m.voxel_size = 'VOXEL', 0.018
    bpy.ops.object.modifier_apply(modifier='r')
    n = len(o.data.vertices)
    v = np.empty(n * 3, np.float32)
    o.data.vertices.foreach_get('co', v)
    v = v.reshape(-1, 3)
    up = np.clip(v[:, 2] / 0.075, 0, 1)
    x, y = v[:, 0], v[:, 1]
    v[:, 2] -= up * (0.028 * np.exp(-(x / 0.24) ** 2 - (y / 0.72) ** 2) + dent * np.exp(-((x + 0.03) / 0.17) ** 2 - ((y - 0.10) / 0.42) ** 2) + dent * 0.6 * np.exp(-(x / 0.12) ** 2 - ((y + 0.55) / 0.35) ** 2))
    v += noise3(v, 3, 9)[:, None] * 0.006
    v[:, 2] += TOP - 0.075
    o.data.vertices.foreach_set('co', v.ravel())
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    return o


def sheet(name, w, h, y0, z, fold=None, step=0.0125, crumple=0.02, seed=1, x0=0.0, turn=0.0):
    nx, ny = int(w / step) + 1, int(h / step) + 1
    gx, gy = np.meshgrid(np.linspace(-w / 2, w / 2, nx), np.linspace(-h / 2, h / 2, ny))
    p = np.stack([gx.ravel(), gy.ravel(), np.zeros(nx * ny)], 1)
    uv = p[:, :2].copy()
    if fold:  # folded back over itself along a slanting line
        a, d = fold
        nrm = np.array([math.sin(a), math.cos(a)])
        s = p[:, :2] @ nrm - d
        over = s > 0
        arc = np.minimum(s, 0.09)
        p[over, 2] = np.where(s[over] < 0.09, 0.028 * (1 - np.cos(arc[over] / 0.09 * math.pi)), 0.056)
        flat = np.where(s < 0.09, 0.028 * np.sin(arc / 0.09 * math.pi), -(s - 0.09))
        p[over, :2] += (flat - s)[over, None] * nrm
    p[:, 2] += noise3(np.c_[uv, uv[:, 0] * 0], seed, 9) * crumple + noise3(np.c_[uv, uv[:, 0] * 0], seed + 5, 28) * crumple * 0.5
    c, s_ = math.cos(turn), math.sin(turn)
    p[:, :2] = p[:, :2] @ np.array([[c, s_], [-s_, c]])
    p += np.array([x0, y0, z])
    f = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    o = mesh_ob(name, p, f)
    lay = o.data.uv_layers.new()
    for lp in o.data.loops:
        lay.data[lp.index].uv = uv[lp.vertex_index]
    return o


def settle(o, frames, mass, bend, gap, pressure=None, shrink=0.0):
    m = o.modifiers.new('cloth', 'CLOTH')
    s, c = m.settings, m.collision_settings
    s.quality, s.mass = 7, mass
    s.tension_stiffness = s.compression_stiffness = 18
    s.shear_stiffness, s.bending_stiffness = 6, bend
    s.air_damping = 1.5
    s.shrink_min = shrink
    if pressure:
        s.use_pressure, s.uniform_pressure_force = True, pressure
    c.collision_quality, c.distance_min = 4, gap
    c.use_self_collision, c.self_distance_min = True, gap
    c.friction = 18
    m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
    S.frame_start, S.frame_end = 1, frames
    for f in range(1, frames + 1):
        S.frame_set(f)
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = bpy.data.meshes.new_from_object(ev)
    o.modifiers.clear()
    o.data = me
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))


def hard(o, out=0.004):
    o.modifiers.new('c', 'COLLISION')
    o.collision.thickness_outer = out
    o.collision.cloth_friction = 25


def make(name, dent, pillow_at, blanket):
    old = set(bpy.data.objects)
    mt = mattress(dent)
    hard(mt)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, TOP - 0.18))
    rail = bpy.context.object
    rail.scale = (0.92, 1.96, 0.05)
    hard(rail)
    under = sheet('undersheet', 1.20, 2.06, 0.0, TOP + 0.03, crumple=0.012, seed=11)
    settle(under, 45, 0.18, 0.25, 0.003)
    hard(under, 0.003)
    # Pillow: a flat bag, blown up a little, dropped, and a head has been on it
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=56, y_subdivisions=36, size=1)
    pl = bpy.context.object
    pl.name = 'pillow'
    pl.scale = (0.64, 0.42, 1)
    bpy.ops.object.transform_apply(scale=True)
    so = pl.modifiers.new('s', 'SOLIDIFY')
    so.thickness, so.offset = 0.02, 0
    bpy.ops.object.modifier_apply(modifier='s')
    pl.location = (pillow_at[0], pillow_at[1], TOP + 0.09)
    pl.rotation_euler = (0, 0, pillow_at[2])
    bpy.ops.object.transform_apply(location=True, rotation=True)
    settle(pl, 42, 0.25, 0.6, 0.003, 1.9)
    v = np.empty(len(pl.data.vertices) * 3, np.float32)
    pl.data.vertices.foreach_get('co', v)
    v = v.reshape(-1, 3)
    d = np.exp(-((v[:, 0] - pillow_at[0]) / 0.13) ** 2 - ((v[:, 1] - pillow_at[1]) / 0.10) ** 2)
    v[:, 2] = np.where(v[:, 2] > TOP + 0.05, v[:, 2] - d * 0.035, v[:, 2])
    pl.data.vertices.foreach_set('co', v.ravel())
    hard(pl, 0.003)
    bl = sheet('blanket', **blanket)
    settle(bl, 60, 0.55, 1.6, 0.006)
    bpy.data.objects.remove(rail)
    col = bpy.data.collections.new('bedding ' + name)
    for o in set(bpy.data.objects) - old:
        o.modifiers.clear()
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    print('BAKED', name, [(o.name, len(o.data.vertices), tuple(round(x, 2) for x in o.dimensions)) for o in col.objects], flush=True)
    return col


bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
which = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['made', 'thrown', 'slept']
KIND = {
    'made': dict(dent=0.0, pillow_at=(0.01, 0.72, 0.03), blanket=dict(w=1.36, h=1.62, y0=-0.30, z=TOP + 0.05, crumple=0.022, seed=21)),
    'thrown': dict(dent=0.030, pillow_at=(-0.03, 0.70, -0.10), blanket=dict(w=1.40, h=1.75, y0=-0.24, z=TOP + 0.06, fold=(0.55, 0.12), crumple=0.040, seed=31, x0=0.04, turn=0.05)),
    'slept': dict(dent=0.060, pillow_at=(0.02, 0.70, 0.05), blanket=dict(w=1.38, h=1.60, y0=-0.32, z=TOP + 0.05, crumple=0.045, seed=41, turn=-0.03)),
}
cols = [make(k, **KIND[k]) for k in which]
out = os.path.join(HERE, 'bedding.blend' if len(which) == 3 else f'bedding_{which[0]}.blend')
bpy.data.libraries.write(out, set(cols), fake_user=True, compress=True)
print('SAVED', out, os.path.getsize(out) // 1024, 'KB')
