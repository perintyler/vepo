from graph import project
from itertools import combinations
from random import Random
rng=Random(282)
count=0
def charge(n):
    global count
    assert count+n<=1400000
    count+=n
def cases(a,b,w):
    facts={}
    for A in combinations(range(a+b),a):
        z=''.join('A' if i in A else 'B' for i in range(a+b))
        if 'A'*w in z or 'B'*w in z:continue
        names=[(int(c=='B'),z[:i+1].count(c)) for i,c in enumerate(z)]
        facts[z]={(i,z[:i].count('A')) for i in range(1,a+b)}
        facts[z]|={(c,k,l) for i,(c,k) in enumerate(names) for d,l in names[i+1:i+w+1] if d!=c}
    return facts
def test(F):
    global panels,negative,triples
    panels+=1
    charge(len(facts))
    keep=[G for G in facts.values() if F<=G]
    S=project(a,b,w,[p for p in F if len(p)==2],[p for p in F if len(p)==3],charge)
    if not keep:
        negative+=1
        assert S is None
        return
    assert S=={t:tuple(sorted({i for G in keep for i in range(a+1) if (t,i) in G})) for t in range(1,a+b)}
    index={(t,i):sum(1<<k for k,G in enumerate(keep) if (t,i) in G) for t in S for i in S[t]}
    for x,y,z in combinations(index.values(),3):
        charge(1)
        triples+=1
        assert not (x&y and y&z and x&z) or x&y&z
panels=negative=triples=0
for a,b in [(2,2),(2,3),(3,3)]:
    for w in range(2,a+b+1):
        facts=cases(a,b,w)
        test(set())
        for G,H in combinations(facts.values(),2):test(G&H)
        for G in facts.values():test(G)
        allfacts=sorted(set.union(*facts.values()))
        for _ in range(40):test(set(rng.sample(allfacts,rng.randint(1,6))))
        print(a,b,w,panels,negative,triples,count,flush=True)
for k in (2,4,8,16,32):
    S=project(2*k,2*k,3*k-1,[],[(0,1,2*k),(1,1,2*k)],charge)
    assert S=={t:tuple(sorted({z[:t].count('A') for z in ['A'*k+'B'*(2*k)+'A'*k,'B'*k+'A'*(2*k)+'B'*k]})) for t in range(1,4*k)}
    T=project(2*k,2*k,4*k,[],[],charge)
    assert sum(map(len,T.values()))==(2*k+1)**2-2
    print('family',k,sum(map(len,S.values())),sum(max(q)-min(q)+1 for q in S.values()),sum(map(len,T.values())),count)
