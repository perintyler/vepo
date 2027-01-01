from split314 import *
n=0
for m in range(1<<6):
    G={i:[]for i in range(3)}
    E=list(permutations(list(G),2))
    for j,(a,b)in enumerate(E):
        if m>>j&1:G[a].append(b)
    for a,b in E:
        same=any(a in row and b in row for row in scc(G))
        sat=any(X[a]!=X[b]and all(X[i]<=X[j]for i in G for j in G[i])for X in product(range(2),repeat=3))
        assert sat!=same
        n+=1
print("graphs",n)
for C in [[(-1,2)],[(-1,2),(-2,1)]]:
    flag,Q=run314({1:0,2:1},C,{0:1,1:1},{1:(0,0),2:(0,0)},2,Work(),[((0,0),(1,0))])
    print(flag)
    assert flag==('sat'if len(C)==1 else 'unsat')
