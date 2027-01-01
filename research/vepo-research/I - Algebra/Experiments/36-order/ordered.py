from start import load
from row_hint import certify
from proof_waves import compile_waves

g,plans,obs=load()
required=[{next(iter(c)) for i,c in obs if i==t and len(c)==1} for t in plans]
for t,rows in zip(plans,required,strict=True):
    for v in rows:
        assert certify({x:ps for x,ps in g.items() if x!=v},t,(1,1)) is None
lower=min((max(len(set().union(*required[:j])),len(set().union(*required[j:]))),j)
          for j in range(1,len(plans)))
best=compile_waves([p for p,_ in plans.values()],lower[0])
assert lower[0]==166 and len(best)==2
print('mandatory tests',sum(map(len,required)),'bound and cut',lower,'achieved',best)
