from opt import optimize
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

def measure(a,b,chain):
    choices=0
    weights=Counter({0:1})
    for (x,y),marker in gaps(a,b,chain):
        if x!=y:
            choices+=1
            shift=sum(map(len,x))-sum(map(len,y))
            weights.update({z+shift:w for z,w in weights.items()})
        if len(weights)>3000:
            raise AssertionError('weight cap')
    return choices,weights[0]

ids,_,regular,_,source=load()
print(ids[-1],source)
C=Counter()
Q=Counter()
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
        value,chosen=optimum(a,b,C)
        base=earliest(a,b)
        patience=list(matches(a,b))
        assert len(base)==value[0]
        g,h=measure(a,b,chosen)
        p,q=measure(a,b,base)
        u,v=measure(a,b,patience)
        assert value[1]==g and g>=p
        best,chain=optimize(a,b,Q,width=len)
        Q['tokens']+=len(a)+len(b)
        assert Q['cells']<475000 and Q['tokens']<1900000
        assert best==measure(a,b,chain)[1] and best>=max(h,q) and len(chain)==value[0]
        Q['balanced_gain']+=best>h
        Q['one']+=best==1
        if best>h:
            print('better',len(a),len(b),h,q,best)
        C.update(cases=1,optimized=g,initial=p,patience=u,gains=int(g>p),balanced_up=int(h>q),
                 balanced_down=int(h<q),disagree=int(chosen!=base),unrestricted_up=int(g>u))
        C['peak']=max(C['peak'],g-p)
        for chain in [base,chosen]:
            for bit in [0,1]:
                text=sum((pair[bit]+marker for pair,marker in gaps(a,b,chain)),())
                assert text==(a,b)[bit]
                assert decode(a,b,chain,text)==(bit,)*measure(a,b,chain)[0]
        if g>p or h!=q:
            print(len(a),len(b),value,p,h,q,u,v)
print(C)

print(Q)
