from pilot import trees
from triwave import TriWave,singleton
from itertools import combinations
from guards import Leaf,prefixes
from git_replay import Index
def tips(t,p=b'r'):
    if not t[1]:yield p
    for i,ch in enumerate(t[1]):
        yield from tips(ch,p+b'/'+str(i).encode())
def subsets(xs):
    for k in range(len(xs)+1):
        yield from combinations(xs,k)
def under(p,q):
    return p==q or q.startswith(p+b'/')
x=Leaf(0o120000,b'x')
count=tests=unproved=choices=0
for n in range(1,9):
    for t in trees(n):
        names=list(tips(t))
        above=sorted({p for k in names for p in prefixes(k)})
        nodes=names+above
        if above:
            s=singleton(nodes)
            bound=n
            for cuts in subsets(above[1:]):
                choices+=1
                assert choices<1000000
                blocks={}
                for p in nodes:
                    key=tuple(q for q in cuts if under(q,p))
                    blocks[key]=blocks.get(key,0)+1
                bound=min(bound,len(cuts)+max(blocks.values()))
            assert bound==s.worst
            for p in nodes:
                assert p in s.last({q:under(q,p) for q in s.cuts})
        try:plan=TriWave(names,{})
        except ValueError as err:
            assert str(err) in ('unproved child tightness','no matching preliminary count')
            unproved+=1
            continue
        count+=1
        for joint in range(1+plan.joint):
            peak=0
            for spares in subsets(above):
                for hit in [None,*nodes]:
                    tests+=1
                    assert tests<2000000
                    i=Index()
                    for p in spares:
                        if hit is None or not under(hit,p):i.change(p+b'/u',x)
                    if hit:i.change(hit,x)
                    i.work.clear()
                    good,trace=plan.validate(i,joint)
                    assert good==(hit is None) and len(trace)<=3+joint
                    assert sum(trace)==sum(i.work.values())<=plan.worst
                    if not hit and not spares and joint:assert sum(trace)==1
                    peak=max(peak,sum(trace))
            assert peak==plan.worst
    print(n,choices,count,unproved,tests)
