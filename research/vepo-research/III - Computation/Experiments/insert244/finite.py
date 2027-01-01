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
def size(x):return 1+sum(size(c) for c in x[2])
def compare(t,script):
    m=size(t)
    if C['pairs']+m>1920000 or C['visits']+len(script)*m>9500000:return False
    x=t
    for a,b,s in reversed(script):x=eager(x,a,b,a+s)
    changes=[v for v in script if v[0]<v[1]]
    inserts={a:s for a,b,s in script if a==b}
    C['cases']+=1
    C['prefix']+=0 in inserts
    C['suffix']+=t[0] in inserts
    C['touch']+=any(b in inserts for a,b,s in changes)
    def F(p):
        return p+sum(s-(min(p,b)-a) for a,b,s in changes if a<p)+sum(z for q,z in inserts.items() if 0<q<=p)
    def visit(o,y,l,cap,ci,edge,cross,first,origin,path):
        C['pairs']+=1
        w,h,ch,_=o
        r=l+w
        cap=min(cap,r+h)
        ci=min(ci,r+max(h,1))
        edge=edge and h>0
        prior=cross and any(a<l<b for a,b,s in changes)
        end=edge and (any(b==l for a,b,s in changes) or l in inserts)
        hit=any(l<=a<cap for a,b,s in changes)
        zero=origin and 0 in inserts
        ins=any(l<p<ci for p in inserts)
        expect=bool(prior or end or hit or zero or ins)
        width=F(r)-F(l)+(inserts.get(0,0) if first else 0)
        if width!=y[0] or expect!=y[3]:
            C['error']+=1
            if C['error']<=3:print('wrong',script,path,l,w,h,cap,ci,width,expect,y[0],y[3],str(t)[:400])
        old=any(l<p<=r or r<p<cap for p in inserts)
        C['oldcap']+=bool((old or prior or end or hit or zero)!=y[3])
        C['prefix_empty']+=bool(not w and zero)
        i=l
        for j,(child,edited) in enumerate(zip(ch,y[2])):
            f=first and j==0
            e=edge or (not child[0] and i>l)
            z=f or (origin and i==0 and child[0]==0 and child[1]>0)
            c=bool(child[0] or i>l or (cross and child[1]))
            visit(child,edited,i,cap,ci,e,c,f,z,path+(j,))
            i+=child[0]
    visit(t,x,0,t[0],t[0]+1,False,True,True,True,())
    return True
def scripts(n,x=0):
    yield []
    for i in range(x,n+1):
        for j in range(i,n+1):
            for s in ([1,3] if i==j else [0,2]):
                for rem in scripts(n,max(j,i+1)):yield [(i,j,s)]+rem
for n in range(4):
    seq=list(scripts(n))
    for l in range(n+1):
        for r in range(l,n+1):
            for hs in itertools.product([0,2],repeat=4):
                a,b,c,d=hs
                t=node(n,0,node(r,d,node(l,a),node(r-l,b),node(0,c,node(0,a))),node(n-r,c))
                for s in seq:assert compare(t,s)
print(C,flush=True)
g=random.Random(244)
def tree(n,d):
    children=[]
    if d and g.random()<.82:
        xs=sorted([0,n]+[g.randrange(n+1) for _ in range(g.randrange(1,4))])
        children=[tree(y-x,d-1) for x,y in zip(xs,xs[1:])]
    return node(n,g.randrange(5),*children)
for _ in range(16000):
    n=g.randrange(18)
    t=tree(n,5)
    s=[]
    i=g.randrange(n+1)
    while i<=n:
        j=g.randrange(i,min(i+3,n)+1) if g.random()<.7 else i
        s.append((i,j,g.randrange(int(i==j),6)))
        i=max(i+1,j)+g.randrange(2)
    if not compare(t,s):break
print(C)
assert not C['error']
