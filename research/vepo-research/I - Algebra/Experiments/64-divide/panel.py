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

from large import trial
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
        picks=[]
        def suffix(x,y):
            return len(x)<=len(y) and y[len(y)-len(x):]==x
        for (x,y),mark in gaps(a,b,earliest(a,b)):
            if x==y:
                continue
            assert not set(x)&set(y)
            isolated=not suffix(x,y) and not suffix(y,x)
            assert isolated==bool(x and y)
            assert isolated==(not suffix(x+mark,y+mark) and not suffix(y+mark,x+mark))
            assert isolated==(not suffix(x[::-1],y[::-1]) and not suffix(y[::-1],x[::-1]))
            C['gaps']+=1
            C['isolated']+=isolated
            picks.append(isolated)
        C.update(cases=1,first=int(picks[0]),last=int(picks[-1]),all_isolated=int(all(picks)),
                 some_isolated=int(any(picks)))
print(C)
