"""Compare interval certificates against optimal explicit state paths."""
from collections import Counter
from itertools import product
if not __debug__:raise RuntimeError
events=Counter(reserve=8000)
def tick(key,n=1):
    if events.total()+n>190000:raise RuntimeError(events)
    events[key]+=n

def greedy(trace,avoid=0):
    guards=(avoid,) if avoid else ()
    cuts=[]
    assignments=[]
    start=positive=0
    negative=list(guards)
    for i,(p,ns) in enumerate(trace):
        tick("extend")
        old=positive
        positive|=p
        negative.extend(ns)
        witness=next((q for q in negative if q&positive==q),None)
        if witness is not None:
            if any(q&p==q for q in ns+guards):return None
            cuts.append((start,i-1,witness))
            assignments.append(old)
            start=i
            positive=p
            negative=list(ns+guards)
    assignments.append(positive)
    assert all(a<=b for a,b,_ in cuts)
    assert all(b<c for (_,b,_),(c,_,_) in zip(cuts,cuts[1:]))
    prev=0
    for i,x in enumerate(assignments):
        end=cuts[i][1]+1 if i<len(cuts) else len(trace)
        assert all(x&p==p and all(x&q!=q for q in ns+guards) for p,ns in trace[prev:end])
        prev=end
    return len(cuts)

def path(trace,dim,avoid=0):
    states={x:0 for x in range(1<<dim) if not avoid or x&avoid!=avoid}
    for p,ns in trace:
        tick("state",len(states))
        states={x:min(cost+(x!=y) for y,cost in states.items())
                for x in range(1<<dim) if x&p==p and all(x&q!=q for q in ns)
                and (not avoid or x&avoid!=avoid)}
        if not states:return None
    return min(states.values())

alphabet=((1,()),(2,()),(0,(1,)),(0,(2,)),(0,(3,)),(1,(2,)),(3,()))
for k in range(1,5):
    hist=Counter()
    for trace in product(alphabet,repeat=k):
        tick("trace")
        for a in (0,3):
            i=greedy(trace,a)
            assert i==path(trace,2,a)
            hist[(a,i)]+=1
    print("observations",k,hist,events.total(),flush=True)

for probes,cover in (((1,2,4),3),((1,3,5,6),2),((1,7),1)):
    for b in range(3):
        want=1+(b+1)*(cover-1)
        def solve():
            for length in range(1,want+1):
                for schedule in product(probes,repeat=length):
                    tick("schedule")
                    trace=[(a,()) for a in schedule]
                    need=greedy(trace,7)
                    if need is None or need>b:
                        assert need==path(trace,3,7)
                        return schedule
        winner=solve()
        assert len(winner)==want
        print("forced",probes,b,winner,events.total(),flush=True)

yes,no=(1,()),(0,(1,))
for s in ((yes,no,yes),(no,no,no),(yes,yes,yes),(yes,no,yes,no)):
    print("tree-only projection",s,greedy(s))
print(events,events.total())

