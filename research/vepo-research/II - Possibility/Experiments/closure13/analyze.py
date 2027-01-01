from pathlib import Path
import sys,zlib,json
from collections import Counter
from itertools import combinations
here=Path(__file__).resolve().parent
base=here.parent/'obligations11'
sys.path.insert(0,str(base))
from circuit import Circuit,support

def inputs():
    for file in sorted(base.glob('*.z')):
        row=json.loads(zlib.decompress(file.read_bytes()))
        yield file.stem,tuple(tuple(c) for c in row['cnf']),row['gains'],row['opt']

def bit(i):
    return 1<<(i-1)

def members(mask):
    while mask:
        v=mask&-mask
        yield v.bit_length()
        mask-=v

def sat(f,m):
    return all(any(bool(m&bit(abs(v)))==(v>0) for v in c) for c in f)

def consequences(f,n):
    c=Circuit()
    root=c.compile(f)
    assert root!=0 and len(c.nodes)<=50000
    nodes=c.nodes
    must={1:0}
    for k,(op,i,j) in enumerate(nodes[2:],2):
        if op=='lit': must[k]=bit(i) if i>0 else 0
        elif op=='*': must[k]=must[i]|must[j]
        elif op=='+': must[k]=must[i]&must[j]
    outside={root:0}
    implied={i:bit(i) for i in range(1,n+1)}
    visits=0
    for k in range(root,1,-1):
        if k not in outside: continue
        visits+=1
        op,i,j=nodes[k]
        if op=='lit':
            if i>0: implied[i]|=outside[k]
            continue
        for a,b in ((i,j),(j,i)):
            msg=outside[k]|(must[b] if op=='*' else 0)
            outside[a]=outside[a]&msg if a in outside else msg
    assert all(implied[-min(c)]&bit(max(c)) for c in f if len(c)==2)
    return implied,(len(nodes),visits,c.work['restriction_slots'])

def quotient(f,imp):
    rep={}
    first={}
    for v,m in imp.items():
        rep[v]=first.setdefault(m,v)
    clauses=set()
    for c in f:
        q=tuple(sorted({rep[abs(v)]*(1 if v>0 else -1) for v in c}))
        if not any(-x in q for x in q):
            clauses.add(q)
    return rep,tuple(sorted(clauses))

def gap(c,imp):
    m=0
    for x in c:
        if x<0: m|=imp[-x]
    if any(m&bit(x) for x in c if x>0): return None
    return m

def pair(c):
    a,b,d=c
    return (-b,-a) if b<0 else (b,d)

def residual(f,imp):
    return tuple(c for c in f if len(c)==3 and gap(c,imp)!=None)

def hitting(edges):
    visited=0
    best=set().union(*edges)
    def rec(picked,left):
        nonlocal best,visited
        visited+=1
        assert visited<=1000000
        if len(picked)>=len(best): return
        if not left:
            best=picked
            return
        freq=Counter(x for e in left for x in e)
        chosen=min(left,key=lambda e:(len(e),-sum(freq[x] for x in e),tuple(sorted(e))))
        for x in sorted(chosen,key=lambda x:(-freq[x],x)):
            rec(picked|{x},[e for e in left if x not in e])
    rec(set(),edges)
    return sorted(best),visited

def summarize(f,g):
    imp,cost=consequences(f,len(g))
    rep,q=quotient(f,imp)
    r=residual(q,imp)
    edges=sorted(set(map(pair,r)))
    guard,vis=hitting(edges)
    for c in r:
        w=gap(c,imp)
        assert not sat(f,w) and all(imp[i]&~w==0 for i in members(w))
    print('circuit',cost,'imp',sum(m.bit_count()-1 for m in imp.values()),'merged',len(g)-len(set(rep.values())),
          'ternary',sum(len(c)==3 for c in f),len(r),'edges',len(edges),'guard',guard,vis)
    print('residual',r)
    return imp,rep,q,r,guard

if __name__=='__main__':
    for name,f,g,opt in inputs():
        print(name)
        summarize(f,g)
