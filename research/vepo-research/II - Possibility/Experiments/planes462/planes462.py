from ext458 import *

def histogram(t,R,y,L,detail=False):
    lanes=list(subsets(y))
    n=len(lanes)
    full=(1<<n)-1
    M=(t.n-1)*t.mass
    w=(2*M).bit_length()+1
    sign=1<<(w-1)
    values=[]
    cache={}
    storage=0
    def register(row,x,base):
        nonlocal storage
        L.charge("records",3*n,2000000)
        L.charge("creation",3*n*w)
        L.charge("fill",n*len(row))
        start=len(values)
        vectors=[0,0,0]
        for pos,z in enumerate(lanes):
            a=b=c=0
            for m,tab in row:
                p,o,h=tab[(z|x)&m]
                a+=p
                b+=o
                c+=h
            assert 0<=a<=b<=c<=M
            for k,d in enumerate((a,b,c)):
                vectors[k]|=((d-base[k])%(2*sign))<<(pos*w)
        for vec in vectors:
            buf=[bytearray((n+7)//8) for _ in range(w)]
            data=vec.to_bytes((w*n+7)//8,"little")
            for j in range(0,n,8):
                v=int.from_bytes(data[j//8*w:j//8*w+w],"little")
                for k in range(w):
                    buf[k][j//8]=sum(((v>>(i*w+k))&1)<<i for i in range(8))
            values.append(tuple(int.from_bytes(b,"little") for b in buf))
        storage+=3*w*((n+7)//8)
        return start

    def make(row):
        meta=[]
        tail=[]
        for m,tab in row:
            mask=m&~y
            codes={}
            entries={}
            for x in subsets(mask):
                state=tuple(sub(tab[x|z],tab[x]) for z in subsets(m&y))
                entries[x]=tab[x],codes.setdefault(state,len(codes))
            meta.append((mask,entries,len(codes)))
            if m&y:tail.append((m,tab))
        known={}
        def find(x):
            a=b=c=tag=0
            L.charge("prefix_terms",len(meta))
            for m,tab,radix in meta:
                (p,o,h),code=tab[m&x]
                a+=p
                b+=o
                c+=h
                tag=tag*radix+code
            if tag not in known:
                offset=(0,0,0)
                for m,tab in tail:offset=add(offset,tab[m&x])
                known[tag]=register(tail,x,offset)
            return known[tag],(a,b,c)
        return find
    roots=[make(row) for row in R]
    def diff(i,j):
        nonlocal storage
        if (i,j) not in cache:
            storage+=w*((n+7)//8)
            if storage>(192<<20):raise OverflowError("storage")
            L.charge("pair",1,200000)
            L.charge("subtract",7*w+1)
            borrow=0
            row=[]
            for a,b in zip(values[i],values[j],strict=True):
                q=a^b
                row.append(q^borrow)
                borrow=((full^a)&b)|((full^q)&borrow)
            row[-1]^=full
            cache[i,j]=tuple(row)
        return cache[i,j]
    def winners(F,k):
        active={0:full}
        for j in range(1,len(F)):
            addmask=0
            after={}
            right,b=F[j]
            L.charge("compare",len(active)*(2*w+3))
            for i,x in active.items():
                left,a=F[i]
                target=sign+a[k]-b[k]
                assert 0<=target<2*sign
                less=0
                for bit in diff(right+k,left+k):
                    less=((full^bit)&less) if not target&1 else ((full^bit)|less)
                    target>>=1
                # Low to high, each strict higher bit overrides all lower bits.
                win=x&less
                if win!=x:after[i]=x^win
                addmask|=win
            if addmask:after[j]=addmask
            active=after
        assert sum(v.bit_count() for v in active.values())==n
        return active
    hist=Counter()
    for x in subsets(t.optional^y):
        F=[f(x) for f in roots]
        A=winners(F,0)
        B=winners(F,1)
        L.charge("cross",len(A)*len(B))
        total=0
        for i,a in A.items():
            for j,b in B.items():
                m=a&b
                if not m:continue
                total+=m.bit_count()
                u,p=F[i]
                v,q=F[j]
                groups=[(m,p[2]-q[1]-sign)]
                for k,plane in enumerate(diff(u+2,v+1)):
                    L.charge("partition",len(groups)*2)
                    nxt=[]
                    for mask,d in groups:
                        ones=mask&plane
                        if ones:nxt.append((ones,d+(1<<k)))
                        if ones!=mask:nxt.append((mask^ones,d))
                    groups=nxt
                for mask,d in groups:
                    assert 0<=d<=M
                    hist[d]+=mask.bit_count()
        assert total==n
    assert sum(hist.values())==1<<t.optional.bit_count()
    if detail:print("suffix",n,w,len(values)//3,len(cache),storage,flush=True)
    return hist

def show(t,R,L):
    if t.n!=6:return 0
    hist=histogram(t,R,0x8000b020080001810004100000000000000000000006000000000000000000000,L,True)
    print("result",t.n,sorted(hist.items()),flush=True)
    assert max(hist)==49
    return max(hist)
if __name__=="__main__":solve(show)
