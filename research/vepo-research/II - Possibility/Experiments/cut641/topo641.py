from cut641 import *
from heapq import heappop,heappush
def query_order(X,T,U,w):
    graph={i:set() for i in X}
    for row in T:
        A=scope(row)
        for i in A:graph[i].update(A-{i})
    for i in U:graph[i].update(U-{i})
    score={}
    heap=[]
    def update(i):
        if i in U:return
        N=graph[i]
        d=len(N)
        w.charge('rank',d)
        z=d*(d-1)-sum(len(graph[t]&N) for t in N)
        score[i]=z,d,i
        heappush(heap,score[i])
        w.charge('updates',1,1000000)
    for i in sorted(X):update(i)
    bags=[]
    order=[]
    while heap:
        z=heappop(heap)
        i=z[-1]
        if score.get(i)!=z:continue
        order.append(i)
        del score[i]
        N=graph.pop(i)
        w.charge('pairs',len(N)**2)
        bags.append(N|{i})
        change=set(N)
        for a,b in combinations(sorted(N),2):
            if a not in graph[b]:
                change.update(graph[a]&graph[b])
                graph[a].add(b)
                graph[b].add(a)
        for a in N:graph[a].remove(i)
        for a in change-{i}:update(a)
    assert set(graph)==U
    return order+sorted(U),bags
def profile(q,V,R,w):
    X,T,H=signed(V,R)
    O,bags=query_order(X,T,q.U,w)
    width=max(map(len,bags),default=1)-1
    freq=Counter(abs(t) for row in R for t in row)
    n=Counter()
    for bag in bags:
        if len(bag)>max(12,width-10):
            for i in bag-H:n[i]+=2**max(0,len(bag)-width+5)
    def key(i):return (-(freq[i]+1)*(1+n[i]),i)
    return X,T,H,O,width,min(freq,key=key) if freq else None
def compute2(V,C,q,w,h,limit=17,force=0):
    def branch(V,C,q,path):
        state=simplify_units(C,w)
        if not state:return Counter()
        fixed,R=state
        q=cofactor(q,fixed)
        V=V-set(map(abs,fixed))
        R=normalize(R)
        X,T,H,O,width,i=profile(q,V,R,w)
        if R and (width>limit or len(path)<force):
            w.charge('splits',1,63)
            return branch(V,R+[(i,)],q,path+[i])+branch(V,R+[(-i,)],q,path+[-i])
        w.charge('leaves',1,64)
        print('leaf',path,width,len(X),len(q.U),w['nodes'])
        return leaf(X,T,H,O,q,w,h)
    return branch(V,reduced(V,C),q,[])

def run():
    expected=completed(str(Path(__file__).parent.parent/'mass640/signed.log'))
    for p,V,F,G,D in each():
        gc.collect()
        w,h=Work(),Work()
        try:
            ok=refuted(F,[tuple(-t for t in c) for c in G],w)
            keep=[c for c,t in zip(G,ok) if not t]
            q=observed(V,F,keep,D,Work())
            print('start',p,len(q.U))
            out=compute2(V,F,q,w,h)
            if (p,'joint') in expected:assert out==expected[p,'joint']
            print('result',*p,'joint',dict(out))
        except (OverflowError,RecursionError) as exc:print('limit',*p,str(exc))
        print('work',*p,dict(w),dict(h))
if __name__=='__main__':run()
