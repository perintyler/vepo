from run622 import *
from itertools import product
import must623,tight623,arc623,block623,cons623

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
        for search in (block623.search,cons623.search,must623.search,tight623.search,arc623.search):
            w=Work()
            try:score,x=search(d.nodes,roots,order,1,w)
            except (Infeasible,block623.Infeasible,cons623.Infeasible,must623.Infeasible,tight623.Infeasible,arc623.Infeasible):
                assert not scores
                stats['infeasible']+=1
            else:
                assert score==max(scores)==value([x[i] for i in order])
                stats['verified']+=1
            stats['pruned']+=w['pruned']
    print('tiny',stats)
    for mode in ('front','back','both'):
        w=Work()
        store=cons623.Store(w)
        for i in range(40):
            row=list(range(100,1700,100))
            row[{'front':0,'back':-1,'both':-2}[mode]]+=i
            assert tuple(store.key(row))==tuple(row)
        print('keys',mode,w['links'])
        assert w['links']=={'front':55,'back':640,'both':601}[mode]
if __name__=='__main__':test()
