from panel824 import read
from collections import Counter
tot=Counter()
ref=read("address823")

for r in read("bytes824"):
    a,b=r["minimum"],r["maximum"]
    if 'unknown' in a or 'unknown' in b:
        print(r['key'],a.get('unknown'),b.get('unknown'))
        continue
    m,t=a['bill'],b['bill']
    u=next(z for z in ref if z['key']==r['key'])
    assert all(m<=o['bill'][1]<=t for o in u['answers'])
    w=Counter(a['work'])
    print(r['key'],r['d'],r['k'],m,t,a['ties'],b['ties'],round(t/m,4) if m else None,a.get('fee'),b.get('fee'))
    tot.update(dict(done=1,both=m!=t,double=t>=m*2,base=a['base'].get('block',0),pairs=w['pairs'],join=w['join'],states=w['states'],sort=w['prices']))
print(dict(tot))
