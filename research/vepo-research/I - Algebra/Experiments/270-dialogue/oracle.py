from itertools import product
from functools import cache
from dialogue import Dialogue
from stagger import factor
tests=splits=0
for d in range(2,6):
    sets=[tuple(i for i in range(d+1) if x>>i&1) for x in range(1<<(d+1))]
    def block(a,b):
        global tests
        for out in product((0,1),repeat=len(a)+len(b)):
            tests+=1
            assert tests<=2000000
            if all((1-out[i])*u+(1-out[len(a)+j])*v+d*out[i]*out[len(a)+j]==min(u,v)
                   for i,u in enumerate(a) for j,v in enumerate(b)):
                return True
        return False
    @cache
    def solve(x,y):
        global splits
        a,b=sets[x],sets[y]
        if block(a,b):
            assert sum(abs(i-j)==1 or i==j in (0,d) for i in a for j in b)<=2
            return 1,0
        count=depth=100
        for side in range(2):
            z=(x,y)[side]
            s=(z-1)&z
            while s:
                if s<z-s:
                    splits+=1
                    assert splits<=2000000
                    (l,h),(r,k)=[solve(x,t) if side else solve(t,y) for t in (s,z-s)]
                    count=min(count,l+r)
                    depth=min(depth,1+max(h,k))
                s=(s-1)&z
        return count,depth
    for x,y in product(range(1,len(sets)),repeat=2):
        solve(x,y)
    print(d,solve(x,y),tests,splits)
    assert solve(x,y)==(d+1,d.bit_length())
for ds in ([2,2],[2,3,4],[0,1,2,2,2],[5,5]):
    c=Dialogue(ds)
    sides=[factor([[0,0],[0,d]]) for d in ds]
    inputs=list(product(*(range(d+1) for d in ds)))
    codes=set()
    for u,v in product(inputs,repeat=2):
        tests+=1
        assert tests<=2000000
        left=[pair[0].offer((x,0)) for x,pair in zip(u,sides)]
        right=[pair[1].offer((x,0)) for x,pair in zip(v,sides)]
        first=c.encode(l.signal for l in left)
        last,j=c.respond(first,right)
        i=c.complete(left,last)
        assert all((1-r)*a+(1-s)*b+d*r*s==min(a,b) for r,s,a,b,d in zip(i,j,u,v,ds))
        assert len(first+last)==c.depth
        codes.add(first+last)
    assert len(codes)==c.leaves
    print(ds,len(codes),c.depth,tests)
