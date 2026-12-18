import sys,json,numpy as np
sys.path.insert(0,'/home/user/ccs/scripts'); from foamio import read_field
C=sys.argv[1]; import os
T=sorted([d for d in os.listdir(C) if d.isdigit() and d!='0'],key=int)[-1]
U,_=read_field(f'{C}/{T}/U',3); m=np.linalg.norm(U,axis=1)
g=json.load(open('/home/user/ccs/out/geom15.json')); fl=np.load('/home/user/ccs/out/fluid15.npy'); N=fl.shape
gidx=np.nonzero(fl.transpose(2,1,0).ravel())[0]; gi=np.stack([gidx%N[0],(gidx//N[0])%N[1],gidx//(N[0]*N[1])],1)
xc=np.array(g['LO'])+(gi+0.5)*g['P']; X,Y,Z=xc.T
inner=np.load('/home/user/ccs/out/inner15.npy')[gi[:,0],gi[:,1],gi[:,2]]
R={'cab1':(X>-215)&(Y<520),'cab2':(X>-215)&(Y>=520)&(Y<1600),'cab3':(X>-215)&(Y>=1600)&(Y<2660),'cab4':(X>-215)&(Y>=2660),'bayFLO':(X<=-215)&(Y>=540)&(Y<1620)&(inner==0),'bayRX':(X<=-215)&(Y>=1620)&(Y<2700)&(inner==0)}
for i,k in enumerate(g['inner_names']): R['in_'+k]=inner==i+1
print(C,'time',T)
for k,v in R.items(): print(f'{k:10s} median |U| {np.median(m[v])*1000:7.1f} mm/s   p90 {np.percentile(m[v],90)*1000:7.1f}')
