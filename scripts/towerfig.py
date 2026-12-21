"""What is actually inside the Incubator Side Chamber, and where the autoport
tower can stand in it."""
import json, re, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
OUT='/mnt/project-files/ccs10-separated/journal/figs'
d=json.load(open('/tmp/incwork/bb.json'))
B=[[v*1000 for v in b] for b in d['boxes']]; L=[l.split('/')[-1] for l in d['labels']]
def union(pat):
    bs=[b for n,b in zip(L,B) if re.search(pat,n,re.I)]
    return [min(b[i] for b in bs) for i in range(3)]+[max(b[i] for b in bs) for i in range(3,6)]
DOOR=union(r'Active Door_(Inside Wall|Passive Heater|Gasket Clamp)|Active Door Insulation|Insulation Frame')
RAIL=union(r'Active Door_(Frame|Rail Guide)$|Active Door Frame')
TOWER=union(r'Auto Loadport Tower|Auto Loadport Base$')
NEST=union(r'Handoff Nest')
fig=plt.figure(figsize=(14.5,9.4))
gs=fig.add_gridspec(2,2,height_ratios=[1.25,1],hspace=.33,wspace=.26)
def box(a,b,i,j,col,ls='-'):
    a.add_patch(Rectangle((b[i],b[j]),b[i+3]-b[i],b[j+3]-b[j],fc=col,ec=col,alpha=.32,lw=1.8,ls=ls))
def tag(a,b,i,j,txt,col,dx,dy,ha='left'):
    a.annotate(txt,((b[i]+b[i+3])/2,(b[j]+b[j+3])/2),
               ((b[i]+b[i+3])/2+dx,(b[j]+b[j+3])/2+dy),fontsize=9,color=col,weight='bold',ha=ha,
               arrowprops=dict(arrowstyle='-',color=col,lw=1.1),annotation_clip=False)
# panel 1 : plan
a=fig.add_subplot(gs[0,0])
for b,c in ((RAIL,'#9aa3ae'),(TOWER,'#1d4ed8'),(NEST,'#b45309'),(DOOR,'#16a34a')): box(a,b,0,1,c)
tag(a,RAIL,0,1,'door frame and rail —\nthe leaf slides along here',' #555'.strip(),30,-260)
tag(a,TOWER,0,1,'AUTOPORT TOWER','#1d4ed8',-120,170,'center')
tag(a,NEST,0,1,'handoff nest','#b45309',40,190)
tag(a,DOOR,0,1,'ACTIVE DOOR leaf','#16a34a',60,60)
a.set_title('1. The real incubator parts, looking down',fontsize=11)
a.set_xlabel('mm'); a.set_ylabel('mm'); a.set_xlim(-500,-60); a.set_ylim(-640,320); a.set_aspect('equal')
# panel 2 : elevation
a=fig.add_subplot(gs[0,1])
for b,c in ((RAIL,'#9aa3ae'),(TOWER,'#1d4ed8'),(NEST,'#b45309'),(DOOR,'#16a34a')): box(a,b,0,2,c)
a.annotate('',(NEST[0]+25,772),(NEST[0]+25,1092),arrowprops=dict(arrowstyle='<->',color='#b45309',lw=2))
tag(a,TOWER,0,2,'AUTOPORT TOWER\n146 x 304 x 430 mm','#1d4ed8',-30,-230,'center')
tag(a,NEST,0,2,'handoff nest\nlifts the plate','#b45309',-150,330,'center')
tag(a,DOOR,0,2,'ACTIVE DOOR leaf\n231 x 584 x 37 mm','#16a34a',95,90)
tag(a,RAIL,0,2,'door frame and rail','#555',95,350)
a.set_title('2. The same parts from the side',fontsize=11)
a.set_xlabel('mm'); a.set_ylabel('height, mm'); a.set_xlim(-500,-60); a.set_ylim(500,1720); a.set_aspect('equal')
# panels 3 and 4 : the chamber, two placements
CX0,CX1,CY0,CY1=-603.,-228.,251.,446.
TW,TD=146.,304.
for n,(x0,ttl,col) in enumerate(((CX0,'A — tower hard against the closed door','#1d4ed8'),
                                 (CX1-TD,'B — tower set forward, gap behind it','#b45309'))):
    a=fig.add_subplot(gs[1,n])
    a.add_patch(Rectangle((CX0,CY0),CX1-CX0,CY1-CY0,fc='#eef2f7',ec='#333',lw=2))
    y0=CY0+(CY1-CY0-TW)/2
    a.add_patch(Rectangle((x0,y0),TD,TW,fc=col,ec=col,alpha=.33,lw=2.2))
    a.text(x0+TD/2,y0+TW/2,'AUTOPORT\nTOWER',ha='center',va='center',fontsize=9,weight='bold',color=col)
    gap=(CX1-TD-CX0) if n==0 else 0
    if n==0: a.annotate('%d mm free here'%round(CX1-(CX0+TD)),(CX1-4,CY1-18),(CX1-4,CY1+34),fontsize=9,color='#b91c1c',ha='right',annotation_clip=False)
    else:    a.annotate('%d mm free here'%round((CX1-TD)-CX0),(CX0+4,CY1-18),(CX0+4,CY1+34),fontsize=9,color='#b91c1c',ha='left',annotation_clip=False)
    a.axvline(CX1,color='#b91c1c',lw=1.8,ls=':')
    a.text(CX1+12,CY0+6,'mouth, into the\nSTACK corridor',color='#b91c1c',fontsize=8.5,rotation=90,va='bottom')
    a.axvline(CX0,color='#166534',lw=3)
    a.text(CX0-16,(CY0+CY1)/2,'closed ACTIVE DOOR',color='#166534',fontsize=8.5,rotation=90,ha='center',va='center')
    a.text((CX0+CX1)/2,CY1+10,'the chamber: 375 deep x 195 wide',ha='center',fontsize=8.5)
    a.set_title('%d. %s'%(n+3,ttl),fontsize=11,color=col)
    a.set_xlabel('x, depth (mm)'); a.set_ylabel('y (mm)')
    a.set_xlim(-700,-110); a.set_ylim(215,500); a.set_aspect('equal')
fig.text(0.5,0.015,'Panels 1 and 2 are measured from the real INC V6 assembly. Panels 3 and 4 put that tower inside the CCS10 side chamber, '
         'the two ways it can stand.\nWhich one is right? That is where the 60 mm fan has to go.',ha='center',fontsize=10)
plt.savefig(OUT+'/side_chamber_parts.png',dpi=95,bbox_inches='tight'); plt.close()
print('ok')
