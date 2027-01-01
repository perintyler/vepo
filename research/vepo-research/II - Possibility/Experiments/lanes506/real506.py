from controls506 import *
pairs,stable,v=recover()
i=124
base,w,u=scalar(pairs,stable,v)
assert sum(map(min,base.values()))==Fraction(235302427,1024)
cond=[]
for q in range(2):
    rows,w1,u1=scalar(*restrict(pairs,stable,v,i,q))
    assert rows.keys()==base.keys()
    print('conditional',q,sum(map(min,rows.values())),dict(w1),dict(u1))
    cond.append(rows)
gain=0
tails=0
for n,r in base.items():
    a,b=[z[n] for z in cond]
    gain+=min(r)-(min(a)+min(b))/2
    tails+=min(r)-min(x+y for x,y in zip(a,b))/2
print('replay',gain,tails,dict(w),dict(u))
assert gain==Fraction(6657,128)
a,b=map(read_snapshot,REFS)
flags=[p for p in sorted(a.keys()|b.keys()) if a.get(p)!=b.get(p)]
assert len(flags)==151
print('flag',i,flags[i])
