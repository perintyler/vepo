"""Independent finite checks of exact counting, comparison, search and discovery."""
from itertools import combinations_with_replacement, product
from collections import Counter

if not __debug__:
    raise SystemExit("assertions required")


def bits(n):
    return tuple(''.join(x) for x in product('01',repeat=n))


def covers(c,x):
    return all(a in ('*',b) for a,b in zip(c,x,strict=True))


def mass(cs):
    return sum(1<<c.count('*') for c in cs)


def encode(cs):
    live=set()
    carries=0
    for c in cs:
        i=c.count('*')
        while i in live:
            live.remove(i)
            i+=1
            carries+=1
        live.add(i)
    assert len(cs)==len(live)+carries
    assert sum(1<<i for i in live)==mass(cs)
    return sorted(live,reverse=True)


def greedy(n,cs):
    assert mass(cs)<1<<n
    out=''
    for i in range(n):
        l,r=([c[1:] for c in cs if c[0] in ('*',b)] for b in '01')
        assert mass(l)+mass(r)==mass(cs)
        b=encode(r)<encode(l)
        assert b==(mass(r)<mass(l))
        out+='01'[b]
        cs=(l,r)[b]
        assert mass(cs)<1<<(n-i-1)
    return out


def partitions(sets,rest,chosen=()):
    if not rest:
        yield chosen
        return
    x=min(rest)
    for c,row in sets.items():
        if x in row and row<=rest:
            yield from partitions(sets,rest-row,chosen+(c,))


def scan(n,fam):
    known=[]
    while mass(known)<1<<n:
        x=greedy(n,known)
        c,=(c for c in fam if covers(c,x))
        assert c not in known
        known.append(c)
    assert sorted(fam)==sorted(known)


checks=Counter()
for n in range(4):
    words=bits(n)
    sets={c:{x for x in words if covers(c,x)}
          for c in map(''.join,product('01*',repeat=n))}
    for r in range(4):
        for cs in combinations_with_replacement(sets,r):
            counts=Counter(x for c in cs for x in sets[c])
            assert mass(cs)==counts.total()
            encode(cs)
            checks['menus']+=1
            if mass(cs)<len(words):
                assert not counts[greedy(n,cs)]
                checks['found']+=1
            elif mass(cs)==len(words):
                assert (len(counts)==len(words))==(max(counts.values())==1)
                checks['false stops']+=int(len(counts)<len(words))
    for fam in partitions(sets,set(words)):
        scan(n,fam)
        checks['partitions']+=1
        checks['calls']+=len(fam)
scan(3,['000','111','*01','1*0','01*'])
print(checks)


def choose(c,u):
    while len(c)>1:
        m=len(c)//2
        if sum(c[:m])-sum(u[:m])>=sum(c[m:])-sum(u[m:]):
            c,u=c[:m],u[:m]
        else:
            c,u=c[m:],u[m:]
    return c[0]-u[0]


tot=0
for c in product(range(3),repeat=4):
    for u in product(range(4),repeat=4):
        tot+=1
        missing=sum(max(0,a-b) for a,b in zip(c,u,strict=True))
        excess=sum(max(0,b-a) for a,b in zip(c,u,strict=True))
        assert sum(u)+missing==sum(c)+excess
        if sum(u)<sum(c):
            assert choose(c,u)>0
print("capacities",tot)
c=(1,0,0,0,1,1,1,0)
u=(1,0,0,0,1,1,0,0)
assert sum(u[:4])<sum(u[4:]) and c[:4]==u[:4] and choose(c,u)==1
