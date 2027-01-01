from panel824 import read
from collections import Counter
for name in ['bytes','unit','signed']:
    c=Counter()
    for a in read("chain834"):
        if a['price']!=name:continue
        if 'unknown' in a:
            print(a['key'],a['unknown']);continue
        w=Counter(a['w'])
        cost=sum(w[k] for k in ['corners','walk','tie','fallback'])
        assert cost<=w['base']
        c.update(w)
        c.update(dict(done=1,n=a['size'],cost=cost,less=cost<w['base']))
        if name=='bytes':print(a['key'],w['base'],cost,w['tie'],w['fallback'],w['hit'],w['missing'])
    print(name,dict(c))
