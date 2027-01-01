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
        j=0
        p,q,r=[],[],[]
        for g in groups:
            if len(g)==1:
                p.append(g)
                q.append(g)
                r.append(g)
            else:
                x,y=g
                p.append((j%3,x,y))
                q.extend([(j%3,x,()),(j%3,(),y)])
                r.append((0,x,y))
                j+=1
        from linked import linked_difference
        both=[(0,a,b)]
        assert linked_difference(r,both,work=C) is None
        assert linked_difference(p,q,work=C) is None
        fail=linked_difference(p,both,nearest=True,work=C)
        candidates=list(product(range(2),repeat=max(1,min(j,3))))
        def bad(x):
            return spell(groups,[x[i%3] for i in range(j)])!=(a,b)[x[0]]
        optimum=min((sum(x) for x in candidates if bad(x)),default=None)
        assert (fail is None and optimum is None) or (fail is not None and bad(fail) and sum(fail.values())==optimum)
        C.update(cases=1,same=fail is None,assignments=len(candidates),bits=j,
                 stages=len(groups),repeated=j>3,base_count=2**j)
        assert C['terms']<6000000
print(C)
n=80
p=[(i,'a','b') for i in range(n)]*2
q=[s for i,x,y in p for s in [(i,x,''),(i,'',y)]]
D=Counter()
assert linked_difference(p,q,work=D) is None
print(n,D)
