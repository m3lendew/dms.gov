"""Builds the people in the photographs and saves them, finished, in people.blend.

Only needed if somebody is to be changed: the pictures use the saved file.
Needs the MPFB add-on (extensions.blender.org) with these packs from makehumancommunity.org, all CC0:
MakeHuman system assets, Skins 02, Suits 01, Eyebrows 01.

blender -b -P tools/darkroom/bake_people.py -- people.blend [name,name]
"""
import importlib
import math
import os
import sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

HS = importlib.import_module('bl_ext.user_default.mpfb.services.humanservice').HumanService
out, *rest = sys.argv[sys.argv.index('--') + 1:]
only = rest[0].split(',') if rest else None

M = lambda **k: dict(dict(gender=1.0, age=0.60, muscle=0.52, weight=0.50, proportions=0.55, height=0.56, cupsize=0.5, firmness=0.5, race=dict(asian=0.0, caucasian=1.0, african=0.0)), **k)
C = lambda n: f'{n}/{n}.mhclo'
PEOPLE = {
    # The opening: worn, ordinary, and a little too thin in the face
    'watcher': dict(look=M(age=0.70, weight=0.36, height=0.62), skin='middleage_caucasian_male', hair='short04', brows='mindfront_eyebrows_05', clothes=['toigo_male_suit_3', 'shoes02'],
                    face={'head/head-age-incr': 0.3, 'cheek/l-cheek-volume-decr': 0.7, 'cheek/r-cheek-volume-decr': 0.7, 'cheek/l-cheek-bones-incr': 0.4, 'cheek/r-cheek-bones-incr': 0.4, 'eyes/l-eye-scale-incr': 0.15, 'eyes/r-eye-scale-incr': 0.15, 'mouth/mouth-scale-horiz-incr': 0.25, 'chin/chin-width-decr': 0.3}, pose='stand', dye=(0.18, 0.62)),
    'orderly': dict(look=M(age=0.5, height=0.55, race=dict(asian=0.0, caucasian=0.35, african=0.65)), skin='young_african_male', hair='short04', brows='eyebrow002', clothes=['male_casualsuit01', 'shoes03'], face={}, pose='walk', hue=(0.008, 0.006, 0.005), hairval=0.2, dye=(0.45, 0.75)),
    'second': dict(look=M(age=0.5, height=0.55, race=dict(asian=0.0, caucasian=0.35, african=0.65)), skin='young_african_male', hair='short04', brows='eyebrow002', clothes=['male_casualsuit01', 'shoes03'], face={}, pose='stand', hue=(0.008, 0.006, 0.005), hairval=0.2, dye=(0.45, 0.75)),
    'doorway': dict(look=M(age=0.55, weight=0.6, height=0.60), skin='middleage_caucasian_male', hair='short01', brows='eyebrow004', clothes=['male_casualsuit05', 'shoes04'], face={}, pose='stand', dye=(0.6, 0.8)),
    'subject': dict(look=M(gender=0.0, age=0.52, weight=0.45, height=0.50), skin='young_caucasian_female', hair='bob01', brows='eyebrow006', clothes=['toigo_female_double-breasted_suit', 'shoes04'], face={}, pose='stand', dye=(0.4, 0.8)),
    'clerk': dict(look=M(age=0.66, weight=0.55, height=0.52), skin='old_caucasian_male', hair='short04', brows='eyebrow008', clothes=['toigo_male_suit_tie_and_jacket', 'shoes04'], face={}, pose='stand', hue=(0.20, 0.19, 0.17), hairval=0.9, dye=(0.5, 0.8)),
}


def turn(rig, bone, axis, deg):
    """Turns a bone about an axis of the room, on both sides if the name ends in '*' (mirrored)."""
    if bone.endswith('*'):
        turn(rig, bone[:-1] + '.L', axis, deg)
        a = Vector(axis)
        return turn(rig, bone[:-1] + '.R', (a.x, -a.y, -a.z), deg)
    pb = rig.pose.bones[bone]
    bpy.context.view_layer.update()
    m = pb.matrix.copy()
    r = Matrix.Rotation(math.radians(deg), 4, Vector(axis))
    pb.matrix = Matrix.Translation(m.translation) @ r @ Matrix.Translation(-m.translation) @ m
    bpy.context.view_layer.update()


def pose(rig, kind):
    # MakeHuman stands with its arms held out. +X is the left side, -Y is forward.
    turn(rig, 'clavicle*', (0, 1, 0), 4)
    turn(rig, 'upperarm01*', (0, 1, 0), 34)
    turn(rig, 'upperarm02*', (0, 1, 0), 5)
    turn(rig, 'lowerarm01*', (0, 1, 0), -8)
    turn(rig, 'lowerarm01*', (1, 0, 0), 20)
    turn(rig, 'wrist*', (0, 1, 0), 4)
    for f in range(2, 6):
        for j, d in ((1, 12), (2, 20), (3, 12)):
            turn(rig, f'finger{f}-{j}*', (0, 1, 0), d + f * 1.5)
    turn(rig, 'upperleg01*', (0, 1, 0), 3)
    if kind == 'walk':
        turn(rig, 'upperleg01.L', (1, 0, 0), -24)
        turn(rig, 'lowerleg01.L', (1, 0, 0), 8)
        turn(rig, 'upperleg01.R', (1, 0, 0), 17)
        turn(rig, 'lowerleg01.R', (1, 0, 0), 26)
        turn(rig, 'foot.R', (1, 0, 0), 14)
        turn(rig, 'upperarm01.L', (1, 0, 0), 20)
        turn(rig, 'upperarm01.R', (1, 0, 0), -20)
        turn(rig, 'lowerarm01.R', (1, 0, 0), -14)
        turn(rig, 'spine03', (0, 0, 1), 4)


def strands(o, count, colour, name):
    """Hair by hair, over the hair shape, so that its outline is not smooth."""
    rs = np.random.default_rng(5)
    me = o.data
    me.calc_loop_triangles()
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    tri = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get('vertices', tri)
    tri = tri.reshape(-1, 3)
    a, b, c = co[tri[:, 0]], co[tri[:, 1]], co[tri[:, 2]]
    nr = np.cross(b - a, c - a)
    ar = np.linalg.norm(nr, axis=1)
    mid = (co.min(0) + co.max(0)) / 2
    nr = nr / (ar[:, None] + 1e-12)
    face_c = (a + b + c) / 3
    nr *= np.sign(((face_c - mid) * nr).sum(1))[:, None]
    out_ = ((face_c - mid) * nr).sum(1) > 0.02  # the outer surface only
    pr = ar * out_
    k = rs.choice(len(tri), count, p=pr / pr.sum())
    u, v = rs.random((2, count))
    f = u + v > 1
    u[f], v[f] = 1 - u[f], 1 - v[f]
    p = a[k] + (b[k] - a[k]) * u[:, None] + (c[k] - a[k]) * v[:, None]
    n = nr[k]
    crown = np.array([mid[0] + 0.01, mid[1] + (co[:, 1].max() - mid[1]) * 0.45, co[:, 2].max()], np.float32)
    d = p - crown
    d /= np.linalg.norm(d, axis=1)[:, None] + 1e-6
    d += np.array([0, 0, -0.35])
    clump = np.floor(p * 85)
    h = np.abs(np.sin(clump @ np.array([12.9898, 78.233, 37.719])) * 43758.5453) % 1
    d += (np.stack([h, (h * 7.3) % 1, (h * 13.7) % 1], 1) - 0.5) * 0.55 + rs.normal(0, 0.10, d.shape)
    d -= n * (d * n).sum(1)[:, None]
    d /= np.linalg.norm(d, axis=1)[:, None] + 1e-6
    ln = rs.uniform(0.014, 0.036, count)[:, None]
    lift = rs.uniform(0.0005, 0.0035, count)[:, None]
    q = [p, p + d * ln * 0.35 + n * lift, p + d * ln * 0.7 + n * lift * 1.1, p + d * ln + n * lift * 0.5]
    w = np.cross(d, n) * 0.00016
    V = np.concatenate([q[0] - w, q[0] + w, q[1] - w, q[1] + w, q[2] - w * 0.8, q[2] + w * 0.8, q[3]], 0)
    i = np.arange(count)
    g = lambda j: j * count + i
    F = np.concatenate([np.stack([g(0), g(1), g(3), g(2)], 1), np.stack([g(2), g(3), g(5), g(4)], 1)], 0).tolist() + np.stack([g(4), g(5), g(6)], 1).tolist()
    hm = bpy.data.meshes.new(name)
    hm.from_pydata(V.tolist(), [], F)
    hm.polygons.foreach_set('use_smooth', [True] * len(F))
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b_ = m.node_tree.nodes['Principled BSDF']
    b_.inputs['Base Color'].default_value = (*colour, 1)
    b_.inputs['Roughness'].default_value = 0.42
    hm.materials.append(m)
    return bpy.data.objects.new(name, hm)


def dull(o, sat, val):
    """Takes the colour out of new clothes."""
    for m in o.data.materials:
        nt = m.node_tree
        for t in [n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.outputs[0].links]:
            for l in list(t.outputs[0].links):
                if l.to_socket.type == 'RGBA' and l.to_node.type != 'NORMAL_MAP':
                    hs = nt.nodes.new('ShaderNodeHueSaturation')
                    hs.inputs['Saturation'].default_value, hs.inputs['Value'].default_value = sat, val
                    to = l.to_socket
                    nt.links.remove(l)
                    nt.links.new(t.outputs[0], hs.inputs['Color'])
                    nt.links.new(hs.outputs[0], to)


def build(name, d):
    info = dict(name=name, phenotype=d['look'], rig='default_no_toes', eyes=C('high-poly'), eyebrows=C(d['brows']), eyelashes=C('eyelashes02'), teeth=C('teeth_base'), tongue=C('tongue01'), hair=C(d['hair']), proxy='',
                targets=[dict(target=k.split('/')[-1], value=v) for k, v in d['face'].items()], clothes=[C(c) for c in d['clothes']], skin_mhmat=f"{d['skin']}/{d['skin']}.mhmat", skin_material_type='ENHANCED_SSS',
                skin_material_settings={}, eyes_material_type='MAKESKIN', eyes_material_settings={}, alternative_materials={}, color_adjustments={}, clothes_material_type='MAKESKIN')
    st = HS.get_default_deserialization_settings()
    st['subdiv_levels'] = 1
    before = set(bpy.data.objects)
    HS.deserialize_from_dict(info, st)
    new = [o for o in bpy.data.objects if o not in before]
    rig = next(o for o in new if o.type == 'ARMATURE')
    pose(rig, d['pose'])
    for o in new:
        for m in o.modifiers:
            if m.type == 'SUBSURF':
                m.levels = m.render_levels
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    done = []
    for o in new:
        if o.type != 'MESH':
            continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
        me.transform(o.matrix_world)
        n = bpy.data.objects.new(f'{name}:{o.name.split(".", 1)[-1]}', me)
        done.append(n)
    low = min(min(v.co.z for v in o.data.vertices) for o in done)
    top = max(max(v.co.z for v in o.data.vertices) for o in done)
    for o in done:
        o.data.transform(Matrix.Translation((0, 0, -low)))
        o['height'] = top - low
        print('PART', o.name, len(o.data.vertices), [m.name for m in o.data.materials if m])
    for o in list(done):
        kind = o.name.split(':')[1]
        if kind == d['hair']:
            done.append(strands(o, 30000 if name == 'watcher' else 9000, d.get('hue', (0.045, 0.032, 0.022)), name + ':strands'))
            dull(o, 0.7, d.get('hairval', 0.45))
        elif kind + '/' in ' '.join(C(c) for c in d['clothes']) and 'dye' in d:
            dull(o, *d['dye'])
    for o in done:
        o['height'] = top - low
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
    return done


def walk(nt):
    for n in nt.nodes:
        yield n
        if n.type == 'GROUP' and n.node_tree:
            yield from walk(n.node_tree)


# The add-on must stay loaded, so the scene is emptied by hand
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
keep = set()
for name, d in PEOPLE.items():
    if not only or name in only:
        c = bpy.data.collections.new('person ' + name)
        for o in build(name, d):
            c.objects.link(o)
        keep.add(c)
import tempfile
used = {n.image: c.name for c in keep for o in c.objects for m in o.data.materials if m for n in walk(m.node_tree) if n.type == 'TEX_IMAGE' and n.image}
for i, (im, owner) in enumerate(used.items()):
    if not max(im.size):
        continue
    top = 2048 if owner == 'person watcher' else 1024
    if max(im.size) > top:
        k = top / max(im.size)
        im.scale(int(im.size[0] * k), int(im.size[1] * k))
    px = np.empty(im.size[0] * im.size[1] * im.channels, np.float32)
    im.pixels.foreach_get(px)
    solid = im.channels < 4 or px[3::4].min() > 0.98
    im.file_format = 'JPEG' if solid else 'PNG'
    f = os.path.join(tempfile.gettempdir(), f'dms_people_{os.getpid()}_{i}.' + ('jpg' if solid else 'png'))
    im.filepath_raw = f
    im.save(**({'quality': 90} if solid else {}))
    im.source = 'FILE'
    im.reload()
    im.pack()
    os.remove(f)
bpy.data.libraries.write(out, keep, fake_user=True, compress=True)
print('SAVED', out, os.path.getsize(out) // 1024, 'KB')
