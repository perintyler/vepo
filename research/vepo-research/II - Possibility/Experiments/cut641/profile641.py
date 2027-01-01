from signed640 import *
def signed(V,F):
    T=[];H=set()
    high=max(V,default=0)
    for c in F:
        if len(c)<=3:T.append(c)
        else:
            i=high+1+len(H)
            H.add(i)
            T.extend((-i,-t) for t in c)
    return V|H,T,H
def widths(V,F,w):
    X,T,H=signed(V,F)
    graph={i:set() for i in X}
    for row in T:
        A=scope(row)
        for i in A:graph[i].update(A-{i})
    O,W=min_fill(graph,w)
    return max(W,default=0),sum(v>=20 for v in W),sum(v>=30 for v in W)
def reduced(V,C):
    return simplify_prices(normalize(C),[],Work())[0]
def profile(p,V,F):
    w=Work()
    C=reduced(V,F)
    choices=Counter(abs(t) for r in C for t in r)
    top=[i for i,n in choices.most_common(5)]
    print('top',p,top)
    for k in (0,1,2,3,5):
        result=[]
        for s in product([1,-1],repeat=k):
            state=simplify_units(C+[(i*b,) for i,b in zip(top,s)],w)
            if not state:continue
            fixed,R=state
            live=V-set(map(abs,fixed))
            result.append((*widths(live,R,w),len(fixed)))
        print('width',p,k,len(result),[tuple([min(t),round(sum(t)/len(t),2),max(t)]) for t in zip(*result)])
    print('work',p,dict(w))
if __name__=='__main__':
    for p,V,F,G,D in each():
        if len(V)>500:
            try:profile(p,V,F)
            except OverflowError as e:print('limit',p,str(e))
