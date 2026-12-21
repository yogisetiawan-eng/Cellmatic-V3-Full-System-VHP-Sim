"""Plan of the bottom compartment: how much air each option moves through it."""
import numpy as np, json, sys, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,'/home/user/ccs/scripts')
from foamio import read_field
OUT='/mnt/project-files/ccs10-separated/journal/figs'
g=json.load(open('/home/user/ccs/out/geom15.json')); P=g['P']; LO=np.array(g['LO'])
CASES=[('D7','out/fluid15b.npy','800','No fan, no vane'),
       ('V1','out/fluid15_V1.npy','400','Vane inside the pocket'),
       ('V3','out/fluid15_V3.npy','400','Wedge with a 30 mm lip'),
       ('P3','out/fluid15b.npy','400','60 mm fan (recommended)')]
fig,ax=plt.subplots(1,len(CASES),figsize=(4.0*len(CASES),4.6),sharey=True)
for a,(c,mf,tm,lab) in zip(np.atleast_1d(ax),CASES):
    fl=np.load('/home/user/ccs/'+mf); N=fl.shape
    gidx=np.nonzero(fl.transpose(2,1,0).ravel())[0]
    gi=np.stack([gidx%N[0],(gidx//N[0])%N[1],gidx//(N[0]*N[1])],1)
    U,_=read_field('/home/user/ccs/case/%s/%s/U'%(c,tm),3)
    sp=np.linalg.norm(U,axis=1)
    k=int(round((149-LO[2])/P))
    img=np.full((N[0],N[1]),np.nan); m=gi[:,2]==k
    img[gi[m,0],gi[m,1]]=sp[m]
    i0,i1=int((-650-LO[0])/P),int((-80-LO[0])/P); j0,j1=int((200-LO[1])/P),int((520-LO[1])/P)
    im=a.imshow(np.clip(img[i0:i1,j0:j1].T,0.004,1.2),origin='lower',
                extent=[LO[0]+i0*P,LO[0]+i1*P,LO[1]+j0*P,LO[1]+j1*P],
                cmap='viridis',norm=matplotlib.colors.LogNorm(vmin=0.004,vmax=1.2),interpolation='nearest',aspect='auto')
    a.axvline(-228,color='w',lw=1.0,ls=':')
    mm=(gi[:,2]==k)
    X=LO[0]+(gi[:,0]+.5)*P; Y=LO[1]+(gi[:,1]+.5)*P; Z=LO[2]+(gi[:,2]+.5)*P
    ins=(X<-240)&(Y>250)&(Y<450)&(Z>89)&(Z<208)
    a.set_title('%s\nair inside the shelf: %.3f m/s'%(lab,sp[ins].mean()),fontsize=10)
    a.set_xlabel('x, depth (mm)')
np.atleast_1d(ax)[0].set_ylabel('y, along the cabinets (mm)')
fig.colorbar(im,ax=np.atleast_1d(ax).tolist(),shrink=.85,label='air speed (m/s), log scale')
fig.text(0.5,-0.06,'Looking down on the bottom compartment of the Incubator Side Chamber (z = 149 mm). '
         'The dotted line is the pocket opening; the STACK corridor is to its right.',ha='center',fontsize=9)
plt.savefig(OUT+'/deflector.png',dpi=90,bbox_inches='tight'); plt.close()
print('ok')
