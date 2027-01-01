from router import *
t=Router('021')
w=Counter()
hist=Counter()
for s in [0,(1<<t.d.n)-1]:
    x=(s&~(FIXED|digit(133)))|ONES
    expected=actual(t,x,w)
    for name in B_NAMES:
        i=t.ids[name]
        j,y=t.route(i,x)
        hist[y]+=1
        assert not (x^t.anchor(j))&expected[i]
assert hist['subset']>0
print(hist,w,t.d.visits)
