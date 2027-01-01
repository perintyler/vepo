from panel824 import read
from collections import Counter
tot=Counter()
for a,r in zip(read("secant831"),read("probe830")):
    w=Counter(a['work'])
    c=sum(w[k] for k in ['nodescan','term','group','degrees','pairs'])
    b=Counter(r['work'])
    prev=sum(b[k] for k in ['nodescan','term','group','degrees','pairs'])
    print(a['key'],w['chords'],w['corner'],w['search'],w['longest'],w['bisect'],w['nodescan'],w['pairs'],b['pairs'],c,prev,a.get('unknown',''))
    if 'front' in a:tot.update(dict(done=1,chords=w['chords'],corners=w['corner'],price=w['search'],nodes=w['nodescan'],term=w['term'],group=w['group'],degrees=w['degrees'],pairs=w['pairs'],prev=b['pairs'],old=prev,new=c,beats=c<prev,ends=w['end'],ep=w['endpoint_pairs'],es=w['endpoint_scans'],early=w['early'],sort=w['sort']+w['resort'],extensions=w['extend'],cert=w['cert'],fallback=w['bisect']))
print(dict(tot))
