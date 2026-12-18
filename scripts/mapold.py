"""Start a case on the new mesh from a converged field on the old mesh.

The two meshes differ only by the cells that the FLO front window opened, so the
mapping is exact: every old cell keeps its value, the new cells start at zero.
usage: mapold.py <source case/time> <target case> <old fluid.npy> <new fluid.npy>
"""
import sys, re, numpy as np
sys.path.insert(0, '/home/user/ccs/scripts')
from foamio import read_field

src, dst, oldf, newf = sys.argv[1:5]
a = np.load(oldf); b = np.load(newf)
N = a.shape
ia = np.nonzero(a.transpose(2, 1, 0).ravel())[0]
ib = np.nonzero(b.transpose(2, 1, 0).ravel())[0]
pos = -np.ones(a.size, np.int64); pos[ia] = np.arange(len(ia))
take = pos[ib]                                   # new cell -> old cell, -1 if new

for fld, ncomp in (('U', 3), ('p', 1), ('k', 1), ('omega', 1), ('nut', 1)):
    v, _ = read_field(f'{src}/{fld}', ncomp)
    out = np.zeros((len(ib), ncomp) if ncomp > 1 else (len(ib),), np.float64)
    ok = take >= 0
    out[ok] = v[take[ok]]
    # The cells the new opening added have no source value. k, omega and nut
    # must not start at zero: the turbulence model divides by omega.
    if fld in ('k', 'omega', 'nut'):
        out[~ok] = float(np.median(v))
    txt = open(f'{dst}/0/{fld}').read()
    head = txt[:txt.index('internalField')]
    tail = txt[txt.index('boundaryField'):]
    if ncomp == 3:
        body = '\n'.join('(%.6g %.6g %.6g)' % tuple(r) for r in out)
    else:
        body = '\n'.join('%.6g' % r for r in out)
    open(f'{dst}/0/{fld}', 'w').write(
        f'{head}internalField   nonuniform List<{"vector" if ncomp == 3 else "scalar"}>\n'
        f'{len(out)}\n(\n{body}\n)\n;\n\n{tail}')
    print(fld, 'mapped', ok.sum(), 'of', len(ib))
