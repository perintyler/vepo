from saturate885 import *
from functools import cache
E=Path(__file__).parent

def one(dd,current):
    @cache
    def visit(v,j,strict):
        dd.work.charge('previous',1)
        if visit.cache_info().misses>100000:raise OverflowError('trace memo')
        if not v:return None
        if j==len(dd.ids):
            assert v==1
            return None if strict else (0,0)
        i,a,b=dd.nodes[v]
        if i>j:a=b=v
        if dd.ids[j] not in current:return visit(a,j+1,strict)
        high=visit(b,j+1,strict)
        if dd.cost[j]>dd.cap:return high
        low=visit(a,j+1,False)
        if low is None:return high
        low=low[0]+dd.cost[j],low[1]|(1<<j)
        return low if high is None else min(low,high)
    cost,mask=visit(dd.layers[-1],0,True)
    visit.cache_clear()
    assert 0<cost<=dd.cap
    return {i for j,i in enumerate(dd.ids) if mask>>j&1}

class Exact(Route):
    @staticmethod
    def exclusions(bits,local,W,cap,w):
        seq=layout(bits,local,True,True,w)
        yield from Saturate(seq,local,W,cap,w).exclusions()
    def leg(self,block,local,target,work):
        if local is None or not block&target:return super().leg(block,local,target,work)
        seq=layout(sorted(block),local,True,True,work)
        dd=Saturate(seq,local,self.weights,self.cap,work)
        current=set(dd.ids)&target
        steps=[]
        assert dd.match(dd.layers[-1],current)
        while current&block:
            step=one(dd,current)
            assert step and step<=block&current
            current-=step
            steps.append(step)
            assert dd.match(dd.layers[-1],current)
        return steps[::-1]

def prepare(z,w):
    x,y,H,K=args(z)
    obs={j:q for j,(_,q,_) in enumerate(K)}
    A,C,cap=endpoints(set(x),H,obs,labels(x,obs),labels(y,obs),w)
    G,rules,pins=lifetime(A,C,H,w)
    cap=max(cap,max(map(len,G.values()),default=0))
    route=Exact(A,C,H,cap,w)
    return route,K

def run_query(z,old,r):
    w=r['work']=Budget()
    r['stage']='compile'
    route,K=prepare(z,w)
    A,C=route.start,route.end
    d=sum(A[i]!=C[i] for i in A)
    r.update(distance=d,peak=route.cap,cuts=sorted(route.cuts),stage='rank')
    def factory(*args):
        q=BranchSpectrum.__new__(BranchSpectrum)
        try:BranchSpectrum.__init__(q,*args)
        finally:r.setdefault('compilers',[]).append(q.work)
        return q
    mid=select(A,C,route.rows,K,d//2,(d+1)//2,None,r,factory)
    if mid is None:
        r.update(stage='empty')
        return
    if 'volume' in old:
        for t in ('distance','peak','rank','volume','active','lo','hi','target'):assert r[t]==old[t],t
    r.update(stage='path',selected=sorted(i for i in mid if mid[i]))
    steps,split=route.expand(mid,w)
    r.update(stage='packing',raw=len(steps))
    steps,split,r['packing']=compact(route,mid,steps,split,w)
    assert max(map(len,steps),default=0)==route.cap
    r.update(stage='done',steps=steps,split=split)
    r.update(forecast=forecast(A,K,steps,w))

if __name__=='__main__':
    z,_,_,_,_,a,b=next(s for s in specs() if s[0]['key']==int(sys.argv[1]))
    r=dict(key=z['key'])
    try:run_query(z,b,r)
    except (ValueError,OverflowError,RuntimeError) as exc:r['error']=error(exc)
    print(json.dumps(r,sort_keys=True))
