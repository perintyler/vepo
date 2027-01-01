from pins import Edit, optimize
from random import Random
from itertools import product
rng=Random(17)
n=0
for text in [b'a',b'aaaa',b'abcaa',b'aabbaba']:
    for _ in range(350):
        edits=[]
        at=0
        while at<=len(text):
            p=rng.randint(at,len(text))
            size=rng.randint(0,min(2,len(text)-p))
            pos=tuple(q for q in range(len(text)+1) if text.startswith(text[p:p+size],q))
            edits.append(Edit(text[p:p+size],b'X',p,pos))
            at=p+size+1
        forced=[]
        for i,e in enumerate(edits):
            lo=edits[i-1].intended+len(edits[i-1].old) if i else -1
            hi=edits[i+1].intended if i+1<len(edits) else len(text)+1
            if any(lo<q and q+len(e.old)<hi and q!=e.intended for q in e.starts):
                forced.append(i)
        value,pins=optimize(text,edits,identities=True)
        assert tuple(forced)==pins
        n+=1
print('forced sets',n)
