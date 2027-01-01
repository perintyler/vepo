from plan import best
from adapt import pick
from collections import Counter,defaultdict
def gather(pins,paths,expected,orders,ask,mode):
    slots=len(pins)
    rows=list(range(slots))
    cols=list(range(len(paths)))
    fresh=[cols[:] for i in rows]
    known=[[] for i in rows]
    data=[{} for i in rows]
    left=[2]*slots
    history=[[] for i in rows]
    tape=[]
    cost=Counter()
    def propose(i):
        cost['decisions']+=1
        rem=[j for j in cols if j not in data[i]]
        if mode=='single':return rem[:1]
        if mode=='retry':return rem
        if mode=='blocks':return [j for j in rem if j//4==rem[0]//4]
        u,h=len(fresh[i]),len(known[i])
        if mode in ('adapt','naive','pair'):
            seen=[j for j in cols if isinstance(data[i].get(j),str)]
            if mode=='adapt':
                q,t,z=pick(u,h,left[i],bool(seen))[1]
                return fresh[i][:q]+known[i][:t]+seen[:z]
            if not seen:return fresh[i]
            if fresh[i]:return fresh[i][:(1 if mode=='naive' else 2)]+seen[:1]
            return [j for j in rem if j//4==rem[0]//4]
        q,t=best(u,h,left[i])[1] if u else (0,h)
        return fresh[i][:q]+known[i][:t]
    def probe(ii,jj):
        ans=ask([pins[i] for i in ii],[paths[j] for j in jj])
        cost.update(calls=1,positions=len(ii)*len(jj),rowcalls=len(ii),tx=ans['tx'],rx=ans['rx'],parses=ans['parses'])
        tape.append(dict(rows=ii,cols=jj,answer=ans))
        for i,r in zip(ii,ans['report']['results'],strict=True):
            assert r['delta_id']==pins[i] and r['draft'] is None
            history[i].append(jj)
            if r['status']=='unavailable':
                err=r['error']
                j,=[j for j in jj if err=='direct view error: lift error: CAS error: blob not found: '+expected[i][j]]
                if j in data[i]:
                    assert data[i][j]==err and j==jj[-1]
                    cost['repeats']+=1
                else:
                    data[i][j]=err
                    fresh[i].remove(j)
                    cost['failed']+=1
                cost['attempts']+=jj.index(j)+1
                for v in jj[:jj.index(j)]:
                    if v in fresh[i]:
                        fresh[i].remove(v)
                        known[i].append(v)
            else:
                cost['attempts']+=len(jj)
                left[i]-=1
                for j,f in zip(jj,r['files'],strict=True):
                    assert f['path']==paths[j] and f['digest']==expected[i][j] and not f['executable']
                    data[i][j]=f
                    (fresh[i] if j in fresh[i] else known[i]).remove(j)
    if mode=='topo':
        from heapq import heappop,heappush
        from ordering import priority
        waiting=defaultdict(list)
        heap=[]
        def enqueue(i,prev):
            if len(data[i])==len(cols):return
            key=tuple(propose(i))
            assert priority[key]>prev
            if not waiting[key]:heappush(heap,(priority[key],key))
            waiting[key].append(i)
        for i in rows:enqueue(i,-1)
        while heap:
            rank,key=heappop(heap)
            ii=waiting.pop(key)
            probe(sorted(ii),list(key))
            for i in ii:enqueue(i,rank)
    while mode!='topo':
        active=[i for i in rows if len(data[i])<len(cols)]
        if not active:break
        if mode=='rank':
            rank=lambda i:(left[i],len(cols)-len(data[i]))
            now=max(map(rank,active))
            active=[i for i in active if rank(i)==now]
        jobs=defaultdict(list)
        for i in active:jobs[tuple(propose(i))].append(i)
        for jj,ii in jobs.items():
            assert jj
            if mode=='solo':
                for i in ii:probe([i],list(jj))
            else:probe(ii,list(jj))
    if mode!='single':assert min(left)>=0
    if mode=='retry':assert min(left)>=1
    def project(i,seq):
        files=[]
        for p in seq:
            z=data[i][paths.index(p)]
            if isinstance(z,str):return dict(delta_id=pins[i],draft=None,status='unavailable',error=z)
            files.append(z)
        return dict(delta_id=pins[i],draft=None,status='parse_error' if any(f['issue'] for f in files) else 'clean',files=files)
    reports=[dict(tool='tree-sitter',results=[project(i,o) for i in rows]) for o in orders]
    return dict(reports=reports,tape=tape,history=history,**cost)

