from persist580 import *
def parallel(E,initial,block,n,w):
    lanes=(n+63)//64
    watch=defaultdict(list)
    for H,T in E:
        for j in sorted(H):watch[j].append((sorted(H),sorted(T)))
    active=defaultdict(int)
    queue=deque()
    waiting=set()
    def add(i,s):
        s&=~block.get(i,0)
        if s&~active[i]:
            active[i]|=s
            if i not in waiting:
                waiting.add(i)
                queue.append(i)
    for i,v in sorted(initial.items()):add(i,v)
    while queue:
        j=queue.popleft()
        waiting.remove(j)
        w.charge('pop',1,400000)
        for H,T in watch[j]:
            w.charge('lanes',lanes*(len(H)+len(T)))
            s=active[j]
            for i in H:s&=active[i]
            if s:
                for i in T:add(i,s)
    return active
def counts(active,X,n,w):
    layers=[]
    for i in sorted(X):
        carry=active.get(i,0)
        j=0
        while carry:
            w.charge('addition',(n+63)//64)
            if j==len(layers):layers.append(0)
            carry,layers[j]=layers[j]&carry,layers[j]^carry
            j+=1
    w.charge('read',len(layers)*n)
    return [sum((z>>i&1)<<k for k,z in enumerate(layers)) for i in range(n)]
def cut(E,Z,X,anchors,w,limit=5):
    fixed=set()
    states=[]
    for step in range(limit+1):
        current=fire([(H,T-fixed) for H,T in E],Z,w)
        states.append((set(fixed),current))
        L=sorted((current&X)-anchors-Z)
        if not L or step==limit:break
        allm=(1<<len(L))-1
        block={j:allm for j in fixed}|{j:1<<i for i,j in enumerate(L)}
        active=parallel(E,{j:allm for j in Z},block,len(L),w)
        costs=counts(active,X,len(L),w)
        best=sorted(zip(costs,L))
        assert best[0][0]<len(current&X)
        print('step',step,len(current&X),len(L),best[:5])
        fixed.add(best[0][1])
    return states
def main():
    p,R,C,J,H,ix=load()
    A,rows,groups=theory(p,C,ix)
    E=deps(A,rows,groups)
    no=deps(A,rows,[])
    X=set(ix.reference)
    lib={k for B in ix.blocks for item in B[1:] for k in bits(item[3])}
    F=p.chunks
    for name,D in cases(R,J,H):
        if name.endswith(' all'):continue
        w=Work()
        Z=seed(p,D,A)
        keys=sorted(D)
        masks=defaultdict(int)
        for i,j in enumerate(keys):
            for k in seed(p,[j],A):masks[k]|=1<<i
        a=parallel(E,masks,{},len(keys),w)
        u=sorted(zip(counts(a,X,len(keys),w),keys))
        print(name,len(D),len(Z),len(fire(no,Z,w)&X),len({j for j in X if a[j]}),u[-5:],Counter(sum(k>=h for h in [1,10,100,500,900]) for k,j in u))
        if name.endswith('disjoint'):continue
        states=cut(E,Z,X,lib if name=='alarm' else set(),w)
        for step,(anchors,S) in enumerate(states):
            if name=='alarm':assert lib<=S
            if step and step!=len(states)-1:continue
            q=Work()
            resid=[c for c in rows if not any(abs(t) in anchors and A[abs(t)]==(t>0) for t in c)]
            print('width',name,step,sorted(anchors),len(S&X),graph_stats(p,D,A,S,resid,q),q['rank'])
        for v in sorted(anchors):
            print('pin',v,A[v],sum(v in h for h,t in E),[(j,r,g,src.split('/')[-1]) for j,(src,t,r,g,b,l) in enumerate(F) if v in (abs(r),abs(g))][:3])
        print('work',dict(w))
if __name__=='__main__':main()
