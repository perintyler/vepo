from panel824 import read
from collections import Counter
c=Counter()
for r in read('width825'):
    if 'unknown' in r:
        print(r['key'],r['unknown'])
        continue
    l,h=r['small'],r['large']
    print(r['key'],r['d'],r['k0'],l['k'],h['k'],r['W'],r['saved'],r['b0'],l['value'],l['ties'],h['ties'],r.get('bill'))
    c.update(dict(done=1,positive=r['W']>0,gaps=r['W'],varies=l['k']<h['k'],blocks=l['work'].get('block',0)))
print(dict(c))
