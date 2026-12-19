import json, numpy as np, os
EXP=json.load(open('/home/user/ccs/scripts/experiments.json'))
out={}
for e in EXP:
    c=e['case']; h=json.load(open(f'res/{c}/history.json')); t=str(e.get('snap',1800))
    s=h['regstat'][t]; cfg=json.load(open(f"case/{e.get('flow',c)}/config.json"))
    cond=[x for x in h['hist'] if x['t']<=int(t)][-1]['cond_g']
    sens=[x for x in h['hist'] if x['t']<=int(t)][-1]['sensors']
    out[c]=dict(label=e['label'],note=e['note'],units=cfg['units'],fans=[f['name'] for f in cfg.get('fans',[])],
        q=h['params']['QCOND'],qd=h['params']['QDWELL'],blower=cfg['units'][0][2]*3600,cond_g=cond,
        sensors=[round(x[0]) for x in sens], rh=[round(100*x[1]) for x in sens],
        reg={k:dict(mean=round(v['mean']),min=round(v['min']),f300=round(100*v['frac300'],1)) for k,v in s.items()})
json.dump(out,open('/mnt/project-files/ccs10-separated/results/summary.json','w'),indent=1)
for c,v in out.items():
    r=v['reg']; print(f"{v['label']:28s} blower {v['blower']:5.0f} inj {v['q']}/{v['qd']} fans {len(v['fans'])} | open {r['open_all']['mean']:4d} FLO {r['in_FLO']['mean']:4d} IMG {r['in_IMAGER']['mean']:4d} RX {r['in_RX']['mean']:4d} MW {r['in_MW1']['mean']:4d}/{r['in_MW2']['mean']:4d} ISC {r['recess_cab1']['mean']:4d} cond {v['cond_g']:.0f}g")
