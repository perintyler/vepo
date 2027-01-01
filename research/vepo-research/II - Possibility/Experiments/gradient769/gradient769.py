from collections import Counter,defaultdict
from effect_spectrum import EffectSpectrum,Budget
from scope719 import cases
from live725 import memory
import gc

def gradient(index,distance,k,w):
    c=index.circuit
    total=index.counts[distance]
    pending=defaultdict(dict)
    marked=Counter()
    def push(edge,d,weight):
        if not edge.proof:return
        w.charge("updates",1)
        row=pending[edge.proof]
        j=d-edge.shift
        if j not in row:
            if not w['outside']%2048:memory()
            w.charge("outside",1,2000000)
        row[j]=row.get(j,0)+weight
        assert 0<row[j]<=total
    push(c.root,distance,1)
    for p in reversed(c.live):
        if p not in pending:continue
        w.charge('visited',1)
        op,a,b,base=c.proofs[p]
        layer=pending.pop(p)
        for j,u in layer.items():
            t=j+base
            if op=='lit':
                marked[b]+=u*c._weight(a,t)
                push(a,t,u)
            elif op=='add':
                if c._weight(a,t):push(a,t,u)
                if c._weight(b,t):push(b,t,u)
            else:
                for x,n,v in c._blocks(a,b,t,w):
                    push(a,x,u*v)
                    push(b,t-x,u*(n//v))
    assert not pending
    assert all(marked[i]+marked[-i]==total for i in index.visible)
    return tuple(total if j in index.on else marked[index.signs[j]] if j in index.signs else 0 for j in range(k))

sample=['double','greedy',((8,0),0),((16,0),5)]
def trial(key,args):
    gc.collect()
    memory()
    z=EffectSpectrum(*args,delay=8 if key==((16,0),5) else 2)
    for d in sorted({min(z.counts),max(z.counts,key=z.counts.get)}):
        w=Budget()
        try:
            counts=gradient(z,d,len(args[-1]),w)
            n=z.counts[d]
            print('ok',key,d,n,len(counts),counts.count(0),counts.count(n),sum(counts)/n,dict(w))
            print('counts',key,d,counts)
        except OverflowError as e:print('unknown',key,d,str(e),dict(w))
if __name__=='__main__':
    for key,args in cases():
        if key in sample:trial(key,args)
