set -e
source /usr/share/openfoam/etc/bashrc 2>/dev/null || true
C=$1; FLUID=$2
blockMesh -case $C > $C/log.blockMesh 2>&1
/tmp/ocpenv/bin/python - "$C" "$FLUID" <<'PY'
import numpy as np, os, sys
C,F=sys.argv[1],sys.argv[2]
fl=np.load(F)
os.makedirs(C+'/constant/polyMesh/sets',exist_ok=True)
idx=np.nonzero(fl.transpose(2,1,0).ravel())[0]
with open(C+'/constant/polyMesh/sets/fluid','w') as f:
    f.write('FoamFile\n{\n    version 2.0;\n    format ascii;\n    class cellSet;\n    location "constant/polyMesh/sets";\n    object fluid;\n}\n'+f'\n{len(idx)}\n(\n'); f.write('\n'.join(map(str,idx))); f.write('\n)\n')
print('fluid cells',len(idx))
PY
subsetMesh -case $C fluid -patch obstacles -overwrite > $C/log.subsetMesh 2>&1
topoSet -case $C > $C/log.topoSet 2>&1
createPatch -case $C -overwrite > $C/log.createPatch 2>&1
/tmp/ocpenv/bin/python - "$C" <<'PY'
import re,sys
p=sys.argv[1]+'/constant/polyMesh/boundary'; s=open(p).read()
i=s.find('obstacles'); j=s.find('}',i)
blk=s[i:j]; blk2=re.sub(r'type\s+\w+;','type            wall;',blk,1); blk2=re.sub(r'inGroups\s+[^;]*;','inGroups        1(wall);',blk2)
if 'inGroups' not in blk2: blk2=blk2.replace('{','{\n        inGroups        1(wall);',1)
s=s[:i]+blk2+s[j:]; open(p,'w').write(s)
for m in re.finditer(r'\n    (\w+)\n    \{(.*?)\n    \}',s,re.S): print(m.group(1), re.search(r'nFaces\s+(\d+)',m.group(2)).group(1), re.search(r'type\s+(\w+)',m.group(2)).group(1))
PY
