from order605 import *
def orient(n,T,removed,w):
    graph=defaultdict(list)
    for (i,j),((a,_),(b,_)) in T.items():
        if i in removed or j in removed:continue
        w.charge('edge',1)
        if a<0 or b>0:
            assert not (a<0<b)
            graph[i].append((j,b>0))
            graph[j].append((i,b>0))
    signs={}
    paths={}
    for t in range(n):
        if t in signs or t in removed:continue
        q=[t]
        signs[t]=0
        paths[t]=[t]
        for i in q:
            for j,d in graph[i]:
                s=signs[i]^d
                if j not in signs:
                    signs[j]=s
                    paths[j]=paths[i]+[j]
                    q.append(j)
                elif s!=signs[j]:
                    a,b=paths[i],paths[j]
                    l=0
                    while l+1<min(len(a),len(b)) and a[l+1]==b[l+1]:l+=1
                    return sorted(a[l:]+b[l+1:]),None
    return [],[t for t in signs if signs[t]]
def solve(n,T,w,common):
    R=[e for e,((l,x),(h,y)) in T.items() if h>0 and (not common or l<0)]
    for k in range(200):
        v,c,Y=hit(R,[1]*n,w)
        if not common:return v,Y,[],k,c
        issues,flips=orient(n,T,set(Y),w)
        if not issues:return v,Y,flips,k,c
        R.append(tuple(issues))
    raise OverflowError()
def prepare():
    p,D,dag,b,Q,ix=read()
    w=Work()
    O=[i for S,F in factors(dag,Q) for i in separator(dag,F,S,w)]
    dag,Q=reorder(dag,Q,O)
    D=[D[j] for j in O]
    T=signs(dag,Q,w)
    return p,D,dag,Q,T,w
def main():
    p,D,dag,Q,T,w=prepare()
    try:
        for flag in [False,True]:
            v,Y,L,k,c=solve(len(D),T,w,flag)
            print(flag,v,[D[i] for i in Y],[D[i] for i in L],k,c)
        for (i,j),bounds in T.items():
            sub={u:a for u,a in Q.items() if dag.supports[u]>>i&1 and dag.supports[u]>>j&1}
            for v,x in bounds:
                assert not (x>>i&1 or x>>j&1)
                val=0
                for s in [0,1]:
                    for t in [0,1]:
                        z=x|s<<i|t<<j
                        for u,a in sub.items():
                            while u>=2:
                                w.charge('verify',1)
                                e,l,h=dag.nodes[u]
                                u=h if z>>(e-1)&1 else l
                            val+=a*u*(1 if s==t else -1)
                assert val==v
        print('checked',len(T)*2)
    finally:print(dict(w))
if __name__=='__main__':main()
