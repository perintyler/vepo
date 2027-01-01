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
        from basis import learn_once
        from once import _emit
        from linked import linked_difference
        from itertools import combinations
        from random import Random
        p=[]
        names=[]
        for g in groups:
            if len(g)==1:p.append(g)
            else:
                p.append((len(names),*g))
                names.append(len(names))
        Random(822+C['cases']).shuffle(names)
        def call(on):
            v=_emit(p,on)
            C['returned_bytes']+=sum(map(len,v))
            return v
        w=Counter()
        q=learn_once(names,call,work=w)
        assert linked_difference(p,q) is None
        base=frozenset(i for i,u,v in (g for g in p if len(g)>1) if len(u)>len(v))
        queries={frozenset(),base}
        for i in names:queries.update([frozenset([i]),base^{i}])
        from once import _window,_schedule
        W=_emit(p,base)
        singles={i:_emit(p,base^{i}) for i in names}
        windows={i:_window(W,v) for i,v in singles.items() if W!=v}
        for i,j in combinations(windows,2):
            f=_schedule(W,singles,windows,(i,j))
            g=_schedule(W,singles,windows,(j,i))
            if f is not None and g is not None and _emit(f,(i,j))!=_emit(g,(i,j)):
                queries.add(base^{i,j})
        C.update(w)
        C.update(cases=1,assignments=2**len(names),all_pairs=len(queries),
                 pair_bytes=sum(sum(map(len,_emit(p,on))) for on in queries),
                 fewer=w['queries']<len(queries),more=w['queries']>len(queries))
print(C)
