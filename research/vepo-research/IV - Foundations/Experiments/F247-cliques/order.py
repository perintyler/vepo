from itertools import permutations,combinations,product
from random import Random
from collections import Counter
rng=Random(247)
used=0

def tick(n):
    global used
    assert used+n<=600000
    used+=n

def setup(m,h):
    pairs=list(combinations(range(m),2))
    events=[(g,a,b,s) for g in range(h+1) for a,b in pairs for s in range(4)
            if (g,s) not in ((0,0),(h,3))]
    masks={}
    for w in permutations(range(m+h)):
        if [x for x in w if x>=m]!=list(range(m,m+h)):continue
        hit=0
        g=0
        seen=set()
        for x in w:
            if x<m:seen.add(x)
            else:g+=1
            for i,(gap,a,b,state) in enumerate(events):
                if g==gap and state==2*(a in seen)+(b in seen):hit|=1<<i
        masks[w]=hit
    cuts={w:tuple(sum(w.index(t)<w.index(i) for t in range(m,m+h)) for i in range(m)) for w in masks}
    moves={w:[w[:i]+(w[i+1],w[i])+w[i+2:] for i in range(len(w)-1)] for w in masks}
    def test(r):
        tick(len(masks))
        left={w for w,x in masks.items() if r&x==0}
        comp={}
        cnt=0
        while left:
            cnt+=1
            todo=[left.pop()]
            for w in todo:
                assert comp.setdefault(cuts[w],cnt)==cnt
                for v in moves[w]:
                    if v in left:
                        left.remove(v)
                        todo.append(v)
        assert cnt<=(h+1)**(m//2)
        for q,i in comp.items():
            for j in range(m):
                t=q[:j]+(q[j]+1,)+q[j+1:]
                assert comp.get(t,i)==i
        return cnt
    return events,test

for m,h,reps in ((2,1,0),(2,2,0),(2,3,0),(3,2,400),(3,3,300),(4,2,120),(4,3,65),(5,2,1)):
    events,test=setup(m,h)
    mask=sum(1<<i for i,(g,a,b,s) in enumerate(events) if a%2==0 and b==a+1 and s==1+g%2)
    exact=test(mask)
    assert exact==(h+1)**(m//2)
    if not reps:
        cases=range(1<<len(events))
    else:
        cases=[sum(1<<i for i in rng.sample(range(len(events)),rng.randrange(1,14))) for _ in range(reps)]
    print(m,h,exact,sorted(Counter(map(test,cases)).items()))
print(used)
