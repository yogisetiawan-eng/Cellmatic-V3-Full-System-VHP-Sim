set -e
source /usr/share/openfoam/etc/bashrc 2>/dev/null || true
C=/home/user/ccs/case/$1; cd $C
if [ -f system/topoSetDictFan ]; then
  topoSet -case $C -dict system/topoSetDictFan > log.topoSetFan 2>&1
  setsToZones -case $C -noFlipMap > log.setsToZones 2>&1
  grep -E "cellSet .* now size|Size of cellSet|Read .*cells" log.topoSetFan | tail -8 || true
fi
decomposePar -case $C -force > log.decompose 2>&1
mpirun --allow-run-as-root -np 4 simpleFoam -case $C -parallel > log.simpleFoam 2>&1
reconstructPar -case $C -latestTime > log.reconstruct 2>&1
rm -rf processor*
ls -d [0-9]*/ | tail -1
