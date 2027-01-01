"""Derive the table independently from finite nearest-common-ancestor semantics."""
from collections import deque
import json,sys
from pathlib import Path


def row(n,s):
    # -1 is Git. 0 is the anchor. 1..n are the writers, n+1..2n their reverts.
    parent={-1:()}
    for i in range(n+1):
        parent[i]=(-1,)
    for i in range(1,n+1):
        parent[n+i]=(i,)
    h=2*n+1
    parent[h]=(0,)+tuple(i+1 for i in range(n) if s>>i&1)
    if not s:
        h=0
    def distances(node):
        d={node:0}
        q=deque([node])
        while q:
            a=q.popleft()
            for b in parent[a]:
                if b not in d:
                    d[b]=d[a]+1
                    q.append(b)
        return d
    a=distances(h)
    result=[]
    for i in range(n):
        b=distances(n+1+i)
        best=min(a.keys() & b.keys(),key=lambda v:a[v]+b[v])
        old=int(0<=best<=n)
        # Current H always 1, revert always 0.
        result.append(0 if old==1 else 1)
    return result


def validate(path):
    rows=list(map(json.loads,Path(path).read_text().splitlines()))
    observed=rows[-1]
    assert len({r['new'] for r in rows[:4]})==4
    assert observed['table']==[row(3,s) for s in range(8)]
    assert observed['flat']==observed['right']==1 and observed['unavailable']=='refused'
    assert sum(a!=b for r in observed['table'] for a,b in zip(r,[1]*3))==12
    for n in range(1,11):
        table=[row(n,s) for s in range(1<<n)]
        for k in range(n+1):
            assert len({tuple(r[:k]) for r in table})==1<<k
        for s,r in enumerate(table):
            assert s==sum((1-v)<<i for i,v in enumerate(r))
        print(n,len(table),n*len(table))


if __name__=='__main__':
    validate(sys.argv[1])
