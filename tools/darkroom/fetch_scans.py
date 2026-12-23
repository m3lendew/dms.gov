"""Scanned real materials and objects for the photographs, from polyhaven.com (all CC0).

python tools/darkroom/fetch_scans.py          lists the files and the total size, downloads nothing
python tools/darkroom/fetch_scans.py --yes    downloads them into tools/darkroom/scanned

The scenes use whatever is in that folder. Without it they fall back to generated surfaces.
"""
import concurrent.futures as cf
import hashlib
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from scans import MATERIALS, PROPS, SKIES

OUT = os.path.join(HERE, 'scanned')
HEAD = {'User-Agent': 'archive-darkroom/1.0'}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=HEAD), timeout=90).read()


def listing(slug, kind):
    d = json.loads(get(f'https://api.polyhaven.com/files/{slug}'))
    if kind == 'material':
        names = {k.lower(): k for k in d}
        for ours, theirs in (('diff', ('diffuse', 'col_01', 'col_1', 'color')), ('rough', ('rough',)), ('disp', ('displacement',))):
            k = next((names[t] for t in theirs if t in names), None)
            if k:
                f = d[k]['2k']['jpg']
                yield f'{slug}/{ours}.jpg', f
    elif kind == 'sky':
        yield f'{slug}/{slug}.exr', d['hdri'][SKIES[slug]]['exr']
    else:
        k = PROPS[slug] if PROPS[slug] in d['blend'] else sorted(d['blend'])[0]
        f = d['blend'][k]['blend']
        yield f'{slug}/{slug}.blend', f
        for path, g in f.get('include', {}).items():
            yield f'{slug}/{path}', g


def fetch(item):
    path, f = item
    to = os.path.join(OUT, *path.split('/'))
    if os.path.exists(to) and os.path.getsize(to) == f['size']:
        return path, 'already here'
    data = get(f['url'])
    if f.get('md5') and hashlib.md5(data).hexdigest() != f['md5']:
        return path, 'DAMAGED, run this again'
    os.makedirs(os.path.dirname(to), exist_ok=True)
    open(to, 'wb').write(data)
    return path, 'ok'


want = [(s, 'material') for s in sorted({v[i] for v in MATERIALS.values() for i in (0, 3) if len(v) > i})] + [(s, 'prop') for s in PROPS] + [(s, 'sky') for s in SKIES]
files, missing = [], []
with cf.ThreadPoolExecutor(6) as ex:
    jobs = {ex.submit(lambda a: list(listing(*a)), w): w for w in want}
    for j in cf.as_completed(jobs):
        try:
            files += j.result()
        except Exception as e:
            missing.append(f'{jobs[j][0]} ({e})')
size = {}
for p, f in files:
    size[p.split('/')[0]] = size.get(p.split('/')[0], 0) + f['size']
for s, n in sorted(size.items()):
    print(f'{n / 1e6:8.1f} MB  {s}')
print(f'{sum(size.values()) / 1e6:8.1f} MB  in all, {len(files)} files, from polyhaven.com (CC0)')
for m in missing:
    print('NOT FOUND:', m)
if '--yes' in sys.argv:
    with cf.ThreadPoolExecutor(4) as ex:
        for p, r in ex.map(fetch, files):
            if r != 'ok':
                print(r, p)
    print('DONE')
