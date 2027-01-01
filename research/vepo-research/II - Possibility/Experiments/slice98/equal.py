from slice import *
def measure(d,f,A,B):
    meet=1
    optional=[]
    for i in labels(S):
        u,v=A[i-1],B[i-1]
        assert d.op(u,v,False)==v
        if u!=v:
            assert u==1
            optional.append(i)
            meet=d.op(meet,v,False)
    # count full cells on S via moment, conditioning on equality
    assert not f.support(meet)&~S
    @cache
    def branch(nodes,z):
        if not z:return 0
        if z==1:return d.count(nodes)
        if branch.cache_info().misses>75000:raise OverflowError
        j=min(d.node[u][0] for u in nodes+(z,))
        def child(u,t):return d.node[u][t] if d.node[u][0]==j else u
        val=sum(branch(tuple(child(u,t) for u in nodes),child(z,t)) for t in (1,2))
        assert not val%2
        return val//2
    total=branch(tuple(A[i-1] for i in labels(S)),meet)
    m=mask&~bit(133)
    assert not m&~S and all(A[i-1]==1 for i in labels(m))
    cells,rem=divmod(total,1<<(d.n+m.bit_count()))
    assert rem==0
    print('differ',optional,'guard',labels(f.support(meet)),branch.cache_info())
    print('cells',cells,'log',math.log2(cells),'extra',2*cells)
    return cells
def open_slices(folder):
    d=Back(151)
    d.node,samples=json.loads((folder/'slices.json').read_bytes())
    d.unique={tuple(v):i for i,v in enumerate(d.node) if i>=2}
    f=Functions(d)
    A,B,*others=samples[0]
    assert samples[1][0]==A
    for k,(u,v,w,y) in enumerate(samples):
        assert v==w==y
        assert all(not f.support(t)&(~S|mask) for t in u+v)
        assert all(u[t-1]==int(bool(bit(t)&F)) for t in labels(U&~S))
        assert all(v[t-1]==int(bool(bit(t)&M) and (k==0 or t!=121)) for t in labels(U&~S))
        assert all(v[t-1]==B[t-1] for t in labels(S))
    return d,f,A,B
if __name__=='__main__':
    d,f,A,B=open_slices(Path(sys.argv[1]))
    measure(d,f,A,B)
    print('stats',d.stats())
