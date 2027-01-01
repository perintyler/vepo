from maximal678 import *
def certificate():
    changes={(183,):[186],(735,):[1396,1449,2075],(900,):[1445],(1177,):[1445],(1458,):[1445],(-2119,-2146):[1485,1497],(-2116,-2143,-2145,-2146,-2151):[1485,1497,2119]}
    return changes
def check(a,g,n,c,w):
    parent,=a.reference[(10,2195,14)]
    changes=certificate()
    known=g.copy()
    tested=0
    for r in sorted(n)+sorted(c):
        state=simplify_units(sorted(known|{(-t,) for t in r}),w)
        known.add(r)
        if state is None:continue
        m=parent.symmetric_difference(changes[r])
        assert all(m not in s for s in a.reference.values())
        fixed,rows=state
        fixed.add(TRUE)
        reduced={tuple(sorted(z)) for z in rows}
        def forces(t):
            w.charge("checked",len(t))
            return bool(fixed.intersection(t) or any(-i in t for i in t) or tuple(sorted(i for i in t if -i not in fixed)) in reduced)
        def post(q):
            return tuple(-i if abs(i) in m else i for i in q)
        def possible(q):
            if all(abs(i) not in m for i in q):return False
            return not all(forces(tuple(-i for i in z)) for z in (q,post(q)))
        assert all(forces(post(q)) for q in a.F)
        assert not any(possible(q) for q in a.D.values())
        costs=[(p,b) for p,q,b in a.K if possible(q)]
        U=(len({p for p,b in costs}),sum(b for p,b in costs),len(m))
        assert not any(all(i<=j for i,j in zip(v,U)) and v!=U for v in a.reference)
        print("certified",r,sorted(m),U)
        tested+=1
    assert tested==7
if __name__=='__main__':
    a,g,n,c=context()
    w=Work()
    check(a,g,n,c,w)
    print("work",dict(w))
