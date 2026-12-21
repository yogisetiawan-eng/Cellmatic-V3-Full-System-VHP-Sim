"""Litres of chamber air still below 300 ppm at a snapshot, per case, split by region.
Uses the same cell ordering and region definitions as scripts/vhp_ccs.py."""
import numpy as np, json, sys, os
g = json.load(open('/home/user/ccs/out/geom15.json'))
def mapping(mesh='b'):
    fl = np.load(os.environ.get('FLUID','/home/user/ccs/out/fluid15%s.npy' % ('b' if mesh == 'b' else '')))
    N = fl.shape
    gidx = np.nonzero(fl.transpose(2, 1, 0).ravel())[0]
    gi = np.stack([gidx % N[0], (gidx // N[0]) % N[1], gidx // (N[0] * N[1])], 1)
    inner = np.load('/home/user/ccs/out/inner15.npy')[gi[:, 0], gi[:, 1], gi[:, 2]]
    V = (g['P'] / 1000.0) ** 3 * 1000.0          # litres per cell
    return inner, V
def short(case, snap='1800', mesh='b'):
    inner, V = mapping(mesh)
    p = np.load('/home/user/ccs/res/%s/results.npz' % case)['ppm_%s' % snap]
    lo = p < 300.0
    parts = {n: (lo & (inner == i + 1)).sum() * V for i, n in enumerate(g['inner_names'])}
    parts['open'] = (lo & (inner == 0)).sum() * V
    return lo.sum() * V, parts
if __name__ == '__main__':
    for c in sys.argv[1:]:
        t, p = short(c)
        print('%-7s %8.1f L  ' % (c, t) + '  '.join('%s %.1f' % (k, v) for k, v in sorted(p.items(), key=lambda x: -x[1]) if v > 0.2))
