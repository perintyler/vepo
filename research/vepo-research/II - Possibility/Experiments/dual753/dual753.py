from deduce752 import *
from integer735 import Diagram,Memo,ONE,ZERO,scale

def count(a,seq,w):
    dd=Diagram(w)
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
    if not ix.count:return 0,0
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
    return t
if __name__=='__main__':
    prior=(Path(__file__).parent/'uniform.log').read_text()
    for key,args in cases():
        if key not in ['double','greedy',((8,0),0),((16,0),5),((16,0),7),((80,64),5),((32,24),7)]:continue
        gc.collect()
        w=Budget()
        try:
            t=solve(args,w)
            assert 'ok '+str(key)+' '+str(t)+' ' in prior
            print("ok",key,t,dict(w))
        except (OverflowError,RecursionError) as e:print('unknown',key,str(e),dict(w))
