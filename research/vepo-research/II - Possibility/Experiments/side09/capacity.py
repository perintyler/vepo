from solve import reduced


def capacity(k,r):
    return min(2*r,1<<(k-2))+sum(min(r,1<<(k-j)) for j in range(3,k+1))


def cost(n,r):
    return next(k for k in range(2,n+2) if n<=capacity(k,r))


def certificate(n,r):
    # Keep candidates as (index, complement), with n a constant zero bit.
    families=[(i,b) for i in range(n+1) for b in (0,1)]
    k=cost(n,r)
    size=min(n,capacity(2,r) if k==2 else min(2*r,1<<(k-2)))
    batches=[list(range(min(r,size))),list(range(min(r,size),size))]
    for j in range(3,k+1):
        end=min(n,size+min(r,1<<(k-j)))
        batches.append(list(range(size,end)))
        size=end
    assert size==n
    peak=0
    for true in families:
        candidates=families[:]
        def ask(selected):
            assert len(selected)<=r
            def value(f):
                return (f[0] in selected)^f[1]
            answer=value(true)
            candidates[:]=[f for f in candidates if value(f)==answer]
            return answer
        first=ask(batches[0])
        used=1
        for batch in batches[1:]:
            if len(candidates)==1:
                break
            used+=1
            if ask(batch)!=first:
                assert all(i!=n for i,_ in candidates)
                while len(candidates)>1:
                    major=max((sorted(i for i,b in candidates if b==v) for v in (0,1)),key=len)
                    cut=len(major)-len(candidates)//2
                    ask(major[:cut])
                    used+=1
                break
        assert candidates==[true] and used<=k
        peak=max(used,peak)
    assert peak==k


if __name__=='__main__':
    cases=states=visits=0
    for n in range(3,65):
        for r in range(1,min(n,17)):
            c,s,v=reduced(n,r)
            assert min(c)==cost(n,r)
            if n<=12 or (n,r)==(64,16):
                certificate(n,r)
            cases+=1
            states=max(s,states)
            visits=max(v,visits)
    cols=[1,2,4,8,16,3]
    assert len({x for c in [0]+cols for x in (c,c^31)})==14
    assert max(sum(c>>i&1 for c in cols) for i in range(5))<=2
    print(cases,states,visits)
