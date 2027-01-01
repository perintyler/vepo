from pin235 import *
from closure import _cut
from math import gcd,lcm

def components(E):
    rev=[[]for _ in E]
    for x,row in enumerate(E):
        for y,k in row:rev[y].append(x)
    seen=set()
    order=[]
    for x in range(len(E)):
        stack=[x]
        while stack:
            a=stack.pop()
            if a<0:order.append(~a);continue
            if a in seen:continue
            seen.add(a)
            stack.append(~a)
            stack.extend(y for y,k in E[a] if y not in seen)
    taken=set()
    for x in reversed(order):
        if x in taken:continue
        part={x}
        stack=[x]
        while stack:
            a=stack.pop()
            for b in rev[a]:
                if b not in taken and b not in part:
                    stack.append(b)
                    part.add(b)
        taken.update(part)
        yield part

def winds(E):
    result=[]
    for part in components(E):
        x=min(part)
        h={x:0}
        todo=[x]
        v=0
        while todo:
            a=todo.pop()
            for b,k in E[a]:
                if b in part:
                    if b not in h:
                        h[b]=h[a]+k
                        todo.append(b)
                    v=gcd(v,h[a]+k-h[b])
        assert len(h)==len(part)
        if v:result.append(v)
    return sorted(result)

def proof(g,s,A,k):
    d=len(s)
    n=len(A)
    gains=sum(A,[])
    rules=[(-t*d-b.bit_length(),t*d+j.bit_length())for t in range(n)
           for b,m in g.pred.items()for j in bits(m)]
    seam=[]
    if k:
        for t in range(n):
            for i,size in enumerate(s):
                a=t*d+i
                b=((t+1)%n)*d+i
                gains[a]-=k*size
                gains[b]-=k*size
                if not b//d:seam.append(len(gains))
                gains.append(2*k*size)
                rules.extend([(-len(gains),a+1),(-len(gains),b+1)])
    assert len(gains)+len(rules)<80000
    f=Flow()
    v,z,adj,pending=_cut(gains,rules,0,0,f)
    assert not pending
    shift={}
    for i,a in enumerate(seam):
        assert len(adj[a])==3
        b,cap,j=adj[a][2]
        assert b==i and cap>0
        shift[a,2]=1
        shift[b,j]=-1
    E=[[(b,shift.get((a,i),0))for i,(b,c,j)in enumerate(row)if c and b<len(gains)]
       for a,row in enumerate(adj[:-2])]
    numbers=winds(E)
    assert sum(numbers)<=d
    return v,numbers,lcm(*numbers),len(E),sum(map(len,E)),f.arc_visits

if __name__=='__main__':
    for t,kind,g,s,T,h,B,w in traces():
        if kind!='cycle':continue
        h=h[:len(B)]
        old,A=linear(g,T,h,w)
        L,U=signs(g,A)
        G,S,Q,restore,off=fix(g,s,A,L,U)
        for k in [1,1000,100000]:
            v,r,z,*counts=proof(g,s,A,k)
            u,R,Z,*reduced=proof(G,S,Q,k)
            assert v==u+off
            print(t,k,old-v,r,z,counts,R,Z,reduced)
