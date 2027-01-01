from span import *
def relax(f,M,p):
    C=f.old.most_common(1)[0][0]&M
    k=C.bit_count()
    d=lcm(2,k)
    t=SimpleNamespace(old=Counter(),new=Counter(),U=M,n=len(p))
    extra=0
    for m,v in f.old.items():
        x=m&M
        if not x:continue
        if x==C:
            for j in bits(x):t.old[j]+=v*d//k
            extra+=v*(k-1)*(d//2)
        elif C&x==C:t.old[x^C]+=v*d
        else:t.old[x]+=v*d
    for m,v in f.new.items():
        if not m&~M:t.new[m]+=v*d
    t.total=t.old.total()
    t.cost=lambda x:Family.cost(t,x)
    return t,extra,d
def solve(t,parts,w):
    score=0
    out=[]
    for x,y in zip(parts,parts[1:]):
        n=(x^y).bit_count()
        if n>17:raise OverflowError(n)
        size=1<<n
        w['states']+=size
        w['updates']+=3*n*size//2
        assert w['states']<=3000000 and w['updates']<=40000000
        dig=list(bits(x^y))
        ix={a:1<<i for i,a in enumerate(dig)}
        costs=[0]*size
        a=[0]*size
        b=[0]*size
        for sign,row,items in [(0,t.old,a),(1,t.new,b)]:
            for m,v in row.items():
                if m&(~y if sign else x):continue
                items[sum(ix[j] for j in bits((x^y)&m))]+=v
        for j in bits(size-1):
            for i in range(size):
                if i&j:
                    a[i]+=a[i^j]
                    b[i]+=b[i^j]
        for i in range(1,size):
            costs[i]=t.total-a[(size-1)^i]-b[i]+min(costs[i^j] for j in bits(i))
        score+=costs[-1]
        q=[]
        i=size-1
        while i:
            j=min(bits(i),key=lambda j:costs[i^j])
            q.append(dig[j.bit_length()-1])
            i^=j
        out+=q[::-1]
    assert score==sum(map(t.cost,accumulate(out,or_)))
    return score,out
def tiny():
    rng=Random(13401)
    for n in range(2,8):
        for _ in range(8):
            m=[rng.randrange(1,1<<n) for i in range(6)]
            f=Family(fixture=([[] for _ in m],m,n))
            M=f.U
            orders=list(permutations(bits(M)))
            vals=[sum(map(f.cost,accumulate(p,or_))) for p in orders]
            for args in [relax(f,M,orders[0]),compress(f,M,orders[0],policies()['tight'])]:
                t,e,d=args
                w=Counter()
                z,q=solve(t,chain(t,w),w)
                allcost=[sum(map(t.cost,accumulate(p,or_))) for p in orders]
                assert z==min(allcost)
                assert all(v*d>=e+c for v,c in zip(vals,allcost))
if __name__=='__main__':
    tiny()
    for tag,f,M,p in series():
        for name,tup in [('all',compress(f,M,p,policies()['all'])),('large',compress(f,M,p,policies()['large'])),('shrink',relax(f,M,p))]:
            w=Counter()
            t,e,d=tup
            parts=chain(t,w)
            try:z,q=solve(t,parts,w)
            except OverflowError as ex:
                print(tag,name,'cap',ex)
                continue
            print(tag,name,(z+e+d-1)//d,sum(map(f.cost,accumulate(p,or_))),sum(map(f.cost,accumulate(q,or_))),max((x^y).bit_count() for x,y in zip(parts,parts[1:])),w,flush=True)
