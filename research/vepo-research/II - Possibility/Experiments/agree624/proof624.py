from heapq import heappush,heappop
from residual_search import Infeasible

def search(nodes,edges,order,start,work):
    support=[0,0]
    for k,(l,_),(r,_) in nodes[2:]:
        support.append((1<<(k-start))|support[l]|support[r] if k>=start else 0)
    from collections import defaultdict
    table=defaultdict(list)
    raw={0:None,1:(0,0,0)}
    def prove(t,off,on):
        if t<2:return raw[t],0,0
        off&=support[t]
        on&=support[t]
        if t in raw:
            z=raw[t]
            if not(z[1]&on or z[2]&off):return z,0,0
            work.charge('look',min(12,len(table[t])))
            for p,lo,hi in table[t][-12:][::-1]:
                if not(lo&~off or hi&~on) and (p is None or not(p[1]&on or p[2]&off)):
                    work['reuse']+=1
                    return p,lo,hi
        work.charge('visit',1,400000)
        k,lo,hi=nodes[t]
        bit=1<<(k-start)
        result=None
        masks=[]
        for i,((u,c),excluded) in enumerate(((lo,on),(hi,off))):
            if not u:continue
            if bit&excluded:
                masks.append((u,c,bit if i else 0,0 if i else bit))
                continue
            if result is not None and u in raw and raw[u][0]+c<=result[0]:continue
            p,a,b=prove(u,off,on)
            masks.append((u,c,a,b))
            if p is not None and (result is None or p[0]+c>result[0]):
                result=p[0]+c,p[1] if i else p[1]|bit,p[2]|bit if i else p[2]
        if not(off|on):
            raw[t]=result
            return result,0,0
        left=right=0
        for u,c,a,b in masks:
            if result is not None and raw[u][0]+c<=result[0]:continue
            left|=a
            right|=b
        entry=result,left,right
        table[t].append(entry)
        return entry
    def best(t,off,on):return prove(t,off,on)[0]
    queue=[]
    def push(off,on):
        low,high=off,on
        score=0
        work.charge('queries',len(edges))
        picks=[]
        for t,c in edges:
            p=best(t,off,on)
            if p is None:
                work['dead']+=1
                return
            picks.append((t,p))
            score+=p[0]+c
            low|=p[1]
            high|=p[2]
        clash=low&high
        conflicts=[]
        pivot=0
        while clash:
            bit=clash&-clash
            clash-=bit
            work.charge('probe',len(picks))
            losses=[0,0]
            banned=[False,False]
            payers=0
            for i,(t,p) in enumerate(picks):
                if bit&p[1]:s=1
                elif bit&p[2]:s=0
                else:continue
                if banned[s]:continue
                q=best(t,off if s else off|bit,on|bit if s else on)
                if q is None:
                    banned[s]=True
                    payers|=1<<i
                elif q[0]<p[0]:
                    losses[s]+=p[0]-q[0]
                    payers|=1<<i
            if all(banned):
                work['double']+=1
                return
            forced=any(banned)
            penalty=losses[int(banned[0])] if forced else min(losses)
            conflicts.append((penalty,forced,max(losses),-bit,payers))
        paid=0
        for penalty,forced,_,minus,payers in sorted(conflicts,reverse=True):
            if not pivot:pivot=-minus
            if penalty and not payers&paid:
                paid|=payers
                score-=penalty
                work['credited']+=1
        work.charge('push',1,200000)
        work.charge('cells',6,2000000)
        heappush(queue,(-score,-(off|on).bit_count(),off,on,pivot,high))
    push(0,0)
    while queue:
        neg,_,off,on,bit,high=heappop(queue)
        if not bit:
            return -neg,{order[j-1]:bool(high>>(j-start)&1) for j in range(start,len(order)+1)}
        assert not bit&(off|on)
        work.charge('expanded',1)
        push(off|bit,on)
        push(off,on|bit)
    raise Infeasible()
