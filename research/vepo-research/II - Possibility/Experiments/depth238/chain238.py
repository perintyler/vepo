from wires238 import *

def chain(n):
    d=2*(n-1)
    g=Groups(list(range(d)),[(-i,i+1)for i in range(1,d)])
    A=[list(r)for r in zip(*[(-2,2,0)if i%2==0 else (0,-2,2)for i in g.ids])]
    return g,[1]*d,A,1

def oracle(g,s,A,k,n,w):
    I=[x for x in range(1<<len(s))if all(not g.pred[b]&~x for b in bits(x))]
    assert len(I)<=16
    dist={(x,y):changes(s,x,y)*k for x in I for y in I}
    R={x:{x:dot(A[0],x)}for x in I}
    for row in A[1:]:
        w.charge('cost',len(I)**3)
        R={x:{y:dot(row,y)+max(v-dist[z,y]for z,v in D.items())for y in I}for x,D in R.items()}
    D=dict.fromkeys(I,0)
    for _ in range(n):
        for row in A:
            w.charge('cost',len(I)**2)
            D={y:dot(row,y)+max(v-dist[x,y]for x,v in D.items())for y in I}
    w.charge('cost',2*len(I)**3+len(I)**2)
    left={z:max(v-dist[y,z]for row in R.values()for y,v in row.items())for z in I}
    right={z:max(v-dist[z,x]for x,row in R.items()for v in row.values())for z in I}
    const=max(left[x]+(n-2)*v-(n-3)*dist[x,y]+right[y]for x,row in R.items()for y,v in row.items())
    return max(D.values()),const

w=Work()
for n in [4,5,6,7,8,10]:
    g,s,A,k=chain(n)
    f=Flow()
    best,p=cut(g,s,A*n,k,f)
    u,*_=quotient(g,s,A,k,n,f)
    assert best==len(s)>u
    assert len(set(zip(p[::3],p[1::3],p[2::3])))==n
    # Phase 2 of each period has a forced odd bit separating it from all earlier periods.
    def sign(i,t):return 1 if (t-1)%3==i%2 else -1
    def closure(seed):
        todo=list(seed);seen=set()
        while todo:
            i,t=todo.pop()
            if (i,t)in seen:continue
            seen.add((i,t))
            if t<3*n and sign(i,t)>0:todo.append((i,t+1))
            if t>1 and sign(i,t-1)<0:todo.append((i,t-1))
            if i+1<len(s):todo.append((i+1,t))
        return seen
    forced=closure([(0,3*n)])
    assert all(t>1 for i,t in forced)
    for j in range(1,n):
        i=2*j-2
        assert all((i,3*h-1)in forced for h in range(n-j+1,n+1))
        assert all(any(t==1 for b,t in closure([(i,3*h-1)]))for h in range(1,n-j+1))
    if n<=8:assert oracle(g,s,A,k,n,w)==(best,u)
    print(n,best,u,f.arc_visits)
print('zigzag',oracle(*zigzag(3),4,w),w)
