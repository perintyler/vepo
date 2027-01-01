from cross602 import *
def bounds(dag,w):
    @cache
    def visit(q):
        w.charge('memo',len(q)+1,400000)
        if not q:return (0,0),(0,0)
        k=min(dag.nodes[u][0] for u,a in q)
        A=[]
        for t in [1,2]:
            R=Counter()
            for u,a in q:
                i=dag.nodes[u]
                R[i[t] if i[0]==k else u]+=a
            l,h=solve(R)
            A.append([(x,y|((t-1)<<(k-1))) for x,y in [l,h]])
        return min(A[0][0],A[1][0]),max(A[0][1],A[1][1])
    def solve(H):
        t=H.get(1,0)
        q=tuple(sorted((u,a) for u,a in H.items() if u>=2 and a))
        return tuple((x+t,y) for x,y in visit(q))
    return solve
def signs(dag,Q,w):
    @cache
    def sub(u,i,bit):
        w.charge('subst',1,200000)
        if not dag.supports[u]>>i&1:return u
        j,l,h=dag.nodes[u]
        if j==i+1:return h if bit else l
        return dag.make(j,sub(l,i,bit),sub(h,i,bit))
    M=defaultdict(list)
    for u,a in Q.items():
        for pair in combinations(sorted(bits(dag.supports[u])),2):
            M[pair].append((u,a))
    out={}
    solve=bounds(dag,w)
    for (i,j),L in sorted(M.items()):
        H=Counter()
        for u,a in L:
            for x in [0,1]:
                for y in [0,1]:
                    z=sub(sub(u,i,x),j,y)
                    H[z]+=a if x==y else -a
        out[i,j]=solve(H)
    sub.cache_clear()
    return out
def main():
    p,D,dag,b,Q,ix=read()
    w=Work()
    order=[j for S,F in factors(dag,Q) for j in separator(dag,F,S,w)]
    dag,Q=reorder(dag,Q,order)
    D=[D[j] for j in order]
    try:T=signs(dag,Q,w)
    finally:print('bounds',dict(w),len(dag.nodes))
    classes=defaultdict(list)
    for (i,j),((a,x),(b,y)) in T.items():
        classes[(a>0)-(a<0),(b>0)-(b<0)].append((i,j))
    print('counts',[(k,len(v)) for k,v in classes.items()])
    for t in ['positive','both']:
        E=[e for e,((l,x),(h,y)) in T.items() if h>0 and (l<0 or t=='positive')]
        print(t,len(E),len(set(j for e in E for j in e)),[(D[i],n) for i,n in Counter(j for e in E for j in e).most_common(22)])
        for i,j in E[:3]:
            print('witness',D[i],D[j],[(a/p.a.total,[D[k] for k in bits(x)]) for a,x in T[i,j]])
if __name__=='__main__':main()
