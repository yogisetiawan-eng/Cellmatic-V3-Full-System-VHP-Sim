import numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
g=json.load(open('/home/user/ccs/out/geom15.json')); P=g['P']; LO=np.array(g['LO']); fl=np.load('/home/user/ccs/out/fluid15.npy'); N=fl.shape
gidx=np.nonzero(fl.transpose(2,1,0).ravel())[0]; gi=np.stack([gidx%N[0],(gidx//N[0])%N[1],gidx//(N[0]*N[1])],1)
xs=LO[0]+(np.arange(N[0])+.5)*P; ys=LO[1]+(np.arange(N[1])+.5)*P; zs=LO[2]+(np.arange(N[2])+.5)*P
inner=np.load('/home/user/ccs/out/inner15.npy')[gi[:,0],gi[:,1],gi[:,2]]
xc=LO+(gi+0.5)*P; X,Y,Z=xc.T
code=np.zeros(len(gi),int)
names=['open chamber']
for i,k in enumerate(g['inner_names']): code[inner==i+1]=i+1; names.append('inside '+k)
code[(inner==0)&(X<=-215)&(Y<540)]=6; names.append('Incubator Side Chamber')
code[(inner==0)&(X>-960)&(X<-600)&(Y>1630)&(Y<1690)&(Z<200)]=7; names.append('RX blind slot (30 mm)')
cols=['#e5e7eb','#2563eb','#dc2626','#059669','#d97706','#7c3aed','#0891b2','#be123c']
cm=matplotlib.colors.ListedColormap(cols)
V=np.full(N,np.nan); V[gi[:,0],gi[:,1],gi[:,2]]=code
fig,ax=plt.subplots(2,1,figsize=(15,9))
for a,x in zip(ax,(-600,-300)):
    i=np.argmin(abs(xs-x))
    a.imshow(V[i].T,origin='lower',extent=[ys[0],ys[-1],zs[0],zs[-1]],cmap=cm,vmin=-0.5,vmax=7.5,interpolation='nearest')
    a.set_facecolor('#9ca3af'); a.set_title(f'Named regions, section at x = {x} mm'); a.set_xlabel('y (mm)'); a.set_ylabel('z (mm)')
    for yy in (520,1600,2660): a.axvline(yy,color='w',ls=':',lw=.9)
import matplotlib.patches as mp
fig.legend(handles=[mp.Patch(color=c,label=n) for c,n in zip(cols,names)],loc='lower center',ncol=4,fontsize=9)
plt.tight_layout(rect=[0,0.07,1,1]); plt.savefig('/mnt/project-files/ccs10-separated/journal/figs/regions.png',dpi=85)
vol={n:round((code==i).sum()*P**3*1e-6,1) for i,n in enumerate(names)}
print(vol)
