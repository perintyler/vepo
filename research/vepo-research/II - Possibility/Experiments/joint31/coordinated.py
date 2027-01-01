from topology import graph,order,_bits
from floors import _product
from heapq import heapify,heappush,heappop
from itertools import product

def subsets(x):
    y=x
    while True:
        yield y
        if not y: break
        y=(y-1)&x

def join(blocks,more):
    a=list(blocks)
    for group in more:
        keep=[]
        for v in a:
            if v&group: group|=v
            else: keep.append(v)
        a=keep+[group]
    return tuple(sorted(a))

def optimize(g,f,off=0):
    part,arcs,b=graph(g,f,off)
    m=len(part)
    steps=order(m,arcs,b)
    seq={v:i for i,(v,_) in enumerate(steps)}
    up=[0]*m
    down=[0]*m
    for i,j in arcs:
        up[i]|=1<<j
        down[j]|=1<<i
    n=len(g)
    scale=1<<(2*n)
    pending=[[] for _ in range(m)]
    roots=[]
    width=labels=visits=checks=0
    for v,rest in steps:
        bit=1<<v
        bag=bit|rest
        width=max(width,rest.bit_count())
        s=sum(g[i] for i in _bits(part[v]))
        add=(0,s*scale-(part[v]<<n),2*s*scale-(part[v]<<n)-part[v])
        table={}
        children=sorted(pending[v],key=lambda item:len(item[1]))
        for hi in subsets(bag):
            for lo in subsets(hi):
                checks+=1
                if checks>3000000: raise OverflowError('bag assignments')
                if any((mask&bit and up[v]&rest&~mask) or
                       (not mask&bit and down[v]&rest&mask) for mask in (hi,lo)):
                    continue
                free=hi^lo
                block=((bit|((up[v]|down[v])&rest))&free,) if bit&free else ()
                entries={(block,0):add[int(bool(hi&bit))+int(bool(lo&bit))]}
                for sep,child in children:
                    choices=child.get((hi&sep,lo&sep),{})
                    visits+=len(entries)*len(choices)
                    if visits>3000000: raise OverflowError('joins')
                    dest={}
                    for (p,i),a in entries.items():
                        for (q,j),c in choices.items():
                            key=join(p,q),i+j
                            if key not in dest or dest[key]<a+c:
                                dest[key]=a+c
                                if labels+len(entries)+len(dest)>200000: raise OverflowError('transient')
                    entries=dest
                    if not entries: break
                if not entries: continue
                row=table.setdefault((hi&rest,lo&rest),{})
                for (p,i),a in entries.items():
                    key=tuple(sorted(w&rest for w in p if w&rest)),i+int(bit in p)
                    if key not in row:
                        labels+=1
                        if labels>200000: raise OverflowError('labels')
                        row[key]=a
                    elif row[key]<a: row[key]=a
        pending[v]=[]
        if rest:
            parent=min(_bits(rest),key=seq.get)
            pending[parent].append((rest,table))
        else:
            ans=table[0,0]
            roots.append([ans[(),i] for i in range(len(ans))])
    heap=[(len(x),i,x) for i,x in enumerate(roots or [[0]])]
    heapify(heap)
    serial=len(heap)
    while len(heap)>1:
        x=heappop(heap)[2]
        y=heappop(heap)[2]
        out=_product(x,y,b)
        heappush(heap,(len(out),serial,out))
        serial+=1
    profile=[]
    for x in heap[0][2]:
        loss,z=divmod(-x,scale)
        hi,lo=divmod(z,1<<n)
        profile.append((-loss,-hi,-lo))
    return profile,(m,len(arcs),width,b.steps,checks,visits,labels,b.candidates)
