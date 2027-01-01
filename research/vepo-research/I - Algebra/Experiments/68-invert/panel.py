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

from hidden import hide,graph
from factor_graph import factor_binary
from math import prod
from binary_normal import normalize_binary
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
        rows,v,b=hide(*graph(groups))
        form=factor_binary(rows,v,b,work=C)
        assert form==normalize_binary(groups)
        C.update(cases=1,states=len(rows),edges=sum(map(len,rows)),mass=prod(map(len,groups)))
        C['peak']=max(C['peak'],prod(map(len,groups)))
print(C)
from math import comb
for n in (32,64,128):
    rows=[[('a',i+1,1)] for i in range(n)]+[[]]
    f={i:comb(n,i) for i in range(n+1)}
    work=Counter()
    assert factor_binary(rows,{0:1},f,work=work)==normalize_binary([('','a')]*n)
    f[n//2]+=1
    f[n//2+1]-=1
    assert factor_binary(rows,{0:1},f,work=work) is None
    print(n,work)
    C.update(work)
keys='steps pull_edges pull_rows products end_edges hist_edges hist_subtractions repeat_edges row_labels'.split()
print('sum',sum(C[k] for k in keys))
assert sum(C[k] for k in keys)<10000000
