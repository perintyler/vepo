from occupancy import cover,F
from itertools import combinations_with_replacement as pairs
count=cells=0
best={}
for p in pairs(range(9),4):
    if sum(p)!=8: continue
    tag='uniform' if min(p)==2 else 'other'
    pop=[0]*15+[1]
    for a in range(9):
        b=8-a
        scale=12**b
        pay=[[int(scale*cover(s.bit_count(),u.bit_count(),b)) if not u&~s else 0 for u in range(16)] for s in range(1,16)]
        cells+=240
        for i,j in pairs(range(15),2):
            count+=1
            cells+=16
            assert count<=100000 and cells<=5000000
            v=F(sum(n*max(x,y) for n,x,y in zip(pop,pay[i],pay[j])),8**a*scale)
            best[tag]=max(best.get(tag,(F(-1),)),(v,p,a,i+1,j+1))
        nex=[0]*16
        for u,n in enumerate(pop):
            for i,v in enumerate(p): nex[u&~(1<<i)]+=n*v
        cells+=64
        pop=nex
        assert sum(pop)==8**(a+1)
print(best,count,cells)
