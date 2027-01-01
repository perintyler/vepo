from collections import Counter
from factored_spectrum import FactoredSpectrum
from factored_query import choose,bounded
from effect_spectrum import Budget
from math import comb

def reachable(z,root,w,allowed=None):
    live=set()
    uses=Counter()
    todo=[root.proof]
    while todo:
        p=todo.pop()
        if not p or p in live:continue
        w.charge('live',1,200000)
        live.add(p)
        op,x,y=z.nodes[p]
        if op=='power':continue
        for e in (x,y):
            if op=='mul' or allowed is None or e in allowed[p]:
                todo.append(e.proof)
                uses[e.proof]+=1
    return sorted(live),uses

def prices(z,w):
    offset=len(z.on)
    cost=Counter()
    for s in z.signs.values():
        if s<0:offset+=1
        cost[abs(s)]+=1 if s>0 else -1
    def price(mask):
        w.charge('bits',mask.bit_count())
        total=0
        while mask:
            b=mask&-mask
            total+=cost[z.names[b.bit_length()-1]]
            mask-=b
        return total
    return offset,price

def full(z,w):
    off,price=prices(z,w)
    order,uses=reachable(z,z.root,w)
    done={0:{0:(0,1)}}
    for p in order:
        op,x,y=z.nodes[p]
        row=done[p]={}
        def put(d,k,n):
            if d not in row:
                w.charge('states',1,2000000)
                row[d]=k,bounded(n)
            elif k<row[d][0]:row[d]=k,bounded(n)
            elif k==row[d][0]:row[d]=k,bounded(row[d][1]+n)
        if op=='power':
            for d,(val,n,m) in choose(x,y,range(0,len(x)*y+1,y or 1),price,w).items():
                put(d,val,n)
            continue
        if op=='add':
            for e in (x,y):
                k=price(e.bits)
                w.charge('extend',len(done[e.proof]))
                for d,(a,n) in done[e.proof].items():put(d+e.shift,a+k,n)
        else:
            a,b=done[x.proof],done[y.proof]
            w.charge('pairs',len(a)*len(b))
            for i,(s,n) in a.items():
                for j,(t,m) in b.items():put(i+j,s+t,m*n)
        for e in (x,y):
            uses[e.proof]-=1
            if not uses[e.proof]:del done[e.proof]
    off+=price(z.root.bits)
    return {d+z.root.shift:(off+k,n) for d,(k,n) in done[z.root.proof].items()}

def face(z,w,A=1,B=1):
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
    done={0:{0:1}}
    for p in order:
        op,x,y=z.nodes[p]
        row=done[p]={}
        def add(d,n):
            if d not in row:w.charge("states",1,2000000)
            row[d]=bounded(row.get(d,0)+n)
        if op=='power':
            shift,tied,step=power[p]
            if not step:add(shift,1<<tied)
            else:
                for j in range(tied+1):add(shift+step*j,comb(tied,j))
            continue
        if op=='add':
            for e in keep[p]:
                w.charge("extend",len(done[e.proof]))
                for i,n in done[e.proof].items():add(i+e.shift,n)
        else:
            a,b=done[x.proof],done[y.proof]
            w.charge('pairs',len(a)*len(b))
            for i,n in a.items():
                for j,m in b.items():add(i+j,n*m)
        for e in (keep[p] if op=='add' else (x,y)):
            uses[e.proof]-=1
            if not uses[e.proof]:del done[e.proof]
    return best,{i+z.root.shift:n for i,n in done[z.root.proof].items()}
