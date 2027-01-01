from types import SimpleNamespace
from forget730 import assemble,simplify_units,Work,Path,gc,ast
from probe722 import Prop
from grade720 import order,scc
from ordinal_diagram import Diagram,ONE,ZERO,scale
from live725 import memory
from scope719 import cases

class Limit(Work):
    def charge(self,key,n,limit=40000000):
        if key=='nodes':
            limit=160000
            if self[key]%1024==0:memory()
        super().charge(key,n,limit)

class Memo(dict):
    def __setitem__(self,k,v):
        if len(self)>=260000:raise OverflowError('memo')
        super().__setitem__(k,v)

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
    return SimpleNamespace(visible={abs(m(i)) for i in visible},V=set(dense.values()),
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
    value=1
    for k,i in enumerate(seq):
        w['step']=k
        if i in a.visible and 'projected' not in w:w['projected']=w['nodes']
        l,h=[product([dd.branch(z,k,b) for z in pool[k]]) for b in (0,1)]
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

def solve(args,w,merged=True):
    a=form(assemble(args,w),w,merged)
    return integer(a,w) if a else 0

def trial(key,args):
    values=set()
    lines=(Path(__file__).parent.parent/'moments729/scope.log').read_text().splitlines()
    for line in lines:
        if line.startswith("ok "+str(key)+" "):values.add(ast.literal_eval(line[line.rindex('('):])[0])
    for merged in (True,False):
        gc.collect()
        w=Limit()
        try:
            n=solve(args,w,merged)
            print("ok",merged,key,dict(w),n)
            assert n
            values.add(n)
        except (OverflowError,RecursionError) as e:print("unknown",merged,key,str(e),dict(w))
    assert len(values)<=1

if __name__=='__main__':
    for key,args in cases():trial(key,args)
