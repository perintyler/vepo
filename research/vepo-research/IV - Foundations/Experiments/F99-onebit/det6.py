from itertools import combinations
F=set(range(6))
A={0,1,2}
T=[set(t) for t in combinations(F,3)]
R=[s for s in T if len(s&A)==2]
for I in combinations(range(9),3):
    B=[A]+[F-s if i in I else s for i,s in enumerate(R)]
    if all(sum(len(t&s)==k for s in B)<=6 for t in T for k in (1,2)):
        print(I,sorted(R[i] for i in I))
        break
else:print('none')
