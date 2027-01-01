from broadcast521 import *
S=sum(1<<j for j in (0,27,31,32,33,35,43,52,55,57,61,63,66,68))

def planes(active,out,s,w):
    dag,G=make(active,out,w)
    size=1<<s.bit_count()
    assert size<=16384
    mask=(1<<size)-1
    pat={b:mask//((1<<(1<<j))+1)<<(1<<j) for j,b in enumerate(bits(s))}
    @cache
    def truth(q):
        if q<2:return mask*q
        w.charge('planes',1,120000)
        i,l,h=dag.nodes[q]
        b=digit(i)
        a,c=truth(l),truth(h)
        if b in pat:return a^((a^c)&pat[b])
        return a|c
    result=[[mask^truth(q) for q in g] for g in G]
    truth.cache_clear()
    return result

def patterns(P,s,w):
    size=1<<s.bit_count()
    T=[[p.to_bytes((size+7)//8,'little') for p in g] for g in P]
    w.charge('scalars',size*sum(map(len,P)))
    allrows={}
    for x in range(size):
        r=tuple(sum(((p[x//8]>>(x%8))&1)<<j for j,p in enumerate(g)) for g in T)
        allrows.setdefault(r,x)
    return allrows

def inspect():
    active,out=data()
    w=Work()
    P=planes(active,out,S,w)
    R=patterns(P,S,w)
    A=minimal(R,w)
    print('count',len(R),len(A),dict(w))
    assert all(all(r) for r in R)
    for r in A[:50]:print(r,R[r],prod(m.bit_count() for m in r))
if __name__=='__main__':inspect()
