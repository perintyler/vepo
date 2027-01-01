from itertools import permutations
from collections import Counter
from trial_parts import E,W,D
# Before observing the second bit of either path, both terminal gates and both
# first path gates are live. The remaining unknown bits are fixed by type.
T=Counter()
def show(order,k):
    gates={0,1}
    for start,typ in ((2,'H'),(4,'U')):
        a,b=sorted([start,start+1],key=order.index)
        gates.add(a)
        if k==typ:gates.add(b)
    seen=set()
    seeds=set()
    steps=[]
    states=[]
    price=0
    for i in order:
        x,y=E[i]
        states.append((i,tuple(steps),frozenset(seeds),frozenset(seen)))
        ok=i in gates
        if ok:
            q={x,y}-seen
            if len(q)==2:seeds.add(i)
            price+=sum(W[v] for v in q)-(len(q)==2)*D[i] if q else min(W[x],W[y])
            seen.update(q)
        steps.append((i,ok))
    first=None
    for t,(i,hist,used,visited) in enumerate(states):
        if i<2:
            if used:first=t,'accept';break
        else:
            if E[i][0] not in visited:
                first=t,'reject' if E[i][1] not in visited else ('rejectH' if i<4 else 'rejectU')
                break
    assert first is not None
    return first,states[first[0]],price,len(seeds)
for order in permutations(range(6)):
    results=[show(order,k) for k in 'HUZ']
    action,history,_,_=results[0]
    assert all(r[:2]==(action,history) for r in results)
    kind=action[1]
    T[kind]+=1
    if kind=='accept':assert results[1][-1]>=2
    elif kind=='rejectU':assert results[1][-2]>=17
    else:assert results[0][-2]>=17
print(T)

