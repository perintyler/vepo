from prove651 import *
import ast
from pathlib import Path

p,V,F,G,D,chunks=next(row for row in data() if row[0]==(16,0,1))
K=[(path,(r,g),b) for path,j,r,g,b,_ in chunks]
parts=pieces(F,G,D,K,Work())
idx,H,N=index(parts,Work())
covered=set()
for line in Path(__file__).with_name("strong.log").read_text().splitlines():
    if line.startswith("pair (16, 0, 1)"):
        S=ast.literal_eval(line[line.index('['):line.index(']')+1])
        assert not covered.intersection(S)
        covered.update(S)
assert N-covered=={2017}
i=2017
g=G[0]
A={-t for t in g}
left=unit(F,A|{-i},Work())
right=unit(F,A|{i},Work())
w=Work()
for free in [{abs(t) for t in right-left},{abs(t) for t in left|right},V]:
    R=free-covered
    h=max(V)+1
    def other(t):return t+(h if t>0 else -h) if abs(t) in R else t
    W=V|{other(j) for j in V}
    assert max(W)<TRUE
    rows=F+[tuple(map(other,r)) for r in F if scope(r)&R]
    u=Work()
    print("trial",len(R))
    try:z=model(W,rows,tuple(-t for t in A|{-i,other(i)}),[],u)
    except OverflowError as exc:
        print("unknown",exc,dict(u))
        continue
    print('joined',z is not None,dict(u))
    if z is None:continue
    x={j:z[j] for j in V}
    y={j:z[other(j)] for j in V}
    S={j for j in V if x[j]!=y[j]}
    assert S&N=={i} and S.isdisjoint(covered)
    for j in sorted(S-{i}):
        if valid(toggle(x,S-{j}),F):S.remove(j)
    y=toggle(x,S)
    assert valid(x,F) and valid(y,F)
    pairs=[]
    for t in [x,y]:
        sparse=read(idx,{j:t[j] for j in N},w)
        complete=solve(parts,t,w)
        def masks(out):return {k:{select(v,j) for j in range(v.ways)} for k,v in out.items()}
        assert masks(sparse)==masks(complete)
        pairs.append(masks(complete))
    assert pairs[0]!=pairs[1]
    print("pair",p,i,sorted(S),hex(sum(1<<j for j in V if x[j])))
    print("answers",pairs)
    break
else:print("open")
