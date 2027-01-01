from real import *
from bound import *
from closure import Work

def run(a,b,t):
    f=compile_family(a,b)
    paths=group(f)
    keys=sorted(paths.keys()|t.keys())
    used=sum({1<<(abs(i)-1) for c in f.clauses for i in c})
    budget=Budget()
    work=Work(max_subproblems=1000,max_visits=10000000)
    filecost={}
    constant=0
    rules=list(f.clauses)
    target=lambda p: lines(t.get(p,b''))
    for p in keys:
        x,y=[lines(w.get(p,b'')) for w in [a,b]]
        z=target(p)
        budget.step(len(x)+len(y),len(z),0,len(set(z)))
        m=matches(z)
        idx=[i for i,w in paths.get(p,[]) if i]
        dx,dy=pair(x,m,len(z)),pair(y,m,len(z))
        if idx:
            filecost[idx[0]]=dx,dy
            for bit in idx[1:]:
                i,j=idx[0].bit_length(),bit.bit_length()
                rules.extend([(-i,j),(-j,i)])
        else:
            assert dx==dy
            constant+=dx
    def verify(label,d,k):
        out=f.materialize(k)
        assert not bad(f,k) and direct(a,b)(out)
        total=0
        for p in keys:
            w,z=lines(out.get(p,b'')),target(p)
            if w!=z:
                budget.step(len(w),len(z),0,len(set(z)))
                total+=pair(w,matches(z),len(z))
        assert d==total
        print(label,d,k.bit_count(),hex(k),flush=True)
    verify('file',*optimize(len(f.gains),rules,filecost,constant,work))
    for direction in (1,-1):
        costs={}
        pivot=0
        for p in keys:
            q=paths.get(p,[])
            z=target(p)
            pivot+=sweep(q if direction==1 else reverse(q),z[::direction],used,costs,budget)
        lower,k=optimize(len(f.gains),f.clauses,costs,pivot,work)
        best=0
        for p in keys:
            d,bits=recover(paths.get(p,[]),target(p),used,k,budget)
            best+=d
            k|=bits
        assert pivot<=lower<=best
        print('bound',direction,pivot,lower,best,best-lower,len(costs),sum(x!=y for x,y in costs.values()),flush=True)
        verify('upper',best,k)
    print(dict(budget),work,flush=True)
if __name__=='__main__':
    for name,a,b,t in triples():
        print(name,flush=True)
        run(a,b,t)
