from panel844 import E,json
from collections import Counter
data={}
for r in map(json.loads,(E.parent/'ablate838/main.log').read_text().splitlines()):
    data[r['key'],r['j'],r['tag']]=r
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
    if 'outer' in r and r['tag']=='provider':
        print(r['j'],r['mode'],len(r['outer']),sum(u[0]<u[3] for u in r['outer'].values()),sum(r['counts'].values()))
    if 'outer' not in r:continue
    data[r['key'],r['j'],r['tag']]=r
    if 'outer' not in r:continue
    assert set(r['outer'])==set(r['counts'])
    for d,(l,b,c,h,top) in r['outer'].items():
        assert l<=h<=top and b>=c and (l<h)==(b>c)
        if 'front' in r:assert (len(r['front'][d])>1)==(l<h)
for j in [0,1]:
    for lo,hi in [('both','provider'),('provider','base'),('caller','base')]:
        x,y=[data[143,j,t].get('counts') for t in [lo,hi]]
        if x and y:
            a=b=0
            for d in sorted(x.keys()|y.keys(),key=int):
                a+=x.get(d,0);b+=y.get(d,0)
                assert a<=b
total=Counter()
assert len(data)==72
for k in sorted(set(a for a,j,t in data)):
    rr=[r for r in data.values() if r['key']==k]
    if any('outer' not in r for r in rr):
        print('missing endpoint',k)
        continue
    ds=set.intersection(*(set(r['counts']) for r in rr))
    s=Counter(common=len(ds))
    for r in rr:
        t=r['tag']+str(r['j'])
        s[t]=sum(r['outer'][d][0]<r['outer'][d][3] for d in ds)
        total[t+'all']+=len(r['outer'])
    total.update(s)
    print(k,dict(s))
print(dict(total))
