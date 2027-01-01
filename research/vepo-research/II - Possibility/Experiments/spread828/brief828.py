from width825 import read
from collections import Counter
allc=Counter()
for a in read('spread828'):
    w=Counter(a['work'])
    b=a['base']
    c=sum(w[k] for k in ['nodescan','term','group','degrees','pairs'])
    print(a['key'],int(a['prior']),a['gap'],a['bottom'],w['tries'],w['keep'],w['pairs'],c,b,len(a.get('front',[])),a.get('miss'),a.get('flat'),a.get('bill'),a.get('unknown',''))
    allc.update(dict(total=1,top=a['gap']==0,bottom=a['bottom']==0))
    if 'unknown' not in a:
        allc.update(dict(done=1,fresh=not a['prior'],one=w['tries']==1,prior=a['prior'],less=c<b,two=c<2*b,dich=c<b*a['calls'],base=b,compare=c,model=b*a['calls'],vertices=a['h'],front=len(a['front']),missing=len(a['miss']),flat=len(a['flat']),some=bool(a['miss']),pairs=w['pairs'],degrees=w['degrees'],term=w['term'],scan=w['nodescan'],group=w['group'],extend=w['extend'],sort=w['sort']))
print(dict(allc))
