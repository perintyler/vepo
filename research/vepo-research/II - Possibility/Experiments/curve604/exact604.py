from functools import reduce
from curve604 import *
s=Scalar(Diagram(0),{},0,Work())
dag=Diagram(2)
s=Scalar(dag,{dag.literal(1):1,dag.literal(2):3,dag.cube(3,3):2},0,Work())
w=Work()
assert curve(s,[1,2],w)[0]==[0,1,2,3]
assert probe(s,[1,2],Fraction(2),w)[1]==2
rng=Random(604)
for trial in range(100):
    d=Diagram(6)
    Q={d.cube(x,x):rng.randint(1,9) for x in rng.sample(range(1,64),18)}
    W=[rng.randint(1,4) for i in range(6)]
    s=Scalar(d,Q,0,Work())
    T,H=curve(s,W,w)
    L=[(*line(s,W,z),z,0) for z in range(64)]
    assert envelope(L)[0]==T
    certified(s,W,T,H,w)
    for i,t in enumerate(T):
        interior=(t+T[i+1])/2 if i+1<len(T) else t+1
        for q in [t,interior]:
            if not q:continue
            r,c,z,m=probe(s,W,q,w)
            costs=[a*q.denominator+b*q.numerator for a,b,_,_ in L]
            best=[j for j,v in enumerate(costs) if v==min(costs)]
            w.charge('cases',1)
            assert z in best and len(best)==c and r==min(costs)
            assert m==reduce(int.__or__,[z^j for j in best])
print('tiny',dict(w))
