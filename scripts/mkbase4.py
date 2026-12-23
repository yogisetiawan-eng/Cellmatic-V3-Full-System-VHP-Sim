"""Base OpenFOAM case (mesh only) for the CCS10 15 mm voxel grid with 8 Puroxia ports as patches."""
import numpy as np, os, sys, json
C=sys.argv[1]; g=json.load(open('/home/user/ccs/out/geom15.json')); P=g['P']/1000; LO=np.array(g['LO'])/1000; N=g['N']; HI=LO+np.array(N)*P
H=lambda cls,obj,loc='': f'FoamFile\n{{\n    version 2.0;\n    format ascii;\n    class {cls};\n    {"location "+chr(34)+loc+chr(34)+";" if loc else ""}\n    object {obj};\n}}\n'
for d in ('system','constant','0'): os.makedirs(f'{C}/{d}',exist_ok=True)
x0,y0,z0=LO; x1,y1,z1=HI
open(C+'/system/blockMeshDict','w').write(H('dictionary','blockMeshDict')+f'''
convertToMeters 1;
vertices (({x0} {y0} {z0}) ({x1} {y0} {z0}) ({x1} {y1} {z0}) ({x0} {y1} {z0}) ({x0} {y0} {z1}) ({x1} {y0} {z1}) ({x1} {y1} {z1}) ({x0} {y1} {z1}));
blocks (hex (0 1 2 3 4 5 6 7) ({N[0]} {N[1]} {N[2]}) simpleGrading (1 1 1));
boundary ( walls {{ type wall; faces ((0 4 7 3)(1 2 6 5)(0 1 5 4)(3 7 6 2)(0 3 2 1)(4 5 6 7)); }} );
''')
# port centres (mm) from the STEP: 31 mm through-holes (IS) and 30 mm holes (STACK end walls)
PORTS={'IMG_back':('x',2280,298),'FLO_win':('x',1170,-80),'FLO_lo':('x',716,-321),'FLO_hi':('x',716,409),'RX_lo':('x',2519,-321),'RX_hi':('x',2519,631),
       'STL_hi':('y-',0,928),'STL_lo':('y-',0,-928),'STR_hi':('y+',0,928),'STR_lo':('y+',0,-928)}
acts=[];pats=[]
for k,(ax,a,z) in PORTS.items():
    if ax=='x': b=((x0-0.005),a/1e3-0.0155,z/1e3-0.0155,(x0+0.005),a/1e3+0.0155,z/1e3+0.0155)
    elif ax=='y-': b=(a/1e3-0.0155,y0-0.005,z/1e3-0.0155,a/1e3+0.0155,y0+0.005,z/1e3+0.0155)
    else: b=(a/1e3-0.0155,y1-0.005,z/1e3-0.0155,a/1e3+0.0155,y1+0.005,z/1e3+0.0155)
    acts.append(f' {{ name {k}; type faceSet; action new; source boxToFace; box ({b[0]:.4f} {b[1]:.4f} {b[2]:.4f})({b[3]:.4f} {b[4]:.4f} {b[5]:.4f}); }}')
    acts.append(f' {{ name {k}; type faceSet; action subset; source patchToFace; patch walls; }}')
    pats.append(f' {{ name {k}; patchInfo {{ type patch; }} constructFrom set; set {k}; }}')

ZPORTS={'ROOF_FLO':(0,1050),'ROOF_RX':(0,2300)}
for k,(xc,yc) in ZPORTS.items():
    b=(xc/1e3-0.0155,yc/1e3-0.0155,1.071-0.005,xc/1e3+0.0155,yc/1e3+0.0155,1.071+0.005)
    acts.append(f' {{ name {k}; type faceSet; action new; source boxToFace; box ({b[0]:.4f} {b[1]:.4f} {b[2]:.4f})({b[3]:.4f} {b[4]:.4f} {b[5]:.4f}); }}')
    acts.append(f' {{ name {k}; type faceSet; action subset; source patchToFace; patch obstacles; }}')
    pats.append(f' {{ name {k}; patchInfo {{ type patch; }} constructFrom set; set {k}; }}')
    PORTS[k]=('z+',yc,0)

IPORTS={'IMG_in':(-881,2314,344),'FLO_in':(-911,994,44)}
for k,(xp,a,z) in IPORTS.items():
    b=(xp/1e3-0.005,a/1e3-0.0155,z/1e3-0.0155,xp/1e3+0.005,a/1e3+0.0155,z/1e3+0.0155)
    acts.append(f' {{ name {k}; type faceSet; action new; source boxToFace; box ({b[0]:.4f} {b[1]:.4f} {b[2]:.4f})({b[3]:.4f} {b[4]:.4f} {b[5]:.4f}); }}')
    acts.append(f' {{ name {k}; type faceSet; action subset; source patchToFace; patch obstacles; }}')
    pats.append(f' {{ name {k}; patchInfo {{ type patch; }} constructFrom set; set {k}; }}')
    PORTS[k]=('x',a,z)
open(C+'/system/topoSetDict','w').write(H('dictionary','topoSetDict')+'actions (\n'+'\n'.join(acts)+'\n);\n')
open(C+'/system/createPatchDict','w').write(H('dictionary','createPatchDict')+'pointSync false;\npatches (\n'+'\n'.join(pats)+'\n);\n')
open(C+'/system/controlDict','w').write(H('dictionary','controlDict')+'application simpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime 1; deltaT 1; writeControl timeStep; writeInterval 1; writeFormat binary; writePrecision 8; runTimeModifiable true;\n')
open(C+'/system/fvSchemes','w').write(H('dictionary','fvSchemes')+'ddtSchemes { default steadyState; } gradSchemes { default Gauss linear; } divSchemes { default none; } laplacianSchemes { default Gauss linear corrected; } interpolationSchemes { default linear; } snGradSchemes { default corrected; }\n')
open(C+'/system/fvSolution','w').write(H('dictionary','fvSolution')+'solvers {} SIMPLE {}\n')
json.dump(PORTS,open(C+'/ports.json','w'))
