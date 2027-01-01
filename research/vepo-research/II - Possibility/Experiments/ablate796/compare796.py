from pathlib import Path
import json
from collections import Counter
home=Path(__file__).parent
def logs(k):
    rows=[json.loads(l) for l in (home/(k+'.log')).read_text().splitlines()]
    assert len(rows)==26
    return rows
def scores(x):
    w=x['arithmetic']
    r=x['reverse']
    return Counter(pairs=w['pairs'],splits=r.get('block',0),updates=r.get('updates',0),
                   combined=w['pairs']+r.get('block',0),states=r.get('outside',0),terms=w['terms'],
                   coeff=w['coefficients'])
ref=logs('../panel795/new')
for tag in ['plain','large']:
    paired=[]
    win=Counter()
    tie=Counter()
    for x,y in zip(ref,logs(tag)):
        assert all(x[k]==y[k] for k in ('name','d','delay'))
        if 'unknown' in y:
            print('unknown',tag,x['name'],y['unknown'])
            continue
        assert x['counts']==y['counts'] and x['compiler']==y['compiler']
        p,q=scores(x),scores(y)
        for k in p:
            win[k]+=int(p[k]<q[k])
            tie[k]+=int(p[k]==q[k])
        paired.append((x['name'],p,q))
        print(tag,x['name'],p['pairs'],q['pairs'],p['splits'],q['splits'],p['combined']-q['combined'])
    print('counts',tag,len(paired),dict(win),dict(tie))
    for name,f in [('all',lambda n:True),('early',lambda n:type(n)==list and n[0][1]!=0),('late',lambda n:type(n)==list and n[0][1]==0)]:
        a,b=Counter(),Counter()
        for n,p,q in paired:
            if f(n):
                a.update(p)
                b.update(q)
        print('paired',tag,name,dict(a),dict(b))
