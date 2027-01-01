from once248 import *
from heapq import heappush,heappop
import ast

def inspect(rows,A,b,w):
    edges=[((i,r-1),(i,r))for i,row in enumerate(rows)for r in range(1,len(row)-1)]
    strict=list(edges)
    either=[]
    G={(i,r):[]for i,row in enumerate(rows)for r in range(len(row)-1)}
    for i,adj in enumerate(A):
        for j,T in adj.items():
            if i>=j:continue
            w.charge('cells',len(rows[i])*len(rows[j]))
            for r,x in enumerate(rows[i]):
                for s,y in enumerate(rows[j]):
                    if T[x]>>y&1:continue
                    if len(rows[i])==1:return None,{(i,0)}
                    if len(rows[j])==1:return None,{(j,0)}
                    out=[]
                    if r+1<len(rows[i])and s:out.append(((i,r),(j,s-1)))
                    if s+1<len(rows[j])and r:out.append(((j,s),(i,r-1)))
                    assert out
                    if len(out)==1:edges.extend(out)
                    else:either.append(out)
    for u,v in edges:G[u].append(v)
    def dfs(k):
        w.charge('orders',1,200000)
        w.charge('arcs',len(edges)+k+len(G))
        parts=scc(G)
        for block in parts:
            if len(block)>b or any(x in block and y in block for x,y in strict):
                return None,set(block)
        if k==len(either):return parts,set()
        bad=set()
        for u,v in either[k]:
            G[u].append(v)
            solution,split=dfs(k+1)
            G[u].pop()
            if solution is not None:return solution,set()
            bad.update(split)
        return None,bad
    return dfs(0)

def opt(X,Y,S,A,b,lim,w):
    root=tuple((x,y)if x!=y else (x,)for x,y in zip(X,Y))
    Q=[(0,root)]
    seen={root}
    while Q:
        d,rows=heappop(Q)
        w.charge('popped',1,200000)
        solution,bad=inspect(rows,A,b,w)
        if solution is not None:
            moves=[[(i,rows[i][r+1])for i,r in block]for block in solution]
            assert sum(map(len,moves))==d+hamming(X,Y)
            return d,moves
        if d>=lim:continue
        for i,r in sorted(bad):
            row=rows[i]
            def insert(h,t):
                if h+d>lim:return
                sub=rows[:i]+(t,)+rows[i+1:]
                if sub in seen:return
                w.charge('inserted',1,200000)
                seen.add(sub)
                heappush(Q,(h+d,sub))
            if len(row)==1:
                for a in indices(S[i]^(1<<row[0])):insert(2,(row[0],a,row[0]))
            else:
                a,z=row[r:r+2]
                for t in indices(S[i]^(1<<a)^(1<<z)):
                    insert(1,row[:r+1]+(t,)+row[r+1:])
                insert(2,row[:r+1]+(z,a)+row[r+1:])
    return None,None

def replay(X,Y,B,b,moves,check):
    x=list(X)
    for move in moves:
        assert 0<len(move)<=b and len(set(i for i,a in move))==len(move)
        for i,a in move:
            assert x[i]!=a
            x[i]=a
        assert not violation(x,B)and check(x)
    assert tuple(x)==tuple(Y)

if __name__=='__main__':
    donors,_=inputs(sys.argv[1:])
    w=Work()
    paths,D,B,u,uses=generate([d for r,d in donors],w)
    S,A=make(D,B)
    X=[tuple(row.index(row[j])for row in D)for j in range(12)]
    L,R=sorted(partition(S,A,w),key=lambda Q:not inside(X[0],Q))
    orig=json.loads((Path(__file__).parent.parent/'symbolic252'/'instance.json').read_text())
    assert orig==json.loads(json.dumps([S,B,L,R]))
    xx,yy=ast.literal_eval((Path(__file__).parent.parent/'maximum249'/'main.log').read_text().splitlines()[-1].replace(') (','), ('))
    cases=[(i,j,X[i],X[j])for i,j in combinations(range(12),2)]
    cases.append((12,13,xx,yy))
    for i,j,x,y in sorted(cases,key=lambda q:(size(route(q[2],q[3],A)),q[0])):
        b=1 if inside(x,L)==inside(y,L)else 5
        try:d,moves=opt(x,y,S,A,b,5,w)
        except OverflowError:
            print('cap',i,j,w)
            raise
        if moves is not None:replay(x,y,B,b,moves,lambda x:valid(x,u,uses))
        print(i,j,hamming(x,y),size(route(x,y,A)),b,d,w['popped'],w['cells'],flush=True)
        print('route',i,j,json.dumps(moves))
    print(w)
