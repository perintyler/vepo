from split461 import *
from types import SimpleNamespace
L=Work()
rng=Random(461)
n=7
for case in range(12):
    R=[]
    for _ in range(4):
        row=[]
        m=127
        while m:
            q=rng.randint(1,127)&m or m&-m
            m^=q
            row.append((q,{x:tuple(rng.randrange(2) for _ in range(3)) for x in subsets(q)}))
        R.append(row)
    S=scorer(SimpleNamespace(n=4),R,L)
    def val(i,x):
        return tuple(map(sum,zip(*(tab[x&m] for m,tab in R[i]))))
    for y in subsets(127):
        states=[set() for _ in R]
        pairs=set()
        for x in subsets(127^y):
            z=tuple(tuple(sub(val(i,x|s),val(i,x)) for s in subsets(y)) for i in range(4))
            for st,c in zip(states,z):st.add(c)
            pairs.add(z[:2])
        counts=S(y)[3]
        assert tuple(map(len,states))==counts and len(pairs)<=counts[0]*counts[1]
print(12*128,dict(L))
