from panel824 import read
from collections import Counter
from fractions import Fraction
from itertools import groupby
for name in ['bytes','unit','signed']:
    c=Counter()
    worst=(0,'')
    for a in read("defect833"):
        if a['price']!=name:continue
        if 'unknown' in a:
            print(a['key'],a['unknown']);continue
        gap=a['gap']
        v=[Fraction(gap.get(str(j),[0,1])[0],gap.get(str(j),[0,1])[1]) for j in sorted(map(int,a['row']))]
        run=max((len(list(g)) for k,g in groupby(v,bool) if k),default=0)
        n=len(v)
        mx=max(v)
        c.update(dict(done=1,n=n,holes=a['holes'],vertices=a['h'],rat=v.count(0),integer=n-len(gap),costly=sum(y>1000 for y in v),ties=sum(t>1 for b,t in a['row'].values()),pairs=a['w'].get('pairs',0)))
        c['run']=max(c['run'],run)
        worst=max(worst,(mx,str(a['key'])))
        if name=='bytes':print(a['key'],n,v.count(0),n-len(gap),round(float(mx),2),run,a['holes'])
    print(name,dict(c),worst)
