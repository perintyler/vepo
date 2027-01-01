import itertools,sys,random
from collections import Counter
print(sys.version)
C=Counter()
# Width, fixed lookahead, children, mark.
def eager(x,a,b,c):
    C['visits']+=1
    assert C['visits']<=10000000
    w,h,ch,flag=x
    if a>w+h or (a==b==c and a==w+h):return x
    width=(c+max(0,w-b)) if a<w or (a==w and b==a) else w
    out=list(ch)
    l=0
    for i,y in enumerate(ch):
        r=l+y[0]
        if r+y[1]>=a:
            if l>b or (l==b and i and y[0]):break
            u=max(0,a-l)
            v=max(0,b-l)
            z=max(0,c-l)
            if r>a or (r==a and b==a):c=a
            else:v=z=u
            out[i]=eager(y,u,v,z)
        l=r
    if ch:assert sum(o[0] for o in out)==width
    return width,h,out,True

def node(w,h,*ch):return w,h,ch,False
def check(t,a,b,c,s):
    sep=eager(eager(t,b,c,b),a,b,a+s)
    join=eager(t,a,c,a+s)
    C['cases']+=1
    def step(left,x,y,z):
        C['pairs']+=1
        assert C['pairs']<=600000
        assert y[0]==z[0]
        if y[3]!=z[3]:
            C['extra']+=1
            assert not y[3] and z[3] and left==b and not x[0]
            C['ownzero' if not x[1] else 'inherited']+=1
        for child,u,v in zip(x[2],y[2],z[2]):
            step(left,child,u,v)
            left+=child[0]
    step(0,t,sep,join)
    return sep,join
print(check(node(2,0,node(1,0),node(0,0),node(1,0)),0,1,2,0))
for n in (2,3,4):
    for l in range(n+1):
        for r in range(l,n+1):
            for h in itertools.product([0,2],repeat=5):
                x=node(l,h[0]);y=node(r-l,h[1]);z=node(n-r,h[2])
                t=node(n,0,node(r,h[3],x,y,node(0,h[4],node(0,h[1]))),z)
                for a,b,c in itertools.combinations(range(n+1),3):
                    for s in [0,1,4]:check(t,a,b,c,s)
print(C)

