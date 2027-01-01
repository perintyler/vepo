from pack659 import *
from caller_projection import OFFSET,eliminate,fold
from math import prod

def blocks(p):
    lines=Path(__file__).with_name("pack.log").read_text().splitlines()
    return [list(map(tuple,block)) for i,r,q,block,x in (json.loads(l[6:]) for l in lines if l.startswith("block ")) if tuple(i)==p]

def joint(V,B,D,domain,w):
    R=sorted(B)+[(-OFFSET-j,t) for j in sorted(D) for t in D[j]]
    flags={100000+j:r for j,r in enumerate(domain)}
    R+=[(-t,*r) for t,r in flags.items()]
    selectors={OFFSET+j for j in D}
    assert all(0<i<OFFSET for i in V) and all(i<100000 for i in selectors)
    pending,R,_=eliminate(V,R,w,100)
    R,alias=fold(R,selectors)
    pending,R,_=eliminate(pending,R,w,1000000)
    assert not pending
    R,last=fold(R,set(alias.values()))
    group={j:last[alias[OFFSET+j]] for j in D}
    edges=[]
    for r in R:
        assert all(-t in flags or -t in selectors for t in r)
        callers=tuple(-t for t in r if -t not in flags)
        active=frozenset(flags[-t] for t in r if -t in flags)
        assert callers
        edges.append((callers,active))
    return group,edges

def conditions(full,group,edges,w):
    ids={}
    left=defaultdict(set)
    right=defaultdict(set)
    for j in sorted(group):
        pair=(full.group[j],group[j])
        bit=ids.setdefault(pair,1<<len(ids))
        left[pair[0]].add(bit)
        right[pair[1]].add(bit)
    terms=[]
    for e,t in edges:
        H=[right[b] for b in e]
        w.charge("term",prod(map(len,H)),200000)
        terms.extend((sum(part),t) for part in product(*H))
    tests=set()
    for e in full.edges:
        for part in product(*(left[i] for i in e)):
            v=sum(part)
            w.charge('matches',len(terms))
            matches={t for z,t in terms if z&v==z}
            if frozenset() in matches:continue
            test=frozenset(t for t in matches if not any(z<t for z in matches))
            tests.add(test)
    return tests

def solve(p,V,B,T,D,records):
    A=fixed(p)
    groups=blocks(p)
    universe=sorted(set().union(*groups))
    assert set(universe)<=T-A and len(universe)==sum(map(len,groups))
    w=Work()
    P=Projection(V,sorted(B|T),D)
    index,edges=joint(V,B|A,D,universe,w)
    tests=conditions(P,index,edges,w)
    print('flags',p,len(A),len(groups),len(universe),len(edges),len(tests),Counter(map(len,tests)),dict(w))
    hits=[]
    for choice in product(*groups):
        selected=set(choice)
        w.charge('queries',1,1000000)
        if all(any(r<=selected for r in row) for row in tests):hits.append(choice)
    print('bound',p,len(A)+len(groups),prod(map(len,groups)),len(hits))
    for i in [0,-1] if len(hits)>1 else range(len(hits)):
        C=Projection(V,sorted(B|A|set(hits[i])),D)
        assert not list(missed(C,P,w)) and not list(missed(P,C,w))
        print('example',p,i,hits[i])
    for row in sorted(tests,key=lambda r:sorted(map(sorted,r))):
        print('need',p,sorted(map(sorted,row)))
    if hits:print('ties',p,[[len(set(c[i] for c in hits)),len(group)] for i,group in enumerate(groups)])
if __name__=='__main__':
    for args in instances():solve(*args)
