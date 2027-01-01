from proj520 import *
from hashlib import sha256
from math import prod
from collections import Counter
def data():
    path=Path(__file__).parent.parent/'observe520'/'fronts.log'
    assert sha256(path.read_bytes()).hexdigest()=='99dbe43dbd293f6b7034674470c31c66ce0e124ab595c1641ea41a5f0e52ebd1'
    return load()

def rows(active,out,w):
    dag,G=make(active,out,w)
    w['nodes']=len(dag.nodes)
    w['ops']=len(dag.ops)
    found={}
    seen=set()
    def visit(state,x):
        if state in seen:return
        w.charge('walk',1,400000)
        seen.add(state)
        w.charge('scan',len(state))
        i=min(dag.nodes[q][0] for q in state)
        if i>dag.n:
            it=iter(state)
            row=tuple(sum((1-next(it))<<j for j in range(len(g))) for g in G)
            assert all(row) and check(x,out)==row
            found[row]=x
            return
        for j in range(2):
            visit(tuple(dag.nodes[q][1+j] if dag.nodes[q][0]==i else q for q in state),x|(j<<(i-1)))
    visit(tuple(q for g in G for q in g),0)
    return found

def check(x,out):
    result=[]
    for n,d,C,cols,F in out:
        scores=[sum(y for b,y in zip(cols,a) if not b or b&x) for a in F] if any(x&~m==v for v,m in C) else [0]*len(F)
        result.append(sum(1<<i for i,c in enumerate(scores) if c==min(scores)))
    return tuple(result)

def minimal(found,w):
    keep=[]
    for r in sorted(found,key=lambda r:(sum(t.bit_count() for t in r),r)):
        w.charge('sub',len(keep)*len(r))
        if not any(all(a&b==a for a,b in zip(q,r)) for q in keep):keep.append(r)
    return keep

def bounds(out,found,w):
    R=minimal(found,w)
    sizes=[len(z[-1]) for z in out]
    lengths=sorted({z[0] for z in out})
    seq=[lengths.index(z[0]) for z in out]
    M=[max(s for i,s in zip(seq,sizes) if i==j) for j in range(len(lengths))]
    upper=[tuple(z[i]%s for i,s in zip(seq,sizes)) for z in product(*map(range,M))]
    assert all(any(covers(t,r) for t in upper) for r in found)
    print('sizes',sizes,prod(sizes),len(upper),'rows',len(found),len(R))
    print('residual',sorted(Counter(tuple(i for i,(m,s) in enumerate(zip(r,sizes)) if m!=(1<<s)-1) for r in R).items()))
    lower=[]
    for r in R:
        if all(any(not a&b for a,b in zip(q,r)) for q in lower):lower.append(r)
    print('lower',len(lower))
    for r in lower:print(r,found[r])
    return R,lower,upper
def covers(t,r):return all(m>>j&1 for m,j in zip(r,t))
def main():
    active,out=data()
    w=Work()
    try:
        found=rows(active,out,w)
        R,L,U=bounds(out,found,w)
    finally:print(dict(w))
if __name__=='__main__':main()
