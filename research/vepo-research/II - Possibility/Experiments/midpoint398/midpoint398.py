from reason397 import *
from isolate339 import xlit
from itertools import combinations
from routing_domains import HINTS,discover,files,splice,library,mask_table,project
from direct_route import verify_route
def formula(V,R,H,W,a,b,pools,w):
    active=a^b
    rules=list(R)
    fixed=lambda i,S:i if i in S else -i
    for g in pools:
        cost=min(W[v]for v in g)
        P=[i for i in sorted(g)if W[i]==cost]
        assert not set(P)&active
        active.update(P)
        row=[-fixed(i,a)for i in P]
        rules.append(tuple(row))
        w.charge("budget",len(row)**2)
        rules.extend((-i,-j)for i,j in combinations(row,2))
    for e in H:
        for s in (a,b):rules.append(tuple(fixed(i,s)for i in sorted(e)))
    F={fixed(i,a)for i in V if i not in active}
    C=[tuple(i for i in c if -i not in F)for c in rules if not F.intersection(c)]
    w.charge("setup",sum(map(len,rules)))
    return sorted(active),C
def dpll(V,R,preferred,w):
    todo=[set()]
    while todo:
        w.charge('nodes',1,50000)
        F=todo.pop()
        if len(todo)>1200:raise OverflowError("depth")
        U=units(R,F,w)
        if U is None:continue
        best=None
        for row in R:
            w.charge("scan",len(row))
            if U.intersection(row):continue
            c=tuple(x for x in row if -x not in U)
            assert len(c)>=2
            if best is None or len(c)<len(best):best=c
            if len(best)==2:break
        if best is None:return {v for v in V if v in U or -v not in U and v in preferred}
        x=next((v for v in best if (v>0)==(abs(v)in preferred)),best[0])
        todo.extend([U|{-x},U|{x}])
def z3(V,R):
    if ()in R:return 'unsat',0
    with Solver()as s:
        rows=[f'(declare-const x{i} Bool)'for i in V]
        rows+=['(assert '+either(xlit(i,set(),0)for i in c)+')'for c in R]
        s.add('\n'.join(rows));status=s.check()
        return status,s.used
def run():
    V,C,rep,R,L=data();W=Counter(rep.values());H=targets()
    labels={v:{f}for v,f in enumerate(V,1)}
    proof=Work();T=discover(L,R,proof,width=2,hints=HINTS,forbidden=H,augment=True)
    menu=[g for g in library(L,L,T)if files(g,L)<=2]
    masks=mask_table(L,menu)
    w=Work();z=0
    for tag,a,b in dataset(rep):
        k,pools=infer(L,R,H,W,a,b,'learn',w)
        A,F=formula(L,R,H,W,a,b,pools,w)
        before=w['nodes']
        p=dpll(A,F,b,w)
        status,used=z3(A,F);z+=used
        print(tag,k,len(A),len(F),w['nodes']-before,p is not None,status,used)
        if status!='unknown':assert (status=='sat')==(p is not None)
        if p is None:continue
        u=p|(a-set(A))
        assert valid(u,R)and sum(W[v]for v in (a^u)&(u^b))==k
        counts=[]
        for x,y in [(a,u),(u,b)]:
            assert not any(e<=x^y for e in H)
            D,Q=project(x,y,R)
            steps=splice(D,Q,L,menu,masks,w,width=2)
            lift=lambda s:{i for i in rep if rep[i]in s}
            assert all(files(t,L)<=2 for t in steps)
            verify_route(*project(lift(x),lift(y),C),list(map(lift,steps)),labels)
            counts.append(len(steps))
        print("path",tag,counts,sorted((a^u)&(u^b)))
    print('totals',w,z,proof)
if __name__=='__main__':run()
