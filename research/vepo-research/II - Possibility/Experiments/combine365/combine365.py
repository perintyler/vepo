from gate364 import *
from isolate339 import both
from itertools import chain
gates=[(1024,952),(1616,1622)]
cycles=[(1608,1787,1651),(1550,1616,1649,1426)]
def guards(R,L,cycle):
    assert breadth(cycle,L)>2
    G=set()
    for x,y in zip(cycle,cycle[1:]+cycle[:1]):
        c=min((row for row in R if -x in row and y in row),key=len)
        outside=set(c)-{-x,y}
        assert not {abs(z)for z in outside}&set(cycle)
        G.update(outside)
    return G
def run(L,R,C,rep):
    w=Work();H={abs(x)for row in PLAN for x in row}
    G=[guards(R,L,cycle)for cycle in cycles]
    targets=set()
    for u,v in gates:
        assert (-u,v)in R and breadth({u,v},L)>2
        forced=units(R,{-u,v},w)
        targets.update(x for x in forced if abs(x)in H-{u,v})
    assert len(targets)==len(set(map(abs,targets)))
    print("forced",sorted(targets),"outside",list(map(sorted,G)))
    with Solver()as s:
        rows=[]
        for i in sorted(L):
            for p in 'xyd':rows.append(f'(declare-const {p}{i} Bool)')
            rows.append(f'(assert (= d{i} (xor x{i} y{i})))')
        def expr(i,side):return xlit(i,L,side)
        for side in (0,1):
            for c in R:rows.append('(assert '+either(expr(i,side)for i in c)+')')
        s.add('\n'.join(rows))
        count=0
        for mask in (3,1,2,0):
            Z=set(chain(*gates))
            off=set()
            for i,c in enumerate(cycles):
                if mask>>i&1:Z.update(c);off.update(G[i])
            s.add('(push 1)\n(assert '+both([f'(and (not x{i}) y{i})'for i in sorted(Z)]
                  +[expr(-i,side)for i in sorted(off)for side in [0,1]])+')')
            for k in (8,7,6,5):
                terms=[both(expr(-x,side)for side in [0,1])for x in sorted(targets)]
                s.add('(push 1)\n(assert ((_ at-least '+str(k)+') '+' '.join(terms)+'))')
                status=s.check();count+=1
                print("case",mask,k,status,s.used,s.size,flush=True)
                if status=='sat':
                    A,B=s.values(L,L)
                    X,Y=[{i for i in rep if rep[i]in state}for state in (A,B)]
                    assert valid(X,C)and valid(Y,C) and valid(A,R) and valid(B,R)
                    assert Z<=B-A and all((abs(x)in S)!=(x>0)for x in off for S in (A,B))
                    must={abs(x)for x in targets if all((abs(x)in S)!=(x>0)for S in (A,B))}
                    assert len(must)>=k
                    bound=len(must);taken=set(must)
                    for i in range(2):
                        if mask>>i&1:
                            pool=set(map(abs,G[i]))
                            if pool and not pool&taken:bound+=1;taken.update(pool)
                    print('bound',bound,sorted(must),len(X^Y))
                    print('pair',*(hex(sum(1<<i for i in state))for state in (X,Y)))
                s.add('(pop 1)')
                if status!='unsat':break
            s.add('(pop 1)')
        print("all",count,w)
if __name__=='__main__':
    key,V,C,rep,R,L,*_=next(row for row in cases()if row[0]=='global'and len(row[1])==2183)
    run(L,R,C,rep)
