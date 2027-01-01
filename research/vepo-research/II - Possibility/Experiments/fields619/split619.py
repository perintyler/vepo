from opt619 import *
from preference_cores import soft,conflict
def core():
    inv,K,active,rules=problem(True)
    H=inv.newer|inv.older
    w=Work()
    T={j:soft(*K[j][2:4],active[2][j]) for j in H}
    c=conflict(inv.clauses,T,sorted(H),w)
    if c:
        for j in sorted(c):
            if j in c:
                r=conflict(inv.clauses,T,sorted(c-{j}),w)
                if r:c=r
    print('conflict',[(j,active[2][j],K[j][:5]) for j in sorted(c or [])],dict(w))
    if c:
        d,_,_,direct=problem(False)
        C={key:list(implications(K,key[0],prov)) for key,prov in rules.items() if key not in direct}
        kk=list(sorted(C))
        f=conflict(d.clauses+[row for j in c for row in T[j]],{i:C[key] for i,key in enumerate(kk)},range(len(kk)),w)
        print('needed',[(kk[i],rules[kk[i]]) for i in sorted(f)])
        for j in sorted(c)[:3]:
            on={k for k in c-{j} if active[2][k]}
            obj,raw,x,actual=choose(inv,{},on,c-{j}-on)
            print('drop',j,float(obj),[(k,k in actual) for k in sorted(c)])
    return sorted(c or [924])[0]
def split(j):
    inv,K,active,rules=problem(True)
    rng=Random(614)
    signed={k:10000*rng.randint(-10,10) for k in sorted(inv.older|inv.newer)}
    for take in [False,True]:
        w=Work()
        try:
            obj,raw,x,actual=choose(inv,signed,{j} if take else set(),set() if take else {j},work=w)
        except (OverflowError,Infeasible) as e:
            print('stop',j,take,type(e).__name__,str(e),dict(w))
            continue
        assert all(satisfies(c,x) for c in inv.clauses)
        print('price',j,take,float(obj),float(raw/inv.problem.a.total),len(actual),[k for k in sorted(signed) if (k in actual)!=active[2][k]][:25],dict(w))
        print('model',j,take,raw,str(obj),hex(sum(1<<i for i in x if x[i])))
if __name__=='__main__':split(core())
