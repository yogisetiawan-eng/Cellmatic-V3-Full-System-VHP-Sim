"""Per-shelf statistics for the Incubator Side Chamber, plus every region, for a list of result dirs.
usage: incshelf.py <case> [<case> ...]"""
import numpy as np, json, sys, os
g = json.load(open('/home/user/ccs/out/geom15.json'))
fl = np.load(os.environ.get('FLUID','/home/user/ccs/out/fluid15b.npy')); N = fl.shape
gidx = np.nonzero(fl.transpose(2, 1, 0).ravel())[0]
gi = np.stack([gidx % N[0], (gidx // N[0]) % N[1], gidx // (N[0] * N[1])], 1)
h = g['P'] / 1000.0; xc = np.array(g['LO']) / 1000.0 + (gi + 0.5) * h
V = h ** 3 * 1000.0
X, Y, Z = xc[:, 0] * 1e3, xc[:, 1] * 1e3, xc[:, 2] * 1e3
inner = np.load('/home/user/ccs/out/inner15.npy')[gi[:, 0], gi[:, 1], gi[:, 2]]
op = inner == 0
REG = {}
for i, k in enumerate(g['inner_names']): REG[k] = inner == i + 1
cor = op & (X > -215)
for k, (a, b) in {'cor1': (-1e9, 520), 'cor2': (520, 1600), 'cor3': (1600, 2660), 'cor4': (2660, 1e9)}.items():
    REG[k] = cor & (Y >= a) & (Y < b)
REG['bayFLO'] = op & (X <= -215) & (Y >= 540) & (Y < 1620)
REG['bayRX'] = op & (X <= -215) & (Y >= 1620) & (Y < 2700)
inc = op & (X <= -215) & (Y < 540)
REG['IncSide'] = inc
REG['Inc_bottom'] = inc & (Z < 209)
REG['Inc_middle'] = inc & (Z >= 239) & (Z < 509)
REG['Inc_top'] = inc & (Z >= 539)
REG['Inc_bot_back'] = inc & (Z < 209) & (X < -510)
REG['plenumT'] = op & (Z > 880); REG['plenumB'] = op & (Z < -970)
REG['open'] = op
ORDER = ['IMAGER', 'RX', 'FLO', 'MW1', 'MW2', 'IncSide', 'Inc_bottom', 'Inc_bot_back',
         'Inc_middle', 'Inc_top', 'bayFLO', 'bayRX', 'cor1', 'cor2', 'cor3', 'cor4',
         'plenumT', 'plenumB', 'open']
for c in sys.argv[1:]:
    z = np.load('/home/user/ccs/res/%s/results.npz' % c)
    snap = sorted(int(k[4:]) for k in z.files if k.startswith('ppm_'))[-1]
    p = z['ppm_%d' % snap]
    print('== %s  t=%d s' % (c, snap))
    for k in ORDER:
        m = REG[k]
        if not m.any(): continue
        q = p[m]
        print('   %-13s mean %5.0f  min %5.0f  p5 %5.0f  below300 %5.1f%%  short %5.2f L'
              % (k, q.mean(), q.min(), np.percentile(q, 5), 100.0 * (q < 300).mean(), (q < 300).sum() * V))
