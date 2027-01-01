from integer735 import *
from delay761 import biased

def integer(a,w):
    seq,width,_,_,stats=biased(a,2)
    w['width']=max(width)
    w['planning']=stats['edges']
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
    pool=[[] for _ in range(len(seq)+1)]
    def add(d,r,n):
        if r==ZERO:return
        assert r[0]==1
        w.charge('arrivals',1,2000000)
        d[r]=d.get(r,0)+n
        if d[r].bit_length()>8192:raise OverflowError('bits')
        w['keys']=max(w['keys'],len(d))
    for c in sorted(map(sorted,a.rows)):
        if not c:return 0
        z=ZERO
        for x in sorted(c,key=lambda i:-pos[abs(i)]):
            k=pos[abs(x)]
            z=dd.mk(k,z,ONE) if x>0 else dd.mk(k,ONE,z)
        w.charge("factors",1,2000000)
        pool[k].append({z:1})
    for k,i in enumerate(seq):
        w['step']=k
        layer=pool[k] or [{ONE:1}]
        pool[k]=[]
        while len(layer)>1:
            w.charge("sort",len(layer))
            layer.sort(key=len,reverse=True)
            a1,a2=layer.pop(),layer.pop()
            d={}
            for u,m in a1.items():
                w.charge("products",len(a2),2000000)
                for v,n in a2.items():add(d,dd.apply(True,u,v),m*n)
            if not d:return 0
            layer.append(d)
        out={}
        for r,n in layer[0].items():
            l,h=[dd.branch(r,k,b) for b in (0,1)]
            if i in a.visible:
                add(out,l,n)
                add(out,h,n)
            else:add(out,forget(l,h),n)
        if not out:return 0
        p=min([len(seq)]+[dd.nodes[r[1]][0] for r in out])
        assert p>k
        w.charge("factors",1,2000000)
        pool[p].append(out)
    value=1
    for d in pool[-1]:
        assert d.keys()=={ONE}
        value*=d[ONE]
        if value.bit_length()>8192:raise OverflowError("total")
    w["memo"]=len(dd.memo)
    return value

def solve(args,w,merged=True):
    assert set(map(tuple,args[3].values()))<={tuple(q) for _,q,_ in args[4]}
    a=form(assemble(args,w),w,merged)
    return integer(a,w) if a else 0

if __name__=='__main__':
    lines=(Path(__file__).parent.parent/'delay761/scope.log').read_text().splitlines()
    for key,args in cases():
        prior=next(s for s in lines if s.startswith('ok '+str(key)+' 2 '))
        expected=ast.literal_eval(prior[prior.rindex('('):])[0]
        for merged in (True,False):
            if not merged and key not in ['double',((8,0),0),((16,0),5)]:continue
            gc.collect()
            memory()
            w=Limit()
            try:
                v=solve(args,w,merged)
                assert v==expected
                print('ok',key,merged,dict(w),v)
            except (OverflowError,RecursionError) as e:print('unknown',key,merged,str(e),dict(w))
