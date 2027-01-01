from powers817 import Direct
from face815 import *
from random import Random
from scope719 import cases
from pathlib import Path
import json,gc
E=Path(__file__).parent

def compile_graph(z,w,A=1,B=1):
    off,price=prices(z,w)
    order,_=reachable(z,z.root,w)
    scores={0:0};keep={};power={}
    def score(e):
        return scores[e.proof]+A*e.shift-B*price(e.bits)
    for p in order:
        op,x,y=z.nodes[p]
        if op=='power':
            shift=tied=val=0
            w.charge("group",len(x))
            for a,b in x:
                s,t=-B*price(a),A*y-B*price(b)
                shift+=int(s<t)*y
                tied+=s==t
                val+=max(s,t)
            scores[p]=val
            power[p]=(shift,tied,y)
        elif op=='add':
            top=scores[p]=max(score(x),score(y))
            keep[p]=[e for e in (x,y) if score(e)==top]
        else:
            scores[p]=scores[x.proof]+scores[y.proof]
    best=score(z.root)-B*off
    order,uses=reachable(z,z.root,w,keep)
    w['retained']=len(order)
    free={0:0}
    blocks={}
    for p in order:
        op,x,y=z.nodes[p]
        if op=='power':
            terms=blocks[p]=[]
            m=0
            for a,b in x:
                s,t=-B*price(a),A*y-B*price(b)
                masks=(a,b) if s==t else (a,) if s>t else (b,)
                terms.append(masks)
                if len(masks)==2 and (a^b).bit_count()==1:m|=a^b
            free[p]=m
        elif op=='add':
            if len(keep[p])==1:free[p]=free[keep[p][0].proof]
            else:
                m=free[x.proof]&free[y.proof]
                if x.proof==y.proof and (x.bits^y.bits).bit_count()==1:m|=x.bits^y.bits
                free[p]=m
        else:free[p]=free[x.proof]|free[y.proof]
    return best,order,keep,blocks,free[z.root.proof]

def check(z,compiled,weights,w):
    best,order,keep,blocks,m=compiled
    def bits(mask):
        while mask:
            b=mask&-mask
            yield b.bit_length()-1
            mask-=b
    def value(mask):
        w.charge('bits818',mask.bit_count())
        v=1
        for i in bits(mask):v=bounded(v*weights[i])
        return v
    table={0:1}
    for p in order:
        w.charge('live',1,200000)
        op,x,y=z.nodes[p]
        if op=='power':
            n=1
            for group in blocks[p]:
                n=bounded(n*sum(value(a) for a in group))
        elif op=='add':
            n=bounded(sum(value(e.bits)*table[e.proof] for e in keep[p]))
        else:n=bounded(table[x.proof]*table[y.proof])
        table[p]=n
    r=z.root
    context=Counter({r.proof:value(r.bits)})
    mass=bounded(context[r.proof]*table[r.proof])
    freq=Counter()
    def record(mask,n):
        w.charge("update",mask.bit_count())
        for i in bits(mask):freq[i]=bounded(freq[i]+n)
    record(r.bits,mass)
    for p in reversed(order):
        w.charge('reverse',1,200000)
        u=context[p]
        op,x,y=z.nodes[p]
        if op=='power':
            for group in blocks[p]:
                common=table[p]//sum(value(a) for a in group)
                for a in group:record(a,bounded(u*common*value(a)))
        elif op=='add':
            for e in keep[p]:
                mult=u*value(e.bits)
                record(e.bits,bounded(mult*table[e.proof]))
                if e.proof:context[e.proof]=bounded(context[e.proof]+mult)
        else:
            context[x.proof]=bounded(context[x.proof]+u*table[y.proof])
            context[y.proof]=bounded(context[y.proof]+u*table[x.proof])
    aliases=Counter(map(abs,z.signs.values()))
    index={v:i for i,v in enumerate(z.names)}
    low=[];high=[]
    for j,s in z.signs.items():
        if aliases[abs(s)]!=1:continue
        i=index[abs(s)]
        if m>>i&1:low.append(j)
        if (mass-freq[i])*weights[i]==freq[i]:high.append(j)
    assert set(low)<=set(high)
    return mass,sorted(low),sorted(high)

def trial(z,w):
    c=compile_graph(z,w)
    mass,low,unit=check(z,c,[1]*len(z.names),w)
    rng=Random(818)
    _,_,rand=check(z,c,[rng.randrange(2,6) for _ in z.names],w)
    return dict(mass=mass,low=low,unit=unit,upper=sorted(set(unit)&set(rand)),M=c[0])

