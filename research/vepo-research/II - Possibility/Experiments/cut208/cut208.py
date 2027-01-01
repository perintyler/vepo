from joint206 import *
def extend(d,rows):
    root=None
    for mask,fee in rows:
        term=(fee,0)
        for j in reversed(list(bits(mask))):
            a=shift(term,-1)
            b=shift(term,1)
            term=d._make(j.bit_length()-1,[a,b,a,b])
        root=term if root==None else d.relax(root,term,1,0,0)
    return root

def compare(d,A,B):
    cells=Counter({(A[1],B[1],A[0]-B[0]):1})
    base=-A[0]*(1<<d.size)
    for i in range(d.size):
        new=Counter()
        for (t,u,delta),m in cells.items():
            W.charge('walk',2)
            for j in range(2):
                a,v=d._child(t,i,j)
                b,w=d._child(u,i,j)
                new[v,w,delta+a-b]+=m
                base-=a*m*(1<<(d.size-i-1))
        assert len(new)+len(cells)<=250000
        cells=new
    return base,{delta:m for (t,u,delta),m in cells.items()},d.size

@cache
def part(action,local):
    m,z=action
    if not local:
        n=m.bit_count()
        return 0,{2*i-n:comb(n,i) for i in range(n+1)},n
    dist={(0,0,0):0}
    todo=deque(dist)
    while todo:
        a,b,f=todo.popleft()
        W.charge('trans',1+len(local))
        for i,(mask,v) in enumerate((action,)+local):
            if not i and f:continue
            flag=int(f or not i)
            r=(a&~mask,b|mask,flag) if v else (a|mask,b&~mask,flag)
            if r not in dist:
                dist[r]=dist[a,b,f]+1
                todo.append(r)
                if len(dist)>175000:raise OverflowError()
    signatures=Counter()
    for v in range(2):
        for j in bits(union(k[v] for k in dist)):
            W.charge('code',len(dist))
            signatures[sum(1<<i for i,key in enumerate(dist) if key[v]&j)]+=1
    masks=[0]*len(dist)
    n=0
    for k,l in sorted(signatures.items(),key=lambda p:p[1]):
        for j in bits(k):masks[j.bit_length()-1]|=((1<<l)-1)<<n
        n+=l
    d=Max(n)
    roots=[extend(d,sorted(((mask,dist[key]-v)for mask,key in zip(masks,dist) if key[2]==v),key=lambda p:p[1])) for v in range(2)]
    result=compare(d,*roots)
    W.charge('nodes',len(d.edges))
    W.charge('apply',d.entries)
    return result

def norm(m,z,rows):
    cols=sorted((tuple(i for i,(a,v) in enumerate(rows) if b&a),bool(m&b)) for b in bits(m|union(r for r,v in rows)))
    act=(sum(1<<i for i,(_,yes) in enumerate(cols)if yes),z)
    return act,tuple((sum(1<<j for j,(row,_)in enumerate(cols) if i in row),v) for i,(r,v) in enumerate(rows))

@cache
def joint(rows):
    if not rows:return 0,0
    m,z=max(rows,key=lambda p:p[0].bit_count())
    rest=[r for r in rows if r!=(m,z)]
    components=[]
    left=union(a for a,v in rest)
    while left:
        c=left&-left
        while True:
            k=c
            for a,v in rest:
                if c&a:c|=a
            if c==k:break
        components.append(part(*norm(c&m,z,[(a,v) for a,v in rest if c&a])))
        left^=c
    free=m&~union(a for a,v in rest)
    if free:components.append(part(((1<<free.bit_count())-1,z),()))
    cur={0:1}
    n=baseline=0
    for base,dist,count in components:
        baseline=(baseline<<count)+(base<<n)
        n+=count
        W.charge('conv',len(dist)*len(cur))
        temp=Counter()
        for i,a in cur.items():
            for j,b in dist.items():temp[i+j]+=a*b
        cur=temp
    assert sum(cur.values())==1<<n
    return baseline+sum((i-1)*v for i,v in cur.items() if i>1),n

if __name__=='__main__':
    original=gain
    lower.__globals__['gain']=joint
    for t,p,_ in inputs():
        if t in ('021','402','513'):
            before=W.copy()
            b=lower(p)
            print(t,b,dict(W-before),part.cache_info(),flush=True)
