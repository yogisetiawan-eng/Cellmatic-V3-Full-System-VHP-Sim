"""Voxelise the CCS10 air void at 15 mm and turn the named modules into hollow shells with openings.
Output: out/fluid15.npy (bool, [nx,ny,nz], True = air), out/geom15.json (grid + module/opening boxes)."""
import trimesh, numpy as np, json
from scipy import ndimage
import sys
OUTF=sys.argv[1] if len(sys.argv)>1 else '/home/user/ccs/out/fluid15.npy'
P=15.0; LO=np.array([-1001.0,-559.0,-1074.0]); N=np.array([82,288,144])
m=trimesh.load('/home/user/ccs/out/shell1.stl')
xs=LO[0]+(np.arange(N[0])+.5)*P; ys=LO[1]+(np.arange(N[1])+.5)*P; zs=LO[2]+(np.arange(N[2])+.5)*P
Y,Z=np.meshgrid(ys,zs,indexing='ij'); n=Y.size
orig=np.stack([np.full(n,-1100.0),Y.ravel()+0.013,Z.ravel()+0.017],1)
loc,ri,_=m.ray.intersects_location(orig,np.tile([1.0,0,0],(n,1)),multiple_hits=True)
occ=np.zeros(tuple(N),bool); order=np.lexsort((loc[:,0],ri)); ri=ri[order]; hx=loc[order,0]
iy,iz=np.unravel_index(np.arange(n),Y.shape); st=np.searchsorted(ri,np.arange(n)); en=np.searchsorted(ri,np.arange(n),side='right')
for r in range(n):
    h=hx[st[r]:en[r]]
    for a,b in zip(h[0::2],h[1::2]): occ[(xs>=a)&(xs<=b),iy[r],iz[r]]=True
print('raw air L',occ.sum()*P**3*1e-6)
def box(b):
    b=np.asarray(b,float)
    return np.ix_((xs>=b[0])&(xs<=b[1]),(ys>=b[2])&(ys<=b[3]),(zs>=b[4])&(zs<=b[5]))
MOD={ # module search boxes (mm): x0 x1 y0 y1 z0 z1
 'FLO':[-960,-280,680,1460,-390,470],
 'IMAGER':[-890,-370,2130,2510,235,475],
 'RX':[-880,-600,2130,2420,-305,0]}
OPEN={ # openings cut through the module walls (assumed sizes, see notes)
 'FLO_front_inlet':[-310,-265,950,1280,300,330],
 # the real FLO air intake: a grille in the back face of the front window (the
 # recess at x -664..-270, y 880..1360, z -320..100 that the CAD already has)
 'FLO_front_window':[-694,-649,1020,1320,-230,70],
 'FLO_backpack':[-940,-895,995,1145,-35,115],
 'IMAGER_rear_slot':[-905,-855,2170,2470,260,335],
 'IMAGER_front_gap':[-395,-350,2170,2470,440,470],
 'IMAGER_top':[-700,-600,2250,2310,455,485],
 'MW1_fan':[-610,-588,1753,1813,510,570],
 'MW1_front':[-398,-372,1733,1833,495,525],
 'MW2_fan':[-610,-588,1940,2000,510,570],
 'MW2_front':[-398,-372,1920,2020,495,525],
 'RX_front_slot':[-625,-580,2200,2320,-150,-120]}
inner={}
for k,b in MOD.items():
    sl=box(b); sol=~occ[sl]
    core=ndimage.binary_erosion(sol,structure=np.ones((3,3,3)),border_value=0)
    lab,nl=ndimage.label(core); 
    if nl>1:
        sz=ndimage.sum(core,lab,range(1,nl+1)); core=lab==(1+int(np.argmax(sz)))
    sub=occ[sl]; sub[core]=True; occ[sl]=sub
    full=np.zeros_like(occ); tmp=full[sl]; tmp[core]=True; full[sl]=tmp; inner[k]=full
    print(k,'hollow interior L',core.sum()*P**3*1e-6)
# MW sleeves are thinner than one cell in CAD, so rebuild them as 1-cell shells (box from the CAD faces)
SHELL={'MW1':[-600,-385,1705,1862,480,608],'MW2':[-600,-385,1891,2048,480,608]}
for k,b in SHELL.items():
    sl=box(b); sub=occ[sl]; sub[:]=False; sub[1:-1,1:-1,1:-1]=True; occ[sl]=sub
    full=np.zeros_like(occ); tmp=full[sl]; tmp[1:-1,1:-1,1:-1]=True; full[sl]=tmp; inner[k]=full
    print(k,'shell interior L',tmp[1:-1,1:-1,1:-1].sum()*P**3*1e-6, 'box cells',sub.shape)
MOD.update(SHELL)
for k,b in OPEN.items():
    sl=box(b); before=occ[sl].sum(); occ[sl]=True; print(k,'opened cells',occ[sl].size-before,'area cm2 ~',(b[3]-b[2])*(b[5]-b[4])/100 if 'IMAGER_top' not in k else (b[1]-b[0])*(b[3]-b[2])/100)
lab,nl=ndimage.label(occ); sz=ndimage.sum(occ,lab,range(1,nl+1)); keep=1+int(np.argmax(sz))
print('components',nl,'sizes L',sorted((sz*P**3*1e-6).round(2))[-5:])
fl=lab==keep
for k,v in inner.items(): print(k,'interior connected to chamber:',(fl&v).sum()==v.sum())
np.save(OUTF,fl)
lab8=np.zeros(occ.shape,np.int8); names=list(inner)
for i,k in enumerate(names): lab8[inner[k]&fl]=i+1
np.save('/home/user/ccs/out/inner15.npy',lab8)
json.dump(dict(inner_names=names,P=P,LO=LO.tolist(),N=N.tolist(),modules=MOD,openings=OPEN),open('/home/user/ccs/out/geom15.json','w'),indent=1)
print('fluid cells',fl.sum(),'air L',fl.sum()*P**3*1e-6)
