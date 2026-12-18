"""Make a simpleFoam case from the meshed base.
usage: mkflow.py <name> '<json config>'
config: {"units":[["STL_lo","STR_hi",0.002778],...], "mwfan":16 (m3/h each, 0=off), "fans":[{"box":[x0,y0,z0,x1,y1,z1] (m), "U":[ux,uy,uz]}], "iters":1500}"""
import sys, os, json, shutil
name=sys.argv[1]; cfg=json.loads(sys.argv[2]); B=os.environ.get('MESH','/home/user/ccs/case/mesh'); C=f'/home/user/ccs/case/{name}'
if os.path.exists(C): shutil.rmtree(C)
os.makedirs(C+'/constant',exist_ok=True); shutil.copytree(B+'/constant/polyMesh',C+'/constant/polyMesh'); shutil.copytree(B+'/system',C+'/system')
json.dump(cfg,open(C+'/config.json','w'),indent=1)
H=lambda cls,obj: f'FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n'
ports=json.load(open(B+'/ports.json'))
ins={u[0]:u[2] for u in cfg['units']}; outs={}
for u in cfg['units']: outs[u[1]]=outs.get(u[1],0)+u[2]
wall='{ type noSlip; }'
def ub(p):
    if p in ins: return f'{{ type flowRateInletVelocity; volumetricFlowRate {ins[p]}; value uniform (0 0 0); }}'
    if p in outs: return f'{{ type flowRateOutletVelocity; volumetricFlowRate {outs[p]}; value uniform (0 0 0); }}'
    return wall
def sb(p,wallbc,inl,val):
    if p in ins: return inl
    if p in outs: return f'{{ type inletOutlet; inletValue uniform {val}; value uniform {val}; }}'
    return '{ type calculated; value uniform 0; }' if 'nutk' in wallbc else '{ type zeroGradient; }'
def field(cls,nm,dim,val,wallbc,inl,vec=False):
    b='walls '+wallbc+' obstacles '+wallbc+'\n'+''.join(f' {p} {(ub(p) if vec else sb(p,wallbc,inl,val))}\n' for p in ports)
    return H(cls,nm)+f'dimensions {dim}; internalField uniform {val};\nboundaryField {{\n{b}}}\n'
os.makedirs(C+'/0',exist_ok=True)
open(C+'/0/U','w').write(field('volVectorField','U','[0 1 -1 0 0 0 0]','(0 0 0)',wall,None,vec=True))
open(C+'/0/k','w').write(field('volScalarField','k','[0 2 -2 0 0 0 0]',1e-4,'{ type kqRWallFunction; value uniform 1e-4; }','{ type turbulentIntensityKineticEnergyInlet; intensity 0.05; value uniform 1e-4; }'))
open(C+'/0/omega','w').write(field('volScalarField','omega','[0 0 -1 0 0 0 0]',1.0,'{ type omegaWallFunction; value uniform 1; }','{ type turbulentMixingLengthFrequencyInlet; mixingLength 0.005; value uniform 1; }'))
open(C+'/0/nut','w').write(field('volScalarField','nut','[0 2 -1 0 0 0 0]',0,'{ type nutkWallFunction; value uniform 0; }','{ type calculated; value uniform 0; }'))
pb='walls { type zeroGradient; } obstacles { type zeroGradient; }\n'+''.join(f' {p} {{ type zeroGradient; }}\n' for p in ports)
open(C+'/0/p','w').write(H('volScalarField','p')+'dimensions [0 2 -2 0 0 0 0]; internalField uniform 0;\nboundaryField {\n'+pb+'}\n')
open(C+'/constant/transportProperties','w').write(H('dictionary','transportProperties')+'transportModel Newtonian; nu 1.56e-05;\n')
open(C+'/constant/turbulenceProperties','w').write(H('dictionary','turbulenceProperties')+'simulationType RAS; RAS { RASModel kOmegaSST; turbulence on; printCoeffs off; }\n')
it=cfg.get('iters',1500)
open(C+'/system/controlDict','w').write(H('dictionary','controlDict')+f'''application simpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime {it}; deltaT 1;
writeControl timeStep; writeInterval {it}; purgeWrite 1; writeFormat binary; writePrecision 8; runTimeModifiable true;

''')
open(C+'/system/fvSchemes','w').write(H('dictionary','fvSchemes')+'''ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; grad(U) cellLimited Gauss linear 1; }
divSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U); div(phi,k) bounded Gauss upwind; div(phi,omega) bounded Gauss upwind; div((nuEff*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear corrected; } interpolationSchemes { default linear; } snGradSchemes { default corrected; } wallDist { method meshWave; }
''')
open(C+'/system/fvSolution','w').write(H('dictionary','fvSolution')+'''solvers {
 p { solver GAMG; smoother GaussSeidel; tolerance 1e-7; relTol 0.05; }
 "(U|k|omega)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-8; relTol 0.1; } }
SIMPLE { nNonOrthogonalCorrectors 0; consistent yes; pRefCell 0; pRefValue 0; residualControl { p 1e-4; U 1e-5; "(k|omega)" 1e-5; } }
relaxationFactors { equations { U 0.9; ".*" 0.8; } fields { p 1; } }
''')
open(C+'/system/decomposeParDict','w').write(H('dictionary','decomposeParDict')+'numberOfSubdomains 4; method simple; simpleCoeffs { n (1 4 1); delta 0.001; }\n')
# fans: MW fans (geometry openings) + extra fans
g=json.load(open('/home/user/ccs/out/geom15.json'))
fans=[]
q=cfg.get('mwfan',16)
if q>0:
    for k in ('MW1_fan','MW2_fan'):
        b=g['openings'][k]; A=(b[3]-b[2])*(b[5]-b[4])*1e-6
        fans.append(dict(box=[b[0]/1e3,b[2]/1e3,b[4]/1e3,b[1]/1e3,b[3]/1e3,b[5]/1e3],U=[q/3600/A,0,0],name=k))
# the FLO's own fan: it exhausts through the backpack HEPA, which draws chamber
# air in through the window in its front. Q in m3/h, 0 = not running.
qf=cfg.get('floflow',0)
if qf>0:
    b=[-0.893,0.920,-0.110,-0.863,1.220,0.190]  # real HEPA face, 300 x 300 mm
    A=(b[4]-b[1])*(b[5]-b[2])
    fans.append(dict(box=b,U=[-qf/3600/A,0,0],name='floExhaust'))
for i,f in enumerate(cfg.get('fans',[])): fans.append(dict(box=f['box'],U=f['U'],name=f.get('name',f'fan{i}')))
if fans:
    acts=''.join(f' {{ name {f["name"]}; type cellSet; action new; source boxToCell; box ({f["box"][0]} {f["box"][1]} {f["box"][2]})({f["box"][3]} {f["box"][4]} {f["box"][5]}); }}\n' for f in fans)
    open(C+'/system/topoSetDictFan','w').write(H('dictionary','topoSetDict')+'actions (\n'+acts+');\n')
    fo=''.join(f'{f["name"]} {{ type vectorFixedValueConstraint; active yes; selectionMode cellZone; cellZone {f["name"]}; fieldValues {{ U ({f["U"][0]} {f["U"][1]} {f["U"][2]}); }} }}\n' for f in fans)
    open(C+'/system/fvOptions','w').write(H('dictionary','fvOptions')+fo)
print(C,'fans',[(f['name'],[round(u,2) for u in f['U']]) for f in fans])
