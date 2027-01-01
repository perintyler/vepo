"""Possible locations for a single writer amongst disjoint checked triples."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from itertools import pairwise
from line_order import Hunk
from line_plan import compile_history


def candidates(data, triples):
    hits=defaultdict(list)
    for p in range(1,len(data)-1):
        hits[data[p-1:p+2]].append(p)
    return [hits[t] for t in triples]


def ordered(hits, index):
    """Writer centers compatible with given reference order of checked triples."""
    prev=-2
    for row in hits[:index]:
        k=bisect_left(row,prev+3)
        if k==len(row):
            return []
        prev=row[k]
    after=float('inf')
    for row in reversed(hits[index+1:]):
        k=bisect_right(row,after-3)
        if not k:
            return []
        after=row[k-1]
    return [p for p in hits[index] if prev+3<=p<=after-3]


def place(hits):
    """One disjoint position per pattern. Return a witness or None."""
    def search(options):
        if not options:
            return {}
        pivot=min(options,key=lambda i:len(options[i]))
        for p in options[pivot]:
            tail=search({i:[q for q in row if abs(q-p)>=3]
                         for i,row in options.items() if i!=pivot})
            if tail is not None:
                tail[pivot]=p
                return tail
    return search(dict(enumerate(hits)))


def evaluate(data, reference, order, writer, fresh):
    """Bind remaining names by payload, and run one compiled checked job."""
    n=len(data)
    names=tuple((0,i) for i in range(n))
    job=[Hunk(names[c-1:c+2],1,2,(fresh,)) if i==writer
         else Hunk(names[c-1:c+2],1,1,()) for i,c in enumerate(reference)]
    patch=compile_history([(1,job)])
    assert patch is not None
    word=[None]*n
    used=set()
    for j,c in enumerate(reference):
        for shift in [-1,0,1]:
            dst=order[j]+shift
            src=c+shift
            assert data[dst]==data[src] and word[dst] is None and src not in used
            word[dst]=names[src]
            used.add(src)
    remaining=defaultdict(list)
    for i,payload in enumerate(data):
        if i not in used:
            remaining[payload].append(names[i])
    for i,payload in enumerate(data):
        if word[i] is None:
            word[i]=remaining[payload].pop()
    result=patch.apply(tuple(zip(word,data)))
    pos=order[writer]
    out=tuple(b for _,b in result)
    assert out==data[:pos]+(fresh,)+data[pos+1:]
    return b''.join(out)
