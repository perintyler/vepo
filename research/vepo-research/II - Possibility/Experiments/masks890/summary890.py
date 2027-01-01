from masks890 import *
prior={}
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(r['key'],r['tag'],r['test'],r['stage'],str(r.get('error',''))[:70],
          [(c['memo'],c['depth'],c.get('width'),c.get('coefficients')) for c in r.get('compilers',[])],
          [r.get(t,{}).get('coefficients') for t in ('forward','reverse')],r.get('volume'))
    for t in ('volume','active','lo','hi','rank','target'):
        if t in r:assert prior.setdefault((r['key'],t),r[t])==r[t]
    if r['key']==48:
        old=json.loads((E.parent/'reverse888/main.log').read_text().splitlines()[0])
        for t in ('volume','active','lo','hi','rank','target','steps'):assert old[t]==r[t],t
        for x,y in zip(old['compilers'],r['compilers']):
            for k in ('memo','gates','proof','live','coefficients'):assert x[k]==y[k],k
    print(r['compilers'][0])

