from final736 import *
from repair_rules import toggle
from random import Random
from effect_prices import witness

def form(s,w,merged):
    if s is None:return None
    visible,rows,_=s
    extra=Prop(rows,w).probe()
    if extra is None:return None
    core=simplify_units(rows|{c for c in extra if merged or len(c)==1},w)
    if core is None:return None
    fixed,tail=core
    visible=visible-set(map(abs,fixed))
    V=visible|{abs(t) for c in tail for t in c}
    rep=scc(V,tail,w) if merged else {t:t for i in V for t in (-i,i)}
    if rep is None:return None
    dense={i:j for j,i in enumerate(sorted({abs(rep[i]) for i in V}),1)}
    def m(t):return dense[abs(rep[t])]*(1 if rep[t]>0 else -1)
    simplified=set()
    for c in tail:
        r=frozenset(map(m,c))
        if not any(-t in r for t in r):simplified.add(r)
    return SimpleNamespace(expand={i:m(i) for i in V},fixed=fixed,
                           visible={abs(m(i)) for i in visible},V=set(dense.values()),
                           rows=Prop(simplified,w).simplify())

def integer(a,w):
    seq=order(a)[0]
    pos={i:j for j,i in enumerate(seq)}
    dd=Diagram(w)
    dd.memo=Memo()
    def neg(z):
        return dd.apply(False,ONE,scale(-1,z))
    def forget(l,h):
        if l==ONE or h==ONE:return ONE
        if l==ZERO or l==h:return h
        if h==ZERO:return l
        return neg(dd.apply(True,neg(l),neg(h)))
    def product(factors):
        layer=sorted(factors)
        while len(layer)>1:
            layer=[dd.apply(True,layer[j],layer[j+1]) if j+1<len(layer) else layer[j] for j in range(0,len(layer),2)]
        return layer[0] if layer else ONE
    pool=[[] for _ in range(len(seq))]
    for c in sorted(map(sorted,a.rows)):
        z=ZERO
        for x in sorted(c,key=lambda i:-pos[abs(i)]):
            k=pos[abs(x)]
            z=dd.mk(k,z,ONE) if x>0 else dd.mk(k,ONE,z)
        pool[k].append(z)
    a.trace=[]
    a.dd=dd
    a.seq=seq
    value=1
    for k,i in enumerate(seq):
        w['step']=k
        if i in a.visible and 'projected' not in w:w['projected']=w['nodes']
        l,h=[product([dd.branch(z,k,b) for z in pool[k]]) for b in (0,1)]
        a.trace.append((k,i,l,h))
        r=dd.apply(False,l,h) if i in a.visible else forget(l,h)
        if r==ZERO:return 0
        if r[1]:
            j=dd.nodes[r[1]][0]
            assert j>k
            pool[j].append(r)
        else:
            assert i in a.visible or r==ONE
            value*=r[0]
            if value.bit_length()>8192:raise OverflowError("total")
    w['memo']=len(dd.memo)
    return value

def build(args,w):
    physical,rows,flags,pay,top=problem(args,w)
    s=simplify_units(physical,w)
    if s is None:return None
    fixed,tail=s
    total=len(pay&fixed)
    tight=pay&fixed
    active=reachable(frozenset(map(frozenset,tail)),w)
    minimum=optimizer(pay,w)
    for c in components(active,w):
        variables={abs(t) for row in c for t in row}
        X=variables&pay
        g=minimum(c)
        if g==inf:return None
        w.charge("blocks",1)
        tight.update(X)
        total+=g
        top=at_most(X,g,top,rows,w)
    w["live"]=len(tight)
    rows.update(frozenset([-i]) for i in pay-tight)
    s=simplify_units(rows,w)
    assert s is not None
    fixed,tail=s
    a=form((flags-set(map(abs,fixed)),set(map(frozenset,tail)),None),w,True)
    assert a is not None
    count=integer(a,w)
    assert count>0
    a.fixed.update(fixed)
    a.total=total
    a.count=count
    a.rows0=rows
    a.args=args
    a.obs={j:q for j,(_,q,_) in enumerate(args[-1])}
    a.active=labels(args[0],a.obs)
    a.inv={abs(t):(i-TRUE-1,t<0) for i,t in a.expand.items() if i>TRUE}
    assert a.inv.keys()==a.visible
    return a


def walk(a,w,k=None,d=None,late=False):
    assert (k is None)!=(d is None)
    if k is not None and (type(k)!=int or not 0<=k<a.count):raise ValueError("rank")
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
        left,right=val(l),val(h)
        if i in a.visible:
            assert left+right and mass%(left+right)==0
            low=mass//(left+right)*left
            if target is None:b=k>=start+low
            else:
                j,neg=a.inv[i]
                b=(j in target)^neg
            if b:start+=low
            mass=mass-low if b else low
            if not mass:raise ValueError("empty choice")
        else:
            assert (left or right) and left in (0,1) and right in (0,1)
            b=bool(right and (late or not left))
        bits[i]=b
    assert mass==1 and (k is None or start==k)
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
    assert labels(u,a.obs)==a.active and sum(u[i]!=y[i] for i in x)==a.total
    visible={i-TRUE-1 for i in selected if i>TRUE}
    assert labels(y,a.obs)==visible
    effect=frozenset(a.active^visible)
    if d is not None and d!=effect:raise ValueError('alias mismatch')
    return start,effect,u,y

def trial(key,args):
    a=build(args,Limit())
    prev=(Path(__file__).parent.parent/'tie736/final.log').read_text()
    assert 'ok '+str(key)+' '+str((a.total,a.count))+' ' in prev
    rng=Random(737)
    q={0,a.count//2,a.count-1}
    ranks=range(a.count) if a.count<=128 else sorted(q|{rng.randrange(a.count) for _ in range(13)})
    w=Work()
    distinct=set()
    alt=0
    for k in ranks:
        j,d,u,y=walk(a,w,k=k)
        t,e,v,z=walk(a,w,d=d,late=True)
        assert (t,e)==(k,d) and d not in distinct
        distinct.add(d)
        alt+=int(u!=v or y!=z)
        if k in q:
            bill,_,_,control=witness(*args,d,a.total)
            print('pin',key,k,len(d),bill,control['scan'])
    print('ok',key,a.count,len(ranks),alt,dict(w))
if __name__=='__main__':
    for key,args in cases():trial(key,args)
