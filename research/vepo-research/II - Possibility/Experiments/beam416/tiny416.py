from track416 import *
from itertools import permutations
L=Lim()
Y=[7,0]
best=conv([20,16,5,0],Y,L)
assert best==[27,20,12,5,0]
print("Sol",grid([20,18,5,0],Y,best,L)[0],grid([20,16,8,0],Y,best,L)[0])
r=Random(416)
for _ in range(20):
    a=set(r.sample(range(7),3))
    b=set(r.sample(range(7),3))
    words=[b'x'+bytes([65+i]) for i in range(7)]
    t=Table(2,{words[i] for i in a},{words[i] for i in b},Counter({x:r.randrange(1,10) for x in words}),L)
    old=sum(t.index[words[i]] for i in a)
    c=option(t,old,(0,0),L)
    oracle=min(max(v-z for v,z in zip(pathcost(t,old,q),c)) for q in permutations(onebits(t.opt)))
    for rev in (False,True):
        assert beam(t,old,c,64,rev,L)[0]==oracle
print("tiny",dict(L))
