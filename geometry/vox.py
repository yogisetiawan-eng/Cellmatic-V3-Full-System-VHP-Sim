import trimesh, numpy as np, time
m=trimesh.load('/tmp/ccs/shell1.stl')
t=time.time()
P=10.0
lo=m.bounds[0]; hi=m.bounds[1]
xs=np.arange(lo[0]+P/2,hi[0],P); ys=np.arange(lo[1]+P/2,hi[1],P); zs=np.arange(lo[2]+P/2,hi[2],P)
# ray parity along x for each (y,z)
Y,Z=np.meshgrid(ys,zs,indexing='ij'); n=Y.size
orig=np.stack([np.full(n,lo[0]-5),Y.ravel()+0.013,Z.ravel()+0.017],1); d=np.tile([1.0,0,0],(n,1))
loc,ri,_=m.ray.intersects_location(orig,d,multiple_hits=True)
print('rays',n,'hits',len(loc),time.time()-t)
occ=np.zeros((len(xs),len(ys),len(zs)),bool)
order=np.lexsort((loc[:,0],ri)); ri=ri[order]; hx=loc[order,0]
iy,iz=np.unravel_index(np.arange(n),Y.shape)
starts=np.searchsorted(ri,np.arange(n)); ends=np.searchsorted(ri,np.arange(n),side='right')
for r in range(n):
    h=hx[starts[r]:ends[r]]
    for a,b in zip(h[0::2],h[1::2]):
        occ[(xs>=a)&(xs<=b),iy[r],iz[r]]=True
np.save('/tmp/ccs/air10.npy',occ); np.save('/tmp/ccs/air10_origin.npy',np.array([xs[0],ys[0],zs[0],P]))
print(occ.shape, occ.sum()*1e-3,'L', time.time()-t)
