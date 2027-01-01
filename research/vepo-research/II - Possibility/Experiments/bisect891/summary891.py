from bisect891 import *
prior={}
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    print(r['key'],r['tag'],r['test'],r['stage'],str(r.get('error',''))[:70],
          [(c['memo'],c['depth'],c.get('rootsize'),c.get('coefficients')) for c in r.get('compilers',[])],
          [r.get(t,{}).get('coefficients') for t in ('forward','reverse')],r.get('volume'))
    for t in ('volume','active','lo','hi','rank','target'):
        if t in r:assert prior.setdefault((r['key'],t),r[t])==r[t]
