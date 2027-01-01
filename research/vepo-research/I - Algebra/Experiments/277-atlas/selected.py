from pathlib import Path
import json
from collections import Counter
p=Path(__file__).parent
s=json.loads((p.parent/'264-portfolio/workflow.json').read_text())
r=json.loads((p/'route.json').read_text())
assert r[-1]==len(s['jobs'])-1
work=span=pairs=0
counts=Counter()
time={}
for a,b in zip([-1]+r,r):
    (_,w,names),=[row for row in s['jobs'][b] if row[0]==a]
    work+=w
    t=w+max((time.get(n,0) for n in names),default=0)
    span=max(span,t)
    for n in names:
        time[n]=t
        pairs+=counts[n]
        counts[n]+=1
print(len(r),work,span,pairs)
assert (work,span,pairs)==(5790,4772,16296) and set(counts)==set(s['target'])
