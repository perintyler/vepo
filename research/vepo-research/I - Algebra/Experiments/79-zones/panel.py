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
        from zones import optimize_zones
        from split import optimize_linked
        mid=len(groups)//3
        def region(i,gs):
            return (i,sum((g[0] for g in gs),()),sum((g[-1] for g in gs),()))
        p=[region(0,groups[:mid]),region(1,groups[mid:2*mid]),region(2,groups[2*mid:])]
        w=Counter()
        q=optimize_zones(p,41,token_cost=lambda t:4+len(t),work=w)
        assert all(_emit(p,s)==_emit(q,s) for s in [[i for i in range(3) if m>>i&1] for m in range(8)])
        assert _emit(q,())==a and _emit(q,(0,1,2))==b
        C.update(cases=1,original=cost(p),final=cost(q),reads=nbits(q),
                 original_reads=3,cuts=w['cuts'],visits=w['visits'],matches=w['matches'],
                 wins=cost(q)<cost(p),more_reads=nbits(q)>3)
        full=Counter()
        try:
            opt=optimize_linked(p,41,token_cost=lambda t:4+len(t),work=full,strategy='complement',max_states=10000)
            assert cost(opt)==cost(q)
            C['verified']+=1
        except OverflowError:
            C['abstain']+=1
        C.update(dense=full['cells'],expanded=full['expanded'])
        assert C['dense']<8000000 and C['visits']<8000000
print(C)
