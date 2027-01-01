from anchors import *
from itertools import product,combinations
from collections import Counter
from git_line_order import lines,matches
from math import prod
C=Counter()

def check(a,b,chain,decode_greedy):
    site=list(gaps(a,b,chain))
    choices=[list(dict.fromkeys(pair)) for pair,m in site]
    texts=set()
    for vec in product(*choices):
        data=sum((x+m for x,(pair,m) in zip(vec,site)),())
        if decode_greedy:
            assert decode(a,b,chain,data)==tuple(pair.index(x) for x,(pair,m) in zip(vec,site) if pair[0]!=pair[1])
        texts.add(data)
        C['vectors']+=1
    return frozenset(texts),prod(map(len,choices))

def earliest(a,word):
    start=0
    for t in word:
        j=a.index(t,start)
        yield j
        start=j+1

def solutions(a,b):
    for k in reversed(range(min(len(a),len(b))+1)):
        exists=False
        for i in combinations(range(len(a)),k):
            word=tuple(a[p] for p in i)
            for j in combinations(range(len(b)),k):
                if word==tuple(b[p] for p in j):
                    exists=True
                    yield word,i,j
        if exists:
            break

tokens=[x for k in range(6) for x in product([b'a\n',b'b\n'],repeat=k)]
for a,b in product(tokens,repeat=2):
    best=(0,0)
    variants=set()
    for word,i,j in solutions(a,b):
        greedy=(i==tuple(earliest(a,word)) and j==tuple(earliest(b,word)))
        texts,count=check(a,b,list(zip(i,j)),greedy)
        C['alignments']+=1
        if count!=len(texts):
            assert not greedy
            C['collisions']+=1
        if greedy:
            best=max(best,(len(word),count.bit_length()-1))
            variants.add(texts)
    value,choice=optimum(a,b,C)
    assert value==best
    assert check(a,b,choice,True)[0] in variants
    t,size=check(a,b,list(matches(a,b)),False)
    assert len(t)==size
    C['pairs_tested']+=1
    C['vary']+=len(variants)>1
print('binary',C,flush=True)
for n in range(1,7):
    for flags in product([0,1],repeat=n):
        a=tuple(t for x in flags for t in ((1,0) if x else (0,)))
        b=(0,)*(2*n)
        chain=list(zip([i for i,t in enumerate(a) if t==0],range(1,2*n,2)))
        texts,count=check(a,b,chain,False)
        expected={tuple(t for w in xs for t in w)[::-1] for xs in product(*[
                  ((0,0),(0,1)) if f else ((0,),(0,0)) for f in flags[::-1]])}
        assert texts==expected
        C['reduction']+=1
        C['ambiguous']+=len(texts)<count
for a,b in product([b'',b'\n',b'a',b'a\n',b'a\na',b'\na\n',b'a\r\n',b'\n\n',b'a\nb\na'],repeat=2):
    aa,bb=map(lambda s:tuple(lines(s)),(a,b))
    value,chain=optimum(aa,bb,C)
    for ch in [chain,list(matches(aa,bb))]:
        texts,count=check(aa,bb,ch,ch==chain)
        for t in texts:
            assert tuple(lines(b''.join(t)))==t
        assert len(texts)==count
    C['line']+=1
assert C['pairs']+C['alignments']+C['vectors']<=500000
print('total',C)
