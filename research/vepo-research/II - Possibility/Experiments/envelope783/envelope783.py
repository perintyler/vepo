from effect_consensus import Layer
from effect_spectrum import Budget, EffectSpectrum
from collections import Counter
from live725 import memory
from main711 import data
import gc

def hull(points):
    # b increasing, h decreasing, marginal reductions strictly decreasing.
    ans=[]
    for b,h in sorted(points):
        if ans and h>=ans[-1][1]:continue
        while len(ans)>=2:
            x,y=ans[-2]
            u,v=ans[-1]
            if (y-v)*(b-u)>(v-h)*(u-x):break
            ans.pop()
        ans.append((b,h))
    return ans

def product(left,right):
    i=j=0
    while True:
        b,h=left[i]
        u,v=right[j]
        yield b+u,h+v
        if i+1==len(left):
            if j+1==len(right):return
            j+=1
        elif j+1==len(right):i+=1
        else:
            c,g=left[i+1]
            x,y=right[j+1]
            diff=(h-g)*(x-u)-(v-y)*(c-b)
            if diff>=0:i+=1
            if diff<=0:j+=1

def envelope(layer,w):
    c=layer.index.circuit
    def children(p):
        op,x,y,_=c.proofs[p]
        yield x.proof
        if op!='lit':yield y.proof
    fan=Counter(i for p in layer.needed for i in children(p))
    tables={0:{0:[(0,0)]}}
    def merge(out,points,n):
        w.charge('candidates',n)
        if n+len(out)>80000:raise OverflowError("pool")
        out.extend(points)
    for p in c.live:
        if p not in layer.needed:continue
        w.charge('live',1)
        op,x,y,base=c.proofs[p]
        table=tables[p]={}
        for j in layer.needed[p]:
            w.charge('states',1,2000000)
            if op=='lit':
                row=tables[x.proof][j]
                w.charge('candidates',len(row))
                result=[(b+layer.cost[y],h+layer.loss[y]) for b,h in row]
            else:
                pool=[]
                if op=='add':
                    for e in (x,y):
                        row=tables.get(e.proof,{}).get(j+base-e.shift,[])
                        merge(pool,row,len(row))
                else:
                    for k,_,_ in c._blocks(x,y,j+base,w):
                        a=tables[x.proof][k-x.shift]
                        b=tables[y.proof][j+base-k-y.shift]
                        merge(pool,product(a,b),len(a)+len(b)-1)
                w['peak']=max(w['peak'],len(pool))
                w.charge('sort',len(pool)*len(pool).bit_length())
                result=hull(pool)
            assert result
            w.charge("vertices",len(result),2000000)
            w["largest"]=max(w["largest"],len(result))
            table[j]=result
        for q in children(p):
            fan[q]-=1
            if q and not fan[q]:tables.pop(q,None)
    return [(layer.fixed+b,h) for b,h in tables[c.root.proof][layer.distance-c.root.shift]]

def run(name):
    args=data(name)
    z=EffectSpectrum(*args,delay=8)
    d=max(z.counts,key=z.counts.get)
    layer=Layer(z,d,[b for _,_,b in args[-1]])
    print('setup',name,d,layer.total,dict(z.work),dict(layer.work))
    w=Budget()
    try:r=envelope(layer,w)
    except OverflowError as e:
        print('unknown',name,str(e),dict(w))
        return
    print('result',name,len(r),r[0][0],r[-1][0],dict(w))
    print('curve',name,r)
    if name=='double':
        assert r[0][0]==32797 and r[-1][0]==248836
        assert max(b for b,h in r if b<=65536)==64173
        assert min(b for b,h in r if b>65536)==69436
    else:assert r[0][0]==32229 and r[-1][0]==187513
if __name__=='__main__':
    for name in ['greedy','double']:
        gc.collect()
        memory()
        run(name)
