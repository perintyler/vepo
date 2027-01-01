from cube import *
for tag in cases:
    f,path,L=get(tag)
    w=Counter()
    total=0
    for b,rel,c in boundary(f,plan(tag),L,w):
        lo,avoid,*_=rel
        hi=f.U^avoid
        if not (exact(f,L,0,hi,w) and exact(f,L,lo|b,f.U,w)):break
        total+=sum(v*factorial(i)*factorial(f.n-i-1) for i,v in enumerate(c))
    else:print(tag,total,factorial(f.n))
