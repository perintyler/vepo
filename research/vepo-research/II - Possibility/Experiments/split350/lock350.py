from inspect350 import *
from splice341 import Solver,hybrid,encode
a,b,V,C,rep,R,L=next(row for row in records()if row[0]==16)
k=3
U={1099,1105,1106,1238,1242}
with Solver()as s:
    s.add(encode(set(L),R,L,U,k+1))
    status=s.check()
    print(status,s.used,s.size)
    if status=='sat':
        X,Y=s.values(set(L),U)
        states=[{i for i in rep if rep[i]in S}for S in (X,Y)]
        print("forced",verify(V,C,*states),len(X^Y))
        print("models",*(hex(sum(1<<i for i in S))for S in states))
