from itertools import product,combinations
from collections import Counter,deque
from evidence import letter,then,regular,apply,accepts
def subsets(items):
    return [s for n in range(len(items)+1) for s in combinations(items,n)]
def sim(state,r,e):
    if state is None:return None
    out=[]
    for i,p in enumerate(state):
        if i in r and len(set(p))>1:return None
        g=list(range(len(p))) if i in r else list(p)
        for a,b in e:
            u,v=sorted([g[a],g[b]])
            g=[u if z==v else z for z in g]
        out.append(tuple(g))
    return tuple(out)
stats=Counter()
for k,n in [(2,1),(2,2),(2,3),(3,1),(3,2)]:
    alphabet={letter(k,n,r,e):(r,e) for r in subsets(range(n)) for e in subsets(list(combinations(range(k),2)))}
    start=((0,)*k,)*n
    def closure(x,action):
        seen={x}
        q=deque([x])
        while q:
            x=q.popleft()
            for a in alphabet:
                y=action(x,a)
                if y not in seen:seen.add(y);q.append(y)
        return list(seen)
    states=closure(start,lambda x,a:sim(x,*alphabet[a]))
    blocks=closure(letter(k,n,[],[]),then)
    maps={f:tuple(apply(x,f) for x in states) for f in blocks}
    assert len(set(maps.values()))==len(blocks)
    for f in blocks:
        assert then(f,f) in (f,None)
        for a,args in alphabet.items():
            assert maps[then(f,a)]==tuple(sim(x,*args) for x in maps[f])
            stats['actions']+=len(states)
    signatures=[tuple(accepts(x) for x in states)]
    for _ in range(2):
        prev=list(zip(*signatures))
        one=list(signatures)
        for a in alphabet:
            for s in signatures:
                one.append(tuple(s[states.index(x)] for x in maps[a]))
        signatures=one
    assert len(set(zip(*signatures)))==len(states)
    tally=Counter()
    for f in blocks:
        yes=any(then(then(f,g),f)==f for g in blocks)
        assert regular(f)==yes
        tally[('regular' if yes else 'irregular')+(' zero' if f is None else ' idem' if then(f,f)==f else ' nil')]+=1
    stats['pairs']+=len(blocks)**2
    print(k,n,len(states),len(blocks),tally,flush=True)
print(stats)
