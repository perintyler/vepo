"""Direct assignments, obstruction chains, online exits and outage masks."""
from itertools import product

def check(q,k,rel):
    T = range(k)
    Q = range(q)
    tuples = [t for t in product(T,repeat=q) if all(t[p]<=t[u] for p,u in rel)]
    chains = [x for x in product(Q,repeat=k) if q and
              all((i,j) in rel for i,j in zip(x,x[1:]))]
    w = (0,2,5)
    cost = lambda m: sum(w[i] for i in T if (m>>i)&1)
    count = 0
    for a in product(range(1<<k),repeat=q):
        paid = {sum(a[p]&(1<<i) for i,p in enumerate(x)) for x in chains}
        destroys = set()
        for e in range(1<<k):
            possible = [t for t in tuples if all(a[p]&~e&(1<<t[p]) for p in Q)]
            assert (not possible)==any((d&~e)==0 for d in paid)
            if not possible:
                destroys.add(e)
            waiting = set(Q)
            ans = [None]*q
            for i in T:
                later = {u for p,u in rel if p in waiting and not a[p]&~e&(1<<i)}
                assert later<=waiting
                for p in waiting-later:
                    ans[p]=i
                waiting=later
            assert bool(waiting)==(not possible)
            if possible:
                assert tuple(ans) in possible
                assert all(all(l<=r for l,r in zip(ans,t)) for t in possible)
            count += 1
        assert min(map(cost,paid),default=None)==min(map(cost,destroys),default=None)
    return count

def quota(n):
    k = 2*n+1
    masks = range(1<<k)
    tasks = list(range(k,-1,-1))*n
    def works(m):
        i = 0
        for forbidden in tasks:
            while i<k and (forbidden==i or not m&(1<<i)):
                i+=1
            if i==k:
                return False
        return True
    feasible = {m for m in masks if works(m)}
    assert feasible=={m for m in masks if m.bit_count()>n}
    assert all((m^((1<<k)-1)) not in feasible for m in feasible)
    return len(masks)

def example():
    # 3 tasks, 2 available rows, 1 reference. All legal Boolean vectors.
    legal = 0
    good = [7,7]
    for ref,s,t in product(range(8),repeat=3):
        if (ref^s)&3 or (ref^t)&6:
            continue
        legal+=1
        if s==0:
            good[0]&=~ref
        if t==0:
            good[1]&=~ref
    assert good==[3,6]
    print("legal states",legal,"eligibility at slots",good)

if __name__=="__main__":
    total = 0
    for q in range(4):
        for k in range(4):
            for ab,ac,bc in product(range(2),repeat=3):
                if ab and bc and not ac:
                    continue
                if q<=2 and (ac or bc or (q<=1 and ab)):
                    continue
                rel = {(i,i) for i in range(q)}|{(i,j) for i,j,b in
                    ((0,1,ab),(0,2,ac),(1,2,bc)) if b}
                total += check(q,k,rel)
            if q==3:
                total += check(q,k,{(p,r) for p in range(q) for r in range(q) if p<=r or r+p==1})
    print("eligibility and loss cases",total,"quota masks",sum(map(quota,range(1,7))))
    assert total<50000
    example()
