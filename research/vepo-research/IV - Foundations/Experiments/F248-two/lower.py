from itertools import permutations
for names,triples,expected in [('abtu',['bat'],2),('abctu',['abt','cbu'],3)]:
    def mid(w,rule):
        x,y,z=map(w.index,rule)
        return min(x,z)<y<max(x,z)
    valid={w for w in permutations(names) if w.index('t')<w.index('u') and all(mid(w,x) for x in triples)}
    groups=0
    while valid:
        todo=[valid.pop()]
        groups+=1
        for w in todo:
            for j in range(len(w)-1):
                z=w[:j]+(w[j+1],w[j])+w[j+2:]
                if z in valid:valid.remove(z);todo.append(z)
    assert groups==expected
    print(names,groups)
def best(n):
    v=1
    if n%2 and n>=3:v*=3;n-=3
    if n%4==2:v*=2;n-=2
    return v*5**(n//4)
p=[1,2,3]
for k in range(3,1001):p.append(p[-1]+p[-3])
for k in range(1,1001):
    assert p[k]<=best(k+1)
    if k>=6 and k%2==0:assert p[k-3]+3*p[k-5]<=best(k)
print([best(k) for k in range(21)])
