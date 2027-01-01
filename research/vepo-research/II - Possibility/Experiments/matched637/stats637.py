from pathlib import Path
from collections import Counter
import json
data=list(map(json.loads,(Path(__file__).parent/'main.log').read_text().splitlines()))
assert len(data)==36
C=Counter()
for z in data:
    if not z['seed']:
        x=z
        continue
    assert z['pair']==x['pair'] and z['changed']>0
    if z['pair']==[16,0]:continue
    C['changed']+=z['changed']
    C['added']+=z['added']
    C[z['stage']]+=1
    if 'K' in z:
        C['width_delta']+=z['ordering']['width']-x['ordering']['width']
        C['wider']+=z['ordering']['width']>x['ordering']['width']
    if z['stage']!='verified':continue
    a=z['synthesis']['pairs']
    b=x['synthesis']['pairs']
    k,h=z['K'],x['K']
    for name,test in [('all',True),('smaller',k<h),('matched',k<=2*h and h<=2*k),('equal',k==h)]:
        if test:
            C[name,'higher' if a>b else 'tie' if a==b else 'lower']+=1
    print(z['pair'],z['seed'],round(a/b,3),round(k/h,4),z['advance'],z['decoder']['gates'])
print(C)
