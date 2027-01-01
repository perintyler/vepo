from ordinal_diagram import compile_index
from order_blocks import Work
from collections import defaultdict
from functools import cache
from hashlib import sha256
from pathlib import Path
import json

def data():
    p=Path(__file__).with_name('data.log')
    assert sha256(p.read_bytes()).hexdigest()=='b8b75313da1ed310bb4286403c46e3c39c9f8fa8f34f20dbe7982ad107a48ec6'
    return json.loads(p.read_bytes())

def tree(C,order,w):
    rank={i:j for j,i in enumerate(order)}
    bags=[{j} for j in range(len(order))]
    children=[[] for _ in order]
    for c in C:
        S={rank[abs(i)] for i in c}
        bags[min(S)].update(S)
    for j,B in enumerate(bags):
        w.charge('width',len(B))
        if len(B)>1:
            p=min(B-{j})
            children[p].append(j)
            bags[p].update(B-{j})
    return bags,children

def quotient(f,R,M,w):
    @cache
    def divide(k,i,l,j):
        w.charge('divide',1)
        if not k:return 0,0
        assert l
        if not j:
            assert k%l==0
            return k//l,i
        a,b=(k,i),(l,j)
        t=min(f.nodes[i][0],f.nodes[j][0])
        return f.mk(t,*(divide(*f.branch(a,t,h),*f.branch(b,t,h)) for h in [0,1]))
    ans=divide(*R,*M)
    divide.cache_clear()
    return ans

def totals(f,joint,B,w):
    pos={i:j for j,i in enumerate(sorted(B))}
    @cache
    def visit(q):
        w.charge('sum',1)
        if not q:return 1
        i,l,h=f.nodes[q]
        assert i in pos
        return sum(side(z,pos[i]+1) for z in [l,h])
    def side(z,start):
        k,q=z
        nxt=pos[f.nodes[q][0]] if q else len(B)
        return k*visit(q)<<(nxt-start)
    a,b=(side(f.branch(joint,min(B),k),1) for k in (0,1))
    visit.cache_clear()
    return a,b

def outside(C,order,index,w):
    N,A,f=index
    bags,children=tree(C,order,w)
    assert N
    f.w=w
    pool={j:[('pre',edge)] for j,(_,edge) in enumerate(A)}
    A.clear()
    f.collect(pool)
    answer={}
    for j in reversed(range(len(order))):
        w['step']=j
        batch=pool.pop(j)
        P=batch[0][1]
        R=batch[1][1] if len(batch)>1 else (N,0)
        assert (len(batch)==1)==(len(bags[j])==1)
        M=f.remove(P,j)
        Z=quotient(f,R,M,w)
        J=f.apply(True,P,Z)
        a,b=totals(f,J,bags[j],w)
        assert a+b==N
        answer[order[j]]=b
        for c in children[j]:
            X=J
            for i in sorted(bags[j]-bags[c]):
                X=f.remove(X,i)
            pool[c].append(('separator',X))
        if len(f.nodes)>95000 or len(f.memo)>130000:f.collect(pool)
    return answer

def test(j):
    _,sizes,L=data()
    _,fixed,C,order=L[j]
    w,u=Work(),Work()
    index=compile_index(set(order),C,order,w)
    assert index[0]==sizes[j]
    print('forward',j,dict(w))
    try:
        counts=outside(C,order,index,u)
        print('counts',j,len(counts),min(counts.values()).bit_length(),max(counts.values()).bit_length())
    except OverflowError as e:print('abort',j,e)
    finally:print('outside',j,dict(u))
if __name__=='__main__':
    for j in [16,1]:test(j)
