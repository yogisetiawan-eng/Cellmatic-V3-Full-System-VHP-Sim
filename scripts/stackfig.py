"""Two Puroxia units without drilling the instrument shelves: where the shortfall sits."""
import numpy as np, json, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
g=json.load(open('/home/user/ccs/out/geom15.json')); P=g['P']; LO=np.array(g['LO'])
PPM_STEPS=[0,100,200,300,400,500,600]
PPM_COLS=['#7f1d1d','#c62828','#ef6c00','#9ccc65','#43a047','#1b5e20']
CM=matplotlib.colors.ListedColormap(PPM_COLS); CM.set_bad('#c9ccd1')
NM=matplotlib.colors.BoundaryNorm(PPM_STEPS,CM.N)
fl=np.load('/home/user/ccs/out/fluid15b.npy'); N=fl.shape
gidx=np.nonzero(fl.transpose(2,1,0).ravel())[0]
gi=np.stack([gidx%N[0],(gidx//N[0])%N[1],gidx//(N[0]*N[1])],1)
def ppm(c):
    z=np.load('/home/user/ccs/res/%s/results.npz'%c)
    s=sorted(int(k[4:]) for k in z.files if k.startswith('ppm_'))[-1]
    return z['ppm_%d'%s]
ZCUT=420.
CASES=[('C12a','Nothing drilled\nthe published two-unit option'),
       ('S3','STACK frame drilled\ntwo new ports through the roof'),
       ('S7','One hole, drilled in the imager')]
fig=plt.figure(figsize=(11.6,8.6))
gs=fig.add_gridspec(2,3,height_ratios=[1.15,1.0],hspace=0.30,wspace=0.10,top=0.82,bottom=0.06,left=0.09,right=0.97)
k=int(round((ZCUT-LO[2])/P))
for n,(c,lab) in enumerate(CASES):
    a=fig.add_subplot(gs[0,n]); p=ppm(c)
    img=np.full((N[0],N[1]),np.nan); m=gi[:,2]==k
    img[gi[m,0],gi[m,1]]=p[m]
    i0,i1=int((-1010-LO[0])/P),int((230-LO[0])/P); j0,j1=int((1900-LO[1])/P),int((2700-LO[1])/P)
    a.imshow(img[i0:i1,j0:j1],origin='lower',
             extent=[LO[1]+j0*P,LO[1]+j1*P,LO[0]+i0*P,LO[0]+i1*P],
             cmap=CM,norm=NM,interpolation='nearest',aspect='auto')
    a.add_patch(plt.Rectangle((2126,-921),2506-2126,560,fill=False,ec='k',lw=1.8,ls='--'))
    a.text(2316,-640,'IMAGER',ha='center',va='center',fontsize=9,fontweight='bold',color='w',
           path_effects=[])
    a.set_title(lab,fontsize=9.5); a.set_xlabel('y, along the machine (mm)',fontsize=8.5)
    a.tick_params(labelsize=8)
    if n: a.set_yticklabels([])
    else: a.set_ylabel('x, depth (mm)',fontsize=8.5)
fig.text(0.5,0.975,'Plan cut at z = 420 mm through the imager, 30 minutes in',
         ha='center',fontsize=11,fontweight='bold')
cax=fig.add_axes([0.28,0.925,0.44,0.013])
fig.colorbar(matplotlib.cm.ScalarMappable(norm=NM,cmap=CM),cax=cax,orientation='horizontal',
             ticks=PPM_STEPS).ax.tick_params(labelsize=8)
cax.set_title('H\u2082O\u2082 (ppm) \u2014 the step is at the 300 ppm requirement',fontsize=8.5,pad=3)
# bar chart
b=fig.add_subplot(gs[1,:])
BARS=[('S1','2 units, existing ports\nsupply at the frame, return low in each bay',60.2,37.3,15.2,7.7),
      ('S5','2 units, existing ports\nreturn high in each bay',55.0,36.9,15.8,2.3),
      ('S2','2 units, existing ports\nsupply into each bay',47.0,37.0,6.2,3.8),
      ('C12','2 units, existing ports\nthe published two-unit option',34.9,10.8,16.1,8.0),
      ('S3','2 units, STACK frame drilled\ntwo new roof ports',34.6,20.0,8.9,5.7),
      ('S7','2 units, one hole in the imager',23.6,0.0,6.3,17.3),
      ('E4','2 units, imager and IS FLO drilled (recommended)',7.7,0.0,2.9,4.8),
      ('C5','4 units, nothing drilled',8.7,0.0,8.5,0.2)]
x=np.arange(len(BARS)); w=0.62
im=[r[3] for r in BARS]; op=[r[4] for r in BARS]; fo=[r[5] for r in BARS]
y=x[::-1]
b.barh(y,im,w,label='inside the imager',color='#c62828')
b.barh(y,fo,w,left=im,label='inside the IS FLO',color='#ef6c00')
b.barh(y,op,w,left=np.array(im)+np.array(fo),label='open chamber and the rest',color='#9ccc65')
for yi,r in zip(y,BARS): b.text(r[2]+0.9,yi,'%.1f L'%r[2],va='center',fontsize=8.5,fontweight='bold')
b.set_yticks(y); b.set_yticklabels([r[1].replace('\n',' — ') for r in BARS],fontsize=8)
b.set_xlabel('litres below 300 ppm',fontsize=9); b.set_xlim(0,70)
b.legend(fontsize=8.5,loc='lower right',frameon=False)
b.set_title('How much air is still below 300 ppm after 30 minutes',fontsize=10.5,pad=6)
b.grid(axis='x',color='0.9'); b.set_axisbelow(True)
for s in ('top','right'): b.spines[s].set_visible(False)
fig.savefig('/home/user/ccs/figs/stackframe.png',dpi=130,bbox_inches='tight')
print('ok')
