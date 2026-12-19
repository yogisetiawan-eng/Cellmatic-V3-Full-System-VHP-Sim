"""Two teaching figures: a pass/fail scorecard over every experiment, and the port price list."""
import json, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
OUT='/mnt/project-files/ccs10-separated/journal/figs'
STEPS=[0,100,200,300,400,500,1e9]
COLS=['#7f1d1d','#c62828','#ef6c00','#9ccc65','#43a047','#1b5e20']
def col(v):
    for i in range(6):
        if v<STEPS[i+1]: return COLS[i]
    return COLS[-1]
ROWS=[('Open chamber','open_all'),('Corridor','cor_cab1'),('Inside FLO','in_FLO'),
      ('Inside imager','in_IMAGER'),('Inside RX','in_RX'),('MW1','in_MW1'),('MW2','in_MW2'),
      ('Incubator Side Chamber','recess_cab1')]

def scorecard():
    EXP=json.load(open('/home/user/ccs/scripts/experiments.json'))
    cols=[]
    for e in EXP:
        h=json.load(open(f"/home/user/ccs/res/{e['case']}/history.json"))
        t=str(e.get('snap',1800)); r=h['regstat'][t]
        cols.append((e['label'].split()[1], r, '(recommended)' in e['label']))
    n=len(cols); m=len(ROWS)
    fig,a=plt.subplots(figsize=(0.62*n+3.4, 0.52*m+1.9))
    for j,(lab,r,rec) in enumerate(cols):
        for i,(rn,k) in enumerate(ROWS):
            v=r[k]['mean']; f=r[k]['frac300']
            a.add_patch(Rectangle((j,m-1-i),1,1,facecolor=col(v),edgecolor='white',lw=1.4))
            a.text(j+0.5,m-1-i+0.56,f'{v:.0f}',ha='center',va='center',fontsize=7.6,
                   color='white',weight='bold')
            if f>0.05:
                sub='#1b2a0d' if col(v)=='#9ccc65' else '#ffe08a'
                a.text(j+0.5,m-1-i+0.21,f'{100*f:.0f}% low',ha='center',va='center',
                       fontsize=5.8,color=sub,weight='bold')
    for j,(lab,r,rec) in enumerate(cols):
        a.text(j+0.5,m+0.14,lab,ha='center',va='bottom',fontsize=8,
               weight='bold' if rec else 'normal', color='#111' if rec else '#444')
        if rec: a.add_patch(Rectangle((j,0),1,m,fill=False,edgecolor='#111',lw=2.2,zorder=5))
    for i,(rn,k) in enumerate(ROWS):
        a.text(-0.25,m-1-i+0.5,rn,ha='right',va='center',fontsize=9)
    # series separators
    prev=None
    for j,(lab,_,_) in enumerate(cols):
        if prev and lab[0]!=prev[0]: a.plot([j,j],[0,m+0.9],color='#111',lw=1.6,clip_on=False)
        prev=lab
    a.set_xlim(0,n); a.set_ylim(0,m); a.axis('off')
    hs=[Rectangle((0,0),1,1,facecolor=c) for c in COLS]
    a.legend(hs,['<100','100-200','200-300','300-400','400-500','>500 ppm'],
             ncol=6,loc='upper center',bbox_to_anchor=(0.5,-0.02),frameon=False,
             fontsize=8,handlelength=1.1,title='mean H\u2082O\u2082 after 30 min   |   reds and orange fail the 300 ppm requirement, greens pass',
             title_fontsize=8.5)
    plt.tight_layout(); plt.savefig(f'{OUT}/scorecard.png',dpi=110,bbox_inches='tight'); plt.close()
    print('scorecard')

def pricelist():
    PPM=1.39e-6; R=8.314; T0=298.15; rho=1.13e3; WF=0.35
    def props(TC):
        T=TC+273.15
        return (0.02304*np.exp(-44000/R*(1/T-1/T0))*(T0/T),
                120.0*np.exp(-51600/R*(1/T-1/T0)))
    def qmax(Q,TC,rh,ppm=300):
        RHOW,PEFF=props(TC)
        # solve RS=1 for liquid rate
        q=np.linspace(0.001,6,20000); m=q/60*1e-6*rho; Qs=Q/3600
        ch=ppm*PPM+m*WF/Qs; cw=rh*RHOW+m*(1-WF)/Qs
        rs=cw/RHOW+ch/PPM*101325e-6/PEFF
        return np.interp(1.0,rs,q)
    Q=np.linspace(4,60,120)
    fig,a=plt.subplots(figsize=(8.6,4.4))
    base=np.array([qmax(q,27,0.2) for q in Q])
    a.fill_between(Q,base,2.6,color='#c62828',alpha=0.09)
    for TC,rh,c,ls in ((27,0.2,'#1b5e20','-'),(27,0.4,'#43a047','--'),(25,0.4,'#1f5fa8','-.')):
        y=[qmax(q,TC,rh) for q in Q]
        a.plot(Q,y,color=c,ls=ls,lw=2.2,label=f'{TC} \u00b0C, air returning at {rh:.0%} RH')
    a.text(58,2.40,'above the line: the surplus condenses at the port',
           fontsize=9.5,color='#8a1c1c',ha='right',weight='bold')
    a.text(26,0.09,'below the line: everything injected travels as vapour',
           fontsize=9.5,color='#1b5e20',ha='center',weight='bold')
    for q,r,lab,c,dx,dy,ha in ((50,1.35,'B3   2 units, 50 m\u00b3/h\n1.3\u00d7 over its line \u2014 43 g of 92 g condensed','#1f5fa8',-2.0,0.55,'right'),
                               (10,1.35,'C5   4 units, 10 m\u00b3/h\n3.3\u00d7 over its line \u2014 117 g of 183 g condensed','#e8590c',1.8,-0.42,'left')):
        a.plot([q],[r],'o',ms=10,color=c,zorder=6)
        a.annotate(lab,(q,r),(q+dx,r+dy),fontsize=9,color=c,weight='bold',ha=ha)
    a.set_xlabel('Puroxia blower, m\u00b3 per hour'); a.set_ylabel('liquid rate per unit, mL per minute')
    a.set_xlim(4,60); a.set_ylim(0,2.6); a.grid(alpha=.25); a.legend(fontsize=9,loc='lower right')
    a.set_title('What one 31 mm port can carry before the vapour starts condensing\n(chamber held at 300 ppm)',fontsize=11)
    plt.tight_layout(); plt.savefig(f'{OUT}/pricelist.png',dpi=110,bbox_inches='tight'); plt.close()
    print('pricelist')

if __name__=='__main__':
    scorecard(); pricelist()
