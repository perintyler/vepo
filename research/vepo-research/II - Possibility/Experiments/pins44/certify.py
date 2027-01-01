from real import *
from pins import *
name,a,b,t=list(triples())[1]
assert name=='604'
f=compile_family(a,b)
q=group(f)
for p in t: q.setdefault(p,[])
z={p:lines(t.get(p,b'')) for p in q}
work=Work(max_subproblems=500,max_visits=15000000)
budget=Budget()
G,L,first,last,U,k=solve(len(f.gains),f.clauses,q,z,work,budget,True)
assert (L,U)==(9531,9541)
out=f.materialize(k)
assert not bad(f,k) and direct(a,b)(out)
score=0
for p in q:
    x=lines(out.get(p,b''))
    if x!=z[p]:
        budget.step(len(x),len(z[p]),0,len(set(z[p])))
        score+=pair(x,matches(z[p]),len(z[p]))
assert score==U
print(G,L,first,last,U,hex(k))
print(work,budget)
