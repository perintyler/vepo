from pathlib import Path
from graphlib import TopologicalSorter
s=Path('exact.py').read_text()
exec(s[:s.index('for n,L in [(2,2)')].replace("Path(__file__).resolve()","Path('exact.py').resolve()").replace("        return q","        return q").replace("    for a in range(0,n*n,2):","    return lift\n    for a in range(0,n*n,2):"))

def serial(n,L,p):
    core,z,V,E,h,S,T=build(n,L)
    lift=cover(n,L)
    def order(g):
        dag=TopologicalSorter()
        for x in V:dag.add(x)
        for x,y,a,b in E:
            if a<=g<=b:dag.add(y,x)
        return tuple(dag.static_order())
    beg,end=order(0),order(h)
    def validate(gaps,cars,active):
        tick()
        for j,q in enumerate(gaps):
            if j!=active:assert q==dict.fromkeys(V,h if j<active else 0)
            for x,y,a,b in E:
                assert q[x]<=q[y] or q[x]<a or q[y]>b
        for j,t in enumerate(cars):
            assert t==h or gaps[j][core[0]]==h
            assert t==0 or gaps[j+1][core[-1]]==0
    total=0
    for j in range(p):
        for k in range(0,n*n,2):
            for i in range(1,n):
                fixed={x:(S[k] if idx<i else T[k+1]) for idx,x in enumerate(core)}
                fixed[z]=T[k]+1
                actual=lift(fixed,S[k],T[k+1])
                states=[dict.fromkeys(V,h if b<j else 0) for b in range(p)]
                states[j]=actual
                validate(states,[0 if c<j else h for c in range(p-1)],j)
                total+=1
    assert total==p*(n*n//2)*(n-1)
    print(n,p,h,p*len(V)+p-1,total)
for n in (2,4,6):
    for p in (2,4,8):serial(n,n,p)
print(count)
