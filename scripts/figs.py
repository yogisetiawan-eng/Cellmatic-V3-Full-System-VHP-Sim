"""Journal figures: setup diagram, H2O2 distribution and airflow, same views and scales for every experiment."""
import numpy as np, json, os, sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrow, FancyArrowPatch
sys.path.insert(0,'/home/user/ccs/scripts'); from foamio import read_field
OUT='/mnt/project-files/ccs10-separated/journal/figs'
g=json.load(open('/home/user/ccs/out/geom15.json')); P=g['P']; LO=np.array(g['LO']); fl=np.load('/home/user/ccs/out/fluid15.npy'); N=fl.shape
gidx=np.nonzero(fl.transpose(2,1,0).ravel())[0]
gi=np.stack([gidx%N[0],(gidx//N[0])%N[1],gidx//(N[0]*N[1])],1)
xs=LO[0]+(np.arange(N[0])+.5)*P; ys=LO[1]+(np.arange(N[1])+.5)*P; zs=LO[2]+(np.arange(N[2])+.5)*P
SEC=[(-600,'Through the instrument shelves (x = -600 mm)'),(0,'Through the STACK corridor (x = 0)')]
PORTS={'FLO_lo':(716,-321),'FLO_hi':(716,409),'RX_lo':(2519,-321),'RX_hi':(2519,631),
       'STL_hi':(-559,928),'STL_lo':(-559,-928),'STR_hi':(3759,928),'STR_lo':(3759,-928)}
UNITCOL=['#e8590c','#7048e8','#0b7285']
FANLBL={'corA':'corridor fan 1','corB':'corridor fan 2','bayF':'FLO bay fan','bayR':'RX bay fan',
        'imgF':'imager feed fan','rxF':'RX feed fan','floF':'FLO feed fan','slotF':'slot fan (no cells)'}
def grid(v):
    V=np.full(N,np.nan); V[gi[:,0],gi[:,1],gi[:,2]]=v; return V
def frame(a,title):
    a.set_facecolor('#c9ccd1'); a.set_xlabel('y, along the cabinets (mm)'); a.set_ylabel('z, height (mm)')
    a.set_title(title,fontsize=11)
    for yy in (520,1600,2660): a.axvline(yy,color='w',ls=':',lw=.9)
    for yy,lab in ((-15,'cabinet 1'),(1060,'cabinet 2'),(2130,'cabinet 3'),(3200,'cabinet 4')):
        a.text(yy,1010,lab,color='w',ha='center',fontsize=8)
def ppm_fig(case,label,snap=1800):
    v=np.load(f'/home/user/ccs/res/{case}/results.npz')[f'ppm_{snap}']; V=grid(v)
    fig,ax=plt.subplots(2,1,figsize=(15,9))
    for a,(x,t) in zip(ax,SEC):
        i=np.argmin(abs(xs-x))
        im=a.imshow(V[i].T,origin='lower',extent=[ys[0],ys[-1],zs[0],zs[-1]],cmap='magma',vmin=0,vmax=600,interpolation='nearest')
        frame(a,f'{label} - H2O2 at 30 min. {t}')
        cb=plt.colorbar(im,ax=a,fraction=0.022,pad=0.01); cb.set_label('ppm'); cb.ax.axhline(300,color='#22d3ee',lw=2)
    fig.text(0.5,0.005,'Cyan line on the scale = the 300 ppm requirement. Grey = solid.',ha='center',fontsize=9)
    plt.tight_layout(rect=[0,0.02,1,1]); plt.savefig(f'{OUT}/{case}_ppm.png',dpi=85); plt.close()
def flow_fig(case,label,src=None):
    C=f'/home/user/ccs/case/{src or case}'
    T=sorted([d for d in os.listdir(C) if d.isdigit() and d!='0'],key=int)[-1]
    U,_=read_field(f'{C}/{T}/U',3); S=grid(np.linalg.norm(U,axis=1)*1000)
    UY=grid(U[:,1]); UZ=grid(U[:,2])
    fig,ax=plt.subplots(2,1,figsize=(15,9.5))
    for a,(x,t) in zip(ax,SEC):
        i=np.argmin(abs(xs-x))
        im=a.imshow(S[i].T,origin='lower',extent=[ys[0],ys[-1],zs[0],zs[-1]],cmap='viridis',
                    norm=matplotlib.colors.LogNorm(vmin=1,vmax=1000),interpolation='nearest')
        uy=np.nan_to_num(UY[i]).T; uz=np.nan_to_num(UZ[i]).T
        a.streamplot(ys,zs,uy,uz,color='w',density=2.2,linewidth=0.55,arrowsize=0.7)
        frame(a,f'{label} - air speed and direction. {t}')
        plt.colorbar(im,ax=a,fraction=0.022,pad=0.01).set_label('mm/s (log scale)')
    fig.text(0.5,0.005,'White lines follow the air. Dark blue = nearly still air, which is where vapour fails to arrive.',ha='center',fontsize=9)
    plt.tight_layout(rect=[0,0.02,1,1]); plt.savefig(f'{OUT}/{case}_flow.png',dpi=85); plt.close()
def setup_fig(case,label,note):
    cfg=json.load(open(f'/home/user/ccs/case/{case}/config.json'))
    out=np.isnan(grid(np.zeros(len(gi)))); 
    occ=np.zeros(N,bool); occ[gi[:,0],gi[:,1],gi[:,2]]=True
    fig,a=plt.subplots(figsize=(15,7.6))
    env=occ.any(axis=0).astype(float)              # anywhere in depth there is air
    shelf=occ[np.argmin(abs(xs+450))].astype(float) # the shelves at x = -450
    a.imshow((env+shelf).T,origin='lower',extent=[ys[0],ys[-1],zs[0],zs[-1]],cmap=matplotlib.colors.ListedColormap(['#c9ccd1','#e6eaf0','#aab6c6']),interpolation='nearest',vmin=0,vmax=2)
    frame(a,f'{label} - setup. {note}')
    ins={u[0] for u in cfg['units']}; outs={u[1] for u in cfg['units']}
    for p,(y,z) in PORTS.items():
        col='#c026d3' if p in ins else ('#0891b2' if p in outs else '#94a3b8')
        a.add_patch(Rectangle((y-40,z-40),80,80,color=col,zorder=5))
        dy=130 if z<0 else -165
        lx=float(np.clip(y,-250,3500))
        a.annotate(('IN ' if p in ins else 'OUT ' if p in outs else 'plug ')+p,(y,z),(lx,z+dy),ha='center',fontsize=8.5,color=col,weight='bold' if col!='#94a3b8' else 'normal',zorder=9,annotation_clip=False)
    for f in cfg.get('fans',[]):
        b=np.array(f['box'])*1000; u=np.array(f['U']); cy=(b[1]+b[4])/2; cz=(b[2]+b[5])/2
        n=np.hypot(u[1],u[2]) or 1
        a.add_patch(Rectangle((cy-45,cz-45),90,90,fill=False,ec='#16a34a',lw=2,zorder=6))
        if np.hypot(u[1],u[2])>0.01: a.arrow(cy,cz,u[1]/n*190,u[2]/n*190,color='#16a34a',width=14,zorder=6,length_includes_head=True)
        else: a.plot(cy,cz,marker='x',ms=12,mew=3,color='#16a34a',zorder=6)
        a.annotate(FANLBL.get(f['name'],f['name']),(cy,cz),(cy,cz+(205 if f['name'] in ('rxF','bayR','corB') else -175)),ha='center',fontsize=8,color='#166534',weight='bold')
    # the Puroxia units themselves, standing on the floor, with their hoses
    for i,u in enumerate(cfg['units']):
        col=UNITCOL[i%3]; sy,sz=PORTS[u[0]]; ry,rz=PORTS[u[1]]
        ux=np.clip(sy+(380 if i%2 else -380),-300,3500); uz=-1480
        a.add_patch(Rectangle((ux-190,uz-130),380,300,fc=col,ec=col,alpha=.22,lw=2,zorder=7))
        a.text(ux,uz-165,f'Puroxia {i+1}',ha='center',va='top',fontsize=10,color=col,weight='bold',zorder=8)
        for (py,pz),into,lab in (((sy,sz),True,'IN'),((ry,rz),False,'OUT')):
            a.add_patch(FancyArrowPatch((ux,uz+170) if into else (py,pz),
                                        (py,pz) if into else (ux,uz+170),
                                        connectionstyle=f'arc3,rad={0.22 if into else -0.22}',
                                        arrowstyle='-|>,head_width=5,head_length=9',
                                        lw=2.4,color=col,zorder=7,shrinkA=2,shrinkB=2))
    q=cfg['units'][0][2]*3600
    a.set_ylim(-1900,1150); a.text(-500,-1850,f"{len(cfg['units'])} Puroxia unit(s), {q:.0f} m3/h each.  Coloured box = a Puroxia, its arrows the supply (IN) and return (OUT) hoses.  Green = added fan, arrow = direction (x-direction fans shown as x).  Magenta = supply port, cyan = return port, grey = plugged.",fontsize=9)
    plt.tight_layout(rect=[0.012,0,1,1]); plt.savefig(f'{OUT}/{case}_setup.png',dpi=85); plt.close()
if __name__=='__main__':
    EXP=json.load(open('/home/user/ccs/scripts/experiments.json'))
    for e in EXP:
        setup_fig(e['case'],e['label'],e['note']); ppm_fig(e['case'],e['label']); flow_fig(e['case'],e['label'],e.get('flow'))
        print('done',e['case'],flush=True)
