from repeat235 import *
from atomic_groups import Groups
rng=Random(236)
w=Work()
def simulate(I,D,R):
    U=[0]*len(I)
    V=[]
    for _ in range(5):
        for a in R:
            U=[y+max(x-c for x,c in zip(U,L))for y,L in zip(a,D)]
        V.append(max(U))
    return V
done=0
for i in range(20000):
    d=rng.randint(2,5)
    s=[rng.randint(1,4)for _ in range(d)]
    rules=[(-j-1,rng.randrange(j)+1)for j in range(1,d)]
    rules=[(-b,-a)if rng.randrange(2)else (a,b)for a,b in rules]
    g=Groups(list(range(d)),rules)
    I=[x for x in range(1<<d)if all(not g.pred[b]&~x for b in bits(x))]
    if len(I)>16:continue
    A=[[rng.randint(-10,10) for j in range(d)]for _ in range(rng.randint(2,6))]
    k=rng.randint(1,5)
    R=[[dot(a,x)for x in I]for a in A]
    D=[[k*changes(s,x,y)for x in I]for y in I]
    count=len(I)**2*5*len(A)
    if w['steps']+count>40000000:break
    w.charge('steps',count)
    V=simulate(I,D,R)
    done+=1
    if len(set(b-a for a,b in zip(V,V[1:])))>1:
        v,p,pi=cycle(g,s,A,k,Flow())
        assert V==[cut(g,s,A*j,k,Flow())[0]for j in range(1,6)]
        print('counterexample',g.rules,s,A,k,V,v,p,pi)
        w['hits']+=1
        if w['hits']==12:break
print(done,w)
