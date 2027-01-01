from local import *
from functools import lru_cache
def optimum(frames,original,owner,D,w):
    members,rules,terms,seq=frames
    blocks={p:0 for p in sorted(set(owner.values()))}
    frozen=0
    rep={}
    for b,m in members.items():
        paths={owner[x] for x in bits(m)}
        for x in bits(m): rep[x]=b
        if len(paths)==1: blocks[paths.pop()]|=b
        else: frozen|=m
    def guard(key,n,cap):
        w[key]+=n
        if w[key]>cap: raise OverflowError(key)
    @lru_cache(maxsize=512)
    def local(allowed,rs,ts):
        solver=Solver()
        root=solver.solve({b:members[b] for b in bits(allowed)},rs,dict(ts),[b for b in seq if b&allowed])
        for k,cap in [('rows',500000),('coeff',1000000),('pairs',8000000)]:
            guard(k,solver.work[k],cap)
        assert root and min(root.poly)==0
        return root
    def restrict(allowed,anchor,low,allrules):
        guard('restrictions',len(terms)+len(allrules),10000000)
        ts=Counter({0:-low})
        for m,c in terms.items():
            if not m&~allowed&~anchor: ts[m&allowed]+=c
        rs=[]
        for clause in allrules:
            if any(not allowed&idx(abs(v)) and bool(anchor&idx(abs(v)))==(v>0) for v in clause): continue
            left=tuple(v for v in clause if allowed&idx(abs(v)))
            assert left
            rs.append(left)
        return local(allowed,tuple(sorted(set(rs))),tuple(sorted((m,c) for m,c in ts.items() if c)))
    todo=[frozenset()]
    seen=set()
    answer=None
    while todo:
        added=todo.pop()
        if added in seen: continue
        seen.add(added)
        guard('solves',1,256)
        allrules=rules+sorted(added)
        low,data,decode,meta,stat=observations(members,allrules,terms,original)
        for key,cap in [('messages',16000000),('rows',2000000),('pointers',3000000)]:
            guard('cal_'+key,stat[key],cap)
        if low>D:
            w['empty']+=1
            continue
        unsafe=[]
        for i,(c,prices) in enumerate(zip(original,data)):
            chunks=split_clause(c,owner)
            latest=max(prices[m][0] for m in chunks.values())
            if latest<=D:
                unsafe.append((latest,-len(chunks),i))
        if not added: w['original_unsafe']=len(unsafe)
        if unsafe:
            _,_,i=max(unsafe)
            c=original[i]
            for m in split_clause(c,owner).values():
                rule=tuple(sorted({rep[idx(abs(v))].bit_length()*(1 if v>0 else -1)
                                   for j,v in enumerate(c) if m>>j&1}))
                assert rule not in added
                todo.append(added|{rule})
            continue
        w['leaves']+=1
        if data: ref=decode(data[0][0])
        else:
            solver=Solver()
            ref=read(solver.solve(*frames),low,0)
        anchor=sum(b for b,m in members.items() if ref&m)
        roots={p:restrict(allowed,anchor,low,allrules) for p,allowed in blocks.items()}
        stats=Counter()
        _,front=solve(roots,D-low,stats)
        guard('dp',stats['knapsack'],4000000)
        e,(v,caps)=max(front.items(),key=lambda pair:pair[1][0])
        g=greedy(roots,D-low)
        assert g<=v
        w['greedy']=max(w['greedy'],g)
        if not answer or v>answer[0]: answer=v,low,e,caps,roots,ref&frozen,sorted(added)
    w['hits']=local.cache_info().hits
    w['builds']=local.cache_info().misses
    local.cache_clear()
    return answer
