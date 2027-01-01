from grades import Grades
from attached import History
from guards import compile_edits,put,Guard,Leaf
from progress import _bits
from functools import reduce
from operator import and_
total=compatible=0
for sizes,edges in [((1,),[]),((2,),[]),((3,),[]),((1,1),[]),((1,1),[(0,1)])]:
    start=0;jobs=[]
    for m in sizes:
        jobs.append(compile_edits(put(bytes([65+i]),Leaf(0o100644,b'x'),Guard.ABSENT) for i in range(start,start+m)))
        start+=m
    h=History(jobs,edges)
    n=len(jobs)
    X=[x for x in range(1<<len(h.down)) if all(not h.down[i]&~x for i in _bits(x))]
    def sub(a,b):return not a&~b
    def introduced(x):return sum(h.groups[i] for i in _bits(x&((1<<n)-1)))
    maps=[]
    for s in range(1<<(len(X)-1)):
        closed={X[-1]}|{X[i] for i in _bits(s)}
        if any(a&b not in closed for a in closed for b in closed):continue
        total+=1
        f={x:reduce(and_,(v for v in closed if sub(x,v))) for x in X}
        if not all(sub(introduced(f[x]),x>>n) for x in X):continue
        S=sum(1<<i for i in range(start) if all(not sub(f[1<<(i+n)],f[x]) for x in X if not x>>(i+n)&1))
        keep=h.codec(S).index.keep
        assert all(x&keep==f[x]&keep for x in X)
        assert all(sub(introduced(f[x]),introduced(x)|((x>>n)&S)) for x in X)
        maps.append((f,S,keep))
    count=0
    for f,s,k in maps:
        for g,t,l in maps:
            if not all(f[g[x]]==f[x] for x in X):continue
            assert sub(s,t)
            z=Grades(h,[s,t],[(0,1)])
            assert z.codes[1].index.size<=len(set(g.values()))
            for x in X:
                a,b=[code.index.rank(x&code.index.keep) for code in z.codes]
                assert z.convert(1,0,b)==a and g[x]&(k|l)==x&(k|l)
            count+=1
    print(sizes,edges,len(X),len(maps),count)
    compatible+=count
print(total,compatible)
