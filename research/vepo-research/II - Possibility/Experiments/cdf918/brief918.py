from pathlib import Path
import json
E=Path(__file__).parent
r=json.load(open(E/'main.log'))
x=r['exact']
n=sum(x)
print(n,r['union'],r['union']/n)
print('marginals',[sum(v for j,v in enumerate(x) if j>>i&1)/n for i in range(6)])
print('support',[i for i,v in enumerate(x) if v])
print('exclusive',[(i,j) for i in range(6) for j in range(i) if not any(v for m,v in enumerate(x) if m>>i&1 and m>>j&1)])
for m in range(64):assert r['intersections'][m]==sum(v for j,v in enumerate(x) if (j&m)==m)
print('multiplicity',[sum(v for j,v in enumerate(x) if j.bit_count()==i)/n for i in range(7)])
z=next(s for s in map(json.loads,(E.parent/'choose898/main.log').read_text().splitlines()) if s['key']==16)
for tag in ['old','size','zero']:
    for s in z[tag]['samples']:
        print(tag,s['rank'],sum(1<<i for i,ids in enumerate(r['events']) if set(ids)<=set(s['active'])))
