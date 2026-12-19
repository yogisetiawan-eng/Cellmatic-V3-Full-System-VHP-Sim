"""Frozen-flow H2O2 + water vapour transport for the CCS10 integrated chamber, 1-3 Puroxia units.
usage: vhp_ccs.py <caseDir> <timeDir> <outDir>
env: KW (wall sink m/s, 5e-4) DT (s) TEND (s) TC (C) RH0 (start RH, 0.40) RHMAX RHON PPMMAX PPMON
     QCOND QDWELL (mL/min PER UNIT) TCOND TDWELL (s) WFRAC SNAPS (comma s)
Units come from <caseDir>/config.json: [[inPort,outPort,Q m3/s],...]. Each unit has its own controller reading its own return port."""
import sys, os, json, time, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl, pyamg
sys.path.insert(0,'/home/user/ccs/scripts')
from foamio import *
case,tdir,outdir=sys.argv[1:4]; E=os.environ.get
kw=float(E('KW',5e-4)); dt=float(E('DT',5)); TEND=float(E('TEND',1800))
TC=float(E('TC',25)); RH0=float(E('RH0',0.40)); RHMAX=float(E('RHMAX',0.65)); RHON=float(E('RHON',0.63))
PPMMAX=float(E('PPMMAX',1000)); PPMON=float(E('PPMON',950))
QCOND=float(E('QCOND',0.7)); QDWELL=float(E('QDWELL',0.5)); TCOND=float(E('TCOND',3000)); TDWELL=float(E('TDWELL',6000))
WFRAC=float(E('WFRAC',0.35)); SNAPS=[int(v) for v in E('SNAPS','600,900,1200,1800').split(',')]
cfg=json.load(open(case+'/config.json')); UNITS=cfg['units']
par=dict(KW=kw,DT=dt,TEND=TEND,TC=TC,RH0=RH0,RHMAX=RHMAX,PPMMAX=PPMMAX,QCOND=QCOND,QDWELL=QDWELL,TCOND=TCOND,WFRAC=WFRAC,units=UNITS)
print('params',par,flush=True); os.makedirs(outdir,exist_ok=True)
P=case+'/constant/polyMesh/'
own=read_labels(P+'owner'); nei=read_labels(P+'neighbour'); bnd=read_boundary(P+'boundary')
nI=len(nei); nC=own.max()+1
phi,phib=read_field(f'{case}/{tdir}/phi'); nut,_=read_field(f'{case}/{tdir}/nut')
g=json.load(open('/home/user/ccs/out/geom15.json')); fl=np.load(os.environ.get('FLUID','/home/user/ccs/out/fluid15.npy')); N=fl.shape
gidx=np.nonzero(fl.transpose(2,1,0).ravel())[0]
gi=np.stack([gidx%N[0],(gidx//N[0])%N[1],gidx//(N[0]*N[1])],1)
h=g['P']/1000; xc=np.array(g['LO'])/1000+(gi+0.5)*h; A=h*h; V=h**3
assert len(xc)==nC
inner=np.load('/home/user/ccs/out/inner15.npy')[gi[:,0],gi[:,1],gi[:,2]]
# ---- regions ----
X,Y,Z=xc[:,0]*1e3,xc[:,1]*1e3,xc[:,2]*1e3
REG={}
for i,k in enumerate(g['inner_names']): REG['in_'+k]=inner==i+1
op=inner==0; cor=op&(X>-215)
for k,(a,b) in {'cab1':(-1e9,520),'cab2':(520,1600),'cab3':(1600,2660),'cab4':(2660,1e9)}.items(): REG['cor_'+k]=cor&(Y>=a)&(Y<b)
REG['bay_FLO']=op&(X<=-215)&(Y>=540)&(Y<1620); REG['bay_RX']=op&(X<=-215)&(Y>=1620)&(Y<2700); REG['recess_cab1']=op&(X<=-215)&(Y<540)
REG['plenum_top']=op&(Z>880); REG['plenum_bot']=op&(Z<-970)
REG['open_all']=op
REG={k:np.nonzero(v)[0] for k,v in REG.items()}
print({k:round(len(v)*V*1e3,1) for k,v in REG.items()},'L',flush=True)
# ---- physics (as IS RX study) ----
PPM=1.39e-6; _T=TC+273.15; _T0=298.15; _R=8.314
RHOW=0.02304*np.exp(-44000/_R*(1/_T-1/_T0))*(_T0/_T); PEFF=120.0*np.exp(-51600/_R*(1/_T-1/_T0))
Dm={'h':1.5e-5,'w':2.5e-5}; Sct=0.7; rho_liq=1.13e3
def inj(t):
    q=QCOND if t<TCOND else (QDWELL if t<TCOND+TDWELL else 0.0)
    m=q/60*1e-6*rho_liq; return m*WFRAC, m*(1-WFRAC)
pf={}
for name,(sf,nf) in bnd.items():
    v=phib.get(name); fc=own[sf:sf+nf]
    if v is None: v=np.zeros(nf)
    elif np.ndim(v)==0 or len(v)==1: v=np.full(nf,float(np.ravel(v)[0]))
    pf[name]=(fc,v)
for u in UNITS: print('unit',u,'in flux',pf[u[0]][1].sum(),'out flux',pf[u[1]][1].sum(),flush=True)
def build(s):
    nutf=0.5*(nut[own[:nI]]+nut[nei]); Dc=(Dm[s]+nutf/Sct)*A/h; F=phi; o=own[:nI]; n=nei
    diag=np.full(nC,V/dt); np.add.at(diag,o,np.maximum(F,0)+Dc); np.add.at(diag,n,np.maximum(-F,0)+Dc)
    rows=[o,n,np.arange(nC)]; cols=[n,o,np.arange(nC)]; vals=[-np.maximum(-F,0)-Dc,-np.maximum(F,0)-Dc]
    for name,(fc,v) in pf.items():
        np.add.at(diag,fc,np.maximum(v,0))
        if name in ('walls','obstacles') and s=='h': np.add.at(diag,fc,kw*A)
    vals.append(diag)
    return sp.csr_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(nC,nC))
t0=time.time(); Ms={s:build(s) for s in 'hw'}
pre={s:pyamg.smoothed_aggregation_solver(Ms[s],symmetry='nonsymmetric').aspreconditioner(cycle='V') for s in 'hw'}
print('assembled',round(time.time()-t0),'s',flush=True)
Ch=np.zeros(nC); Cw=np.full(nC,RH0*RHOW); CT=np.zeros(nC); maxRS=np.zeros(nC); t300=np.full(nC,np.nan); cond=np.zeros(nC)
on=[True]*len(UNITS); hist=[]; snaps={}; regstat={}
def fw(C,p):
    fc,v=pf[p]; return (C[fc]*v).sum()/v.sum() if v.sum()>0 else C[fc].mean()
def stats(ppm):
    return {k:dict(mean=float(ppm[ix].mean()),min=float(ppm[ix].min()),p10=float(np.percentile(ppm[ix],10)),frac300=float((ppm[ix]<300).mean())) for k,ix in REG.items()}
nst=int(round(TEND/dt))
for it in range(1,nst+1):
    t=it*dt; mh,mw=inj(t); sens=[]
    for i,u in enumerate(UNITS):
        pp=fw(Ch,u[1])/PPM; rh=fw(Cw,u[1])/RHOW; sens.append((pp,rh))
        if on[i] and (rh>RHMAX or pp>PPMMAX): on[i]=False
        elif (not on[i]) and rh<RHON and pp<PPMON: on[i]=True
    out=[]
    for s,C,m in (('h',Ch,mh),('w',Cw,mw)):
        b=V/dt*C
        for i,u in enumerate(UNITS):
            fi,vi=pf[u[0]]; Q=-vi.sum(); cin=fw(C,u[1])+(m if on[i] else 0.0)/Q
            np.add.at(b,fi,-vi*cin)
        x,info=spl.bicgstab(Ms[s],b,x0=C,rtol=1e-6,atol=1e-16,M=pre[s],maxiter=400)
        if info!=0:
            x,info=spl.bicgstab(Ms[s],b,x0=C,rtol=1e-5,atol=1e-16,M=pre[s],maxiter=1200)
        assert info==0,(s,info,t)
        out.append(np.maximum(x,0))
    Ch,Cw=out
    RS=Cw/RHOW+Ch/PPM*101325e-6/PEFF; over=RS>1
    if over.any():
        f=1/RS[over]; dh=Ch[over]*(1-f); dw=Cw[over]*(1-f); Ch[over]-=dh; Cw[over]-=dw; cond[over]+=(dh+dw)*V; RS[over]=1
    ppm=Ch/PPM; CT+=ppm*dt/60; maxRS=np.maximum(maxRS,RS); nw=np.isnan(t300)&(ppm>=300); t300[nw]=t
    if it%max(1,int(30/dt))==0:
        hist.append(dict(t=t,sensors=sens,on=list(on),mean=float(ppm.mean()),min=float(ppm.min()),cond_g=float(cond.sum()*1e3),
            reg={k:float(ppm[ix].mean()) for k,ix in REG.items()},regmin={k:float(ppm[ix].min()) for k,ix in REG.items()}))
    if it%int(300/dt)==0:
        print(f't={t:.0f} sensors {[round(s[0]) for s in sens]} ppm RH {[round(100*s[1]) for s in sens]}% on {on} mean {ppm.mean():.0f} min {ppm.min():.0f} cond {cond.sum()*1e3:.1f} g wall {time.time()-t0:.0f}s',flush=True)
    if int(round(t)) in SNAPS and abs(t-round(t))<dt/2:
        snaps[int(round(t))]=ppm.astype(np.float32); regstat[int(round(t))]=stats(ppm)
        np.savez_compressed(outdir+'/results.npz',CT=CT.astype(np.float32),maxRS=maxRS.astype(np.float32),t300=t300.astype(np.float32),cond=cond.astype(np.float32),**{f'ppm_{k}':v for k,v in snaps.items()})
        json.dump(dict(params=par,hist=hist,regstat=regstat,tdone=t),open(outdir+'/history.json','w'))
        print('  snapshot',int(round(t)),{k:round(v['mean']) for k,v in regstat[int(round(t))].items()},flush=True)
np.savez_compressed(outdir+'/results.npz',CT=CT.astype(np.float32),maxRS=maxRS.astype(np.float32),t300=t300.astype(np.float32),cond=cond.astype(np.float32),**{f'ppm_{k}':v for k,v in snaps.items()})
json.dump(dict(params=par,hist=hist,regstat=regstat,tdone=TEND),open(outdir+'/history.json','w'))
print('done',round(time.time()-t0),'s')
