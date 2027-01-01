from collections import Counter,deque
from pathlib import Path
from hashlib import sha256
from anchor358 import breadth,Work
from visit_proof import components
from heapq import heappush,heappop
def source():
    raw=(Path(__file__).parent.parent/'hard357'/'main.log').read_bytes()
    assert sha256(raw).hexdigest()=='c9b221f7c700bf9418540a9bd61805f156d7da92758816a80d7cdd6c0fd6f969'
    a,b=raw.split(b'case 2183 global')[1].split(b'models ')[1].splitlines()[0].split()
    return [{i for i in range(1,2184)if int(t,16)>>i&1}for t in [a,b]]
def trial(L,R,X,Y,H,w):
    D=X^Y;U=D|H
    assert len(U)<=14
    G={i:set()for i in D};cause={}
    rows=[]
    for c in R:
        w.charge('rows',len(c))
        if any(abs(x)not in U and (abs(x)in X)==(x>0)for x in c):continue
        p={abs(x)for x in c}
        T=p&U
        assert T
        rows.append((T,{abs(x)for x in c if x<0}&U,p-U))
        if len(T)==2 and T<=D:
            a,=[abs(x)for x in c if abs(x)in D and (abs(x)in X)==(x>0)]
            b,=T-{a}
            G[a].add(b)
            if (a,b)not in cause or len(p-U)<len(cause[a,b]):cause[a,b]=p-U
    for part in components(G,w):
        if breadth(part,L)>2:
            w['lock']+=1
            return None,set().union(*(cause[a,b]for a in part for b in G[a]&set(part)))
    W=sorted(U)
    moves=[]
    for m in range(1,1<<len(W)):
        w.charge('masks',len(W))
        A=frozenset(v for i,v in enumerate(W)if m>>i&1)
        if breadth(A,L)<=2:moves.append(A)
    rows.sort(key=lambda r:len(r[2]))
    seed=frozenset(X&U);goal=Y&U
    queue=deque([seed]);parent={seed:None};fail=set();cut=set()
    while queue:
        S=queue.popleft()
        if S==goal:
            route=[]
            while S is not None:
                route.append((X-U)|S);S=parent[S]
            return route[::-1],None
        for A in moves:
            w.charge('steps',1)
            s=S^A
            if s in parent or s in fail:continue
            for T,F,B in rows:
                w.charge('checks',len(T))
                if s&T==F:
                    fail.add(s);cut.update(B)
                    break
            else:
                parent[s]=S;queue.append(s)
    w['blocked']+=1
    return None,cut
def search(L,R,X,Y,cost,w,limit=5):
    assert all(any((abs(x)in S)==(x>0)for x in c)for S in [X,Y]for c in R)
    queue=[(0,())];seen={()};hist=Counter()
    while queue:
        n,t=heappop(queue);w.charge('nodes',1,1000)
        hist[n]+=1
        path,B=trial(L,R,X,Y,set(t),w)
        if path:
            return n,path,hist
        for i in sorted(B):
            h=tuple(sorted((*t,i)))
            if h not in seen and n+cost[i]<=limit:
                heappush(queue,(n+cost[i],h));seen.add(h)
    return None,None,hist
def project_pair(A,B,rep):
    X,Y=[{rep[i]for i in S}for S in (A,B)]
    assert all({v for v in rep if rep[v]in S}==T for S,T in [(X,A),(Y,B)])
    return X,Y
def verify(A,B,V,C,rep,n,path):
    steps=[{v for v in rep if rep[v]in S} for S in path]
    assert steps[0]==A and steps[-1]==B
    assert all(any((abs(x)in S)==(x>0)for x in c)for S in steps for c in C)
    moves=[sorted(S^T)for S,T in zip(steps,steps[1:])]
    assert all(0<len({V[i-1]for i in row})<=2 for row in moves)
    H=set().union(*moves)-(A^B)
    assert len(H)==n
    print('winner',sorted(H),len(moves),moves)
if __name__=='__main__':
    from scope356 import cases
    from refine350 import refine
    key,V,C,rep,R,L,*_=next(r for r in cases()if r[0]=='global'and len(r[1])==2183)
    A,B=source()
    X,Y=project_pair(A,B,rep)
    print('delta',sorted(X^Y),sorted(A^B))
    w=Work()
    n,path,hist=search(L,R,X,Y,Counter(rep.values()),w)
    print('search',n,hist,w,flush=True)
    if path:verify(A,B,V,C,rep,n,path)
    w=Work()
    U,F=refine(L,R,w,2,set(L),set())
    print('residual',len(U),breadth(U,L),len(F),w)
    print(sorted(U))
