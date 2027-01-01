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
def ht(x):return x.h if x else 0
def ln(x):return x.n if x else 0
def leaf(x,v=None):
    assert x and len(x)<2*W
    C['new']+=1
    C['leaf']+=1
    return Node(len(x),1,1,-63 if v else None,len(x)+v[1]*W if v else None,text=x,bit=v)
def bounds(a,b):
    L=[a.low] if a.low is not None else []
    H=[a.high] if a.high is not None else []
    if b.low is not None:L.append(a.n+b.low);H.append(a.n+b.high)
    return (min(L),max(H)) if L else (None,None)
def node(a,b):
    assert a and b and abs(a.h-b.h)<=1
    C['new']+=1
    return Node(a.n+b.n,a.count+b.count,1+max(a.h,b.h),*bounds(a,b),a,b)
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
def acquire(t,s,shape,queries):
    whole,p=oracle(s,shape)
    updated=list(shape)
    m=Counter()
    for l,r,d in queries:
        assert check(s,updated,W,l,r,d,m,'shift')==ok(whole[p[l]:p[r]],d)
    for i,(old,new) in enumerate(zip(shape,updated,strict=True)):
        if old!=new:
            assert old[1] is None
            t=attach(t,i,new[1])
    oracle(s,updated)
    return t,updated
rng=random.Random(9405)
totals=Counter()
def batch(label,raw,events,rich=False):
    tree=pieces(raw)
    seed=bare(len(raw),W)
    tree,seed=acquire(tree,raw,seed,[(0,len(raw),1)])
    roots=[(tree,raw,seed)]
    m=Counter()
    for i,(parent,a,b,x) in enumerate(events):
        t,s,shape=roots[parent]
        expect=s[:a]+x+s[b:]
        frame,oldseq,pre=project(t)
        assert frame==s and oldseq==shape
        C.clear()
        fresh=change(t,a,b,x)
        m.update(C)
        out,z,post=project(fresh)
        assert out==expect
        oracle(out,z)
        f=Counter()
        ref=revise(shape,W,a,b,len(x),'shift',f) if s else bare(len(x),W)
        assert z==ref,(i,parent,a,b,len(x),len(s),z[:5],ref[:5])
        m.update(shared=len(pre&post),shared_leaves=sum(u.text is not None for u in pre&post),
                 old_leaves=len(shape),rebuild=len(post),retained=sum(bool(q) for n,q in z),
                 negative=sum(bool(q) and not q[0] for n,q in z),bytes=len(out),edits=1)
        if out and (rich or i%5==0):
            C.clear()
            l=rng.randrange(len(out))
            fresh,z=acquire(fresh,out,z,[(l,len(out),rng.randrange(1,8))])
            m['attachment_nodes']+=C['new']
        roots.append((fresh,out,z))
        for k in (parent,0,rng.randrange(len(roots))):
            checktree,actual,saved=roots[k]
            rr,rs,_=project(checktree)
            assert rr==actual and rs==saved
    for t,s,shape in roots:
        rr,rs,_=project(t)
        assert rr==s and rs==shape
    print(label,dict(m))
    totals.update(m)
for n in (1024,8192,65536):
    batch(str(n),b' '*n,[(0,0,0,b'x') for _ in range(6)])
batch('negative',b' '*4050+b'.'+b' '*4100,[(i,0,0,b' ') for i in range(10)],True)
batch('remove',b' '*8192,[(0,7,8170,b'!'),(1,0,30,b''),(2,0,0,b' '*5000),(3,31,32,b'q'*63),(2,0,0,b'abc')],True)
def forks():
    sizes=[4096]
    for i in range(250):
        parent=rng.randrange(len(sizes))
        n=sizes[parent]
        a=rng.randrange(n+1)
        b=min(n,a+rng.choice([0,1,2,31,32,33,62,63,64,511,n]))
        x=rng.choice([b'',b' ',b'foo',b'q'*63,b'q'*64,b'_'*128,b' '*rng.randrange(2000)])
        sizes.append(n+len(x)-(b-a))
        yield parent,a,b,x
batch('forks',b' '*4096,forks(),True)
print('totals',dict(totals))
assert totals['bytes']<=20000000 and totals['edits']<=2000
