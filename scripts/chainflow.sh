cd /home/user/ccs
while ! grep -q real case/$1.run 2>/dev/null; do sleep 20; done
( (time bash scripts/solve.sh $2) > case/$2.run 2>&1 )
