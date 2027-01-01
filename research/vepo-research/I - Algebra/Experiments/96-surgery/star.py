from surgery import compile_index
from choose import Choices
from collections import Counter
n=48
p=[(1,)]
q=[(i,0,1) for i in range(n)]
g=Choices()
t=g.weight(range(n),1,1)
w=Counter()
index=compile_index(p,q,g,t,dict.fromkeys(range(n),0),work=w)
m=index.monitor([0]*(n+1),work=w)
for j in range(1000):
    old=w['comparisons']
    result=m.replace(0,1-j%2)
    assert result==((0,{0}) if j%2==0 else None)
    assert w['comparisons']-old<=2
print(w)
