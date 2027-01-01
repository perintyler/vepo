from itertools import product
from collections import Counter
def deck(s,d):
    c=Counter({'':1})
    for x in s:
        c.update({w+x:n for w,n in c.items() if len(w)<d})
    return tuple(sorted(c.items()))
for n in range(1,12):
    keys={}
    pairs=[]
    for w in product('ab',repeat=n):
        s=''.join(w)
        d=deck(s,3)
        if d in keys:
            pairs.append((keys[d],s))
        keys[d]=s
    print(n,len(keys),len(pairs),pairs[:3])
