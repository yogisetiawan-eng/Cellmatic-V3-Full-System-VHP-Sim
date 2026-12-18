set -e
cd /home/user/ccs
for C in G1 G0; do
  ( time bash scripts/solve.sh $C ) > case/$C.run 2>&1
  T=$(ls -d case/$C/[0-9]* | sed 's#.*/##' | sort -n | tail -1)
  FLUID=/home/user/ccs/out/fluid15b.npy OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
    /tmp/ocpenv/bin/python scripts/vhp_ccs.py case/$C $T res/$C > res/$C.log 2>&1
  echo "$C done" >> /home/user/ccs/res/chainG.status
done
echo ALLDONE >> /home/user/ccs/res/chainG.status
