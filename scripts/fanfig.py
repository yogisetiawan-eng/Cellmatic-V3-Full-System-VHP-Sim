"""One figure that answers 'where is each fan and which way does it blow'.
Top panel: plan view (looking down). Bottom panel: elevation (looking from the front).
usage: fanfig.py <caseName> <outputName>"""
import numpy as np, json, sys, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import matplotlib.patheffects as pe
OUT = '/mnt/project-files/ccs10-separated/journal/figs'
g = json.load(open('/home/user/ccs/out/geom15.json')); P = g['P']; LO = np.array(g['LO'])
fl = np.load('/home/user/ccs/out/fluid15b.npy'); N = fl.shape
xs = LO[0] + (np.arange(N[0]) + .5) * P
ys = LO[1] + (np.arange(N[1]) + .5) * P
zs = LO[2] + (np.arange(N[2]) + .5) * P
NAME = {'corA': '1  corridor fan 1', 'corB': '2  corridor fan 2', 'bayF': '3  FLO bay fan',
        'bayR': '4  RX bay fan', 'rxF': '5  RX feed fan', 'incF': '6  side-chamber fan',
        'imgF': 'imager feed fan', 'floExhaust': 'FLO backpack fans (existing)',
        'MW1 fan': 'MW1 fan', 'MW2 fan': 'MW2 fan'}
EXIST = {'floExhaust', 'MW1 fan', 'MW2 fan'}
case, out = sys.argv[1], sys.argv[2]
cfg = json.load(open('/home/user/ccs/case/%s/config.json' % case))
fans = list(cfg.get('fans', []))
if cfg.get('floflow', 0) > 0:
    fans.append({'name': 'floExhaust', 'box': [-0.893, 0.920, -0.110, -0.863, 1.220, 0.190], 'U': [-1, 0, 0]})
for nm, y in (('MW1 fan', 1.783), ('MW2 fan', 1.970)):
    fans.append({'name': nm, 'box': [-0.629, y - .03, .51, -0.569, y + .03, .57], 'U': [1, 0, 0]})
fig, ax = plt.subplots(2, 1, figsize=(15, 11), gridspec_kw={'height_ratios': [1, 1.5]})
# ---------- plan view: y across, x up ----------
a = ax[0]
plan = fl.any(axis=2).astype(float)
a.imshow(plan, origin='lower', extent=[ys[0], ys[-1], xs[0], xs[-1]], aspect='auto',
         cmap=matplotlib.colors.ListedColormap(['#c9ccd1', '#e6eaf0']), interpolation='nearest')
a.set_ylabel('x, depth (mm)\nback  <->  front')
a.set_xlabel('y, along the cabinets (mm)')
a.set_title('Looking down on the machine. Fans that blow in depth or along the machine show their arrow here.', fontsize=11)
for yy in (520, 1600, 2660): a.axvline(yy, color='w', ls=':', lw=.9)
# ---------- elevation: y across, z up ----------
b = ax[1]
elev = fl.any(axis=0).astype(float)
b.imshow(elev.T, origin='lower', extent=[ys[0], ys[-1], zs[0], zs[-1]],
         cmap=matplotlib.colors.ListedColormap(['#c9ccd1', '#e6eaf0']), interpolation='nearest')
b.set_xlabel('y, along the cabinets (mm)'); b.set_ylabel('z, height (mm)')
b.set_title('Looking at the front of the machine. Arrows that go up, down or along show here.', fontsize=11)
for yy in (520, 1600, 2660): b.axvline(yy, color='w', ls=':', lw=.9)
for yy, lab in ((-15, 'cabinet 1'), (1060, 'cabinet 2'), (2130, 'cabinet 3'), (3200, 'cabinet 4')):
    b.text(yy, 1010, lab, color='#55606e', ha='center', fontsize=8)
def tag(axis, px, py, txt, col, dy):
    axis.annotate(txt, (px, py), (px, py + dy), ha='center', fontsize=8.5, color=col, weight='bold',
                  zorder=12, annotation_clip=False,
                  path_effects=[pe.withStroke(linewidth=2.4, foreground='white')])
for f in fans:
    col = '#1f5fa8' if f['name'] in EXIST else '#16a34a'
    bx = np.array(f['box']) * 1000; u = np.array(f['U'], float)
    cx, cy, cz = (bx[0] + bx[3]) / 2, (bx[1] + bx[4]) / 2, (bx[2] + bx[5]) / 2
    lab = NAME.get(f['name'], f['name'])
    # plan panel: x-y
    a.add_patch(Rectangle((cy - 70, cx - 22), 140, 44, fill=False, ec=col, lw=2, zorder=6))
    n = np.hypot(u[0], u[1])
    if n > .01:
        a.arrow(cy, cx, u[1] / n * 230, u[0] / n * 70, color=col, width=16, head_width=46,
                head_length=60, zorder=6, length_includes_head=True)
        tag(a, cy, cx, lab, col, 75 if u[0] <= 0 else -105)
    else:
        a.plot(cy, cx, marker='o', ms=9, mfc='none', mew=2.5, color=col, zorder=6)
        tag(a, cy, cx, lab, col, 75)
    # elevation panel: y-z
    b.add_patch(Rectangle((cy - 45, cz - 45), 90, 90, fill=False, ec=col, lw=2, zorder=6))
    n = np.hypot(u[1], u[2])
    if n > .01:
        b.arrow(cy, cz, u[1] / n * 230, u[2] / n * 230, color=col, width=14, zorder=6, length_includes_head=True)
        tag(b, cy, cz, lab, col, -290 if cz > 600 else 250)
    else:
        b.plot(cy, cz, marker='o', ms=10, mfc='none', mew=2.5, color=col, zorder=6)
        b.plot(cy, cz, marker='.', ms=5, color=col, zorder=7)
        tag(b, cy, cz, lab, col, -250 if f['name'] == 'MW2 fan' else 250)
fig.text(0.5, 0.012,
         'Green = a fan the proposal adds, blue = a fan the machine already has. The arrow is the direction the air leaves the fan.\n'
         'A circle means the fan blows straight into or out of that view, so look at the other panel for its direction.',
         ha='center', va='bottom', fontsize=9)
fig.subplots_adjust(left=0.07, right=0.99, top=0.95, bottom=0.10, hspace=0.28)
plt.savefig('%s/%s.png' % (OUT, out), dpi=85, bbox_inches='tight'); plt.close()
print('wrote', out)
