#!/usr/bin/env python3
"""Export the 3D viewer's data: a 30 mm grid of H2O2 ppm and air speed per experiment.

Usage: python scripts/export_web.py OUTDIR
Writes OUTDIR/grid.json, OUTDIR/air.bin.gz and, per case, OUTDIR/<case>_ppm.bin.gz and
OUTDIR/<case>_spd.bin.gz -- all uint8 volumes in i-fastest order, gzipped (the web
viewer unpacks them; GitHub Pages does not compress .bin files itself).
"""
import gzip
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, '/home/user/ccs/scripts')
from foamio import read_field

OUT = sys.argv[1]
SNAP = 1800
PPM_MAX = 600.0           # ppm at 255
SPD_LO, SPD_HI = 1.0, 1000.0   # mm/s, log scale

g = json.load(open('out/geom15.json'))
P = g['P']
LO = np.array(g['LO'])
MESHES = {'a': 'out/fluid15.npy', 'b': 'out/fluid15b.npy', 'V1': 'out/fluid15_V1.npy', 'V3': 'out/fluid15_V3.npy'}
fl = np.load(MESHES['b'])          # the newer mask is a superset; use it for the scene
N = fl.shape


def grid_index(path):
    a = np.load(path)
    idx = np.nonzero(a.transpose(2, 1, 0).ravel())[0]
    return np.stack([idx % N[0], (idx // N[0]) % N[1], idx // (N[0] * N[1])], 1)


GI = {k: grid_index(v) for k, v in MESHES.items()}
gi = GI['b']

# Pad to even sizes so that a 2x2x2 block mean halves the grid exactly.
Np = tuple(n + (n % 2) for n in N)
N2 = tuple(n // 2 for n in Np)


def blocks(vol):
    """2x2x2 block view of a padded volume."""
    pad = np.full(Np, np.nan, np.float32)
    pad[:N[0], :N[1], :N[2]] = vol
    return pad.reshape(N2[0], 2, N2[1], 2, N2[2], 2)


def scatter(values, g_i=None):
    g_i = gi if g_i is None else g_i
    v = np.full(N, np.nan, np.float32)
    v[g_i[:, 0], g_i[:, 1], g_i[:, 2]] = values
    return v


def coarse_mean(vol):
    b = blocks(vol)
    with np.errstate(invalid='ignore'):
        return np.nanmean(b, axis=(1, 3, 5))


def save(vol, path):
    """One uint8 volume, i-fastest, gzipped with a fixed timestamp."""
    raw = vol.transpose(2, 1, 0).ravel().tobytes()
    with open(path, 'wb') as fh, gzip.GzipFile(fileobj=fh, mode='wb', mtime=0) as gz:
        gz.write(raw)


air = coarse_mean(scatter(np.ones(len(gi), np.float32)))
airmask = np.nan_to_num(air, nan=0.0)
save(np.round(airmask * 255).astype(np.uint8), f'{OUT}/air.bin.gz')

cases = json.load(open('scripts/experiments.json'))
meta = {'N': list(N2), 'P': P * 2, 'LO': LO.tolist(), 'ppmMax': PPM_MAX,
        'spdLo': SPD_LO, 'spdHi': SPD_HI, 'snap': SNAP, 'cases': []}

for c in cases:
    if not pathlib.Path(f"res/{c['case']}/results.npz").exists():
        print('skip', c['case']); continue  # SKIP_MISSING
    name = c['case']
    gc = GI[c.get('mesh', 'a')]
    ppm = np.load(f'res/{name}/results.npz')[f"ppm_{c.get('snap', SNAP)}"]
    v = coarse_mean(scatter(ppm, gc))
    q = np.clip(np.nan_to_num(v) / PPM_MAX, 0, 1) * 255
    save(q.round().astype(np.uint8), f'{OUT}/{name}_ppm.bin.gz')

    flow = c.get('flow', name)
    tdir = max((d for d in pathlib.Path(f'case/{flow}').iterdir()
                if d.is_dir() and d.name.replace('.', '').isdigit()),
               key=lambda d: float(d.name))
    U, _ = read_field(f'{tdir}/U', 3)
    spd = np.linalg.norm(U, axis=1) * 1000.0          # mm/s
    s = coarse_mean(scatter(spd.astype(np.float32), gc))
    ls = (np.log10(np.clip(np.nan_to_num(s), SPD_LO, SPD_HI)) - np.log10(SPD_LO))
    ls = ls / (np.log10(SPD_HI) - np.log10(SPD_LO)) * 255
    save(ls.round().astype(np.uint8), f'{OUT}/{name}_spd.bin.gz')

    entry = {'case': name, 'label': c['label'], 'note': c['note']}
    if c.get('anim'):
        z = np.load(f'res/{name}/results.npz')
        times = sorted(int(k[4:]) for k in z.files if k.startswith('ppm_'))
        for t in times:
            vt = coarse_mean(scatter(z['ppm_%d' % t], gc))
            save((np.clip(np.nan_to_num(vt) / PPM_MAX, 0, 1) * 255).round().astype(np.uint8),
                 f'{OUT}/{name}_ppm_{t}.bin.gz')
        entry['times'] = times
        VEL_MAX = 1500.0            # mm/s at the ends of the stored range
        comp = [np.nan_to_num(coarse_mean(scatter((U[:, ax] * 1000.0).astype(np.float32), gc)))
                for ax in range(3)]
        vel = np.stack([np.clip(cv / VEL_MAX, -1, 1) * 127 + 128 for cv in comp], -1)
        raw = vel.round().astype(np.uint8).transpose(2, 1, 0, 3).ravel().tobytes()
        with open(f'{OUT}/{name}_vel.bin.gz', 'wb') as fh, \
                gzip.GzipFile(fileobj=fh, mode='wb', mtime=0) as gz:
            gz.write(raw)
        entry['velMax'] = VEL_MAX
    # the rise of each named region over the cycle, for the chart beside the view
    try:
        H = json.load(open(f'res/{name}/history.json'))['hist']
        keys = list(H[0]['reg'])
        entry['curve'] = {'t': [int(round(h['t'])) for h in H],
                          'reg': {k: [int(round(h['reg'][k])) for h in H] for k in keys},
                          'min': {k: [int(round(h['regmin'][k])) for h in H] for k in keys}
                                 if 'regmin' in H[0] else None}
    except Exception as e:
        print('  no curve for', name, e)
    meta['cases'].append(entry)
    print(name, 'ppm max', np.nanmax(v).round(1), 'speed max', np.nanmax(s).round(1))

json.dump(meta, open(f'{OUT}/grid.json', 'w'), indent=1)
print('grid', N2, 'written to', OUT)

# ---------------------------------------------------------------- scene data
import re

PORTS = json.load(open('case/mesh4/ports.json'))
PORTS.update(json.load(open('case/mesh_RF/ports.json')))   # the two roof ports of 6.12
XOVER = {'IMG_in': -881.0, 'FLO_in': -911.0}   # ports that open on an interior wall
HI = LO + np.array(N) * P
port_xyz = {}
for k, (ax, a, z) in PORTS.items():
    if ax == 'x':
        port_xyz[k] = [XOVER.get(k, LO[0]), a, z]
    elif ax == 'y-':
        port_xyz[k] = [a, LO[1], z]
    elif ax == 'z+':
        port_xyz[k] = [0.0, a, 1071.0]
    else:
        port_xyz[k] = [a, HI[1], z]

inner = np.load('out/inner15.npy')
names = g['inner_names']
boxes = {}
for lab, nm in enumerate(names, 1):
    w = np.argwhere(inner == lab)
    if len(w):
        boxes[nm] = [*(LO + w.min(0) * P), *(LO + (w.max(0) + 1) * P)]
boxes['Incubator Side Chamber'] = [-604, 274, 89, -229, 424, 779]
boxes['RX blind slot'] = [-956, 1620, -414, -626, 1680, 171]

fl15 = fl  # 15 mm air mask, for counting the cells a fan zone actually contains
xs15 = LO[0] + (np.arange(N[0]) + .5) * P
ys15 = LO[1] + (np.arange(N[1]) + .5) * P
zs15 = LO[2] + (np.arange(N[2]) + .5) * P

MW_Q = 16.0          # m3/h, the media-warmer rear fans that are already in the machine
FAN_LABEL = {
    'corA': ('Corridor fan 1', '150 mm'), 'corB': ('Corridor fan 2', '150 mm'),
    'bayF': ('FLO bay fan', '150 mm'), 'bayR': ('RX bay fan', '150 mm'),
    'floF': ('FLO feed fan', '60 mm'), 'rxF': ('RX feed fan', '60 mm'),
    'imgF': ('Imager feed fan', '60 mm'), 'slotF': ('Blind-slot fan', '60 mm'),
    'incF': ('Side-chamber fan', '60 mm'),
}


def fan_cells(box):
    bx = [v * 1000 for v in box]
    sel = (np.ix_((xs15 >= bx[0]) & (xs15 <= bx[3]),
                  (ys15 >= bx[1]) & (ys15 <= bx[4]),
                  (zs15 >= bx[2]) & (zs15 <= bx[5])))
    return int(fl15[sel].sum())


for entry in meta['cases']:
    name = entry['case']
    flow = next(c.get('flow', c['case']) for c in cases if c['case'] == name)
    cfg = json.load(open(f'case/{flow}/config.json'))
    entry['units'] = [{'supply': u[0], 'return': u[1], 'Q_m3h': round(u[2] * 3600, 1)}
                      for u in cfg['units']]
    speeds = {n: np.linalg.norm([float(x) for x in v.split()])
              for n, v in re.findall(
                  r'(\w+) \{ type vectorFixedValueConstraint.*?U \(([^)]*)\)',
                  open(f'case/{flow}/system/fvOptions').read())}
    fans = []
    if cfg.get('mwfan', MW_Q) > 0:                 # fans the machine already has
        for k, nm in (('MW1_fan', 'MW1 rear fan'), ('MW2_fan', 'MW2 rear fan')):
            o = g['openings'][k]
            area = (o[3] - o[2]) * (o[5] - o[4]) * 1e-6
            fans.append({'name': k, 'label': nm, 'size': '60 mm', 'existing': True,
                         'centre': [round((o[0] + o[1]) / 2, 1), round((o[2] + o[3]) / 2, 1),
                                    round((o[4] + o[5]) / 2, 1)],
                         'dir': [1, 0, 0], 'speed': round(cfg.get('mwfan', MW_Q) / 3600 / area, 2),
                         'Q_m3h': cfg.get('mwfan', MW_Q), 'cells': 16})
    if cfg.get('floflow', 0) > 0:        # the FLO's own fan and the air it pulls in
        q = cfg['floflow']
        fans.append({'name': 'floExhaust', 'label': 'FLO exhaust to the backpack HEPA',
                     'size': '60 mm', 'existing': True, 'centre': [-878.0, 1070.0, 40.0],
                     'dir': [-1, 0, 0], 'speed': round(q / 3600 / 0.09, 2), 'Q_m3h': q,
                     'cells': 1323})
        fans.append({'name': 'floIntake', 'label': 'air drawn into the FLO front window',
                     'size': '150 mm', 'existing': True, 'centre': [-664.0, 1170.0, -80.0],
                     'dir': [-1, 0, 0], 'speed': 0.0, 'Q_m3h': q, 'cells': 1200})
    for f in cfg.get('fans', []):
        b = f['box']
        u = np.array(f['U'], float)
        d = u / (np.linalg.norm(u) or 1)
        spd = float(speeds.get(f['name'], np.linalg.norm(u)))
        face = [(b[3] - b[0]), (b[4] - b[1]), (b[5] - b[2])]
        area = np.prod([s for ax, s in enumerate(face) if ax != int(np.argmax(abs(d)))])
        lab, size = FAN_LABEL.get(f['name'], (f['name'], ''))
        fans.append({'name': f['name'], 'label': lab, 'size': size, 'existing': False,
                     'centre': [round((b[i] + b[i + 3]) * 500, 1) for i in range(3)],
                     'dir': [round(v, 3) for v in d], 'speed': round(spd, 2),
                     'Q_m3h': round(abs(spd) * area * 3600, 1), 'cells': fan_cells(b)})
    entry['fans'] = fans

meta['ports'] = {k: [round(v, 1) for v in xyz] for k, xyz in port_xyz.items()}
meta['boxes'] = {k: [round(v, 1) for v in b] for k, b in boxes.items()}
meta['bounds'] = [*LO.round(1).tolist(), *HI.round(1).tolist()]
json.dump(meta, open(f'{OUT}/grid.json', 'w'), indent=1)
print('scene data written')
