from reach246 import *
from random import Random
def groups(X):
    G=set(X)
    parts=set()
    while G:
        x=min(G);G.remove(x)
        todo=[x]
        comp={x}
        while todo:
            y=todo.pop()
            adj={z for z in G if sum(a!=b for a,b in zip(y,z))==1}
            todo.extend(adj)
            G-=adj;comp|=adj
        parts.add(frozenset(comp))
    return parts
rng=Random(246)
w=Work()
def test(n,k,B):
    S,A=make([list(range(k))]*n,B)
    good={x for x in product(range(k),repeat=n)if not violation(x,B)}
    full=groups(good)
    boxes=cert=0
    for Q in partition(S,A,w):
        H={x for x in good if inside(x,Q)}
        if not H:continue
        boxes+=1
        G=groups(H)
        assert G<=full
        full-=G
        R,steps=fold(Q,A,w)
        E={x for x in H if inside(x,R)}
        assert len(groups(E))==len(G)
        for x in H:
            y=list(x)
            for i,a,b in steps:
                if y[i]==a:
                    y[i]=b;assert tuple(y)in H
            assert tuple(y)in E
        if all(m.bit_count()==1 for m in R):
            assert len(G)==1
            cert+=1
    assert not full
    return len(good),len(groups(good)),boxes,cert
for n in (2,3):
    print('colors',n,test(n,3,[((i,1<<a),(j,1<<a))for i,j in combinations(range(n),2)for a in range(3)]))
n=4
print('matching',test(2*n,2,[((i,1),(i+n,2))for i in range(n)]+[((i,2),(i+n,1))for i in range(n)]))
print('independent',test(4,3,[]))
out=[]
for _ in range(120):
    n,k=rng.randint(2,5),rng.randint(2,3)
    B=[((i,1<<a),(j,1<<b))for i,j in combinations(range(n),2)for a,b in product(range(k),repeat=2)if rng.randrange(4)==0]
    out.append(test(n,k,B))
print(list(map(sum,zip(*out))),w)
