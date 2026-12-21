"""Journal figures: setup diagram, H2O2 distribution and airflow, same views and scales for every experiment."""
import numpy as np, json, os, sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrow, FancyArrowPatch
sys.path.insert(0,'/home/user/ccs/scripts'); from foamio import read_field
OUT='/mnt/project-files/ccs10-separated/journal/figs'
g=json.load(open('/home/user/ccs/out/geom15.json')); P=g['P']; LO=np.array(g['LO']); MESHES={'a':'/home/user/ccs/out/fluid15.npy','b':'/home/user/ccs/out/fluid15b.npy','V1':'/home/user/ccs/out/fluid15_V1.npy','V3':'/home/user/ccs/out/fluid15_V3.npy'}
fl=np.load(MESHES['b']); N=fl.shape
def _gi(path):
    a=np.load(path); idx=np.nonzero(a.transpose(2,1,0).ravel())[0]
    return np.stack([idx%N[0],(idx//N[0])%N[1],idx//(N[0]*N[1])],1)
GI={k:_gi(v) for k,v in MESHES.items()}
gi=GI['b']
xs=LO[0]+(np.arange(N[0])+.5)*P; ys=LO[1]+(np.arange(N[1])+.5)*P; zs=LO[2]+(np.arange(N[2])+.5)*P
SEC=[(-600,'Through the instrument shelves (x = -600 mm)'),(0,'Through the STACK corridor (x = 0)')]
PORTS={'FLO_lo':(716,-321),'FLO_hi':(716,409),'RX_lo':(2519,-321),'RX_hi':(2519,631),
       'STL_hi':(-559,928),'STL_lo':(-559,-928),'STR_hi':(3759,928),'STR_lo':(3759,-928),
       'IMG_back':(2280,298),'FLO_win':(1170,-80),'IMG_in':(2314,344),'FLO_in':(994,44)}
NEWPORTS={'IMG_back','FLO_win','IMG_in','FLO_in'}   # ports this study proposes drilling
UNITCOL=['#e8590c','#7048e8','#0b7285','#c2255c']
FANLBL={'corA':'corridor fan 1','corB':'corridor fan 2','bayF':'FLO bay fan','bayR':'RX bay fan',
        'imgF':'imager feed fan','rxF':'RX feed fan','floF':'FLO feed fan','slotF':'slot fan (no cells)','floExhaust':'FLO backpack fan'}
def grid(v,g=None):
    g=gi if g is None else g
    V=np.full(N,np.nan); V[g[:,0],g[:,1],g[:,2]]=v; return V

PPM_STEPS=[0,100,200,300,400,500,600]
PPM_COLS=['#7f1d1d','#c62828','#ef6c00','#9ccc65','#43a047','#1b5e20']
PPM_CMAP=matplotlib.colors.ListedColormap(PPM_COLS); PPM_CMAP.set_bad('#c9ccd1')
PPM_NORM=matplotlib.colors.BoundaryNorm(PPM_STEPS,PPM_CMAP.N)
MODLBL={'FLO':'IS FLO','IMAGER':'IMAGER','RX':'IS RX','MW1':'MW1','MW2':'MW2'}
import matplotlib.patheffects as pe
def modlabels(a,shelves=True):
    """Name the instruments on a y-z cut, so the reader can find them."""
    if not shelves: return
    for k,lab in MODLBL.items():
        b=g['modules'][k]                      # [x0,x1,y0,y1,z0,z1] mm
        cy=(b[2]+b[3])/2; cz=(b[4]+b[5])/2
        if k=='MW1': cz=b[5]+95
        if k=='MW2': cz=b[5]+95; cy=b[3]+40
        a.text(cy,cz,lab,ha='center',va='center',fontsize=9.5,color='w',weight='bold',zorder=11,
               path_effects=[pe.withStroke(linewidth=2.6,foreground='#1b2430')])
    a.text(349,434,'Incubator\nSide Chamber',ha='center',va='center',fontsize=8,color='w',weight='bold',zorder=11,
           path_effects=[pe.withStroke(linewidth=2.6,foreground='#1b2430')])

def frame(a,title):
    a.set_facecolor('#c9ccd1'); a.set_xlabel('y, along the cabinets (mm)'); a.set_ylabel('z, height (mm)')
    a.set_title(title,fontsize=11)
    for yy in (520,1600,2660): a.axvline(yy,color='w',ls=':',lw=.9)
    for yy,lab in ((-15,'cabinet 1'),(1060,'cabinet 2'),(2130,'cabinet 3'),(3200,'cabinet 4')):
        a.text(yy,1010,lab,color='w',ha='center',fontsize=8)
def ppm_fig(case,label,snap=1800,mesh='a'):
    v=np.load(f'/home/user/ccs/res/{case}/results.npz')[f'ppm_{snap}']; V=grid(v,GI[mesh])
    fig,ax=plt.subplots(2,1,figsize=(15,9))
    for a,(x,t) in zip(ax,SEC):
        i=np.argmin(abs(xs-x))
        im=a.imshow(np.clip(V[i],0,599).T,origin='lower',extent=[ys[0],ys[-1],zs[0],zs[-1]],cmap=PPM_CMAP,norm=PPM_NORM,interpolation='nearest')
        frame(a,f'{label} - H2O2 at 30 min. {t}'); modlabels(a,x<-100)
        cb=plt.colorbar(im,ax=a,fraction=0.022,pad=0.01,ticks=PPM_STEPS)
        cb.set_label('ppm'); cb.ax.set_yticklabels(['0','100','200','300','400','500','600+'])
    fig.text(0.5,0.005,'Reds and orange are below the 300 ppm requirement; greens are above it. Grey = solid.',ha='center',fontsize=9)
    plt.tight_layout(rect=[0,0.03,1,1]); plt.savefig(f'{OUT}/{case}_ppm.png',dpi=85,bbox_inches='tight'); plt.close()
def flow_fig(case,label,src=None,mesh='a'):
    C=f'/home/user/ccs/case/{src or case}'
    T=sorted([d for d in os.listdir(C) if d.isdigit() and d!='0'],key=int)[-1]
    g=GI[mesh]
    U,_=read_field(f'{C}/{T}/U',3); S=grid(np.linalg.norm(U,axis=1)*1000,g)
    UY=grid(U[:,1],g); UZ=grid(U[:,2],g)
    fig,ax=plt.subplots(2,1,figsize=(15,9.5))
    for a,(x,t) in zip(ax,SEC):
        i=np.argmin(abs(xs-x))
        im=a.imshow(S[i].T,origin='lower',extent=[ys[0],ys[-1],zs[0],zs[-1]],cmap='viridis',
                    norm=matplotlib.colors.LogNorm(vmin=1,vmax=1000),interpolation='nearest')
        uy=np.nan_to_num(UY[i]).T; uz=np.nan_to_num(UZ[i]).T
        a.streamplot(ys,zs,uy,uz,color='w',density=2.2,linewidth=0.55,arrowsize=0.7)
        frame(a,f'{label} - air speed and direction. {t}'); modlabels(a,x<-100)
        plt.colorbar(im,ax=a,fraction=0.022,pad=0.01).set_label('mm/s (log scale)')
    fig.text(0.5,0.005,'White lines follow the air. Dark blue = nearly still air, which is where vapour fails to arrive.',ha='center',fontsize=9)
    plt.tight_layout(rect=[0,0.03,1,1]); plt.savefig(f'{OUT}/{case}_flow.png',dpi=85,bbox_inches='tight'); plt.close()
def setup_fig(case,label,note,mesh='a',src=None):
    cfg=json.load(open(f'/home/user/ccs/case/{src or case}/config.json'))
    g=GI[mesh]
    occ=np.zeros(N,bool); occ[g[:,0],g[:,1],g[:,2]]=True
    fig,a=plt.subplots(figsize=(15,7.6))
    env=occ.any(axis=0).astype(float)              # anywhere in depth there is air
    shelf=occ[np.argmin(abs(xs+450))].astype(float) # the shelves at x = -450
    a.imshow((env+shelf).T,origin='lower',extent=[ys[0],ys[-1],zs[0],zs[-1]],cmap=matplotlib.colors.ListedColormap(['#c9ccd1','#e6eaf0','#aab6c6']),interpolation='nearest',vmin=0,vmax=2)
    frame(a,f'{label} - setup. {note}'); modlabels(a)
    ins={u[0] for u in cfg['units']}; outs={u[1] for u in cfg['units']}
    for p,(y,z) in PORTS.items():
        col='#c026d3' if p in ins else ('#0891b2' if p in outs else '#94a3b8')
        a.add_patch(Rectangle((y-40,z-40),80,80,color=col,zorder=5))
        dy=130 if z<0 else -165
        lx=float(np.clip(y,-250,3500))
        a.annotate(('IN ' if p in ins else 'OUT ' if p in outs else 'plug ')+p,(y,z),(lx,z+dy),ha='center',fontsize=8.5,color=col,weight='bold' if col!='#94a3b8' else 'normal',zorder=9,annotation_clip=False)
    extra=[]
    if cfg.get('floflow',0)>0:
        extra.append({'name':'floExhaust','box':[-0.893,0.920,-0.110,-0.863,1.220,0.190],
                      'U':[-1,0,0],'existing':True})
    for f in list(cfg.get('fans',[]))+extra:
        EC='#1f5fa8' if f.get('existing') else '#16a34a'
        b=np.array(f['box'])*1000; u=np.array(f['U']); cy=(b[1]+b[4])/2; cz=(b[2]+b[5])/2
        n=np.hypot(u[1],u[2]) or 1
        a.add_patch(Rectangle((cy-45,cz-45),90,90,fill=False,ec=EC,lw=2,zorder=6))
        if np.hypot(u[1],u[2])>0.01: a.arrow(cy,cz,u[1]/n*190,u[2]/n*190,color=EC,width=14,zorder=6,length_includes_head=True)
        else: a.plot(cy,cz,marker='x',ms=12,mew=3,color=EC,zorder=6)
        a.annotate(FANLBL.get(f['name'],f['name']),(cy,cz),(cy,cz+(205 if f['name'] in ('rxF','bayR','corB') else -175)),ha='center',fontsize=8,color='#14406e' if f.get('existing') else '#166534',weight='bold')
    # the Puroxia units themselves, standing on the floor, with their hoses
    for i,u in enumerate(cfg['units']):
        col=UNITCOL[i%len(UNITCOL)]; sy,sz=PORTS[u[0]]; ry,rz=PORTS[u[1]]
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
    a.set_ylim(-1900,1150)
    cap=(f"{len(cfg['units'])} Puroxia unit(s), {q:.0f} m3/h each.  Coloured box = a Puroxia, its arrows the supply (IN) and return (OUT) hoses.\n"
         "Green square = a fan the proposal adds, blue square = a fan the machine already has; the arrow is the direction it blows (x-direction fans are marked x).\n"
         "Magenta port = supply, cyan port = return, grey port = plugged.")
    fig.text(0.5,0.012,cap,ha='center',va='bottom',fontsize=9)
    fig.subplots_adjust(left=0.06,right=0.99,top=0.93,bottom=0.17)
    plt.savefig(f'{OUT}/{case}_setup.png',dpi=85,bbox_inches='tight'); plt.close()
if __name__=='__main__':
    EXP=json.load(open('/home/user/ccs/scripts/experiments.json'))
    if len(sys.argv)>1: EXP=[e for e in EXP if e['case'] in sys.argv[1:]]
    for e in EXP:
        if not os.path.exists(f"/home/user/ccs/res/{e['case']}/results.npz"): print('skip',e['case']); continue  # SKIP_MISSING
        m=e.get('mesh','a')
        setup_fig(e['case'],e['label'],e['note'],m,e.get('flow')); ppm_fig(e['case'],e['label'],snap=e.get('snap',1800),mesh=m); flow_fig(e['case'],e['label'],e.get('flow'),mesh=m)
        print('done',e['case'],flush=True)
