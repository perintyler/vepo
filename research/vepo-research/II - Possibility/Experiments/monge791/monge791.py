from pathlib import Path
import ast,sys
from bisect import bisect_left,bisect_right
from between784 import *

def convex(row,w):
    w.charge('inspect',len(row))
    start=min(row)
    if max(row)-start+1!=len(row):return False
    for j in range(start+1,start+len(row)-1):
        a,b=row[j-1]
        u,v=row[j]
        c,d=row[j+1]
        if (u-a,v-b)>(c-u,d-v):return False
    return True

def monge(A,B,D,w):
    # Column k from A, contiguous convex B. Leftmost minimizer.
    K=sorted(A)
    D=sorted(D)
    lo,hi=min(B),max(B)
    results={}
    def descend(l,r,u,v):
        if l>=r:return
        i=(l+r)//2
        d=D[i]
        start=bisect_left(K,d-hi,u,v+1)
        stop=bisect_right(K,d-lo,start,v+1)
        assert start<stop
        w.charge('entries',stop-start)
        w.charge('queries',1)
        best=None
        for j in range(start,stop):
            k=K[j]
            a,b=A[k]
            x,y=B[d-k]
            p=a+x,b+y
            if best is None or p<best:best,col=p,j
        results[d]=best
        descend(l,i,u,col)
        descend(i+1,r,col,v)
    descend(0,len(D),0,len(K)-1)
    return results

def combine(A,B,D,w):
    aa=convex(A,w)
    bb=convex(B,w)
    kind='both' if aa and bb else 'one' if aa or bb else 'neither'
    w.charge('groups_'+kind,1)
    w.charge('output_'+kind,len(D))
    if aa and (not bb or len(A)>len(B)):A,B=B,A
    ref={}
    lo,hi=min(A),max(A)
    left,right=min(B),max(B)
    for d in D:
        best=None
        start=max(lo,d-right)
        end=min(hi,d-left)
        w.charge('scan',end-start+1)
        used=0
        for k in range(start,end+1):
            if k in A and d-k in B:
                a,b=A[k]
                x,y=B[d-k]
                used+=1
                p=a+x,b+y
                if best is None or p<best:best=p
        w.charge(kind,used)
        assert best is not None
        ref[d]=best
    if not (aa or bb):
        return ref
    out=monge(A,B,D,w)
    assert out==ref
    return out

def endpoint(layer,a,b,sign,w):
    bounded(a*layer.total*len(layer.prices)+b*sum(layer.prices))
    c=layer.index.circuit
    def children(p):
        op,x,y,_=c.proofs[p]
        yield x.proof
        if op!='lit':yield y.proof
    fan=Counter(i for p in layer.needed for i in children(p))
    tables={0:{0:(0,0)}}
    for p in c.live:
        if p not in layer.needed:continue
        w.charge('live',1)
        op,x,y,base=c.proofs[p]
        table=tables[p]={}
        if op=='mul':
            assert base==x.shift+y.shift
            w.charge('states',len(layer.needed[p]),2000000)
            tables[p]=combine(tables[x.proof],tables[y.proof],layer.needed[p],w)
        for j in layer.needed[p] if op!='mul' else ():
            w.charge('states',1,2000000)
            if op=='lit':
                v,k=tables[x.proof][j]
                table[j]=v+a*layer.loss[y]+b*layer.cost[y],k+sign*layer.cost[y]
            elif op=='add':
                table[j]=min(tables[e.proof][j+base-e.shift] for e in (x,y)
                             if j+base-e.shift in tables.get(e.proof,{}))
        for q in children(p):
            fan[q]-=1
            if q and not fan[q]:tables.pop(q,None)
    value,bill=tables[c.root.proof][layer.distance-c.root.shift]
    bill*=sign
    return bill,(value-b*bill)//a


def run(name):
    args=data(name)
    z=EffectSpectrum(*args,delay=8)
    d=max(z.counts,key=z.counts.get)
    layer=Layer(z,d,[v for _,_,v in args[-1]])
    w=Budget()
    b,h=endpoint(layer,100000,30*layer.total,-1,w)
    line=next(l for l in (Path(__file__).parent.parent/'rounded785'/(name+'.log')).read_text().splitlines() if l.startswith('curve '))
    assert ast.literal_eval(line.split(' ',2)[-1])[0]==(b+layer.fixed,h)
    print('matched',name,b+layer.fixed,dict(w))
    print('ratio',w['entries']+w['neither'],w['scan'],(w['entries']+w['neither'])/w['scan'])
if __name__=='__main__':run(sys.argv[1])
