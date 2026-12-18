cd /home/user/ccs
while ! grep -q "^done" res/$1.log 2>/dev/null; do sleep 30; done
shift
for c in "$@"; do
  T=$(ls -d case/$c/[0-9]* | sed 's#.*/##' | sort -n | tail -1)
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 /tmp/ocpenv/bin/python scripts/vhp_ccs.py case/$c $T res/$c > res/$c.log 2>&1
done
