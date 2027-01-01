from block import game
from functools import cache
from random import Random
from itertools import product
r=Random(6001)
states=0
valid=0
for trial in range(150):
    n=r.randint(1,4)
    sizes=[r.randint(1,2) for i in range(n)]
    F=r.randint(1,2)
    needs=[tuple(r.randint(0,k) for k in sizes) for j in range(8)]
    if any(all(not x for x in row) for row in needs): continue
    def finish(good,cap):
        return min([sum(max(0,x-y) for x,y in zip(row,good)) for row in needs if all(x<=z for x,z in zip(row,cap))]+[100])
    if any(finish([0]*n,[k-b for k,b in zip(sizes,bad)])>=100 for bad in product(*(range(k+1) for k in sizes)) if sum(bad)<=F): continue
    def terminal(s,f):
        good=[k-(v<0) if v else 0 for k,v in zip(sizes,s)]
        cap=[k-int(v<0 or v==0 and f>0) for k,v in zip(sizes,s)]
        return finish(good,cap)
    @cache
    def play(good,bad,full):
        global states
        states+=1
        assert states<=10**6
        if finish(good,good)==0: return 0,0
        best=[100,100]
        for i,k in enumerate(sizes):
            left=k-good[i]-bad[i]
            if not left: continue
            a,b=play(good[:i]+(good[i]+1,)+good[i+1:],bad,full)
            a,b=a+1,b+1
            if sum(bad)<F and (full or left==1):
                u,v=play(good,bad[:i]+(bad[i]+1,)+bad[i+1:],full)
                a,b=max(a,1+u),max(b,v)
            best=[min(best[0],a),min(best[1],b)]
        return tuple(best)
    x=play((0,)*n,(0,)*n,False)
    y=play((0,)*n,(0,)*n,True)
    assert x==game(sizes,F,terminal) and y[0]>=max(x[0],x[1]+F)
    valid+=1
    play.cache_clear()
print('tiny',valid,states)
