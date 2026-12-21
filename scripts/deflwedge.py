"""Solid wedge deflector: fills the triangle between the diagonal deflecting
face and the pocket's upstream (high-y) wall, in the bottom compartment only.
usage: deflwedge.py <out.npy> <x_tip_mm>"""
import numpy as np, json, sys
g=json.load(open('/home/user/ccs/out/geom15.json')); P=g['P']; LO=np.array(g['LO'])
fl=np.load('/home/user/ccs/out/fluid15b.npy').copy()
out=sys.argv[1]; XT=float(sys.argv[2])
YT=446.0; XR,YR=-310.0,380.0; Z0,Z1=89.0,208.0
xs=LO[0]+(np.arange(fl.shape[0])+.5)*P
ys=LO[1]+(np.arange(fl.shape[1])+.5)*P
zs=LO[2]+(np.arange(fl.shape[2])+.5)*P
n=0
for i,x in enumerate(xs):
    if not (min(XT,XR)<=x<=max(XT,XR)): continue
    t=(x-XT)/(XR-XT); yv=YT+t*(YR-YT)
    for j,y in enumerate(ys):
        if not (yv-P*0.5<=y<=YT+P*0.5): continue
        for k,z in enumerate(zs):
            if Z0<=z<=Z1 and fl[i,j,k]: fl[i,j,k]=False; n+=1
np.save(out,fl); print('wedge cells',n,'air',int(fl.sum()))
