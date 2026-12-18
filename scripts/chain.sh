# wait for flow case $1 to finish, then start flow $2 (optional) and transport of $1
cd /home/user/ccs
while ! grep -q real case/$1.run 2>/dev/null; do sleep 20; done
if [ -n "$2" ]; then ( (time bash scripts/solve.sh $2) > case/$2.run 2>&1 & ); fi
T=$(ls -d case/$1/[0-9]* | sed 's#.*/##' | sort -n | tail -1)
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nohup /tmp/ocpenv/bin/python scripts/vhp_ccs.py case/$1 $T res/$1 > res/$1.log 2>&1
