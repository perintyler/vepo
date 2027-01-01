from subs612 import *
from collections import deque

def columns(D,masks,w):
    assert 0<len(masks)<=4096
    M=dict.fromkeys(D,0)
    for i,S in enumerate(masks):
        w.charge('bits',len(S))
        for t in S:M[t]|=1<<i
    return M,(1<<len(masks))-1,(len(masks)+63)//64

def extend(C,A,D,masks,w):
    M,U,k=columns(D,masks,w)
    X={offset+j:u for j,u in M.items()}
    X[TRUE]=U
    def false(t):return U^X[t] if t>0 else X[-t]
    for i,pos in reversed(A):
        val=0
        w.charge('fill',k*(1+sum(map(len,pos))))
        for row in pos:
            z=U
            for t in row:
                if t!=i:z&=false(t)
            val|=z
        X[i]=val
    for c in C:
        w.charge('physical',k*len(c))
        u=U
        for t in c:u&=false(t)
        assert not u
    for j,u in M.items():
        for t in D[j]:assert not u&false(t)

def closure(C,D,masks,w):
    M,U,k=columns(D,masks,w)
    fixed=defaultdict(int)
    fixed[TRUE]=U
    for j,u in M.items():
        for t in D[j]:fixed[t]|=u
    bad=0
    for t in list(fixed):bad|=fixed[t]&fixed[-t]
    incident=defaultdict(list)
    for i,c in enumerate(C):
        for t in c:incident[-t].append(i)
    queue=deque(range(len(C)))
    queued=set(queue)
    while queue and bad!=U:
        i=queue.popleft()
        queued.remove(i)
        row=C[i]
        w.charge('lanes',k*len(row))
        prefix=[U^bad]
        for t in row:prefix.append(prefix[-1]&fixed[-t])
        bad|=prefix.pop()
        suffix=U^bad
        for t,p in zip(reversed(row),reversed(prefix),strict=True):
            new=p&suffix&~fixed[t]
            suffix&=fixed[-t]
            if new:
                bad|=new&fixed[-t]
                fixed[t]|=new
                for j in incident[t]:
                    if j not in queued:
                        queued.add(j)
                        queue.append(j)
    return [r for i,r in enumerate(masks) if not (bad>>i)&1]

def main():
    V,C,D,L,N=inputs()
    w=Work()
    Q,A=project(V,C,D,w)
    Q=sorted(Q)
    omit=sorted({tuple(t for t in row if t!=j) for row in Q for j in row})
    assert len(Q)+len(omit)<=25000
    for i in range(0,len(omit),4096):extend(C,A,D,omit[i:i+4096],w)
    unknown=[]
    for i in range(0,len(Q),4096):unknown.extend(closure(C,D,Q[i:i+4096],w))
    print('deletions',len(omit),'cores',len(Q),'unknown',len(unknown),Counter(map(len,unknown)),unknown[:5])
    for j in [1627]+[i for i,_ in Counter(abs(t) for c in C for t in c).most_common(12)]:
        if not unknown:break
        plus=closure(C+[(j,)],D,unknown,w)
        minus=closure(C+[(-j,)],D,unknown,w)
        unknown=sorted(set(plus+minus))
        print('split',j,len(plus),len(minus),len(unknown))
    print('donors',sorted(Counter((len(set(c)&(L-N)),len(set(c)&(N-L)),len(set(c)&L&N)) for c in Q).items()))
    path=Path(__file__).parent.parent/'compose584/main.log'
    K=json.loads(path.read_text().splitlines()[0][6:])[0]
    for j in min(c for c in Q if len(c)==5):
        print('request',j,'old' if j in L else 'new',K[j][:5])
    print('work',dict(w))
if __name__=='__main__':main()
