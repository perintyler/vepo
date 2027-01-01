"""Given a boundary-feasible interval family, output five event-feasible subplans."""
from itertools import permutations,product
from collections import Counter
def patterns(ids):
    if not ids: return ((),)*5
    if len(ids)==1: return ((),(),(),ids,ids)
    x,y=ids
    return ((),(),(x,),(y,),ids)

def fits(ids,sizes,cap):
    return len(ids)<=2 and sum(sizes[x] for x in ids)<=cap

def step(cols,incoming,outgoing,sizes,cap):
    assert Counter(cols)==Counter(patterns(incoming))
    same=set(incoming)&set(outgoing)
    # The construction can also be implemented with a constant-size matching.
    allowed=[]
    for x in cols:
        a=set(x)
        allowed.append(set(y for y in patterns(outgoing) if
                      a&same==set(y)&same and fits(a.union(y),sizes,cap)))
    for nxt in permutations(patterns(outgoing)):
        if all(y in allowed[i] for i,y in enumerate(nxt)):
            return nxt
    raise AssertionError((cols,incoming,outgoing,sizes,cap))

def exhaust():
    c=Counter()
    for k in range(9):
      for a,b in product(range(3),repeat=2):
        for t in range(min(a,b)+1):
          before=tuple(range(a))
          after=tuple(range(t))+tuple(range(a,a+b-t))
          for sizes in product(range(k+1),repeat=a+b-t):
            if fits(before,sizes,k) and fits(after,sizes,k):
                step(patterns(before),before,after,sizes,k)
                c[a,b,t]+=1
    print('local feasible',sum(c.values()),sorted(c.items()))
    assert sum(c.values())<=200000

def construct(events,ends,sizes,cap):
    # Events are plus/minus pairs encoded by a second visit to the same interval.
    cols=patterns(())
    ans=[set() for _ in cols]
    active=set()
    for row in events:
        old=tuple(sorted(active))
        for x in row: active.symmetric_difference_update([x])
        new=tuple(sorted(active))
        assert fits(new,sizes,cap)
        cols=step(cols,old,new,sizes,cap)
        for i,col in enumerate(cols): ans[i].update(col)
    assert not active
    assert Counter(x for plan in ans for x in plan)==Counter({x:2 for x in ends})
    for plan in ans:
        for row in events:
            for x in row:
                if x in plan: active.symmetric_difference_update([x])
                assert fits(active,sizes,cap)
        assert not active
    return [''.join(sorted(s)) for s in ans]

def cycle():
    rows=['a','bea','cb','dce','d']
    sizes=dict(zip('abcde',[3,2,2,3,1]))
    plans=construct(rows,sizes,sizes,3)
    print('cycle',plans)
    assert all(len(p)==2 for p in plans)
    legal=[]
    for mask in product([0,1],repeat=5):
        chosen=set(x for x,y in zip(sizes,mask) if y)
        active=set()
        for x in ''.join(rows):
            if x in chosen: active.symmetric_difference_update([x])
            if not fits(active,sizes,3): break
        else: legal.append(''.join(sorted(chosen)))
    assert max(map(len,legal))==2
    weights=[1,0,3,5]
    for w in product(weights,repeat=5):
        value=lambda p:sum(w[ord(x)-97] for x in p)
        assert 5*max(map(value,plans))>=2*sum(w)
    print('legal',legal,'weighted checks',len(weights)**5)
if __name__=='__main__':
    exhaust()
    cycle()
