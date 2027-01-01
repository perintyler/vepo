from itertools import product,permutations
from collections import Counter
from fractions import Fraction as F
def states(w):
    x=0
    yield x
    for i in w:
        x^=1<<i
        yield x
def masks(w,h):
    ans=0
    steps=[(x,i) for x,i in zip(states(w),w)]
    for z,t in enumerate(product(range(3),repeat=4)):
        zero=sum(1<<i for i,d in enumerate(t) if not d)
        middle=sum(1<<i for i,d in enumerate(t) if d==h)
        if all((zero&~x|middle&x)&~(1<<i) for x,i in steps):
            ans|=1<<z
    return ans
def solve(a,b):
    left=set(states(a))
    right=sorted(set(states(b)))
    base={}
    for s in sorted(set(range(16))-left,key=lambda v:-v.bit_count()):
        u=[F(int(s&t==s)) for t in right]+[F(int(i==s)) for i in range(16)]
        for j,v in base.items():
            if u[j]:u=[x-u[j]*y for x,y in zip(u,v)]
        j=next((i for i,x in enumerate(u[:len(right)]) if x),None)
        if j==None:
            yield tuple((i,int(e)) for i,e in enumerate(u[len(right):]) if e)
        else:base[j]=[x/u[j] for x in u]
if __name__=='__main__':
    words=sorted(set(permutations([0,1,2,3]*2)))
    q=[(w,masks(w,2)) for w in words]
    C=Counter()
    cases=[]
    for a in words:
        if tuple(dict.fromkeys(a))!=(0,1,2,3):continue
        m=masks(a,1)
        for b,v in q:
            C['total']+=1
            if m&v:continue
            cases.append((a,b))
    for a,b in cases:
        C['escaped']+=1
        C['length'+str(len(set(states(a)))+len(set(states(b))))]+=1
        print(''.join(map(str,a)),''.join(map(str,b)),list(solve(a,b)))
    print(C)
