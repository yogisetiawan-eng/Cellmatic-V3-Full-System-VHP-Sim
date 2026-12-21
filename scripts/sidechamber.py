"""Labelled drawing of the Incubator Side Chamber as the simulation sees it,
with the three candidate fan positions."""
import numpy as np, json, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
OUT = '/mnt/project-files/ccs10-separated/journal/figs'
g = json.load(open('/home/user/ccs/out/geom15.json')); P = g['P']; LO = np.array(g['LO'])
fl = np.load('/home/user/ccs/out/fluid15b.npy'); N = fl.shape
xs = LO[0] + (np.arange(N[0]) + .5) * P
ys = LO[1] + (np.arange(N[1]) + .5) * P
zs = LO[2] + (np.arange(N[2]) + .5) * P
POS = {'P1': ([-289, 319, 119, -244, 379, 179], (-1, 0), '#16a34a',
              'P1  middle of the mouth, blows in'),
       'P2': ([-599, 319, 119, -554, 379, 179], (1, 0), '#1d4ed8',
              'P2  back wall, blows out'),
       'P3': ([-289, 274, 119, -244, 334, 179], (-1, 0), '#b45309',
              'P3  mouth, pushed to one side')}
fig, ax = plt.subplots(1, 2, figsize=(14, 6.2), gridspec_kw={'width_ratios': [1.25, 1]})
# ---------- elevation through the middle of the pocket, y = 349 ----------
a = ax[0]
j = np.argmin(abs(ys - 349))
sl = fl[:, j, :]
i0, i1 = np.argmin(abs(xs + 700)), np.argmin(abs(xs + 120))
k0, k1 = np.argmin(abs(zs - 20)), np.argmin(abs(zs - 850))
a.imshow(sl[i0:i1, k0:k1].T, origin='lower', extent=[xs[i0], xs[i1], zs[k0], zs[k1]],
         cmap=matplotlib.colors.ListedColormap(['#9aa3ae', '#eef2f7']), interpolation='nearest', aspect='auto')
a.set_xlabel('x, depth (mm)      back  <-->  front, towards the STACK corridor')
a.set_ylabel('z, height (mm)')
a.set_title('Side view through the middle of the pocket (y = 349 mm)', fontsize=11)
a.set_xlim(-700, -120)
for z0, z1, lab, c in ((89, 208, 'BOTTOM shelf, 119 mm tall\nthe one that fails: 377 ppm', '#b91c1c'),
                       (238, 508, 'MIDDLE shelf, 270 mm\nalready 505 ppm', '#166534'),
                       (538, 778, 'TOP shelf, 240 mm\nalready 565 ppm', '#166534')):
    a.annotate(lab, (-215, (z0 + z1) / 2), (-200, (z0 + z1) / 2), ha='left', va='center',
               fontsize=9, color=c, annotation_clip=False)
for z in (208, 238, 508, 538):
    a.axhline(z, color='#55606e', lw=.7, ls='--')
a.annotate('shelf plate', (-650, 223), (-680, 300), fontsize=8, color='#55606e',
           arrowprops=dict(arrowstyle='->', color='#55606e'))
a.axvline(-228, color='#b91c1c', lw=1.2, ls=':')
a.annotate('the only opening is this front face.\nThe STACK corridor starts here;\nno fan position reaches it', (-228, 700), (-560, 660),
           fontsize=8.5, color='#b91c1c', arrowprops=dict(arrowstyle='->', color='#b91c1c'))
# ---------- plan of the bottom shelf ----------
b = ax[1]
k = np.argmin(abs(zs - 149))
sl2 = fl[:, :, k]
j0, j1 = np.argmin(abs(ys - 190)), np.argmin(abs(ys - 510))
b.imshow(sl2[i0:i1, j0:j1].T, origin='lower', extent=[xs[i0], xs[i1], ys[j0], ys[j1]],
         cmap=matplotlib.colors.ListedColormap(['#9aa3ae', '#eef2f7']), interpolation='nearest', aspect='auto')
b.set_xlabel('x, depth (mm)      back  <-->  front')
b.set_ylabel('y, along the cabinets (mm)')
b.set_title('Looking down on the BOTTOM shelf (z = 149 mm)', fontsize=11)
for a_, hz in ((a, 2), (b, 1)):
    for nm, (bx, u, col, lab) in POS.items():
        if hz == 2:
            if nm == 'P3': continue          # same x and z as P1, only the y differs - see the plan
            a_.add_patch(Rectangle((bx[0], bx[2]), bx[3] - bx[0], bx[5] - bx[2], fc=col, ec=col, alpha=.45, lw=2))
            a_.arrow((bx[0] + bx[3]) / 2, (bx[2] + bx[5]) / 2, u[0] * 85, 0, color=col, width=10,
                     head_width=34, head_length=30, length_includes_head=True, zorder=6)
            a_.text((bx[0] + bx[3]) / 2, bx[5] + 10, nm + (' / P3' if nm == 'P1' else ''),
                    ha='center', fontsize=9, color=col, weight='bold')
        else:
            a_.add_patch(Rectangle((bx[0], bx[1]), bx[3] - bx[0], bx[4] - bx[1], fc=col, ec=col, alpha=.35, lw=2))
            a_.arrow((bx[0] + bx[3]) / 2, (bx[1] + bx[4]) / 2, u[0] * 95, 0, color=col, width=11,
                     head_width=38, head_length=34, length_includes_head=True, zorder=6)
            a_.text((bx[0] + bx[3]) / 2, bx[1] - 26 if nm == 'P3' else bx[4] + 12, nm, ha='center', fontsize=9, color=col, weight='bold')
b.axvline(-228, color='#b91c1c', lw=1.2, ls=':')
b.text(-224, 480, 'pocket opening', color='#b91c1c', fontsize=8.5, rotation=90, va='top')
fig.text(0.5, 0.015,
         'Grey = solid, pale = air. Every fan position sits entirely inside the pocket; none of them reaches past the opening at x = -228 mm.\n'
         'P1 ' + '\u2014' + ' green, P2 ' + '\u2014' + ' blue, P3 ' + '\u2014' + ' orange. The arrow is the direction the air leaves the fan.\n'
         'Measured at 32 m\u00b3/h: P1 leaves 10.0 L of the machine under 300 ppm, P2 18.5 L, P3 7.7 L. All three clear the pocket itself; P3 is the best of them.',
         ha='center', va='bottom', fontsize=9)
fig.subplots_adjust(left=0.06, right=0.99, top=0.93, bottom=0.17, wspace=0.40)
plt.savefig(OUT + '/side_chamber.png', dpi=90, bbox_inches='tight'); plt.close()
print('ok')
