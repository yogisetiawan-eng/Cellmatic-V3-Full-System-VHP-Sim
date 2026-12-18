import numpy as np, json, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
g=json.load(open('out/geom15.json')); P=g['P']; LO=np.array(g['LO']); fl=np.load('out/fluid15.npy'); N=fl.shape
gidx=np.nonzero(fl.transpose(2,1,0).ravel())[0]; gi=np.stack([gidx%N[0],(gidx//N[0])%N[1],gidx//(N[0]*N[1])],1)
cases=sys.argv[1:]; snap=1800
fig,axes=plt.subplots(len(cases)*2,1,figsize=(16,5.2*len(cases)*2))
xs=LO[0]+(np.arange(N[0])+.5)*P; ys=LO[1]+(np.arange(N[1])+.5)*P; zs=LO[2]+(np.arange(N[2])+.5)*P
for ci,c in enumerate(cases):
    ppm=np.load(f'res/{c}/results.npz')[f'ppm_{snap}']
    V=np.full(N,np.nan); V[gi[:,0],gi[:,1],gi[:,2]]=ppm
    for r,(x,lab) in enumerate([(-600,'through the shelves, x = -600 mm'),(0,'through the STACK corridor, x = 0')]):
        a=axes[ci*2+r]; i=np.argmin(abs(xs-x))
        im=a.imshow(V[i].T,origin='lower',extent=[ys[0],ys[-1],zs[0],zs[-1]],cmap='magma',vmin=0,vmax=600,interpolation='nearest')
        a.set_title(f'{c}: H2O2 ppm at 30 min, {lab}'); a.set_xlabel('y (mm)'); a.set_ylabel('z (mm)')
        a.set_facecolor('#d9d9d9'); plt.colorbar(im,ax=a,fraction=0.02,label='ppm')
        for yy in (520,1600,2660): a.axvline(yy,color='w',ls=':',lw=.8)
plt.tight_layout(); plt.savefig(sys.argv[0].rsplit('/',1)[0]+'/../out/maps.png',dpi=70)
print('ok')
