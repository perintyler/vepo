from git_line_order import lines,matches,load
from anchors import optimum,gaps,decode
from collections import Counter
from itertools import islice

def earliest(a,b):
    # independent table for maximum length and lex-first anchor word.
    row=[()]*(len(b)+1)
    for x in reversed(a):
        new=[()]*(len(b)+1)
        for j in reversed(range(len(b))):
            new[j]=(x,)+row[j+1] if x==b[j] else min([new[j+1],row[j]],key=lambda w:(-len(w),w))
        row=new
    i=j=0
    chain=[]
    for token in row[0]:
        i=a.index(token,i)
        j=b.index(token,j)
        chain.append((i,j))
        i+=1
        j+=1
    return chain

from frame import frame_binary
from branch_map import branch_map
from itertools import product
def spell(plan,bits):
    it=iter(bits)
    return sum((g[next(it)] if len(g)>1 else g[0] for g in plan),())
ids,_,regular,_,source=load()
print(ids[-1],source)
C=Counter()
stats={i:Counter() for i in (1,3,999)}
for path,versions in sorted(regular.items()):
    for (_,s),(_,t) in zip(versions,versions[1:]):
        if not s or not t or s==t or max(len(s),len(t))>10000:
            continue
        if C['cases']>=100 or C['bytes']+len(s)+len(t)>2000000:
            continue
        C['bytes']+=len(s)+len(t)
        a,b=tuple(lines(s)),tuple(lines(t))
        if max(len(a),len(b))>160 or C['cells']+len(a)*len(b)>400000:
            continue
        C['cells']+=len(a)*len(b)
        groups=[tuple(dict.fromkeys(w+marker for w in pair)) for pair,marker in gaps(a,b,earliest(a,b))]
        from once import compile_once,_emit
        def pack(P):
            out=[]
            for g in P:
                if out and len(out[-1])==len(g)==1:
                    out[-1]=(out[-1][0]+g[0],)
                else: out.append(g)
            return out
        def cost(P):
            return sum(41+sum(4+len(x) for w in (g if len(g)==1 else g[1:]) for x in w) for g in P)
        def nbits(P):
            return sum(len(g)==3 for g in P)
        from sparse import SparsePair
        def estimate(a,b):
            C['rectangles']+=(len(a)+1)*(len(b)+1)
            index=SparsePair(a,b,header=41,token_cost=lambda x:len(x)+4,work=C)
            plan=index.stages(0)
            assert _emit(plan,())==a and _emit(plan,(0,))==b
            value=cost(plan)
            assert 2*value==index.twice()
            return value
        p=[]
        q=[]
        j=0
        for g in groups:
            if len(g)==1:p.append(g);q.append(g)
            else:
                p.append((j,*g))
                q.append((j%3,*g))
                j+=1
        independent=compile_once(pack(p),41,token_cost=lambda x:4+len(x)).plan
        assert independent is not None
        lower=estimate(a,b)
        best=lower
        for mask in range(1,1<<(min(j,3)-1)):
            l={i for i in range(3) if (mask>>i)&1}
            best=max(best,estimate(_emit(q,l),_emit(q,set(range(3))-l)))
        value=cost(independent)
        assert lower<=value
        for i in range(j):
            assert _emit(p,(i,))!=a
        vals=[lower]
        for price in (41,20):
            index=SparsePair(a,b,header=41,discount=price,token_cost=lambda x:len(x)+4,work=C)
            val=index.twice()//2+j*price
            assert val<=value
            vals.append(val)
        C.update(cases=1,lower=lower,upper=value,full=vals[1],half=vals[2],best=max(vals),
                 exact_any=max(vals)==value,exact_41=vals[1]==value,exact_20=vals[2]==value,
                 proved=lower==value,assignments=1<<j,
                 certified_assignments=(1<<j) if max(vals)==value else 0)
        if max(vals)!=value:print(C['cases'],j,value,vals,flush=True)
        assert C['nodes']<8000000
print(C)
