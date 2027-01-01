from fill555 import *
from itertools import product
a,F,C,D,X=begin()
d=D[0]
S=dict(zip(a.atlas.paths,a.atlas.streams))
target=[presence(d,r,g) for p,t,r,g,b,v in F]
L=read()
t,_,_,z=L[52]
y=L[51][3]
J=list(bits(z^y))
assert len(J)<10
def show(j):
    p,k,r,g,b,v=F[j]
    print('label',j,p,k,r,g,b,target[j],(y>>j)&1,(z>>j)&1,S[p][k][1][:78])
for j in J:show(j)
w=Work()
for vals in product([False,True],repeat=len(J)):
    m=(z&~(z^y))|sum(1<<j for j,v in zip(J,vals) if v)
    T=[soft(r,g,target[j]^bool(m>>j&1)) for j,(_,_,r,g,b,v) in enumerate(F)]
    result=simplify_units(C+[c for pref in T for c in pref],w)
    if result is None:
        if not any(vals):
            E=conflict(C,T,range(len(T)),w)
            for j in sorted(E):
                if j in E and simplify_units(C+[c for h in E-{j} for c in T[h]],w) is None:E=E-{j}
            print('core',sorted(E))
            for j in sorted(E):show(j)
            assumptions=[c for h in E for c in T[h]]
            print('assumptions',assumptions)
            print('base_refutes',simplify_units(a.clauses+assumptions,w) is None)
        continue
    forced,R=result
    assert not R
    x={abs(i):i>0 for i in forced}
    assert all(satisfies(c,x) for c in C)
    print('legal',vals,dist(F,x,d),float((objective(F,a.total,x)-L[52][1])/Fraction(a.total)+t*(dist(F,x,d)-L[52][2])))
print(dict(w))
