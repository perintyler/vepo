from repair311 import *
def assigned(path,Q):
    n=Counter()
    D={}
    for row in Q:
        for i in row:D[i]=(n[path[i]],)*2
        n.update({path[i]for i in row})
    return n,D
def necessary(path,B,C,limits,D,w):
    sub,S,M=grouped(path,C,D)
    H=propagate(sub,S,w)
    assert sum(map(len,H.values()))<=200000
    sizes={};G={}
    for p,n in sorted(limits.items()):
        for j in range(n):
            G[p,j]={(p,j-1)}if j else set()
            sizes[p,j]=sum(len(b)for g,b in B[p]if not g or (g>0 and D[g][1]<=j)or(g<0 and D[-g][0]>j))
    for i,row in H.items():
        G[sub[i],D[i][1]].update((sub[x],D[x][0])for x in row)
    return sizes,G
def measure(sizes,G):
    rows=sorted([(sum(sizes[x]for x in row),sorted(row))for row in scc(G)],reverse=True)
    assert all(len(row)==len({p for p,j in row})<=8 for z,row in rows)
    print("mandatory",len(rows),sum(sizes.values()),rows[:4])
    return rows[0][0]
def go(folder):
    D,path,B,C,F,cores=load310(folder)
    w=Work()
    V=options310(path,C,F,cores,w)
    Q=json.loads((Path(__file__).parent.parent/'repair311'/'steps0.json').read_text())
    verify(path,C,Q,w)
    n,exact=assigned(path,Q)
    sizes,G=necessary(path,B,C,n,exact,w)
    print("fixed",end=' ')
    measure(sizes,G)
    assert sum(sizes.values())==5036506
    for u in V:
        old,r=domain(path,C,counts(path,u),8,w)
        print('check',list(labels(u)),r)
        assert old is None and r[:3]==('conflict',0,131)
        limits=counts(path,u,131)
        Y,r=domain(path,C,limits,8,w)
        if Y is None:print("excluded",r);continue
        z,G=necessary(path,B,C,limits,Y,w)
        if n==limits:
            assert all(z[k]<=sizes[k]for k in z)
            assert all(a<=exact[i][0]<=b for i,(a,b)in Y.items())
        measure(z,G)
    print(w)
if __name__=='__main__':go(sys.argv[1])
