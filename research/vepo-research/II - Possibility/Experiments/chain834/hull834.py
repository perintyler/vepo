from defect833 import *

def hull(a,w):
    z=[]
    w.charge("sort",len(a)*len(a).bit_length())
    for i in sorted(a):
        v=a[i][0]
        while len(z)>1:
            x,y=z[-2:]
            if (a[y][0]-a[x][0])*(i-y)<=(v-a[y][0])*(y-x):break
            z.pop()
        z.append(i)
    return z

def groups(a,x,w):
    out=[]
    for i,(j,k) in enumerate(zip(x,x[1:])):
        w.charge("step",1)
        delta,span=a[k][0]-a[j][0],k-j
        if out and delta*out[-1][1]==span*out[-1][0]:
            out[-1][2]=i+1
        else:out.append([delta,span,i+1])
    return out

def merge(a,b,row,put,w):
    w.charge('base',len(a)*len(b))
    x,y=hull(a,w),hull(b,w)
    if x[-1]+y[-1]>=8192:raise OverflowError('span')
    A,B=groups(a,x,w),groups(b,y,w)
    def emit(i,j):
        s,n=a[i];t,m=b[j]
        put(i+j,s+t,n*m)
    emit(x[0],y[0])
    w.charge('corners',1)
    i=j=l=r=0
    while l<len(A) or r<len(B):
        h,k=i,j
        if l==len(A):cmp=1
        elif r==len(B):cmp=-1
        else:cmp=A[l][0]*B[r][1]-A[l][1]*B[r][0]
        if cmp<=0:h=A[l][2];l+=1
        if cmp>=0:k=B[r][2];r+=1
        if cmp:
            w.charge('walk',h-i+k-j)
            if h>i:
                for u in range(i+1,h+1):emit(x[u],y[j])
            else:
                for v in range(j+1,k+1):emit(x[i],y[v])
        else:
            size=(h-i+1)*(k-j+1)-1
            w.charge("tie",size)
            if size>=128:w.charge("long",size)
            w["biggest"]=max(w["biggest"],size)
            for u in range(i,h+1):
                for v in range(j+(u==i),k+1):emit(x[u],y[v])
        i,j=h,k
    w.charge('hit',len(row))
    if len(row)==x[-1]+y[-1]-x[0]-y[0]+1:return
    if len(a)>len(b):a,b=b,a
    w.charge('masks',len(a)+len(b)+len(row))
    left=sum(1<<i for i in a)
    n=max(b)
    right=sum(1<<j for j in b)
    rev=sum(1<<(n-j) for j in b)
    if left&(left+1)==0 and right&(right+1)==0:
        avail=(1<<(left.bit_length()+n))-1
    else:
        avail=0
        w.charge('shifts',len(a))
        for i in a:avail|=right<<i
    avail^=sum(1<<d for d in row)
    w.charge("missing",avail.bit_count())
    while avail:
        t=avail&-avail;avail-=t
        d=t.bit_length()-1
        m=left&(rev>>(n-d) if d<=n else rev<<(d-n))
        w.charge("fallback",m.bit_count())
        while m:
            bit=m&-m;m-=bit
            i=bit.bit_length()-1
            emit(i,d-i)
def full(z,w,bills):
    off,price=prices(z,w,bills)
    order,uses=reachable(z,z.root,w)
    done={0:{0:(0,1)}}
    for p in order:
        op,x,y=z.nodes[p]
        row=done[p]={}
        def put(d,k,n):
            if d not in row:
                w.charge('states',1,2000000)
                row[d]=k,bounded(n)
            elif k<row[d][0]:row[d]=k,bounded(n)
            elif k==row[d][0]:row[d]=k,bounded(row[d][1]+n)
        if op=='power':
            for d,(val,n,m) in choose(x,y,range(0,len(x)*y+1,y or 1),price,w).items():
                put(d,val,n)
            continue
        if op=='add':
            for e in (x,y):
                k=price(e.bits)
                w.charge('extend',len(done[e.proof]))
                for d,(a,n) in done[e.proof].items():put(d+e.shift,a+k,n)
        else:
            a,b=done[x.proof],done[y.proof]
            merge(a,b,row,put,w)
        for e in (x,y):
            uses[e.proof]-=1
            if not uses[e.proof]:del done[e.proof]
    off+=price(z.root.bits)
    return {d+z.root.shift:(off+k,n) for d,(k,n) in done[z.root.proof].items()}


