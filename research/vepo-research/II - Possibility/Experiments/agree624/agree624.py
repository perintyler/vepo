from heapq import heappush,heappop
from residual_search import Infeasible

def search(nodes,edges,order,start,work):
    support=[0,0]
    for k,(l,_),(r,_) in nodes[2:]:
        support.append((1<<(k-start))|support[l]|support[r] if k>=start else 0)
    memo={}
    def best(t,off,on):
        if t==0:return None
        if t==1:return (0,0,0)
        off&=support[t]
        on&=support[t]
        free=memo.get((t,0,0))
        if free is not None and not (free[1]&on or free[2]&off):
            return free
        key=t,off,on
        if key in memo:return memo[key]
        work.charge('visit',1,400000)
        k,lo,hi=nodes[t]
        bit=1<<(k-start)
        result=None
        for i,((u,c),excluded) in enumerate(((lo,on),(hi,off))):
            if bit&excluded:continue
            p=best(u,off,on)
            if p is not None and (result is None or p[0]+c>result[0]):
                result=p[0]+c,p[1] if i else p[1]|bit,p[2]|bit if i else p[2]
        memo[key]=result
        return result
    queue=[]
    def push(off,on):
        low,high=off,on
        score=0
        work.charge('queries',len(edges))
        for t,c in edges:
            p=best(t,off,on)
            if p is None:
                work['dead']+=1
                return
            score+=p[0]+c
            low|=p[1]
            high|=p[2]
        clash=low&high
        pivot=clash&-clash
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
