from poset import *
from functools import cache
def exact(g,r):
    scores={}
    value={0:0}
    states={0}
    arcs=0
    for k in range(1,g.n+1):
        nxt={}
        for x in states:
            for j in bits(g.U^x):
                if g.pred[j]&~x:continue
                arcs+=1
                y=x|j
                if y not in scores:scores[y]=g.cost(y)
                val=max(value[x],scores[y])
                if val<nxt.get(y,10**8):nxt[y]=val
        states=nxt.keys()
        value.update(nxt)
    assert len(value)==r['valid'] and arcs<=40000000
    P=value[g.U]
    total={0:0}
    order={}
    count={0:1}
    for x,c in scores.items():
        if c>P:continue
        prev=[x^j for j in bits(x) if x^j in total]
        if prev:
            v=min(total[z] for z in prev)
            total[x]=v+c
            order[x]=min(z for z in prev if total[z]==v)
            count[x]=sum(count[z] for z in prev if total[z]==v)
    x=g.U
    path=[x]
    while x:
        x=order[x]
        path.append(x)
    assert evaluate(g,path)==(P,total[g.U])
    return P,total[g.U],count[g.U],arcs,len(scores)*(len(g.old)+len(g.new))
if __name__=='__main__':
    for tag,g,f,r in graphs145():
        if r['valid']<=180000:
            assert r['valid']*(len(g.old)+len(g.new))<=40000000
            print(tag,exact(g,r),flush=True)
