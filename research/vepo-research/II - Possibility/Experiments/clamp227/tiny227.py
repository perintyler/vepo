from clamp227 import *
rng=Random(227)
tests=zero=extra=0
for it in range(64):
    d=rng.randrange(1,6)
    g=Groups(list(range(d)),[(-j-1,i+1)for j in range(d)for i in range(j)if rng.randrange(3)==0])
    A=[[rng.randrange(-2,3)for _ in range(d)]for _ in range(rng.randrange(1,6))]
    if it==0:A=[[0]*d]
    I=[x for x in range(1<<d)if all(not g.pred[b]&~x for b in bits(x))]
    D={x:[sum(r[i]for i in range(d)if x>>i&1)for r in A]for x in I}
    safe=set()
    for a in I:
        for b in I:
            if a&~b:continue
            tests+=1
            if all(all(i<=j for i,j in zip(D[x],D[(x|a)&b]))for x in I):safe.add((a,b))
    L,U=interval(g,A,Flow())
    l,u=signs(g,A)
    assert (L,L|U)in safe and (l,l|u)in safe
    assert all(not a&~L and not U&~b for a,b in safe)
    zero+=not U&~L
    extra+=U&~L!=u&~l
print('checked',tests,zero,extra)
