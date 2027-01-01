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
        from certify import certify_once
        from linked import linked_difference
        P=[]
        i=0
        for g in groups:
            if len(g)==1:P.append(g)
            else:
                P.append((i,*g))
                i+=1
        q=certify_once(P,41,token_cost=lambda t:4+len(t),work=C)
        assert q.optimal and q.cost==cost(q.plan)
        assert linked_difference(pack(P),q.plan,work=C) is None
        C.update(cases=1,assignments=2**i,initial=cost(pack(P)),final=q.cost)
print(C)
