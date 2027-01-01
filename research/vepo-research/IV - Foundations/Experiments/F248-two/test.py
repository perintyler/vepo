from itertools import permutations,product
from collections import Counter
orders=[w for w in permutations("abcdtu") if w.index('t')<w.index('u')]
count=0
def tick(n):
    global count
    assert count+n<=600000
    count+=n
def middle(w,triple):
    a,b,c=map(w.index,triple)
    return min(a,c)<b<max(a,c)
def direct(triples,printout=False):
    tick(len(orders))
    left={w for w in orders if all(middle(w,r) for r in triples)}
    components=[]
    while left:
        todo=[min(left)]
        left.remove(todo[0])
        for w in todo:
            for i in range(5):
                v=w[:i]+(w[i+1],w[i])+w[i+2:]
                if v in left:left.remove(v);todo.append(v)
        components.append((''.join(todo[0]),len(todo)))
    if printout:print(triples,components)
    return len(components)
assert direct(['bat','cdt','dau','cbu'],True)==5
print('review count',direct(['bat','cdt','cbu','adu'],True))
def options(a,b,t):return [a+b+t,b+a+t,a+t+b]
freq=Counter(direct(t) for t in product(*(options(*s) for s in ['abt','cdt','adu','bcu'])))
print('cycle',sorted(freq.items()))
P=[1,2,3]
for k in range(3,1001):P.append(P[-1]+P[-3])
C={4:5}
for k in range(6,1001,2):C[k]=P[k-3]+3*P[k-5]
# partition by choosing one of three consecutive vertices or none
for k in range(1,17):
    for cycle in (False,True):
        if cycle and (k%2 or k<4):continue
        tick(1<<k)
        total=0
        for x in range(1<<k):
            y=x|(x<<k) if cycle else x
            total+=not (y&((y<<1)|(y<<2)))
        assert total==(C[k] if cycle else P[k])
B=[1]
for n in range(1,1001):
    B.append(max([B[n-1],*(P[k-1]*B[n-k] for k in range(2,n+1)),
                  *(C[k]*B[n-k] for k in range(4,n+1,2))]))
    assert B[n]**4<=5**n
print('packing',B[:21])
print('checks',count)
