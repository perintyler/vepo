from itertools import combinations_with_replacement
from staging import Cost,simulate,run,worst,choose
from random import Random
import json
from pathlib import Path
ops=0
def step(n):
    global ops
    assert ops+n<=900000
    ops+=n
def check(trial):
    n=len(trial.first)
    words=['F'*(n-i)+'S'+'F'*j+'S' for batch in (trial.first,trial.second) for i,row in enumerate(batch) for j in row]
    assert len(words)==len(set(words))
    trie={w[:k] for w in words for k in range(1,len(w)+1)}
    assert trial.cost==Cost(len(words),len(trie),sum(map(len,words)))
    return len(trie)
rand=Random(238)
for n in range(1,7):
    best=10**8
    tables=list(combinations_with_replacement(range(1,n+2),n))
    for z in (range(1<<(n*n)) if n<=3 else [rand.randrange(1<<(n*n)) for _ in range(25)]):
        step(n*(n+1)**2+len(tables)+1)
        mask=tuple(tuple(j+1 for j in range(n) if z>>(i*n+j)&1) for i in range(n))
        held={}
        for g in tables:
            key=tuple(tuple(v<=j for j in row) for v,row in zip(g,mask))
            held.setdefault(key,[]).append(g)
        peak=0
        for group in held.values():
            needed=tuple(tuple(j for j in range(1,n+1) if len({g[i]<=j for g in group})==2) for i in range(n))
            for g in group:
                trial=simulate(mask,g)
                assert trial.second==needed and trial.values==g
                peak=max(peak,check(trial))
        forcing=worst(mask)
        assert peak==check(forcing)
        best=min(best,peak)
    print(n,'best tested',best,ops)
for n in (8,16,32,48):
    step(4*n*(n+1)**2)
    trial=choose(n)
    check(trial)
    print(n,trial.cost,ops)
# F234 competing models match their measured heavy-history signatures
for v in (1,2):
    step(4)
    def drive(word):
        x=2
        out=[]
        for a in word:
            if x<0:out.append(1)
            elif a=='F':
                x=max(x-1,0)
                out.append(0)
            else:
                x=(v,2)[x-1] if x else -1
                out.append(2)
        return out
    assert [drive('F'*i+'SS')[-2:] for i in range(3)]==[[2,2],[2,2],[2,1]]
    trial=run(((1,),),lambda mask:((drive('FSFSS')[-1]==1,),))
    assert trial.values==(v,)
    print('simulated',v,trial,ops)
r,=json.loads(Path('syntax.json').read_text())['results']
assert r['status']=='clean' and len(r['files'])==98 and r['delta_id']=='156cbb1736610cbad3306e7380734bf4d351713043ea17774c166f245c7555d0'
