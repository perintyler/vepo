from git_line_order import load,lines
from discover import discover
from collections import Counter
def trie(X):
    T=[{}]
    finals={}
    for w in X:
        i=0
        for t in w:
            if t not in T[i]:
                T[i][t]=len(T)
                T.append({})
            i=T[i][t]
        finals[i]=1
    return [[(a,j,1) for a,j in row.items()] for row in T],{0:1},finals

ids,_,regular,_,source=load()
print(ids[-1],source)
c=Counter()
w=Counter()
for path,versions in sorted(regular.items()):
    for block in zip(versions,versions[1:],versions[2:],versions[3:]):
        inputs=[s for _,s in block]
        if not all(inputs) or max(map(len,inputs))>10000 or len(set(inputs))<4:
            continue
        n=sum(map(len,inputs))
        if c['bytes']+n>2000000:
            continue
        c['bytes']+=n
        words=tuple(tuple(lines(s)) for s in inputs)
        if max(map(len,words))>160:
            continue
        verdict=discover(*trie(words),work=w)
        c.update(cases=1,found=int(verdict is not None))
print(c,w)
