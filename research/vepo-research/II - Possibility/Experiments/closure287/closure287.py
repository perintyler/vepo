from temporal286 import *

def propagate(path,clauses,w):
    out={v:{v}for v in path}
    for s in (1,-1):
        by=defaultdict(list)
        for C in clauses:
            f=[x*s for x in C if x*s>0]
            if len(f)==1:
                for x in C:
                    if x*s<0:by[-s*x].append((f[0],[-s*y for y in C if s*y<0]))
        for v in path:
            stack=[v];hit={v}
            while stack:
                a=stack.pop()
                w.charge("unit",len(by[a]))
                for b,pred in by[a]:
                    if b not in hit and all(i in hit for i in pred):
                        stack.append(b);hit.add(b)
            for u in hit:
                if s>0:out[v].add(u)
                else:out[u].add(v)
    return out

def solve(path,clauses,w):
    G={v:[]for v in path}
    for c in clauses:
        if len(c)==2:G[-c[0]].append(c[1])
    def peak(groups):
        return max([0]+[len({path[i]for i in row})for row in groups])
    binpeak=peak(scc(G))
    H=propagate(path,clauses,w)
    lower=scc(H)
    implied=peak(lower)
    fixed=set()
    for row in lower:
        if len(row)>1:fixed.update(zip(row,row[1:]+row[:1]))
    remain=[]
    for C in clauses:
        arc=next(((a,b)for a,b in product([-x for x in C if x<0],[x for x in C if x>0])if b in H[a]),None)
        if arc:fixed.add(arc)
        else:remain.append(C)
    for i,j in fixed:G[i].append(j)
    for C in remain:
        for x,y in product(C,repeat=2):
            if x<0<y:G[-x].append(y)
    pieces=scc(G)[::-1]
    order={i:j for j,row in enumerate(pieces)for i in row}
    local=defaultdict(list)
    for a,b in fixed:
        assert order[b]<=order[a]
        if order[b]==order[a]:local[order[a]].append((-a,b))
    for C in remain:
        J={order[abs(v)]for v in C}
        if len(J)==1:local[min(J)].append(C)
        else:assert any(order[y]<order[-x]for x,y in product(C,repeat=2)if x<0<y)
    w.charge("stored",sum(map(len,H.values())),200000)
    w.charge("blocks",len(pieces))
    stats=(binpeak,implied,len(fixed),len(remain),len(pieces),sum(sum(len(c)>2 for c in row)for row in local.values()),sorted([len(C)for C in pieces if len(C)>1],reverse=True)[:12])
    if len(path)>100:print('structure',stats,w,flush=True)
    steps=[]
    for j,P in enumerate(pieces):
        if len(P)==1:steps.append(P)
        else:
            p={i:path[i]for i in P}
            if len(P)>40:print('focus',j,len(P),Counter(map(len,local[j])),flush=True)
            _,_,part=schedule(p,local[j],w)
            steps.extend(part)
    val=peak(steps)
    assert val>=implied>=binpeak
    verify(path,clauses,steps,w)
    return stats,steps,val

if __name__=='__main__':
    D=read(sys.argv[1])
    cuts,failed=bounds(D)
    for separate in [False,True]:
        w=Work()
        path,blocks,clauses=compile_model(D,cuts,failed,separate,w)
        try:
            stats,steps,val=solve(path,clauses,w)
            print("answer",separate,val,len(steps),Counter(len(set(path[i]for i in C))for C in steps),w)
            print('proof',sha256(json.dumps(steps).encode()).hexdigest())
        except OverflowError as e:print("stop",e,w)
