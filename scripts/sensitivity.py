"""Markdown table of the worst regions for a set of cases, at one snapshot.
usage: sensitivity.py <snap> <case>[:label] ..."""
import numpy as np, json, sys, os
g = json.load(open('/home/user/ccs/out/geom15.json'))
fl = np.load(os.environ.get('FLUID','/home/user/ccs/out/fluid15b.npy')); N = fl.shape
gidx = np.nonzero(fl.transpose(2, 1, 0).ravel())[0]
gi = np.stack([gidx % N[0], (gidx // N[0]) % N[1], gidx // (N[0] * N[1])], 1)
h = g['P'] / 1000.0; xc = np.array(g['LO']) / 1000.0 + (gi + 0.5) * h; V = h ** 3 * 1000.0
X, Y, Z = xc[:, 0] * 1e3, xc[:, 1] * 1e3, xc[:, 2] * 1e3
inner = np.load('/home/user/ccs/out/inner15.npy')[gi[:, 0], gi[:, 1], gi[:, 2]]
op = inner == 0
R = {k: inner == i + 1 for i, k in enumerate(g['inner_names'])}
inc = op & (X <= -215) & (Y < 540)
R['IncSide'] = inc
R['bay_FLO'] = op & (X <= -215) & (Y >= 540) & (Y < 1620)
R['bay_RX'] = op & (X <= -215) & (Y >= 1620) & (Y < 2700)
R['corridor'] = op & (X > -215)
COLS = ['IMAGER', 'RX', 'FLO', 'MW1', 'MW2', 'IncSide', 'bay_FLO', 'bay_RX', 'corridor']
snap = sys.argv[1]
print('| Case | ' + ' | '.join(COLS) + ' | litres < 300 |')
print('|---' * (len(COLS) + 2) + '|')
for a in sys.argv[2:]:
    c, _, lab = a.partition(':')
    p = np.load('/home/user/ccs/res/%s/results.npz' % c)['ppm_%s' % snap]
    cells = []
    for k in COLS:
        q = p[R[k]]
        cells.append('**%.0f**' % q.mean() if q.min() < 300 else '%.0f' % q.mean())
    print('| %s | %s | %.1f |' % (lab or c, ' | '.join(cells), (p < 300).sum() * V))
