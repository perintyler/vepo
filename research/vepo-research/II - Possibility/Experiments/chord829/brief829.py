from panel824 import read
from collections import Counter
tot=Counter()
for a,r in zip(read("chord829"),read("spread828")):
    w=Counter(a['work'])
    c=sum(w[k] for k in ['nodescan','term','group','degrees','pairs'])
    b=Counter(r['work'])
    prev=sum(b[k] for k in ['nodescan','term','group','degrees','pairs'])
    print(a['key'],w['chords'],w['corners'],w['search'],w['nodescan'],w['pairs'],b['pairs'],c,prev,a.get('unknown',''))
    if 'front' in a:tot.update(dict(done=1,chords=w['chords'],corners=w['corners'],price=w['search'],nodes=w['nodescan'],term=w['term'],group=w['group'],degrees=w['degrees'],pairs=w['pairs'],prev=b['pairs'],old=prev,new=c,beats=c<prev,cold=c+2*r['base'],wins=c+2*r['base']<prev))
print(dict(tot))
