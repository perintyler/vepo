from lifted2 import *
from functools import cache
def curve(g,seq):
    return [g.cost(x) for x in accumulate(seq,or_,initial=0)]
def sort(g,seq):
    q=list(seq)
    swaps=0
    while True:
        x=0
        for i,b in enumerate(q):
            remaining=g.pred[b]&~x
            if remaining:
                k=q.index(remaining&-remaining)
                q[i],q[k]=q[k],q[i]
                swaps+=1
                assert swaps<=g.n*(g.n-1)//2
                break
            x|=b
        else:
            assert g.legal(q)
            return q,swaps
def test():
    for tag,g,f,r in graphs145():
        h=expand(g)
        names=list(range(g.n))
        try:
            out=optimize(names,h.a,h.b)
            if out['status']=='certified':
                check(names,h.a,h.b,out)
                order,n=sort(g,[1<<i for i in out['plan']['order']])
                z=curve(g,order)
                assert z==out['plan']['misses']
                p=curve(f,[r['groups'][i.bit_length()-1] for i in order])
                assert p==z
                print(tag,out['method'],max(z),sum(z),n,out['work']['states'],flush=True)
            else:print(tag,out['status'],out['lower'],out['upper'],out['attempts'],flush=True)
        except (OverflowError,ValueError) as e:print(tag,'stop',e)
if __name__=='__main__':test()
