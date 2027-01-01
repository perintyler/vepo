from donors837 import E,json
from collections import Counter
a=list(map(json.loads,(E/'main.log').read_text().splitlines()))
def info(r,ds):
    return dict(n=len(ds),positive=sum(len(r['front'][d])>1 for d in ds),priceeq=sum(r['outer'][d][0]==int(d) for d in ds),constant=sum(r['outer'][d][0]==r['outer'][d][-1] for d in ds),points=sum(len(r['front'][d]) for d in ds),miss=sum(len(r['miss'].get(d,[])) for d in ds))
tot=[Counter(),Counter(),Counter(),Counter()]
for l,r in zip(a[::2],a[1::2]):
    if 'unknown' in l or 'unknown' in r:
        print(l['key'],l.get('unknown'),r.get('unknown'))
        continue
    ds=l['counts'].keys()&r['counts'].keys()
    u,v=info(l,ds),info(r,ds)
    print(l['key'],u,v)
    for i,t in enumerate([l,r]):
        all=info(t,t['counts'])
        print(i,all,t['work'].get('pairs',0))
        tot[i].update(all)
        tot[i+2].update(info(t,ds))
for x in tot:print(dict(x))
