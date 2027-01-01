from sides import *
from order_blocks import Costs
from order_total import Proof
def inspect():
    for tag,g,f,r,h,T in hard():
        w=Work()
        B=list(boundaries(g,h,T,w))
        a=Costs(h.old,h.new,w)
        top=[m for m,v in a.old.items() if v>T//4]
        print(tag,len(B),len(top),[m.bit_count() for m in top])
        nsets=Counter()
        starts=set()
        for x,j,y in B:
            visited=set()
            def visit(s):
                if s in visited:return
                visited.add(s)
                w.charge("visit",1,250000)
                free=x^s
                if not any(not s&m and (free&m)!=free and (free&m).bit_count()>10 for m in top):
                    starts.add(s)
                    nsets['leaves']+=1
                    return
                for k in bits(free):
                    if not g.pred[k]&~s:visit(s|k)
            visit(0)
            nsets['prefixes']+=len(visited)
        print(tag,nsets,len(starts))
if __name__=='__main__':inspect()
