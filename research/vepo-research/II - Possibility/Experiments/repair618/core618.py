from shift618 import *
from itertools import chain
def triggers(d,u):
    w=Work()
    @cache
    def go(u):
        if u<2:return (0,) if u else ()
        i,l,h=d.nodes[u]
        assert not d.apply(l,inverter(d)(h))
        A=go(l)
        B=[]
        for x in go(h):
            w.charge('subset',len(A))
            if not any(y&x==y for y in A):B.append(x|1<<(i-1))
        w.charge('cubes',len(A)+len(B),400000)
        return A+tuple(B)
    out=go(u)
    return out,w
def core():
    inv,K,rules,extra=load()
    s=LearnedSelector(inv,'new')
    d=s.dag
    a=1601
    u=d.apply(inverter(d)(s.roots[2209]),s.roots[1883])
    cubes,w=triggers(d,u)
    assert len(cubes)<=4096
    tests=[]
    r=0
    for x in cubes:
        t=[j for k,j in enumerate(s.inputs) if x>>k&1]
        tests.append(t)
        r=d.apply(r,d.cube(x,x),True)
    assert r==u
    print('triggers',len(tests),Counter(map(len,tests)),dict(w),tests[:30])
    pairs=[tuple(chain.from_iterable(K[j][2:4] for j in t)) for t in tests]
    # add one hard clause saying caller absent
    result=refuted(inv.clauses+[tuple(-t for t in K[a][2:4])],pairs,w)
    print('forced',sum(result),[t for t,b in zip(tests,result) if not b][:30],dict(w))
    print('unforced',Fraction(count(d,u),2**d.n))
if __name__=='__main__':core()
