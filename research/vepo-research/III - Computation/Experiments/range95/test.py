from pathlib import Path
from dataclasses import dataclass
import hashlib
prior=(Path(__file__).parent.parent/'inherit93/test.py').read_bytes()
assert hashlib.sha256(prior).hexdigest()=='865f33d70679c6deeba8c8b560facf2a10f76c01ea066e777449f250cb1f42bb'
exec(prior.decode().split('tot=Counter()')[0])
W=32
C=Counter()
@dataclass(frozen=True,slots=True,eq=False)
class Node:
    n:int
    count:int
    h:int
    low:int|None
    high:int|None
    left:object=None
    right:object=None
    text:bytes=None
    bit:tuple=None
    state:int=0
def ht(x):return x.h if x else 0
def ln(x):return x.n if x else 0
def leaf(x,v=None):
    assert x and len(x)<2*W
    C['new']+=1
    C['leaf']+=1
    return Node(len(x),1,1,-63 if v else None,len(x)+v[1]*W if v else None,text=x,bit=v,state=(0 if v is None else 1 if v[0] else 2))
def bounds(a,b):
    L=[a.low] if a.low is not None else []
    H=[a.high] if a.high is not None else []
    if b.low is not None:L.append(a.n+b.low);H.append(a.n+b.high)
    return (min(L),max(H)) if L else (None,None)
def node(a,b):
    assert a and b and abs(a.h-b.h)<=1
    C['new']+=1
    return Node(a.n+b.n,a.count+b.count,1+max(a.h,b.h),*bounds(a,b),a,b,state=2 if 2 in (a.state,b.state) else int(a.state==b.state==1))
def fix(a,b):
    assert abs(a.h-b.h)<=2
    if a.h>b.h+1:
        u,v=a.left,a.right
        if u.h>=v.h:return node(u,node(v,b))
        return node(node(u,v.left),node(v.right,b))
    if b.h>a.h+1:
        u,v=b.left,b.right
        if v.h>=u.h:return node(node(a,u),v)
        return node(node(a,u.left),node(u.right,v))
    return node(a,b)
def join(a,b):
    C['join']+=1
    if not a:return b
    if not b:return a
    if a.h>b.h+1:return fix(a.left,join(a.right,b))
    if b.h>a.h+1:return fix(join(a,b.left),b.right)
    return node(a,b)
def buildtree(nodes):
    def go(l,r):
        if r==l:return None
        if r==l+1:return nodes[l]
        mid=(l+r)//2
        return node(go(l,mid),go(mid,r))
    return go(0,len(nodes))
def pieces(x):
    sizes=split(len(x),W)
    i=0
    out=[]
    for l in sizes:
        out.append(leaf(x[i:i+l]))
        i+=l
    return buildtree(out)
def cut(t,pos,prefix):
    C['cut']+=1
    assert 0<=pos<=ln(t)
    if pos==0:return (None if prefix else t),b''
    if pos==t.n:return (t if prefix else None),b''
    if t.text:return None,t.text[:pos] if prefix else t.text[pos:]
    a,b=t.left,t.right
    if pos<a.n:
        u,x=cut(a,pos,prefix)
        return (u if prefix else join(u,b)),x
    v,y=cut(b,pos-a.n,prefix)
    return (join(a,v) if prefix else v),y
def pop(t,last):
    C['pop']+=1
    if t.text:return None,t.text
    if last:
        tail,v=pop(t.right,last)
        return join(t.left,tail),v
    head,v=pop(t.left,last)
    return join(head,t.right),v
def strip(t,l,r):
    C['strip']+=1
    if not t or t.low is None or ((l is None or t.low>=l) and (r is None or t.high<=r)):return t
    if t.text:
        C['lost']+=1
        return leaf(t.text)
    u=strip(t.left,l,r)
    v=strip(t.right,l-t.left.n if l is not None else None,r-t.left.n if r is not None else None)
    return node(u,v)
def change(t,a,b,x):
    assert 0<=a<=b<=ln(t)
    if ln(t)<W:
        old=t.text if t else b''
        C['middle']+=a+len(x)+len(old)-b
        return pieces(old[:a]+x+old[b:])
    left,y=cut(t,a,True)
    right,z=cut(t,b,False)
    left=strip(left,None,a)
    right=strip(right,-len(z),None)
    mid=y+x+z
    if 0<len(mid)<W:
        if left:
            left,u=pop(left,True)
            mid=u+mid
        elif right:
            right,u=pop(right,False)
            mid+=u
    C['middle']+=len(mid)
    assert len(mid)<=len(x)+6*W
    return join(join(left,pieces(mid)),right)
def inspect(t,root=True):
    if not t:return [],set()
    if t.text:
        assert len(t.text)==t.n and (root or t.n>=W)
        assert (t.low,t.high)==((-63,t.n+t.bit[1]*W) if t.bit else (None,None))
        assert t.count==t.h==1
        return [t],{t}
    a,b=t.left,t.right
    A,L=inspect(a,False)
    B,R=inspect(b,False)
    assert abs(a.h-b.h)<=1 and t.h==1+max(a.h,b.h)
    assert a.n+b.n==t.n and a.count+b.count==t.count
    assert (t.low,t.high)==bounds(a,b)
    assert not (L&R)
    return A+B,L|R|{t}
def attach(t,i,bit):
    assert 0<=i<t.count
    if t.text:return leaf(t.text,bit)
    if i<t.left.count:return node(attach(t.left,i,bit),t.right)
    return node(t.left,attach(t.right,i-t.left.count,bit))
def project(t):
    L,S=inspect(t)
    return b''.join(u.text for u in L),[(u.n,u.bit) for u in L],S
def oracle(s,shape):
    emits=list(parts(s))
    whole=b''.join(emits)
    p=[0]
    for x in emits:p.append(p[-1]+len(x))
    A=starts(shape)
    for i,(z,q) in enumerate(shape):
        if not q:continue
        t=p[A[i+1]]+2*W
        assert t<=len(whole) and (periods(whole[p[A[i]]:t])<=W)==q[0]
        assert p[min(len(s),A[i+1]+q[1]*W-63)]>=t
    return whole,p
def boundary(t,pos,ceil):
    C['seek']+=1
    assert 0<=pos<=t.n
    if pos==0 or pos==t.n:return pos
    if t.text:return t.n if ceil else 0
    if pos<t.left.n:return boundary(t.left,pos,ceil)
    return t.left.n+boundary(t.right,pos-t.left.n,ceil)
def spanread(t,a,b):
    C['io']+=1
    assert 0<=a<=b<=t.n
    if not a<b:return b''
    if t.text:
        C['raw']+=b-a
        return t.text[a:b]
    c=t.left.n
    return ((spanread(t.left,a,min(b,c)) if a<c else b'')+
            (spanread(t.right,max(0,a-c),b-c) if b>c else b''))
def spanemit(t,a,b):
    if a==b:return b''
    l=max(0,a-63)
    s=spanread(t,l,min(t.n,b+63))
    return b''.join(list(parts(s))[a-l:b-l])
def after(t,a,b,need):
    z=bytearray()
    while len(z)<need and a<b:
        k=min(a+W,b)
        z.extend(spanemit(t,a,k))
        a=k
    return a,bytes(z)
def period(t,L,H,p):
    assert 0<=L<=H<=t.n and 1<=p<=W
    l=boundary(t,L,True)
    if l>=H:return t,ok(spanemit(t,L,H),p)
    j,extra=after(t,l,H,p)
    if not ok(spanemit(t,L,l)+extra,p):return t,False
    if j==H:return t,True
    r=H
    tail=[]
    total=0
    while total<2*W and r>l:
        k=boundary(t,r-1,False)
        x=spanemit(t,k,r)
        tail.append(x)
        total+=len(x)
        r=k
    if not ok(b''.join(reversed(tail)),p):return t,False
    if r==l:return t,True
    def walk(u,a):
        C['walk']+=1
        b=a+u.n
        if b<=l or r<=a:return u,True
        if u.state==1:return u,True
        if l<=a and b<=r and u.state==2:
            C['false']+=1
            return u,False
        if u.text:
            assert u.bit is None and l<=a and b<=r
            x=spanemit(t,a,b)
            e,y=after(t,b,H,2*W)
            assert len(y)>=2*W
            yes=x==(x+y[:p])[p:]
            q=(yes,(e-b+63+W-1)//W)
            C['u']+=1
            return leaf(u.text,q),yes
        v,ans=walk(u.right,a+u.left.n)
        z=u.left
        if ans:z,ans=walk(z,a)
        return (u if z is u.left and v is u.right else node(z,v)),ans
    return walk(t,0)
def states(t):
    if t.text:
        assert t.state==(0 if t.bit is None else 1 if t.bit[0] else 2)
    else:
        a=states(t.left)
        b=states(t.right)
        assert t.state==(2 if 2 in (a,b) else int(a==b==1))
    return t.state
tot=Counter()
def run(label,s,Q):
    roots=[(pieces(s),s)]
    m=Counter()
    for j,(parent,ed,l,h,p) in enumerate(Q):
        base,src=roots[parent]
        oldshape=project(base)[1]
        t=base
        if ed:
            a,b,x=ed
            t=change(t,a,b,x)
            data=src[:a]+x+src[b:]
        else:data=src
        before,z,S=project(t)
        assert before==data
        full,P=oracle(before,z)
        states(t)
        h=len(data) if h is None else h
        C.clear()
        out,truth=period(t,l,h,p)
        cost=C.copy()
        assert truth==ok(full[P[l]:P[h]],p),(label,j,l,h,p)
        assert cost['raw']<=2000*W*(1+cost['u'])
        assert cost['walk']<=10*ht(t)*(1+cost['u'])
        assert cost['u'] or out is t
        assert project(base)[:2]==(src,oldshape) and project(t)[:2]==(data,z)
        result,flags,U=project(out)
        assert result==data
        states(out)
        oracle(result,flags)
        assert set(S-U) or not cost['u']
        if j<3:print(label,j,truth,dict(cost))
        roots.append((out,data))
        m.update(cost)
        m.update(q=1,yes=int(truth),bytes=len(data),full=P[h]-P[l],baseline_leaves=len(z))
    print(label,'sum',dict(m))
    tot.update(m)
for n in (2048,8192,32768):
    Q=[(0,None,0,None,1),(1,None,0,None,3),(1,None,15,n-15,17)]
    Q.extend((1,(i,i,b' '),0,None,2) for i in (0,n//2,n-1))
    run(str(n),b' '*n,Q)
run('dot',b' '*4000+b'.'+b' '*4000,[(0,None,0,None,1),(1,None,0,None,3),(1,None,0,4000,1),(1,(4000,4001,b' '),0,None,1),(1,None,4001,None,1)])
x=(b'q'+b'a'*62+b' ')*128
run('markers',x,[(0,None,0,None,3),(1,None,20,len(x)-30,6),(1,None,10,30,1),(1,(32,33,b' '),0,None,3)])
rng=random.Random(9506)
def randomed():
    sizes=[3072]
    for i in range(128):
        root=rng.randrange(len(sizes))
        n=sizes[root]
        a=rng.randrange(n+1)
        b=min(n,a+rng.choice([0,1,32,63,128]))
        x=rng.choice([b' ',b' '*23,b'qx ',b'.',b'_',b'q'*63])
        n=n-(b-a)+len(x)
        sizes.append(n)
        l=rng.randrange(n+1)
        h=rng.randint(l,n)
        yield root,(a,b,x),l,h,rng.randint(1,W)
run('mixed',b' '*3072,randomed())
print('all',dict(tot))
assert tot['q']<=3000 and tot['bytes']<16000000
