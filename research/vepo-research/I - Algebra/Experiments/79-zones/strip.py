from random import Random
from collections import Counter
from itertools import product
r=Random(790)
counts=Counter()
def shuffle(x,y,z):
    states={(0,0,-1):0}
    for c in z:
        nxt={}
        for (i,j,b),v in states.items():
            for u,w,t in [(0,x,i),(1,y,j)]:
                if t<len(w) and w[t]==c:
                    s=i+(u==0),j+(u==1),u
                    nxt[s]=min(nxt.get(s,9999),v+(b!=u))
        states=nxt
    return min(states.values(),default=9999)
ws=[''.join(w) for n in range(4) for w in product('ab',repeat=n)]
for _ in range(100000):
    p=[(i%2,*r.choices(ws,k=2)) for i in range(r.randint(3,6))]
    words=[''.join(g[1+((m>>g[0])&1)] for g in p) for m in range(4)]
    b=min(range(4),key=lambda i:len(words[i]))
    s=words[b]
    if not s or not all(t.startswith(s) and (t==s or len(t)>len(s)) for t in words):continue
    x,y,z=[words[b^i][len(s):] for i in [1,2,3]]
    if not x or not y:continue
    counts['tested']+=1
    if shuffle(x,y,z)>len(p):
        print(p,words,b,s,x,y,z,shuffle(x,y,z))
        break
print(counts)
