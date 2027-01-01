import json,pathlib
from collections import Counter
logs=pathlib.Path(__file__).with_name("second.log").read_text().splitlines()
cases=[(line.split()[1],json.loads(line.split()[2])) for line in logs if line.startswith('graph ')]
assert len(cases)==16
for i in range(2,5):
    rows=[(t,x,y,m,d,s,k,count,p) for t,(_,_,rr) in cases for x,y,*rest in rr for m,d,s,k,count,p in [rest[i-2]]]
    gains=[(s-k,t,x,y,m,d,s,k,p) for t,x,y,m,d,s,k,count,p in rows if s>k]
    print(i,len(rows),[sum(r[j] for r in rows) for j in (4,5,6,7)],len(gains),Counter(r[1] for r in gains),max(gains),max(r[7] for r in rows))
    for t,x,y,m,d,s,k,count,p in rows:
        if i==2:assert d==s
for t,(pred,_,rr) in cases:
    edges=[(i,j)for i,m in enumerate(pred)for j in range(len(pred))if m>>j&1]
    u=set(range(len(pred)))
    comp=[]
    while u:
        c={u.pop()}
        while True:
            old=len(c)
            for i,j in edges:
                if i in c or j in c:c|={i,j}
            if old==len(c):break
        u-=c
        comp.append(len(c))
    print(t,len(pred),len(edges),sorted((x for x in comp if x>1),reverse=True),comp.count(1))
