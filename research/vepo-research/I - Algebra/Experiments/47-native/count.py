from choose import *
from choose import _dist
rows=[r.split() for r in git('rev-list','--parents','--topo-order',TIP).decode().splitlines()]
ids={x:i for i,x in enumerate(sorted(r[0] for r in rows))}
for label,order in [('natural',tuple),('reverse',lambda a:tuple(reversed(a))),('sorted',lambda a:tuple(sorted(a)))]:
    g={ids[v]:order(tuple(ids[y] for y in row)) for v,*row in rows}
    for w in W:
        c=Counter()
        for I in g.values():
            if len(I)!=2:
                continue
            for cost,h,p in prefixes(g,I):
                if p is None:
                    break
                if len(p)<2 or sum(map(len,h.values()))>4*cost:
                    continue
                c['bfs_edges']+=sum(len(h[x]) for s in I for x in _dist(h,s))
                c['attempts']+=1
                result=probe(h,I,p,w)
                if result is None:
                    continue
                answer,threats=result
                if not threats:
                    break
                c['masks']+=1
                if len(p)>64:
                    continue
                reach={v:{v} if v in p else set() for v in h}
                for j in range(3):
                    for x in reversed(h):
                        for y in h[x]:
                            c['or']+=1
                            reach[x]|=reach[y]
                    if all(reach[v]==p for v in threats):
                        c['pass'+str(j+1)]+=1
                        break
                else:
                    continue
                break
            c['reads']+=cost
        print(label,w,dict(c))
