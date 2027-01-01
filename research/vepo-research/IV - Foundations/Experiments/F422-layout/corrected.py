from pathlib import Path
from collections import Counter
from itertools import product
import json
from edit_index import EditIndex,ReadPlan
units=0
events=json.loads((Path(__file__).resolve().parent.parent/'F421-revisions/input.json').read_text())
assert [e[0] for e in events]==[361,370,378,391,403,411,420]
assert all(len(e[3])==3 for e in events)
def charge(k):
    global units
    assert units+k<=899500
    units+=k
def check(w,counts,offsets):
    groups=[0,15,1]
    pools=[iter([9*g+i for i in order]) for g,order in zip(groups,offsets)]
    revisions=[]
    charge(1000)
    for row,event in zip(counts,events):
        slots=[next(p) for n,p in zip(row,pools) for _ in range(n)]
        assert len(slots)==3 and max(row)==w
        def pair(s):
            g,j=divmod(s,9)
            return g,(g if g<14 else (g-14-j)%14)*9+j
        assert max(max(Counter(c).values()) for c in zip(*map(pair,slots)))==w
        revisions.append(dict(zip(event[3],slots)))
    hist=Counter()
    for i in range(7):
        index=EditIndex(28)
        active=[]
        for revision in revisions[i:]:
            charge(200)
            for s in revision.values():
                index.transition(s,now_changed=True)
                active.append(s)
            plan=ReadPlan(index.first_batch())
            hist[len(plan.addresses)]+=1
            assert plan.decode(index.second_batch(plan))==tuple(sorted(active))
    print(w,sorted(hist.items()),sum(i*x for i,x in hist.items()))
allslots=list(range(9))
check(1,[(1,1,1)]*7,[allslots,range(2,9),allslots])
check(2,[(2,1,0)]*3+[(1,2,0)]*2+[(0,1,2)]*2,
      [[0]+list(range(2,9)),allslots,range(1,9)])
check(3,[(3,0,0)]*3+[(0,3,0)]*3+[(0,0,3)],[allslots]*3)
# Relax all layouts to run lengths of one-group or two-group windows.
def upper(n,cap):
    charge(1)
    if not n:return 0
    return max(k*(k+1)//2+upper(n-k,cap) for k in range(1,min(n,cap)+1))
assert (upper(7,5),upper(7,3))==(18,13)
print('with replay',2*units)
