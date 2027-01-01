from sorting import *
from order_space import transition
from order_total import solve
from migration_check import verify
from migration_order import Budget,Scheduler
def boundaries(g,h,T,w):
    v,b,C,_=cores(h)
    assert T==b
    s=Scheduler(list(range(g.n)),h.a,h.b,Budget())
    p=dict(lower=T,upper=T,core=C,pairs={str(j.bit_length()):s.pack(C,j) for j in bits(C) if s.forced(C,j)<T})
    for j in bits(C):
        bounds=transition(s,p,j)
        if not bounds:continue
        L,H=bounds
        L|=g.pred[j]
        L|=unite(g.pred[k] for k in bits(L))
        H&=~(g.succ[j]|unite(g.succ[k] for k in bits(g.U^H)))
        if L&~H:continue
        free=H^L
        w.charge('coarse',1<<free.bit_count(),1000000)
        q=free
        while True:
            x=L|q
            if not any(g.pred[k]&~x for k in bits(q)):
                w.charge('terms',2*(len(g.old)+len(g.new)))
                if max(g.cost(x),g.cost(x|j))<=T:
                    assert g.cost(x)==T
                    w.charge('edges',1,100000)
                    yield x,j,g.U^x^j
            if not q:break
            q=(q-1)&free
def side(g,T,w):
    @cache
    def dp(x,rev):
        w.charge('states',1,250000)
        if not x:return 0
        w.charge('terms',len(g.old)+len(g.new))
        c=g.cost(g.U^x if rev else x)
        if c>T:return 10**12
        row=g.pred if rev else g.succ
        w.charge('probes',x.bit_count())
        return c+min(dp(x^j,rev) for j in bits(x) if not row[j]&x)
    return dp
def hard():
    data=loadraw()
    for tag,g,f,r in graphs145():
        if tag in ['402','513','604','615','021']:
            yield tag,g,f,r,expand(g),data[tag]['best'][0]
def run():
    for tag,g,f,r,h,T in hard():
        w=Work()
        d=side(g,T,w)
        try:
            bb=list(boundaries(g,h,T,w))
            print(tag,T,len(bb),Counter((x.bit_count(),j.bit_length(),y.bit_count()) for x,j,y in bb).most_common(14),w,flush=True)
            for i,rev in [(0,False),(2,True)]:
                for row in bb:d(row[i],rev)
                print(tag,i,dict(w),flush=True)
            total=min(d(x,False)+d(y,True) for x,j,y in bb)
            print(tag,total,flush=True)
        except OverflowError as ex:print(tag,ex,dict(w),flush=True)
        finally:d.cache_clear()
if __name__=='__main__':run()
