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
        rewritten=[tuple(sorted(g,reverse=True)) for g in frame_binary(groups,41,token_cost=lambda x:4+len(x))]
        P,Q=map(branch_map,(groups,rewritten))
        mapping=P.transport(Q)
        assert P.accepts(Q,mapping)
        n=len(mapping)
        C.update(cases=1,bits=n,flips=sum(f for j,f in mapping),moved=sum(j!=i for i,(j,f) in enumerate(mapping)),
                 ambiguous=n-len({r for r,a in P.roles}),mass=2**n,
                 identity=P.accepts(Q,[(i,0) for i in range(n)]))
        if C['assignments']+2**n<=300000:
            xs=product((0,1),repeat=n)
            C['exhaust']+=1
        else:
            xs=[(0,)*n,(1,)*n]
            C['oversize']+=1
        for x in xs:
            y=[0]*n
            for bit,(j,f) in zip(x,mapping):
                y[j]=bit^f
            assert spell(groups,x)==spell(rewritten,y)
            C['assignments']+=1
            assert C['assignments']<=300000
print(C)
