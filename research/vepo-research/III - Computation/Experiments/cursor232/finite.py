import itertools,sys,random
from collections import Counter
print(sys.version)
C=Counter()
def native(node,pos,old,new,id=()):
    n,h,ch=node
    noop=old==pos and new==pos
    insertion=old==pos
    if pos>n+h or (noop and pos==n+h):return set()
    out={id}
    l=0
    for j,c in enumerate(ch):
        r=l+c[0]
        if r+c[1]>=pos:
            if l>old or (l==old and c[0] and j>0):break
            a=max(0,pos-l);b=max(0,old-l);z=max(0,new-l)
            if r>pos or (r==pos and insertion):new=pos
            else:b=z=a
            out|=native(c,a,b,z,id+(j,))
        l=r
    return out
def check(root):
    n=root[0]
    truth=[native(root,i,i+1,i+1) for i in range(n)]
    def visit(v,L,cap,special,id=()):
        w,h,ch=v
        R=L+w
        cap=min(cap,R+h)
        if special and not h:C['rejected']+=1
        special=special and h>0
        for p,A in enumerate(truth):
            C['pairs']+=1
            assert C['pairs']<=3000000
            expect=L<=p<cap or (special and p==L-1)
            assert bool(expect)==(id in A),(root,id,p,A)
        l=L
        for i,c in enumerate(ch):
            visit(c,l,cap,special or (not c[0] and l>L),id+(i,))
            l+=c[0]
    visit(root,0,n,False)
    C['trees']+=1
for i,j in itertools.product(range(3),repeat=2):
    check((1,0,[(1,0,[]),(0,i,[(0,j,[])])]))
for widths in itertools.product(range(3),repeat=3):
    if not sum(widths):continue
    for hs in itertools.product(range(3),repeat=5):
        a,b,d=[(w,h,[]) for w,h in zip(widths,hs)]
        check((sum(widths),0,[(a[0]+b[0],hs[3],[a,b]),d,(0,hs[4],[])]))
        check((sum(widths),0,[a,(b[0]+d[0],hs[4],[b,d]),(0,hs[3],[])]))
r=random.Random(232)
def random_tree(n,depth):
    k=r.randrange(2,5) if depth and r.random()<.75 else 0
    ch=[]
    if k:
        bounds=sorted([0,n]+[r.randrange(n+1) for _ in range(k-1)])
        ch=[random_tree(b-a,depth-1) for a,b in zip(bounds,bounds[1:])]
    return n,r.randrange(5),ch
for _ in range(3000):check(random_tree(r.randrange(1,14),4))
print(C)
