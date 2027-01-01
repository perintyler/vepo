from attain298 import *
def collapse(path,C,U,fixed):
    M=defaultdict(list)
    for i,p in path.items():
        M[p,fixed.get(i,i)if U>>p&1 else 0].append(i)
    rep={i:r[0]for r in M.values()for i in r}
    sub={i:path[i]for i in set(rep.values())}
    S=set()
    for c in C:
        a={rep[x]if x>0 else -rep[-x]for x in c}
        if not any(-x in a for x in a):S.add(tuple(sorted(a)))
    for p in labels(U):
        if (p,-1)in M and (p,0)in M:S.add((-M[p,0][0],M[p,-1][0]))
    return sub,sorted(S),{v[0]:v for v in M.values()}
def index(sub,S,w):
    G=propagate(sub,S,w)
    assert sum(map(len,G.values()))<=200000
    L=scc(G)[::-1]
    idx={v:j for j,row in enumerate(L)for v in row}
    F=[union(1<<sub[v]for v in row)for row in L]
    down=[1<<i for i in range(len(L))]
    up=down.copy()
    for j,row in enumerate(L):
        for x in row:
            for y in G[x]:
                assert idx[y]<=j
                down[j]|=down[idx[y]]
    for j in range(len(L)-1,-1,-1):
        for x in L[j]:
            for y in G[x]:up[idx[y]]|=up[j]
    w.charge("closure",sum(map(len,G.values()))*2)
    return idx,F,down,up
def strict(path,C,U,k,w,verbose=False):
    fixed={}
    for step in range(30):
        sub,S,M=collapse(path,C,U,fixed)
        idx,F,down,up=index(sub,S,w)
        if verbose:print("step",step,len(fixed),len(sub),len(S),max(f.bit_count()for f in F))
        if any(f.bit_count()>k for f in F):return None,'width'
        groups=defaultdict(list)
        for i,p in sub.items():
            if U>>p&1:groups[p].append(i)
        added={}
        for p,row in groups.items():
            w.charge("pairs",len(row)**2)
            for x,y in permutations(row,2):
                a,b=idx[x],idx[y]
                known=fixed.get(x)==0 and fixed.get(y)==-1
                if known and a==b:return None,('equality',p,x,y)
                if known or a==b or not down[a]>>b&1:continue
                mask=down[a]&up[b]
                w.charge("scan_interval",mask.bit_count())
                if union(F[z]for z in labels(mask)).bit_count()<=k:continue
                for j,use in ((x,0),(y,-1)):
                    for v in M[j]:
                        if fixed.get(v,added.get(v,use))!=use:return None,('conflict',p,v,x,y)
                        if v not in fixed:added[v]=use
        if not added:return fixed,'open'
        fixed.update(added)
    raise OverflowError()
def main(folder):
    D,path,B,L,C=build(folder,Work())
    for name,rows,U in [('known',L,free291()),('old',C,free291()),('new',C,cohort())]:
        w=Work()
        fixed,r=strict(path,rows,U,8,w,True)
        print(name,r,w)
        if name=='known':
            steps=json.loads((Path(__file__).parent.parent/'twice291'/'37.json').read_bytes())
            times=defaultdict(list)
            t={}
            for j,row in enumerate(steps):
                for p in {path[i]for i in row}:times[p].append(j)
                for i in row:t[i]=j
            assert fixed is not None
            assert all(t[i]==times[path[i]][-1-b]for i,b in fixed.items())
        if fixed is not None:print("fixed",sorted(Counter((path[i],v)for i,v in fixed.items()).items()))
if __name__=='__main__':main(sys.argv[1])
