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
def compare(t,script):
    x=t
    for a,b,s in reversed(script):
        x=eager(x,a,b,a+s)
    adj=any(b==d for (_,b,_),(d,_,_) in zip(script,script[1:]))
    label='touch' if adj else 'apart'
    C[label]+=1
    def F(p):
        return p+sum(s-(min(p,b)-a) for a,b,s in script if a<p)
    def visit(o,y,l,cap,special,path,cross=True):
        C['pairs']+=1
        assert C['pairs']<=2000000
        w,h,ch,_=o
        r=l+w
        cap=min(cap,r+h)
        special=special and h>0
        assert F(r)-F(l)==y[0],(o,t,script,path,y)
        prior=cross and any(a<l<b for a,b,s in script)
        edge=special and any(b==l for a,b,s in script)
        normal=any(l<=a<cap for a,b,s in script)
        expected=normal or prior or edge
        if expected!=y[3]:
            C[label+'error']+=1
            if C[label+'error']<=2:print(label,'wrong',script,path,l,cap,y[:2],expected,flush=True)
        C['noclip']+=bool(any(l<=a<r+h for a,b,s in script) and not y[3])
        C['noedge']+=bool(edge and not normal and not prior and y[3])
        i=l
        for k,(old,new) in enumerate(zip(ch,y[2])):
            visit(old,new,i,cap,special or (not old[0] and i>l),path+(k,),bool(old[0] or i>l or (cross and old[1])))
            i+=old[0]
    visit(t,x,0,t[0],False,())
def node(w,h,k=()):return w,h,k,False
def scripts(n,a=0):
    yield []
    for i in range(a,n):
        for j in range(i+1,n+1):
            for s in [0,1,3]:
                for rem in scripts(n,j):
                    yield [(i,j,s)]+rem
# Leading empty leaf inside a strictly covered occurrence.
bad=node(3,0,[node(1,0),node(1,0,[node(0,0),node(1,0)]),node(1,0)])
print('strict',eager(bad,0,3,0))
assert not eager(bad,0,3,0)[2][1][2][0][3]
compare(bad,[(0,3,0)])
for n in (3,4):
    seq=list(scripts(n))
    for i in range(n+1):
        for j in range(i,n+1):
            for h in itertools.product((0,2),repeat=5):
                a,b,c=node(i,h[0]),node(j-i,h[1]),node(n-j,h[2])
                v=node(n,0,[node(j,h[3],[a,b]),c,node(0,h[4])])
                for s in seq:compare(v,s)
print(C,flush=True)
g=random.Random(239)
def tree(n,d):
    children=[]
    if d and g.random()<.8:
        xs=sorted([0,n]+[g.randrange(n+1) for _ in range(g.randrange(1,4))])
        children=[tree(y-x,d-1) for x,y in zip(xs,xs[1:])]
    return node(n,g.randrange(5),children)
def number(t):return 1+sum(number(y) for y in t[2])
for _ in range(7000):
    n=g.randrange(1,18)
    t=tree(n,5)
    m=number(t)
    if C['pairs']+m>=1900000 or C['visits']+n*m>=9900000:break
    script=[]
    i=g.randrange(n)
    while i<n:
        j=g.randrange(i+1,min(i+5,n)+1)
        script.append((i,j,g.randrange(7)))
        i=j+g.randrange(3)
    compare(t,script)
print(C)
assert not (C['toucherror'] or C['aparterror'])

