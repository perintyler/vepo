from joint541 import *
def frequency(N,M,D,r,g):
    def singleton(t):
        if abs(t)==TRUE:return N if t>0 else 0
        return M[t] if t>0 else N-M[-t]
    if r==TRUE or r==g:return singleton(g)
    if g==TRUE:return singleton(r)
    if r==-g or -TRUE in (r,g):return 0
    joint=D[tuple(sorted((abs(r),abs(g))))]
    if r<0:joint=M[abs(g)]-joint
    if g<0:joint=singleton(r)-joint
    assert max(0,singleton(g)+singleton(r)-N)<=joint<=min(singleton(g),singleton(r))
    return joint

def frequencies():
    N,M,L=load()
    T,_=read_terms()
    p=Path(__file__).with_name('main.log')
    assert sha256(p.read_bytes()).hexdigest()=='b1119b813e7c539285f09e731b199d28bf939bbebc2aee468391f0ccb18dcbab'
    D={(i,j):v for i,j,v in json.loads(p.read_text().splitlines()[-1].split(' ',1)[1])}
    assert set(D)==scopes(T)
    return N,M,D,[(p,t,r,g,b,frequency(N,M,D,r,g)) for p,t,r,g,b in T]

def main():
    N,M,D,F=frequencies()
    mass=0
    err=0
    changed=0
    for p,t,r,g,b,v in F:
        m=frequency(N,M,D,TRUE,r)*frequency(N,M,D,TRUE,g)
        mass+=v*b
        err+=abs(m-v*N)*b
        changed+=int((2*m>N*N)!=(2*v>N))
    print('mean_bytes',mass/N,'product_absolute',err/N**2,'changed',changed)
    print('full',sum(max(0,M[i]+M[j]-N)<v<min(M[i],M[j]) for (i,j),v in D.items()))
    print('lower',sum(min(v,N-v)*b for p,t,r,g,b,v in F)/N)
    a=Attached(*map(read_snapshot,REFS))
    assert [list(t) for t in terms(a)]==read_terms()[0]
    old,new=map(read_snapshot,REFS)
    def check(x,image):
        sizes=Counter()
        out=defaultdict(list)
        for p,t,r,g,b,v in F:
            def active(t):return t==TRUE or abs(t)!=TRUE and x[abs(t)]==(t>0)
            if active(r) and active(g):
                sizes[p]+=b
                out[p].append(t)
        assert dict(sizes)=={p:len(b) for p,b in image.items()}
        streams=dict(zip(a.atlas.paths,a.atlas.streams))
        assert all(b''.join(streams[p][t][1] for t in out[p])==b for p,b in image.items())
        print('bytes',len(image),sum(sizes.values()))
    for state in [old,new]:
        image=observe(a.atlas.paths,state,Work())
        x,_=invert(a.atlas,image,a.source,a.rules,a.archive,Work())
        for i,r in a.gates.items():x[i]=satisfies(r,x)
        check(x,image)
    for k in (0,10**12,N//2,N-1):
        image,y=a.select(k)
        x={i:y[i] for i in a.source}
        for i,r in a.gates.items():x[i]=satisfies(r,x)
        check(x,image)
if __name__=='__main__':main()
