import json,sys,numpy as np,os
rows=[]
for c in sys.argv[1:]:
    h=json.load(open(f'res/{c}/history.json')); t=max(int(k) for k in h['regstat']); s=h['regstat'][str(t)]
    last=h['hist'][-1]
    rows.append((c,t,last['cond_g'],{k:(v['mean'],v['min'],v['frac300']) for k,v in s.items()}))
keys=list(rows[0][3])
print(f"{'region':14s}"+''.join(f"{c:>22s}" for c,_,_,_ in rows))
print(f"{'':14s}"+''.join(f"{'mean/min/<300':>22s}" for _ in rows))
for k in keys:
    print(f"{k:14s}"+''.join(f"{v[3][k][0]:8.0f}{v[3][k][1]:7.0f}{v[3][k][2]*100:6.0f}%" for v in rows))
print(f"{'condensate g':14s}"+''.join(f"{v[2]:21.1f} " for v in rows))
print('t =',[r[1] for r in rows])
