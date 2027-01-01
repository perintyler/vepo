from collections import Counter,deque
from itertools import permutations,product
from barriers import optimize
from test_barriers import problem
from guards import apply
stats=Counter()
for n in range(1,5):
    possible=list(permutations(range(n),2))
    for mask in range(1<<len(possible)):
        arcs=[e for i,e in enumerate(possible) if mask>>i&1]
        best=max(sum(order.index(u)>order.index(v) for u,v in arcs) for order in permutations(range(n)))
        value,order=optimize(n,arcs)
        assert best==value
        stats['graphs']+=1
        stats['orders']+=1 if n==1 else [0,1,2,6,24][n]
        if n<4 or mask%37==0:
            r=problem(n,arcs)
            state=dict(r.plan.inputs)
            for atom in r.atoms:state=apply(atom,state)
            assert state==dict(r.plan.outputs)
            for root in r.plan.roots:
                state=dict(r.plan.inputs)|{root+b'/other':r.plan.inputs[0][1]}
                for atom in r.atoms:
                    state=apply(atom,state)
                    if state is None:break
                assert state is None
                stats['extra']+=1
            stats['scripts']+=1
print(stats,flush=True)

def bfs(n,arcs):
    r=problem(n,arcs)
    names=list(r.plan.roots)+[p for p,v in r.plan.inputs]+[p for p,v in r.plan.outputs]
    values={v:i+1 for i,(p,v) in enumerate(r.plan.inputs)}
    def state(pairs):
        return tuple(values.get(dict(pairs).get(p),0) for p in names)
    conflict=[[j for j,q in enumerate(names) if p.startswith(q+b'/') or q.startswith(p+b'/')] for p in names]
    start=state(r.plan.inputs),0
    goal=state(r.plan.outputs),(1<<n)-1
    queue=deque([start])
    dist={start:0}
    def put(z,m):
        key=tuple(z),m
        stats['bfs_edges']+=1
        if key not in dist:
            dist[key]=d+1
            queue.append(key)
    while queue:
        s,m=queue.popleft()
        d=dist[s,m]
        if (s,m)==goal:
            assert d==len(r.atoms)
            print('bfs',n,arcs,d,len(dist),flush=True)
            return
        for i,w in enumerate(s):
            visit=m|((1<<i) if i<n else 0)
            if not any(s[j] for j in conflict[i]):
                for v in values.values():
                    z=list(s)
                    z[i]=v
                    put(z,visit)
            if w:
                z=list(s)
                z[i]=0
                put(z,visit)
                for j in range(len(z)):
                    if j!=i and not z[j] and not any(z[a] for a in conflict[j]):
                        y=z.copy()
                        y[j]=w
                        put(y,visit|((1<<j) if j<n else 0))
        assert stats['bfs_edges']<1800000
    raise AssertionError
bfs(1,[])
bfs(2,[])
bfs(2,[(0,1)])
print(stats)
