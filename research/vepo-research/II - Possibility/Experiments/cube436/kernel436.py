from grid431 import *
def insert(ss,a,b,x,depth,free,L,cap):
    base=len(x)-depth
    tail=x[base:]
    assert len(set(free))==len(free) and set(free)<=set(tail)
    chain=[s for s in tail if s not in free]
    r=len(free)
    size=1<<r
    block=len(a).bit_length()
    L.charge("cells",size*(1+len(chain)))
    L.charge("edges",size*len(chain)+size*r*(len(chain)+1)//2)
    def bit(s):
        t=ss[len(s)]
        return 1<<t.all.index(t.t.bits[s])
    init={n:s.m for n,s in ss.items()}
    for s in tail:init[len(s)]^=bit(s)
    offsets=defaultdict(lambda:[0]*size)
    for j,s in enumerate(free):
        t=offsets[len(s)]
        v=bit(s)
        for i in range(size):
            if i>>j&1:t[i]|=v
    A=[0]*size
    B=[0]*size
    zero=[0]*size
    for n,s in ss.items():
        if n not in offsets:
            u,v=s.cost(init[n])
            A[0]+=u
            B[0]+=v
    A=[A[0]]*size
    B=[B[0]]*size
    for n,row in offsets.items():
        for i,z in enumerate(row):
            u,v=ss[n].cost(init[n]^z)
            A[i]+=u
            B[i]+=v
    prev=[None]*size
    prev[0]=0
    history=[]
    neighbors=[[(m^z,z.bit_length()) for z in bits(m)] for m in range(size)]
    for j,s in enumerate([None]+chain):
        if s:
            n=len(s)
            t=ss[n]
            change=bit(s)
            start=init[n]
            init[n]^=change
            for i,z in enumerate(offsets.get(n,zero)):
                u,v=t.cost(start^z)
                f,g=t.cost(init[n]^z)
                A[i]+=f-u
                B[i]+=g-v
        path=bytearray(size)
        for m,others in enumerate(neighbors):
            k=base+j+m.bit_count()
            h=max(A[m]-a[k],B[m]-b[k])
            if h>cap:
                prev[m]=None
                continue
            w=prev[m]
            for l,i in others:
                if prev[l] is not None and (w is None or prev[l]<w):
                    path[m]=i
                    w=prev[l]
            prev[m]=None if w is None else w+(1<<(block*h))
        history.append(path)
    out=[]
    j,m=len(chain),size-1
    assert prev[m] is not None
    while j or m:
        i=history[j][m]
        if i:
            out.append(free[i-1])
            m^=1<<(i-1)
        else:
            j-=1
            out.append(chain[j])
    return prev[-1],x[:base]+out[::-1]
