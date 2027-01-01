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
from binary_normal import normalize_binary
from hashlib import sha256

def encode(plan,d):
    out=[]
    for menu in plan:
        payload=bytes([len(menu)])+b''.join(len(w).to_bytes(8,'little')+b''.join(len(x).to_bytes(4,'little')+x for x in w) for w in menu)
        if d:
            out.append(sha256(payload).digest())
        out.append(payload)
    return b''.join(out)

def pack(norm):
    tmp=[]
    result=[]
    for g in norm:
        if len(g)==1:
            tmp.extend(next(iter(g)))
        else:
            if tmp:
                result.append((tuple(tmp),))
                tmp=[]
            result.append(tuple(g))
    if tmp:
        result.append((tuple(tmp),))
    return result

def compare(groups,d,c):
    norm=normalize_binary(groups)
    simple=pack(norm)
    best=frame_binary(groups,9+32*d,token_cost=lambda x:4+len(x),work=c)
    assert normalize_binary(best)==norm
    orig,coalesced,cost=[len(encode(p,d)) for p in (groups,simple,best)]
    assert cost<=min(orig,coalesced)
    c.update(cases=1,original=orig,packed=coalesced,best=cost,beats_orig=cost<orig,
             beats_packed=cost<coalesced,orig_count=len(groups),packed_count=len(simple),count=len(best))

ids,_,regular,_,source=load()
print(ids[-1],source)
C=Counter()
D=[Counter(),Counter()]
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
        C['cases']+=1
        for d in (0,1):
            compare(groups,d,D[d])
print(C)
print(*D,sep='\n')
for groups in [ [((),(b'a',))]*1024+[((b'a',)*1024,)],
                [((b'b',),(b'c',)),((b'a',),)]*1024 ]:
    work=Counter()
    compare(groups,1,work)
    print(work)
