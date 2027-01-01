from math import log,log1p,sqrt
from itertools import product
for l in [2,10,100,10**3,10**6,10**10]:
    n=l*l
    z=log1p(-l/n)
    D=-log(l)-(n-1)*z
    B=-log(l)+(n-1)*(log1p(-1/n)-z)
    X=B+(n-1)*(-z)-2*D
    assert X<=log(2)+2*log1p(sqrt(B))
    print(l,D,X,X/log(D))
for d in [2,3,4]:
    obs=[]
    for x in product((0,1),repeat=3*d):
        bits=[sum(x[i*d:(i+1)*d])%2 for i in range(3)]
        if sum(bits)<=1:
            obs.append(x)
    assert len(obs)==2**(3*d-1)
    assert all(sum(x[i] for x in obs)*2==len(obs) for i in range(3*d))
    print('block',d,'uniform marginals',len(obs))
