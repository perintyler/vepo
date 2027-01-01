import json,math,itertools,ast
from pathlib import Path
from collections import Counter
data=json.loads(Path('offers.json').read_bytes())
names=json.loads(Path('../feedback73/three.json').read_bytes())[0]
assert sorted(names)==sorted(p for p,r in data.items() if r!=[[0,1,1]])
a,b=json.loads(Path('cover.json').read_text())
b=ast.literal_eval(Path('focus.txt').read_text().splitlines()[0].split('} ')[1].split(' Counter')[0])+((0,0),)*20
plans=[]
for goal in [a,b]:
    t=[]
    for p,(k,h) in zip(names,goal,strict=True):
        q=next((n-f for c,f,n in data[p] if n>f),0)
        assert h==min(k,q) and k<=data[p][-1][-1]-data[p][-1][1]
        t.append(k)
    plans.append(t)
first=[(i,k) for i in (0,6) for k in [1,2]]
print('first',[(names[i],k) for i,k in first])
schedules=[]
for t in plans:
    keys=[(i,j) for i,k in enumerate(t) for j in range(1,k+1)]
    seq=first+[x for x in keys if x not in first]
    assert sorted(seq)==keys and len(seq)==len(set(seq))==81
    schedules.append(seq)
print('union',len(set.union(*map(set,schedules))))
out={}
checks=Counter()
vals={}
for d in range(3):
    for neg in itertools.combinations(range(81),d):
        j=int(sum(i<4 for i in neg)==2)
        deleted=[schedules[j][i] for i in neg]
        checks[j]+=1
        sig=j,tuple(sorted((p,next(c for c,f,n in data[names[p]] if r<=n-f)) for p,r in deleted))
        if sig not in vals:
            dp=[1]*21
            for i,k in enumerate(plans[j]):
                chosen=[r for p,r in schedules[j] if p==i and (p,r) not in deleted]
                menu={}
                for c,f,n in data[names[i]]:
                    v=f+sum(r<=n-f for r in chosen)
                    menu.setdefault(v,c)
                assert menu
                if menu=={1:0}:continue
                checks['scalar']+=sum(21-c for c in menu.values())
                dp=[max(v*dp[e-c] for v,c in menu.items() if c<=e) for e in range(21)]
            assert dp[-1]>=10**12
            vals[sig]=dp[-1]
        out[neg]=vals[sig]
print('verification',checks,len(vals),min((v,k) for k,v in out.items()))
print('backup',[(k,v) for k,v in out.items() if k and max(k)<4 and len(k)==2])
assert len(out)==3322 and checks['scalar']<=1000000
Path('policy.json').write_text(json.dumps(dict(first=first,names=names,plans=plans)))
