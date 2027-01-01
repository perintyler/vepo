from collections import Counter
from itertools import product
from bar import curve
C=Counter()
def step(k,n=1):
    assert C.total()+n<=5000000
    C[k]+=n
def bits(m):
    while m:
        j=m&-m
        yield j.bit_length()-1
        m-=j
def graph(E,w,d):
    for L in range(1<<len(E)):
        c,v,r=curve(E,w,d,L)
        V=set(x for i in bits(L) for x in E[i])
        ans=[10**9]*(len(E)+1)
        for actions in product((1,2,3),repeat=L.bit_count()):
            step('assignment')
            cost=n=0
            seen=set()
            for i,a in zip(bits(L),actions):
                n+=a.bit_count()
                for j in bits(a):
                    x=E[i][j]
                    seen.add(x);cost+=w[x]
                if a==3:cost-=d[i]
            if seen!=V:continue
            s=max(0,n-L.bit_count()-c)
            ans[s]=min(cost,ans[s])
        acyclic=len(V)==L.bit_count()+c
        gap=False
        for s in range(len(E)+1):
            step('cap')
            delta=v-sum(r[:s])-min(ans[:s+1])
            assert delta>=0 and not (delta and acyclic)
            gap|=bool(delta)
        C['forest' if acyclic else ('cycle_gap' if gap else 'cycle_equal')]+=1
if __name__=='__main__':
    import random
    rng=random.Random(184)
    for i in range(140):
        E=[(rng.randrange(3),3+rng.randrange(3)) for _ in range(6)]
        w=[rng.randrange(10) for _ in range(6)]
        d=[rng.randrange(min(w[x],w[y])+1) for x,y in E]
        graph(E,w,d)
    print(C)

