"""Put the auto loadport tower into the Incubator Side Chamber as a solid.
usage: tower.py <out.npy> <A|B>
Tower 304 (x) x 146 (y) x 430 (z), centred across the chamber's width, standing
on its floor.  A = hard against the closed door (back); B = set forward.
"""
import numpy as np, json, sys
from scipy import ndimage
g=json.load(open('/home/user/ccs/out/geom15.json')); P=g['P']; LO=np.array(g['LO'])
fl=np.load('/home/user/ccs/out/fluid15_OP.npy').copy()     # the chamber with no shelves
out, which = sys.argv[1], sys.argv[2]
CX0,CX1,CY0,CY1,CZ0 = -603.,-228.,251.,446.,89.
TD,TW,TH = 304.,146.,430.
x0 = CX0 if which=='A' else CX1-TD
y0 = CY0+(CY1-CY0-TW)/2
b = (x0,x0+TD,y0,y0+TW,CZ0,CZ0+TH)
xs=LO[0]+(np.arange(fl.shape[0])+.5)*P; ys=LO[1]+(np.arange(fl.shape[1])+.5)*P; zs=LO[2]+(np.arange(fl.shape[2])+.5)*P
m=((xs[:,None,None]>=b[0])&(xs[:,None,None]<b[1])&(ys[None,:,None]>=b[2])&(ys[None,:,None]<b[3])
   &(zs[None,None,:]>=b[4])&(zs[None,None,:]<b[5]))
n=int((fl&m).sum()); fl[m]=False
np.save(out,fl)
lab,k=ndimage.label(fl); sz=np.bincount(lab.ravel())[1:]
print(which,'tower cells',n,'air',int(fl.sum()),'regions',k,'largest',sz.max())
