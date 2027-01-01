from functools import cache
from itertools import combinations
from pilot import trees
from twowave import TwoWave
from guards import Leaf,prefixes
from git_replay import Index
def tips(t,p=b'r'):
    if not t[1]:yield p
    for i,ch in enumerate(t[1]):
        yield from tips(ch,p+b'/'+str(i).encode())
def subsets(a):
    for k in range(len(a)+1):
        yield from combinations(a,k)
def below(p,q):
    return p==q or q.startswith(p+b'/')
def nondom(pairs):
    return [(x,y) for x,y in sorted(set(pairs)) if not any(u<=x and v<=y and (u,v)!=(x,y) for u,v in pairs)]
states=hosts=cuts=0
def direct(names,nodes,internal):
    global states
    # At most one fresh spare at each node, and a possible file at internal nodes.
    D=[]
    for row in subsets(internal+[p+b'/u' for p in nodes]):
        if any(p!=q and below(p,q) for p in row for q in row):continue
        bad=any(p in internal or any(below(q,p) for q in names) for p in row)
        answer=tuple(sum(below(p,q) for q in row) for p in nodes)+tuple(p in row for p in internal)
        D.append((bad,answer))
    probes=range(len(D[0][1]))
    @cache
    def last(rows):
        global states
        assert states<1000000
        states+=1
        diff={sum(1<<j for j in probes if D[a][1][j]!=D[b][1][j])
              for a in rows if D[a][0] for b in rows if not D[b][0]}
        return next(len(q) for q in subsets(probes) if all(sum(1<<i for i in q)&m for m in diff))
    prices=[]
    for q in subsets(probes):
        groups={}
        for i,(_,a) in enumerate(D):
            groups.setdefault(tuple(a[j] for j in q),[]).append(i)
        costs=[len(q)+last(tuple(g)) for g in groups.values()]
        prices.append((max(costs),costs[0]))
    last.cache_clear()
    return nondom(prices)
def run(t,n):
    global hosts,cuts
    names=list(tips(t))
    internal=sorted({a for p in names for a in prefixes(p)})
    nodes=internal+names
    plan=TwoWave(names,{})
    actual=[(p.worst,p.empty) for p in plan.front]
    if n<=5:
        expect=direct(names,nodes,internal)
        assert expect==actual,(expect,actual,t)
    prices=[]
    for c in subsets(internal):
        scores=[]
        for active in subsets(c):
            assert cuts<1000000
            cuts+=1
            zero=set(c)-set(active)
            if any(below(p,q) for p in zero for q in active):continue
            scores.append(len(c)+sum(not any(below(a,p) for a in zero) and
                                     not any(p!=a and below(p,a) for a in active) for p in nodes))
        prices.append((max(scores),scores[0]))
    assert nondom(prices)==actual
    x=Leaf(0o100755,b'x')
    for k,line in enumerate(plan.front):
        costs=[]
        for spare in subsets(internal):
            for hit in [None,*nodes]:
                assert hosts<2000000
                hosts+=1
                idx=Index()
                for p in spare:
                    if hit is None or not below(hit,p):idx.change(p+b'/u',x)
                if hit:idx.change(hit,x)
                idx.work.clear()
                good,sizes=plan.validate(idx,k)
                cost=sum(sizes)
                assert good==(hit is None) and sum(idx.work.values())==cost<=line.worst
                costs.append(cost)
        assert max(costs)==line.worst and line.empty==costs[0]
for n in range(1,9):
    for t in trees(n):run(t,n)
    print(n,len(trees(n)),states,cuts,hosts,flush=True)
