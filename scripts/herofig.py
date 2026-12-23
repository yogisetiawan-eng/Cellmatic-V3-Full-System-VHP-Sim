"""One picture: does every part of the machine reach 300 ppm, today and with the recommendation?"""
import json, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
ROWS=[('Open chamber, all of it','open_all'),
      ('STACK corridor, cabinet 1','cor_cab1'),
      ('STACK corridor, cabinet 2','cor_cab2'),
      ('STACK corridor, cabinet 3','cor_cab3'),
      ('STACK corridor, cabinet 4','cor_cab4'),
      ('Top plenum','plenum_top'),
      ('Bottom plenum','plenum_bot'),
      ('IS FLO bay','bay_FLO'),
      ('IS RX bay','bay_RX'),
      ('Incubator Side Chamber','recess_cab1'),
      ('Inside the IS FLO','in_FLO'),
      ('Inside the imager','in_IMAGER'),
      ('Inside the IS RX','in_RX'),
      ('Inside media warmer 1','in_MW1'),
      ('Inside media warmer 2','in_MW2')]
def reg(c):
    return json.load(open('/home/user/ccs/res/%s/history.json'%c))['hist'][-1]['reg']
A=reg('A'); B=reg('P3')
COLS=[('Today','the cycle as it runs now,\none Puroxia unit',A),
      ('Recommended','two units, two drilled ports,\nsix fans',B)]
def col(v):
    if v>=500: return '#1b5e20','w'
    if v>=400: return '#43a047','w'
    if v>=300: return '#9ccc65','#1f2d3d'
    if v>=200: return '#ef6c00','w'
    if v>=100: return '#c62828','w'
    return '#7f1d1d','w'
n=len(ROWS)
fig,ax=plt.subplots(figsize=(9.8,7.8)); ax.set_xlim(0,10); ax.set_ylim(-1.6,n+3.0); ax.axis('off')
X=[5.3,7.7]; W=2.1; H=0.78
for cx,(t1,t2,_) in zip(X,COLS):
    ax.text(cx+W/2,n+1.55,t1,ha='center',va='bottom',fontsize=11,fontweight='bold')
    ax.text(cx+W/2,n+0.30,t2,ha='center',va='bottom',fontsize=8.8,color='#5b6b7b',linespacing=1.35)
for i,(lab,key) in enumerate(ROWS):
    y=n-1-i
    ax.text(5.05,y+H/2,lab,ha='right',va='center',fontsize=10.2)
    for cx,(_,_,d) in zip(X,COLS):
        v=d[key]; c,tc=col(v)
        ax.add_patch(FancyBboxPatch((cx,y),W,H,boxstyle='round,pad=0,rounding_size=0.12',
                                    fc=c,ec='w',lw=2))
        ax.text(cx+W/2,y+H/2,'%d ppm'%round(v),ha='center',va='center',
                fontsize=10.6,fontweight='bold',color=tc)
        ax.text(cx+W-0.14,y+H-0.12,'\u2713' if v>=300 else '\u2717',ha='right',va='top',
                fontsize=9,color=tc,alpha=.85)
ax.text(5,n+2.5,'Does every part of the machine reach 300 ppm?',ha='center',va='bottom',
        fontsize=14,fontweight='bold')
# legend strip
for j,(lo,hi,t) in enumerate([(0,100,'under 100'),(100,200,'100\u2013200'),(200,300,'200\u2013300'),
                              (300,400,'300\u2013400'),(400,500,'400\u2013500'),(500,999,'over 500')]):
    c,_=col(lo if lo else 0)
    ax.add_patch(FancyBboxPatch((0.5+j*1.45,-1.15),1.3,0.4,boxstyle='round,pad=0,rounding_size=0.08',
                                fc=col((lo+hi)/2 if hi<999 else 600)[0],ec='w',lw=1.5))
    ax.text(0.5+j*1.45+0.65,-0.95,t,ha='center',va='center',fontsize=8.4,
            color='w' if (lo>=400 or lo<200) else '#1f2d3d')
ax.text(0.5,-1.45,'ppm of H\u2082O\u2082 after 30 minutes. Green is at or above the 300 ppm requirement.',
        ha='left',va='top',fontsize=9,color='#5b6b7b')
fig.savefig('/home/user/ccs/figs/hero.png',dpi=130,bbox_inches='tight')
print('ok')
