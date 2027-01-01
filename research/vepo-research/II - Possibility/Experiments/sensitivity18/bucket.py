from inputs import *
from collections import Counter
from itertools import product
from math import comb
from functools import reduce

class Stop(Exception): pass

def simplify(r,e,vertices):
    reach={i:{i} for i in vertices}
    for a,b in r:
        reach[-a].add(b)
    for i in sorted(vertices):
        for x in vertices:
            if i in reach[x]: reach[x]|=reach[i]
    rep={i:min(j for j in reach[i] if i in reach[j]) for i in vertices}
    classes=set(rep.values())
    strict={i:reach[i]&classes-{i} for i in classes}
    sparse=set()
    for x in classes:
        for y in strict[x]-set().union(*(strict[z] for z in strict[x])):
            sparse.add((-x,y))
    extras={(-rep[-x],rep[y]) for x,y in e if y not in reach[-x]}
    return tuple(sorted(sparse)),tuple(sorted(extras)),Counter(rep.values())

def insert(d,x,weight,w):
    if x not in d:
        if w['stored']+len(x)>1_000_000: raise Stop('storage')
        if w['tables']>=100000: raise Stop('profiles')
        w['stored']+=len(x)
        w['tables']+=1
    d[x]+=weight

def run(n,r,e,mode,normalize,compact,w,forced=None):
    scale=2*n+1
    vertices=support(r+e)
    if compact:
        r,e,mult=simplify(r,e,vertices)
    else: mult=Counter(vertices)
    graph=tuple(sorted(set(r+e)))
    seq=order(graph,mode)
    width=max((b for _,b in seq),default=0)
    w['width']=width
    if width>12: raise Stop('width')
    restrictions=set(r)
    messages=[]
    for a,b in graph:
        # incoming tables are keyed by x followed by y (little endian)
        old=(0,None,0,0) if (a,b) in restrictions else (0,0,0,0)
        msg=Counter()
        insert(msg,old+(0,None,0,0),1,w)
        messages.append(((-a,b),msg))
    for v,width in seq:
        bucket=[m for m in messages if v in m[0]]
        messages=[m for m in messages if v not in m[0]]
        axes=[v]+sorted(set().union(*(set(p) for p,d in bucket))-{v})
        assert width==len(axes)-1
        size=1<<width
        indexes=[]
        for p,d in bucket:
            axis=[axes.index(x) for x in p]
            indexes.append([sum(((m>>i)&1)<<j for j,i in enumerate(axis)) for m in range(2*size)])
        out=Counter()
        weight=mult[v]
        for entries in product(*(m.items() for p,m in bucket)):
            count=1
            for table,z in entries: count*=z
            w['merge']+=4*size
            if w['merge']>10_000_000: raise Stop('merge')
            values=[]
            for family in (0,1):
                for m in range(2*size):
                    value=0
                    for ix,(table,z) in zip(indexes,entries):
                        cost=table[family*(len(table)//2)+ix[m]]
                        if cost==None:
                            value=None
                            break
                        value+=cost
                    values.append(value)
            for k in range(weight+1):
                if forced!=None and k!=forced[v]: continue
                add=scale*(2*k-weight)-weight
                w['merge']+=len(values)
                if w['merge']>10_000_000: raise Stop('merge')
                row=[]
                for a,b in zip(values[::2],values[1::2]):
                    row.append(a if b is None else b+add if a is None else max(a,b+add))
                if normalize:
                    base=row[0]
                    row=[x-base if x!=None else None for x in row]
                insert(out,tuple(row),count*comb(weight,k),w)
        messages.append((tuple(axes[1:]),out))
        w['processed']+=1
        w['peak']=max(w['peak'],len(out))
    hist=Counter({0:1})
    for scope,d in messages:
        assert not scope
        result=Counter()
        for (x,y),z in d.items():
            for delta,h in hist.items():
                result[x-y+delta]+=z*h
        hist=result
    missed=n-sum(mult[x] for x,_ in seq)
    if forced is None:
        for key in hist: hist[key]<<=missed
        assert sum(hist.values())==1<<n
    return hist

def summary(hist,n):
    loss=Counter()
    for d,c in hist.items():
        assert d>=0
        loss[(d+n)//(2*n+1)]+=c
    print('loss',sorted(loss.items()),'changed',sum(hist.values())-hist[0],'tie changes',loss[0]-hist[0])
    print('full',sorted(hist.items()))

if __name__=='__main__':
    n,r,e=source(sys.argv[1])
    answer=None
    for compact,mode,norm in ((True,'fill',True),(True,'degree',True),(True,'fill',False),(False,'fill',True),(False,'file',True)):
        w=Counter()
        try:
            hist=run(n,r,e,mode,norm,compact,w)
            if answer is None:
                summary(hist,n)
                answer=hist
            assert hist==answer
            print('ok',compact,mode,norm,dict(w),flush=True)
        except Stop as ex: print('capped',ex,compact,mode,norm,dict(w),flush=True)
