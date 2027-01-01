from types799 import *
from pathlib import Path
from collections import defaultdict
import ast

def dense(hist,w):
    # exactly emulate merging two smallest weights in batches
    freq=hist.copy()
    heap=list(freq)
    heapify(heap)
    def put(i,n):
        if i not in freq:heappush(heap,i)
        freq[i]+=n
    score=0
    while heap:
        w.charge('batches',1)
        k=heappop(heap)
        n=freq.pop(k)
        if n>1:
            put(2*k,n//2)
            score+=2*(n//2)*(k+1)**2
        if n%2 and heap:
            j=heappop(heap)
            count=freq.pop(j)
            if count>1:put(j,count-1)
            put(k+j,1)
            score+=2*(k+1)*(j+1)
    return score

def split(labels,w):
    assert labels and all(x>0 and x&1 for x in labels)
    if sum(x.bit_length()-1 for x in labels)>8192:raise OverflowError('degree')
    zeros=labels.count(1)
    solid=[x for x in labels if x!=1]
    def gap(x):
        q=list(members(x))
        return max((b-a for a,b in zip(q,q[1:])),default=1)
    threshold=max([2]+[gap(x) for x in solid])
    regular=[]
    rare=Counter()
    for x in solid:
        if x.bit_length()>=threshold and not x&(x+1):regular.append(x)
        else:rare[x]+=1
    base=Counter(x.bit_length()-1 for x in regular)
    masks=sorted(rare)
    top=tuple(rare[k] for k in masks)
    if prod(x+1 for x in top)>80000:raise OverflowError('states')
    if prod((x+1)*(x+2)//2 for x in top)>2000000:raise OverflowError('offers')
    def options(s):return product(*(range(k+1) for k in s))
    S={}
    plans={}
    for t in options(top):
        if not any(t):continue
        w.charge("live",1,80000)
        if sum(t)==1:
            m=masks[t.index(1)]
            S[t]=m
            plans[t]=0,m
            continue
        best=None
        for a in options(t):
            w.charge('offers',1,2000000)
            b=dif(t,a)
            if not any(a) or a>b:continue
            if t not in S:S[t]=convolve(S[a],S[b],w)
            c=plans[a][0]+plans[b][0]+toll(S[a],S[b],S[t],w)
            if best is None or c<best:
                best=c
                plans[t]=c,(plans[a][1],plans[b][1])
    best=None
    def visit(t,prev,parts,spent):
        nonlocal best
        if not any(t):
            w.charge('partitions',1,80000)
            hist=base.copy()
            hist.update(S[a].bit_length()-1 for a in parts)
            cost=spent+dense(hist,w)
            if best is None or cost<best[0]:best=cost,parts
            return
        for a in options(t):
            w.charge('parts',1)
            if not any(a) or (prev and a<prev):continue
            visit(dif(t,a),a,parts+(a,),spent+plans[a][0])
    visit(top,None,(),0)
    estimate,parts=best
    # Build one labelled tree, then replay it with the actual gap masks.
    ids=defaultdict(list)
    for i,x in enumerate(labels):ids[x].append(i)
    rows=list(labels)
    operations=[]
    total=0
    def join(i,j):
        nonlocal total
        a,b=rows[i],rows[j]
        c=convolve(a,b,w)
        rows.append(c)
        total+=toll(a,b,c,w)
        operations.append((i,j))
        return len(rows)-1
    def emit(code):
        if type(code)==int:return ids[code].pop()
        return join(emit(code[0]),emit(code[1]))
    forest=[emit(x) for x in regular]+[emit(plans[a][1]) for a in parts]
    heap=[(rows[i].bit_length()-1,i) for i in forest]
    heapify(heap)
    while len(heap)>1:
        a,i=heappop(heap)
        b,j=heappop(heap)
        heappush(heap,(a+b,join(i,j)))
    assert estimate==total
    if zeros:
        zero=ids[1].pop()
        while ids[1]:zero=join(zero,ids[1].pop())
        if solid:
            i=min((j for j,x in enumerate(labels) if x!=1),key=lambda j:labels[j].bit_length()+labels[j].bit_count())
            # Rebuild operations in topological order, remapping the inserted identity edge.
            old=operations[:len(solid)-1]
            anchor=operations[len(solid)-1:]
            offset=len(labels)
            remap={j:j for j in range(offset)}
            merged=[]
            for q,(a,b) in enumerate(anchor):
                remap[offset+len(old)+q]=offset+len(merged)
                merged.append((remap[a],remap[b]))
            merged.append((remap[zero],i))
            remap[i]=offset+len(merged)-1
            for q,(a,b) in enumerate(old):
                remap[offset+q]=offset+len(merged)
                merged.append((remap[a],remap[b]))
            operations=merged
            total+=labels[i].bit_length()+labels[i].bit_count()
    assert all(not v for v in ids.values()) and len(operations)==len(labels)-1
    active=dict(enumerate(labels))
    verify=0
    for i,(a,b) in enumerate(operations,len(labels)):
        u,v=active.pop(a),active.pop(b)
        active[i]=convolve(u,v,w)
        verify+=toll(u,v,active[i],w)
    assert len(active)==1 and verify==total
    return total,operations,parts
