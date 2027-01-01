from fault282 import *
from math import comb
def join(S,p,w):
    guards=defaultdict(int)
    for i,row in enumerate(S.values()):
        for m in row:guards[m]|=1<<i
    U={0}
    for m in sorted(guards,key=lambda x:(-x.bit_count(),x)):
        w.charge("joins",len(U))
        A={m|u for u in U if (m|u).bit_count()<=p}
        U.update(A)
        if len(U)>250000:raise OverflowError("union limit")
    return guards,U

def count(S,p,n,w):
    guards,U=join(S,p,w)
    table={m:[comb(n-m.bit_count(),j-m.bit_count())if m.bit_count()<=j else 0 for j in range(p+1)]for m in U}
    answer=[Counter()for _ in range(p+1)]
    wit={}
    for m in sorted(U,key=lambda x:(-x.bit_count(),x)):
        mass=table[m]
        assert mass[m.bit_count()]==1 and min(mass)>=0
        lost=0
        u=m
        w.charge("subsets",1<<m.bit_count())
        while True:
            lost|=guards.get(u,0)
            if u!=m and u in table:
                w.charge("sub",p+1-m.bit_count())
                for j in range(m.bit_count(),p+1):table[u][j]-=mass[j]
            if not u:break
            u=(u-1)&m
        size=len(S)-lost.bit_count()
        if size<=len(S)//2:
            stats[m.bit_count(),size]+=1
            if m.bit_count()==p:
                bad=[e for e,h in T.items()if h and not h&~m]
                w.charge("exceptions",len(V)+len(E))
                C=parts(V,E.keys()-set(bad))
                print("island",size,bad,sorted(map(len,C),reverse=True))
                assert size==len(next((c for c in C if 141 in c),[141]))
                size=max([1]+list(map(len,C)))
        for j,q in enumerate(mass):
            if q:
                answer[j][size]+=q
                if j not in wit or wit[j][0]>size:wit[j]=size,m
    for j,row in enumerate(answer):assert sum(row.values())==comb(n,j)
    w.charge("unions",len(U),250000)
    return answer,wit

def lift(A,n,extra):
    for j,row in enumerate(A):
        b=Counter()
        for k in range(j+1):
            for x,q in A[k].items():b[x]+=q*comb(extra,j-k)
        assert sum(b.values())==comb(n+extra,j)
        yield b

def early(V,E,n,w):
    def peak(E0):
        w.charge("scc",len(V)+len(E))
        return max([1]+list(map(len,parts(V,E.keys()-set(E0)))))
    single=[e for e,d in E.items()if d==1]
    both=[e for e,d in E.items()if d==2]
    r=n-len(single)
    a=Counter({peak([]):r})
    b=Counter({peak([]):comb(r,2)-len(both)})
    for e in single:
        k=peak([e]);a[k]+=1;b[k]+=r
    for e in both:b[peak([e])]+=1
    for x in combinations(single,2):
        assert len(E.keys()-set(x))==len(E)-2
        b[peak(x)]+=1
    return a,b

if __name__=='__main__':
    V,E=real()
    T=masks(E)
    w=Work()
    B=protected(V,E,w)
    p=6
    S=losses(V,{e:m if B[e]<=p else 0 for e,m in T.items()},141,p,w)
    stats=Counter()
    A,wit=count(S,p,986,w)
    print("summary",w,flush=True)
    print("exceptions",stats)
    limit=min([j for j,z in stats if j<p]+[p+1])
    print("valid below",limit)
    for j,(size,m)in sorted(wit.items()):
        if j>=limit:continue
        assert m.bit_count()<=j
        bad=[e for e,h in T.items()if h and not h&~m]
        C=parts(V,E.keys()-set(bad))
        assert size==max([1]+list(map(len,C)))
        print("witness",j,size,m.bit_count(),bad)
    for n,out in [(986,A),(9665,list(lift(A,986,9665-986)))]:
        for j,row in enumerate(out):print(n,j,sum(row.values()),dict(sorted(row.items())))
    assert early(V,E,986,w)==tuple(A[1:3])
    print("work",w)
