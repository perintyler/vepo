"""Anonymous failures in separate groups with overlapping dependencies."""
from collections import Counter
from functools import cache
from math import comb

if not __debug__: raise RuntimeError
charged=Counter()


def tick(name,count=1):
    if charged.total()+count>180000:
        raise RuntimeError("aggregate")
    charged[name]+=count


@cache
def U(t,k):
    tick("cell")
    if k==1:
        return 1<<t
    if k>t+1:
        return 0
    return min((1<<t)//k,U(t-1,k)+U(t-1,k-1))


def lower(g,d):
    t=0
    while U(t,d)<g:
        t+=1
    return t+1


def codes(t,k,g):
    tick("tree")
    assert g<=U(t,k)
    if not g:
        return []
    if k==1:
        return [(i+1,) for i in range(g)]
    y=min(U(t-1,k),g)
    left=codes(t-1,k,y)
    right=codes(t-1,k-1,g-y)
    taken=set(v for group in left for v in group)
    free=(i for i in range(1,1<<t) if i not in taken)
    return left+[(next(free),*(v+(1<<t) for v in group)) for group in right]


def worlds(g,d):
    pool=(1<<(g*d))-1
    losses=[]
    for i in range(g):
        group=((1<<d)-1)<<(i*d)
        losses.extend(group^(1<<(i*d+j)) for j in range(d))
    return pool,losses+[0]


def compile_tree(t,g,d):
    words=[v for group in codes(t,d,g) for v in group]+[0]
    assert len(set(words))==g*d+1
    queries={}
    pool,losses=worlds(g,d)
    for depth in range(t+1):
        layer={}
        shift=t-depth
        for i,w in enumerate(words):
            tick("compile")
            prefix=w>>(shift+1)
            key=(depth,prefix)
            yes,no=layer.setdefault(key,[[],[]])
            (no if (w>>shift)&1 else yes).append(i)
        for key,(success,failure) in layer.items():
            q=pool
            for i in success:
                q &= ~losses[i]
            assert all(q&losses[i] for i in failure)
            queries[key]=q
    return words,queries


def replay(t,g,d):
    words,tree=compile_tree(t,g,d)
    pool,losses=worlds(g,d)
    decode=dict(zip(words,losses))
    for expected,lost in zip(words,losses):
        prefix=read=0
        for step in range(t+1):
            tick("probe")
            q=tree[step,prefix]
            failed=bool(q&lost)
            if not failed:
                read |= q
            prefix=2*prefix+failed
        assert prefix==expected
        tick("final")
        last=pool & ~decode[prefix] & ~read
        assert not last&lost and read|last==pool^lost


def optimum(g,d):
    pool,losses=worlds(g,d)

    @cache
    def fits(states,read,b):
        tick("oracle")
        if len(states)==1:
            return b>0 or read==pool^states[0]
        if len(states)>1<<b:
            return False
        q=pool^read
        while q:
            tick("trial")
            fail=tuple(f for f in states if q&f)
            yes=tuple(f for f in states if not q&f)
            if yes and fits(yes,read|q,b-1) and (not fail or fits(fail,read,b-1)):
                return True
            q=(q-1)&(pool^read)
        return False
    for b in range(1,g*d+1):
        if fits(tuple(losses),0,b):
            return b
    raise AssertionError


for g,d in [(1,2),(1,3),(1,4),(1,5),(2,2),(2,3),(3,2)]:
    cost=optimum(g,d)
    print("direct",g,d,lower(g,d),cost)
    assert lower(g,d)<=cost<=lower(g,d)+1
print("oracle",charged.total())
for t in range(1,10):
    for d in range(2,t+2):
        g=U(t,d)
        assert g<=sum(comb(t,i) for i in range(d-1,t+1))
        replay(t,g,d)
    print("capacity",t,[U(t,k) for k in range(2,t+2)])
print("compiler",charged.total())
for d in [4,8,16,32,64,128]:
    g=(1<<d)//d
    l=lower(g,d)
    print("many",d,l,l+1)
print(charged,charged.total())

