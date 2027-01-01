from collections import Counter
from itertools import product
from math import inf
from git_replay import git,TIP
from history import prefixes
from optimistic import matrix, optimistic

WEIGHTS=[(1,1),(7,3),(257,1)]


def response(table,I,wt):
    def base(a,b):
        return min(((a*x+b*y,key) for key,(x,y) in table.items()
                    if x!=inf and y!=inf),default=(inf,None))
    heads=tuple(i for j,i in enumerate(I) if table[i][1-j]==inf)
    return heads,base(*wt),base(1,1) if len(heads)==2 else None


def possible(g,I,pending,stats):
    tab,exact=optimistic(g,pending,I)
    near=[min(tab[p][j] for p in pending)+1 for j in [0,1]]
    scans=sum(len(ps)*sum(x!=inf for x in tab[v]) for v,ps in g.items())
    same=all((tab[p][0]==inf)==(tab[p][1]==inf) for p in pending)
    for wt in WEIGHTS:
        resp=response(tab,I,wt)
        heads,raw,planned=resp
        if len(heads)==2 and not same:
            yield wt,resp,scans,[False]*3
            continue
        basic=weak=strong=True
        for (a,b),best in [(wt,raw)]+([((1,1),planned)] if planned else []):
            if best[0]>=min(near[0]*a,near[1]*b):
                basic=False
            if best[0]==inf:
                weak=strong=False
                break
            if a*near[0]+b*near[1]<=best[0]:
                weak=False
            for v,(x,y) in tab.items():
                i,j=min(x,near[0]),min(y,near[1])
                if (a*i+b*j,v)<best:
                    weak=False
                    break
            for v,(i,j) in exact.items():
                if (a*i+b*j,v)<best:
                    strong=False
                    break
        assert basic<=weak<=strong,(I,pending,wt,resp,basic,weak,strong)
        yield wt,resp,scans,[basic,weak,strong]


def run(g,I):
    truth=matrix(g,I)
    answers={w:response(truth,I,w) for w in WEIGHTS}
    stats={w:Counter() for w in WEIGHTS}
    for cost,h,pending in prefixes(g,I):
        if pending is None:
            for w in WEIGHTS:
                c=stats[w]
                c['base']=cost
                for j in range(3):
                    if not c[str(j)]:
                        c[str(j)]=cost
                    if c[str(j)]<cost:
                        c['gain'+str(j)]+=1
                assert response(matrix(h,I),I,w)==answers[w]
            break
        if len(pending)<2 or sum(map(len,h.values()))>4*cost:
            continue
        for wt,resp,scans,passes in possible(h,I,pending,stats):
            c=stats[wt]
            for j,ok in enumerate(passes):
                if c[str(j)]:
                    continue
                c['scans'+str(j)]+=scans
                c['attempts'+str(j)]+=1
                if ok:
                    assert resp==answers[wt],(wt,I,resp,answers[wt])
                    c[str(j)]=cost
    return stats


def main():
    raw=[r.split() for r in git('rev-list','--parents','--topo-order',TIP).decode().splitlines()]
    ids={x:i for i,x in enumerate(sorted(r[0] for r in raw))}
    original={ids[x]:tuple(ids[y] for y in ps) for x,*ps in raw}
    print('commits and parent degrees',len(original),Counter(map(len,original.values())),flush=True)
    for label,order in [('natural',tuple),('reverse',lambda a:tuple(reversed(a))),('sorted',lambda a:tuple(sorted(a)))]:
        g={v:order(row) for v,row in original.items()}
        totals={w:Counter() for w in WEIGHTS}
        for I in g.values():
            if len(I)==2:
                for w,row in run(g,I).items():
                    totals[w].update(row)
        for w,c in totals.items():
            print(label,w,dict(c),flush=True)


if __name__=='__main__':
    main()
