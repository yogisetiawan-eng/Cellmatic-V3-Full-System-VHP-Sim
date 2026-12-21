"""Carve a passive airflow deflector into the 15 mm voxel air mask.

The vane is a staircase approximation of a flat plate that runs from a point at
the pocket's upstream (high-y) edge, diagonally back into the bottom compartment
of the Incubator Side Chamber, so that the corridor's -y stream is turned into
the pocket instead of passing it.

usage: deflector.py <out.npy> <x_tip_mm> [--name V2]
   x_tip_mm = the x of the vane's leading edge.  -228 = flush with the pocket
   mouth (nothing enters the STACK corridor); -183 = a 45 mm lip in the corridor.
"""
import numpy as np, json, sys
g = json.load(open('/home/user/ccs/out/geom15.json')); P = g['P']; LO = np.array(g['LO'])
fl = np.load('/home/user/ccs/out/fluid15b.npy').copy()
out = sys.argv[1]; xtip = float(sys.argv[2])
XT, YT = xtip, 446.0            # leading edge, upstream corner of the mouth
XR, YR = -310.0, 380.0          # trailing edge, inside the bottom compartment
Z0, Z1 = 89.0, 208.0            # the bottom compartment only
xs = LO[0] + (np.arange(fl.shape[0]) + .5) * P
ys = LO[1] + (np.arange(fl.shape[1]) + .5) * P
zs = LO[2] + (np.arange(fl.shape[2]) + .5) * P
n = 0
for i, x in enumerate(xs):
    if not (min(XT, XR) - P <= x <= max(XT, XR) + P): continue
    t = (x - XT) / (XR - XT)
    yv = YT + t * (YR - YT)
    for j, y in enumerate(ys):
        if abs(y - yv) > P * 0.75: continue
        for k, z in enumerate(zs):
            if Z0 <= z <= Z1 and fl[i, j, k]:
                fl[i, j, k] = False; n += 1
np.save(out, fl)
print('vane cells removed', n, '-> air cells', int(fl.sum()))
