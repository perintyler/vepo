from gradient769 import *
from effect_prices import witness
from pathlib import Path
from nearest_reduce import members
from array import array
import ast

def demands(c,d,w):
    need=defaultdict(int)
    fan=Counter()
    mask={}
    def support(e):
        if e.gate not in mask:
            row=c.values[e.gate]
            w.charge("support",len(row),2000000)
            mask[e.gate]=sum(1<<i for i,t in enumerate(row) if t)
        return mask[e.gate]
    def add(e,bitmap):
        if not e.proof:return
        x=bitmap&support(e)
        if x:
            need[e.proof]|=x
        fan[e.proof]+=1
    add(c.root,1<<(d-c.root.shift))
    for p in reversed(c.live):
        if p not in need:continue
        op,a,b,base=c.proofs[p]
        bits=need[p]
        w.charge('states',bits.bit_count(),2000000)
        if op=='mul':
            assert base==a.shift+b.shift
            for x,y in [(a,b),(b,a)]:
                if not x.proof:continue
                avail=support(y)&((1<<bits.bit_length())-1)
                w.charge('shifts',avail.bit_count())
                new=0
                for j in members(avail):new|=bits>>j
                add(x,new)
        else:
            add(a,bits>>(a.shift-base))
            if op=='add':add(b,bits>>(b.shift-base))
    return need,fan

def solve(z,d,counts,w,weights,acoef,bcoef,sign):
    c=z.circuit
    n=z.counts[d]
    assert len(weights)==len(counts) and all(t>0 for t in weights)
    assert acoef>0 and bcoef>0
    penalty=Counter()
    for j,s in z.signs.items():
        margin=n-2*counts[j]
        penalty[s if margin>0 else -s]+=acoef*abs(margin)
        penalty[s]+=bcoef*weights[j]
    penalty[-sign]+=1+acoef*n*len(weights)+bcoef*sum(weights)
    need,fan=demands(c,d,w)
    decisions={}
    table={0:{0:(0,1)}}
    for p in c.live:
        if p not in need:continue
        if not w['used']%256:memory()
        w.charge("used",1)
        op,a,b,base=c.proofs[p]
        out={}
        table[p]=out
        if op!='lit':
            start=(need[p]&-need[p]).bit_length()-1
            length=need[p].bit_length()-start
            w.charge("trace",length,2000000)
            decisions[p]=(start,array('h',[-1])*length)
        left=table.get(a.proof,{})
        if op!='lit':right=table.get(b.proof,{})
        for j in members(need[p]):
            if op=='lit':
                price,k=left[j]
                out[j]=price+penalty[b],k
            elif op=='add':
                x=left.get(j+base-a.shift)
                y=right.get(j+base-b.shift)
                if not y or x and x[0]<=y[0]:
                    out[j]=(x[0],x[1]+y[1]) if y and x[0]==y[0] else x
                    decisions[p][1][j-decisions[p][0]]=0
                else:
                    out[j]=y
                    decisions[p][1][j-decisions[p][0]]=1
            else:
                low=max(0,j+1-len(c.values[b.gate]))
                high=min(j+1,len(c.values[a.gate]))
                w.charge('trials',high-low)
                best=None
                for k in range(low,high):
                    if k not in left or j-k not in right:continue
                    u,s=left[k]
                    v,t=right[j-k]
                    val=u+v
                    if best is None or val<best:
                        best,ties=val,s*t
                        decisions[p][1][j-decisions[p][0]]=k
                    elif val==best:ties+=s*t
                assert best is not None
                out[j]=best,ties
            assert max(out[j]).bit_length()<=8192
        for e in ([a] if op=='lit' else [a,b]):
            if e.proof and e.proof in table:
                fan[e.proof]-=1
                if not fan[e.proof]:del table[e.proof]
    target=d-c.root.shift
    opt,ties=table[c.root.proof][target]
    signs=set()
    todo=[(c.root.proof,target)]
    while todo:
        p,j=todo.pop()
        if not p:continue
        op,a,b,base=c.proofs[p]
        if op=='lit':
            signs.add(b)
            todo.append((a.proof,j))
        elif op=='add':
            chosen=(a,b)[decisions[p][1][j-decisions[p][0]]]
            todo.append((chosen.proof,j+base-chosen.shift))
        else:
            k=decisions[p][1][j-decisions[p][0]]
            assert k>=0
            todo.extend(((a.proof,k),(b.proof,j-k)))
    x=z._expand(signs)
    lower=sum(min(t,n-t) for t in counts)
    def loss(x):return sum(n-t if j in x else t for j,t in enumerate(counts))
    def bill(x):return sum(weights[i] for i in x)
    if any(((j in x)!=(s==sign)) for j,s in z.signs.items() if abs(s)==abs(sign)):return None
    assert (loss(x)-lower)*acoef+(bill(x)-bill(z.on))*bcoef==opt
    f,r=z.address(x,w)
    assert f==d and z.select(f,r,w)==x
    return x,loss(x),bill(x),ties,r

