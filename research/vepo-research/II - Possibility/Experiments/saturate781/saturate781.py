from heapq import heappush,heappop
from effect_spectrum import EffectSpectrum,Budget
from gradient769 import gradient
from pathlib import Path
from collections import Counter,defaultdict
from live725 import memory
from effect_prices import witness
from main711 import data
import gc,ast

def indices(m):
    while m:
        k=m&-m
        yield k.bit_length()-1
        m-=k

def run(z,fee,freq,byte,cap,maximum,a,b,pin,w):
    n=z.counts[fee]
    c=z.circuit
    bits={i:1<<j for j,i in enumerate(sorted(z.visible))}
    required={z.signs[j] if value else -z.signs[j] for j,value in pin.items()}
    if any(-i in required for i in required):return None
    charges=Counter()
    prices=Counter()
    for j,i in z.signs.items():
        charges[i]+=n-freq[j]
        charges[-i]+=freq[j]
        prices[i]+=byte[j]
    fixed=sum(byte[j] for j in z.on)
    cap-=fixed
    if cap<0:return None
    limit=a*maximum+b*cap
    target=fee-c.root.shift
    support={}
    def domain(e):
        if e.gate not in support:
            row=c.values[e.gate]
            w.charge('support',len(row),2000000)
            support[e.gate]=int(''.join('1' if t else '0' for t in reversed(row)),2)
        return support[e.gate]
    root=c.root.proof
    # Reachability ignores pins. Each child may occur with different shifts.
    live=defaultdict(int)
    live[root]=1<<target
    for p in reversed(c.live):
        if not live[p]:continue
        op,x,y,h=c.proofs[p]
        if op=='lit':
            if -y not in required:live[x.proof]|=live[p]
        elif op=='add':
            for e in (x,y):live[e.proof]|=(live[p]>>(e.shift-h))&domain(e)
        else:
            for e,f in [(x,y),(y,x)]:
                feasible=0
                w.charge("reverse",domain(f).bit_count())
                for j in indices(domain(f)):feasible|=live[p]>>j
                live[e.proof]|=feasible&domain(e)
    mins={0:{0:0}}
    def arcs(p,j):
        op,x,y,h=c.proofs[p]
        if op=='lit':
            if -y not in required and j in mins[x.proof]:
                yield (x.proof,j),None,y
        elif op=='add':
            for e in (x,y):
                k=j+h-e.shift
                if k in mins[e.proof]:yield (e.proof,k),None,0
        else:
            lo=max(0,j+1-len(c.values[y.gate]))
            hi=min(j+1,len(c.values[x.gate]))
            w.charge("pairs",hi-lo)
            for k in range(lo,hi):
                if k in mins[x.proof] and j-k in mins[y.proof]:
                    yield (x.proof,k),(y.proof,j-k),0
    def score(x,y,s):
        return mins[x[0]][x[1]]+(mins[y[0]][y[1]] if y else 0)+a*charges[s]+b*prices[s]
    for p in c.live:
        if not p%128:memory()
        minima=mins[p]={}
        w.charge('states',live[p].bit_count(),2000000)
        for j in indices(live[p]):
            price=min((score(*arc) for arc in arcs(p,j)),default=None)
            if price is not None:minima[j]=price
    if target not in mins[root]:return None
    gap=limit-mins[root][target]
    if gap<0:
        w['strict']=1
        return None
    room=defaultdict(dict)
    room[root][target]=gap
    for p in reversed(c.live):
        if p not in room:continue
        for j,delta in room[p].items():
            for x,y,s in arcs(p,j):
                child=delta+mins[p][j]-score(x,y,s)
                if child<0:continue
                for e in (x,y):
                    if e:
                        table=room[e[0]]
                        if e[1] not in table:w.charge("use",1,2000000)
                        table[e[1]]=max(child,table.get(e[1],0))
    bounds={(0,0):(0,0),None:(0,0)}
    def hull(table,e,lo,hi):
        if lo>hi:return
        if e in table:
            a0,a1=table[e]
            lo,hi=min(lo,a0),max(hi,a1)
        table[e]=(lo,hi)
    for p in c.live:
        for j,delta in room.get(p,{}).items():
            for x,y,s in arcs(p,j):
                if score(x,y,s)>mins[p][j]+delta:continue
                lo,hi=bounds[x]
                lo2,hi2=bounds[y]
                hull(bounds,(p,j),lo+lo2+prices[s],hi+hi2+prices[s])
    want={}
    def send(x,l,r):
        if x is None:return
        lo,hi=bounds[x]
        hull(want,x,max(l,lo),min(r,hi))
    bottom=(mins[root][target]-a*maximum+b-1)//b
    w['range']=cap-bottom+1
    send((root,target),bottom,cap)
    if (root,target) not in want:return None
    for p in reversed(c.live):
        for j,delta in room.get(p,{}).items():
            if (p,j) not in want:continue
            l,r=want[p,j]
            for x,y,s in arcs(p,j):
                if score(x,y,s)>mins[p][j]+delta:continue
                for e,f in [(x,y),(y,x)]:
                    lo,hi=bounds[f]
                    send(e,l-prices[s]-hi,r-prices[s]-lo)
    w["intervals"]=len(want)
    unit={0:(0,1,(0,))}
    rows={(0,0):unit}
    for p in c.live:
        if p not in room:continue
        memory()
        for j,delta in room[p].items():
            out=rows[p,j]={}
            if (p,j) not in want:continue
            start,end=want[p,j]
            heap=[]
            def stream(left,right,sign):
                u,(h,m,ls)=left
                for v,(k,t,rs) in right.items():
                    price=u+v+prices[sign]
                    if price>end:break
                    value=h+k+charges[sign]
                    if price>=start and value<=maximum and a*value+b*price<=delta+mins[p][j]:
                        yield price,value,m*t,ls,rs,sign
            def advance(source):
                row=next(source,None)
                if row is None:return
                w.charge("emitted",1)
                if len(heap)>=80000:raise OverflowError("join")
                heappush(heap,(row[0],w["emitted"],row,source))
            for x,y,s in arcs(p,j):
                if score(x,y,s)>delta+mins[p][j]:continue
                left,right=rows[x],rows[y] if y else unit
                w.charge('products',len(left)*len(right),2000000)
                if len(left)>len(right):left,right=right,left
                for entry in left.items():advance(stream(entry,right,s))
            w['heap']=max(w['heap'],len(heap))
            record=maximum
            while heap:
                price=heap[0][0]
                prior=record if out else None
                count=0
                witnesses=()
                while heap and heap[0][0]==price:
                    _,_,(_,value,k,ls,rs,s),source=heappop(heap)
                    advance(source)
                    if value>record:continue
                    if value<record:
                        record=value
                        count=0
                        witnesses=()
                    count+=k
                    if len(witnesses)<2:
                        witnesses=(witnesses+tuple(i|l|bits.get(s,0) for i in ls for l in rs))[:2]
                if count and (prior is None or record<prior):
                    assert len(set(witnesses))==min(count,2)
                    assert max(count,record).bit_length()<=8192
                    w.charge('rows',1,250000)
                    out[price]=record,count,witnesses
    if not rows[root,target]:return None
    h,g=min((v[0],k) for k,v in rows[root,target].items())
    amount=rows[root,target][g][1] if g==cap else None
    _,num,masks=rows[root,target][g]
    outputs=[]
    for mask in masks:
        signs={i if value&mask else -i for i,value in bits.items()}
        assert required<=signs
        x=z._expand(signs)
        assert sum(byte[j] for j in x)==g+fixed
        assert sum(n-u if j in x else u for j,u in enumerate(freq))==h
        outputs.append(x)
    return h,g+fixed,num,amount,outputs

