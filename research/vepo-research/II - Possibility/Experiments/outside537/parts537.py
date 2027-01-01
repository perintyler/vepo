from outside537 import *
from collections import Counter
from ordinal_rules import simplify
from ordinal_diagram import min_fill
def build(C,order,pins,w):
    if not pins:return set(),C,order
    try:fixed,R=simplify(C,pins,w)
    except ValueError:return None
    G={i:set() for i in set(order)-set(map(abs,fixed))}
    for r in R:
        B=set(map(abs,r))
        for i in B:G[i].update(B-{i})
    return fixed,R,min_fill(G,w)[0]

first={8:1649,11:1649,13:735}
def run(only):
    _,sizes,L=data()
    used=0
    for j in only:
        path,pinned,C,order=L[j]
        found=Counter()
        def visit(p):
            nonlocal used
            used+=1
            assert used<=16
            w,u=Work(),Work()
            part=build(C,order,p,w)
            if part is None:return 0
            fixed,R,o=part
            try:
                I=compile_index(set(o),R,o,w)
                n=I[0]
                if not n:return 0
                z=outside(R,o,I,u)
                for i in fixed:z[abs(i)]=n if i>0 else 0
                assert z.keys()==set(order)
                found.update(z)
                print('cost',j,p,n.bit_length(),w['apply'],dict(u))
                return n
            except OverflowError as e:
                assert str(e)=='live'
                print('abort',j,p,dict(w),dict(u))
            finally:
                if 'I' in locals():del I
            freq=Counter(abs(i) for r in R for i in r)
            q=max([v for v in [1654,1652,2203,2192,1693] if v in o],key=lambda v:freq[v])
            return visit(p+(q,))+visit(p+(-q,))
        i=first[j]
        assert visit((i,))+visit((-i,))==sizes[j]
        print('ok',j)
if __name__=='__main__':run(first)
