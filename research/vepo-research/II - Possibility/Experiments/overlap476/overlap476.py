from lean475 import *
from local476 import local
from spelling_roots import retain
from itertools import combinations

def conflict(A,B,L):
    m,x=A
    n,y=B
    v=m&n
    L.charge("project",len(x)+len(y))
    return not {i&v for i in x}.isdisjoint(j&v for j in y)

def choose(events,weight,L,detail=False):
    pool=sum(1<<n for n in events)
    bad={n:1<<n for n in events}
    for i,j in combinations(events,2):
        if conflict(events[i],events[j],L):
            bad[i]|=1<<j
            bad[j]|=1<<i
        elif detail:print("disjoint",i,j)
    def visit(m):
        if not m:return 0,[]
        L.charge("branch",1,200000)
        v=m&-m
        i=v.bit_length()-1
        a,A=visit(m^v)
        b,B=visit(m&~bad[i])
        return max((a,A),(weight[i]+b,[i]+B))
    return visit(pool)

def failure(M,menu,L):
    S=[b.bit_length()-1 for b in bits(menu)]
    others=[i for i in retain(M,L) if i not in S]
    F={i:[(m,tab) for m,tab in M.roots[i] if m] for i in S+others}
    K={i:sum(tab[0] for m,tab in M.roots[i] if not m) for i in S+others}
    v=reduce(or_,(m for row in F.values() for m,_ in row),0)
    rows=1<<v.bit_count()
    visits=rows*sum(len(z)+1 for z in F.values())
    if rows+L["rows"]>2000000 or visits+L["visits"]>40000000:return None
    L.charge("rows",rows)
    L.charge("visits",visits)
    result=[]
    for x in subsets(v):
        def cost(i):return K[i]+sum(tab[m&x] for m,tab in F[i])
        gap=min(map(cost,S))-min(map(cost,others))
        if gap>0:
            assert gap==1
            result.append(x)
    assert result
    return v,result

def main():
    A,L,W=Work(),Work(),Work()
    names,D,fixed,C,ts=lazydata(sys.argv[1],W)
    E={}
    weight={}
    total=0
    try:
        for n,t in ts.items():
            M=make(t,C,W)
            exact,relaxed=local(M,A,1)
            total+=exact[0]
            if exact[0]>relaxed[0]:
                weight[n]=exact[0]-relaxed[0]
                f=failure(M,relaxed[2],L)
                if f:E[n]=f
                print("length",n,weight[n],M.optional.bit_count(),len(f[1]) if f else "unknown",exact,relaxed,flush=True)
        assert total==12956
        z,chosen=choose(E,weight,L,True)
        print("result",total,max(weight.values()),len(weight),len(E),z,chosen,"entries",total-z)
    finally:print(n,dict(W),dict(L),dict(A))
if __name__=="__main__":main()
