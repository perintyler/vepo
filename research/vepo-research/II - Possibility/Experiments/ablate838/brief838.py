from ablate838 import E,json
from collections import Counter
rows=list(map(json.loads,(E/'main.log').read_text().splitlines()))
prior=list(map(json.loads,(E.parent/'donors837/main.log').read_text().splitlines()))
tags=['both','caller','provider','base','reverse','constant']
summary=Counter();data={}
for r in rows:
    if 'unknown' in r:print('guard',r['key'],r['tag'],r['j'],r['unknown'])
    data[r['key'],r['j'],r['tag']]=r
for row in prior:
    k,j=row['key'],row['j']
    for tag in tags:
        q=data[k,j,tag]
        if 'unknown' in q:continue
        if tag=='both':assert q['front']==row['front']
        if tag=='constant':assert all(len(a)==1 for a in q['front'].values())
        if tag in ['constant','reverse']:assert q['counts']==row['counts']
        summary.update(done=1,pairs=q['work'].get('pairs',0),degrees=len(q['counts']))
    for low,high in [('both','caller'),('both','provider'),('caller','base'),('provider','base')]:
        l,h=[data[k,j,tag].get('counts') for tag in (low,high)]
        if l is None or h is None:continue
        x=y=0
        for d in sorted(l.keys()|h.keys(),key=int):
            x+=l.get(d,0);y+=h.get(d,0)
            assert x<=y
            summary['shrunk']+=h.get(d,0)<l.get(d,0)
print(dict(summary))
total=Counter()
for k in sorted({r['key'] for r in prior}):
    rr=[data[k,j,t] for j in [0,1] for t in tags]
    if any('unknown' in r for r in rr):continue
    ds=set.intersection(*(set(r['counts']) for r in rr))
    s=Counter(common=len(ds))
    for r in rr:
        t=r['tag']+str(r['j'])
        s[t]=sum(len(r['front'][d])>1 for d in ds)
        total[t+'all']+=len(r['front'])
    total.update(s)
    print(k,dict(s))
print(dict(total))
