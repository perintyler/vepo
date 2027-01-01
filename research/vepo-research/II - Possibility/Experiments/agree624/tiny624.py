from run622 import *
from itertools import product
import agree624,regret624,forced624,proof624

def test():
    rng=Random(622)
    stats=Counter()
    for trial in range(240):
        n=2+trial%6
        order=list(range(1,n+1))
        d=wb.Diagram(n,Work())
        roots=[]
        for i in range(2+trial%5):
            support=sorted(rng.sample(order,rng.randint(1,min(4,n))))
            def build(vars):
                if not vars:return wb.IMPOSSIBLE if rng.randrange(5)==0 else (1,rng.randint(-9,9))
                return d.make(vars[0],build(vars[1:]),build(vars[1:]))
            z=build(support)
            if not z[0]:z=wb.ZERO
            roots.append(z)
        if trial%4==0:roots.append(roots[0])
        def value(bits):
            out=0
            for u,a in roots:
                out+=a
                while u>1:
                    k,l,h=d.nodes[u]
                    u,c=h if bits[k-1] else l
                    out+=c
                if not u:return
            return out
        scores=[v for bits in product([False,True],repeat=n) if (v:=value(bits)) is not None]
        for search in (agree624.search,regret624.search,forced624.search,proof624.search):
            w=Work()
            try:score,x=search(d.nodes,roots,order,1,w)
            except Infeasible:
                assert not scores
                stats['infeasible']+=1
            else:
                assert score==max(scores)==value([x[i] for i in order])
                stats['verified']+=1
            stats['credits']+=w['credited']
    print('tiny',stats)
    for n in [4,8,12]:
        d=wb.Diagram(n,Work())
        A=[d.make(i,(1,n+1),(1,0)) for i in range(1,n+1)]
        B=[d.make(i,(1,0),(1,n)) for i in range(1,n+1)]
        for search,roots in [(agree624.search,A+B),(regret624.search,A+B),(agree624.search,[d.combine(a,b) for a,b in zip(A,B)])]:
            w=Work()
            obj,x=search(d.nodes,roots,list(range(1,n+1)),1,w)
            assert obj==n*(n+1) and not any(x.values())
            if len(roots)==2*n and search==agree624.search:assert w['expanded']==(1<<n)-1
            print('adversary',n,search.__module__,len(roots),w['expanded'],w['credited'])
if __name__=='__main__':test()
