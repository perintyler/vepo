from collections import Counter
from split import _alignment
from sparse import SparsePair
from once import _emit
from itertools import product
weight={'a':1,'b':3}
words=[w for d in range(6) for w in product('ab',repeat=d)]
C=Counter()
for a,b in product(words,repeat=2):
    for h,t in [(1,0),(2,0)]:
        for proj in (False,True):
            X=SparsePair(a,b,header=h,discount=h-t,token_cost=weight.get,projection=proj,work=C)
            D=_alignment(a,b,weight,h,t,proj)
            for i,row in enumerate(D):
                for j,v in enumerate(row):
                    actual=tuple(X.twice(i,j,m) for m in range(3))
                    assert actual==v,(a,b,i,j,v,actual)
                    C['cells']+=1
            p=X.stages('x')
            assert _emit(p,())==a and _emit(p,('x',))==b
            val=sum((0 if proj else 2*(h+sum(map(weight.get,g[0])))) if len(g)==1 else
                    2*t+(1 if proj else 2)*sum(weight[x] for w in g[1:] for x in w) for g in p)
            assert val==D[0][0][2],(a,b,p,proj,val,D[0][0])
            C['trials']+=1
print(C)
for a in (tuple(range(2048)),('a',)*128):
    c=Counter()
    X=SparsePair(a,a,work=c)
    assert X.twice()==2*(1+len(a))
    print(len(a),c)
