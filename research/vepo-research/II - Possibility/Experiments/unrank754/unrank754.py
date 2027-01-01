from deduce752 import *
from integer735 import Diagram,Memo,ONE,ZERO,scale

def count(a,seq,w):
    a.trace=[]
    dd=a.dd=Diagram(w)
    dd.memo=Memo()
    def mul(a,b):return dd.apply(True,a,b)
    def add(a,b):return dd.apply(False,a,b)
    def neg(a):return add(ONE,scale(-1,a))
    def either(a,b):
        if a==b or b==ZERO:return a
        if a==ZERO:return b
        if ONE in (a,b):return ONE
        return neg(mul(neg(a),neg(b)))
    def convolve(a,b):
        return mul(a[0],b[0]),add(mul(a[0],b[1]),mul(a[1],b[0]))
    def product(parts):
        layer=sorted(parts)
        while len(layer)>1:
            layer=[convolve(layer[j],layer[j+1]) if j+1<len(layer) else layer[j] for j in range(0,len(layer),2)]
        return layer[0] if layer else (ONE,ZERO)
    pos={i:j for j,i in enumerate(seq)}
    buckets=[[] for i in range(len(seq)+1)]
    def put(x,y):
        w.charge("factors",1,2000000)
        buckets[min(dd.nodes[x[1]][0],dd.nodes[y[1]][0],len(seq))].append((x,y))
    for row in sorted(map(sorted,a.rows)):
        z=ZERO
        for i in sorted(row,key=lambda t:-pos[abs(t)]):
            k=pos[abs(i)]
            z=dd.mk(k,z,ONE) if i>0 else dd.mk(k,ONE,z)
        put(z,ZERO)
    for k,i in enumerate(seq):
        w["step"]=k
        if i in a.visible and 'projected' not in w:w['projected']=w["nodes"]
        def branch(side):
            x,y=product((dd.branch(f,k,side),dd.branch(g,k,side)) for f,g in buckets[k])
            d=a.cost[i if side else -i]
            return (x,y) if d==0 else (ZERO,x) if d==1 else (ZERO,ZERO)
        l,h=branch(0),branch(1)
        a.trace.append((k,i,l,h))
        if i in a.visible:
            put(add(l[0],h[0]),add(l[1],h[1]))
        else:
            z=either(l[0],h[0])
            put(z,mul(neg(z),either(l[1],h[1])))
    x,y=product(buckets[-1])
    assert x[1]==y[1]==0 and a.base==0
    w["memo"]=len(dd.memo)
    return x[0],y[0]

def solve(args,w,mode='B',yes=set(),no=set()):
    ix=Nearest(*args)
    if not ix.count:return None
    physical,rows,flags,payments,top=encode(*args[:4],ix.obs,w)
    fixed,tail=simplify_units(physical,w)
    outside=payments-set(map(abs,fixed))
    blocks=[]
    if mode!='A':
        active=reachable(frozenset(map(frozenset,tail)),w)
        minimum=optimizer(payments,w)
        total=len(payments&fixed)
        for part in components(active,w):
            local={abs(t) for c in part for t in c}&payments
            assert local<=outside
            outside-=local
            b=minimum(part)
            total+=b
            blocks.append((b,local))
        assert total==ix.distance
        cap=1
    else:cap=ix.distance+1-len(fixed&payments)
    w['slack']=len(outside)

    blocks.append((0,outside))
    extra=Budget()
    try:learn(rows,blocks,extra)
    finally:
        for k,n in extra.items():w["learn_"+k]=n
    outside=outside.copy()
    for b,g in blocks[:-1]:
        top,paid=mark(g,b+1,top,rows,w)
        if paid:outside.add(paid)
    simple,visible,fixed,expand=reduce_formula(rows,flags,w)
    seq=graded_order(simple,visible,expand,w)

    obj=SimpleNamespace(bad=False,base=len(outside&fixed),rows=simple,visible=visible,
        cost=Counter(expand[i] for i in outside if i in expand),
        channels={i-TRUE-1:t for i,t in expand.items() if i>TRUE},
        on={i-TRUE-1 for i in fixed if i>TRUE})
    t=count(obj,seq,w)
    assert t[0]==ix.count
    obj.seq=seq
    obj.inv={abs(t):(j,t<0) for j,t in obj.channels.items()}
    obj.fixed,obj.expand,obj.args,obj.obs,obj.rows0=fixed,expand,args,ix.obs,rows
    obj.active,obj.total,obj.count=ix.active,ix.distance,t
    return obj
from order_blocks import Work
from repair_rules import toggle,valid,labels
from effect_prices import witness
from random import Random
def split(total,l,h,w):
    a,b=total
    x,y=l
    s=x+h[0]
    t=y+h[1]
    if s:
        c,r=divmod(a,s)
        assert not r
        e,r=divmod(b-c*t,s)
        assert not r and e>=0
        return x*c,y*c+x*e
    w.charge("singular",1)
    assert not a and t
    c,r=divmod(b,t)
    assert not r
    return 0,y*c
def walk(a,w,g,k=None,d=None,late=False):
    assert (k is None)!=(d is None)
    if k is not None and (type(k)!=int or not 0<=k<a.count[g]):raise ValueError("rank")
    target=a.active^d if d is not None else None
    bits={}
    def val(edge):
        cost,j=edge
        while j:
            w.charge("lookups",1)
            level,l,h=a.dd.nodes[j]
            f,j=h if bits[a.seq[level]] else l
            cost*=f
        return cost
    start=0
    mass=a.count
    for level,i,l,h in reversed(a.trace):
        w.charge('steps',1)
        left,right=tuple(map(val,l)),tuple(map(val,h))
        if i in a.visible:
            low=split(mass,left,right,w)
            if target is None:b=k>=start+low[g]
            else:
                j,neg=a.inv[i]
                b=(j in target)^neg
            if b:start+=low[g]
            mass=tuple(t-r for t,r in zip(mass,low)) if b else low
            if not mass[g]:raise ValueError("empty choice")
        else:
            j=0 if left[0] or right[0] else 1
            assert left[j] or right[j]
            b=bool(right[j] and (late or not left[j]))
        bits[i]=b
    assert mass[g]==1 and sum(mass)==1 and (k is None or start==k)
    selected={i for i in a.fixed if i>0}
    selected.update(i for i,t in a.expand.items() if bits[abs(t)]==(t>0))
    w.charge("audit",sum(map(len,a.rows0)))
    assert all(any((abs(t) in selected)==(t>0) for t in c) for c in a.rows0)
    x,B,F,D,K=a.args
    n=max(x,default=0)
    u=toggle(x,{i for i in x if i in selected})
    y=toggle(x,{i for i in x if i+n in selected})
    assert all((i+2*n in selected)==(u[i]!=y[i]) for i in x)
    assert valid(u,B) and valid(y,F) and labels(u,D)==labels(y,D)
    assert labels(u,a.obs)==a.active and sum(u[i]!=y[i] for i in x)==a.total+g
    visible={i-TRUE-1 for i in selected if i>TRUE}
    assert labels(y,a.obs)==visible
    effect=frozenset(a.active^visible)
    if d is not None and d!=effect:raise ValueError('alias mismatch')
    return start,effect,u,y


def trial(key,args):
    gc.collect()
    memory()
    w=Budget()
    try:
        a=solve(args,w)
        prior=(Path(__file__).parent.parent/'dual753/uniform.log').read_text()
        assert 'ok '+str(key)+' '+str(a.count)+' ' in prior
        rng=Random(754)
        work=Work()
        seen=set()
        for g,n in enumerate(a.count):
            for k in sorted({0,n//2,n-1}|{rng.randrange(n) for i in range(3)}) if n else []:
                j,d,u,y=walk(a,work,g,k=k)
                t,e,r,s=walk(a,work,g,d=d,late=True)
                assert j==t==k and e==d and d not in seen
                seen.add(d)
                if k in (0,n-1):
                    bill,_,_,control=witness(*args,d,a.total+g)
                    print("pin",key,g,k,len(d),bill,control["scan"])
        print("ok",key,a.count,len(seen),w["nodes"],dict(work))
    except (OverflowError,RecursionError) as e:print("unknown",key,str(e),dict(w))
if __name__=='__main__':
    for key,args in cases():trial(key,args)
