from paired import *
from order_total import Proof,Costs,Work
from migration_order import Scheduler,Budget
from itertools import accumulate
from operator import or_
def edge(p,j):
    d=p.d
    @cache
    def meet(u,v):
        d.w.add('logic',1,500000)
        if not u or not v:return 0
        if u==v==1:return 1
        b=min((d.nodes[t][0] for t in (u,v) if t>1),key=p.rank.get)
        def child(t,i):
            return d.nodes[t][1+i] if t>1 and d.nodes[t][0]==b else t
        if b==j:return meet(child(u,0),child(v,1))
        return d.make(b,meet(child(u,0),child(v,0)),meet(child(u,1),child(v,1)))
    u=meet(p.root,p.root)
    meet.cache_clear()
    return u
def models(d,u,vars,x=0):
    if not u:return
    if u==1:
        s=vars
        while True:
            d.w.add('edges',1,4096)
            yield s|x
            if not s:break
            s=(s-1)&vars
    else:
        b,l,h=d.nodes[u]
        assert vars&b
        yield from models(d,l,vars^b,x)
        yield from models(d,h,vars^b,x|b)
def find(f,w):
    bud=Budget()
    s=Scheduler(list(range(f.n)),f.a,f.b,bud)
    plan=s.solve()
    gap={j:(s.cost(j),s.cost(f.U^j)) for j in bits(f.U)}
    j=max(gap,key=lambda j:(min(gap[j]),-j))
    null=sum(b for b in gap if gap[b]==(0,0) and b!=j)
    w['scheduler']=bud['work']
    hi=min(plan['upper'],*gap[j])
    lo=-1
    w['upper']=plan['upper']
    w['pivot']=j.bit_length()
    def query(T):
        w.add('thresholds',1,20)
        p=Pair(f,T,w)
        r=edge(p,j)
        return p.d,r
    while hi>lo+1:
        T=hi-1 if w['thresholds']<2 else (hi+lo)//2
        if query(T)[1]:hi=T
        else:lo=T
    w['bound']=hi
    d,r=query(hi)
    assert r
    X=list(models(d,r,f.U^j^null))
    assert X
    return hi,j,null,X
def solve(f,T,j,null,X,w):
    a,b=Costs(f.old,f.new,w),Costs(f.new,f.old,w)
    proof=Proof(None)
    result=None
    for x in X:
        assert max(a.cost(x),a.cost(x|j))==T
        lv,left=proof.segment(a,0,x)
        rv,right=proof.segment(b,0,f.U^null^j^x)
        w.charge('proof',len(proof.records),1000000)
        proof.records.clear()
        proof.next=0
        if not result or lv+rv<=result[0]:
            order=list(bits(null))+left+[j]+right[::-1]
            assert sum(order)==f.U and len(set(order))==f.n
            curve=[a.cost(v) for v in accumulate(order,or_)]
            assert sum(curve)==lv+rv
            value=sum(curve),max(curve),order
            result=min(result,value) if result else value
    return result
def run(tag,f):
    w,z=Cap(),Work()
    try:
        T,j,null,X=find(f,w)
        ans,peak,order=solve(f,T,j,null,X,z)
        assert sum(f.concrete(x) for x in accumulate(order,or_))==ans
        print(tag,T,peak,ans,'ok' if peak==T else 'gap',null.bit_count(),dict(w),dict(z),flush=True)
    except OverflowError as e:
        print(tag,'cap',e,dict(w),dict(z),flush=True)
    gc.collect()
if __name__=='__main__':
    for tag,f,_ in corpus():
        if tag in recent or 120<=int(tag)<=240:run(tag,f)
