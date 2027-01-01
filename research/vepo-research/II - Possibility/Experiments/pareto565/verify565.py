from proof565 import *
def main():
    p,r,z,N,dual,c,d=init()
    P=int(r.lines[81][0]*N)
    x=r.model(z,Work())
    def read(name):return (Path(__file__).with_name(name+'.log')).read_text().splitlines()
    def costs(name):return next(t.split()[1] for t in read(name) if t.startswith('costs '))
    assert costs('main')==costs('only')
    for line in read('main'):
        if not line.startswith('json '):continue
        k,h,u,n,y=json.loads(line[5:])
        a={i:t^bool(y>>i&1) for i,t in x.items()}
        m=sum(1<<i for i,t in enumerate(labels(p.chunks,a)) if t!=r.target[i])
        assert r.model(m,Work())==a
        assert sum(d[i] for i in bits(z^m))==h<=k
        U=sum(length*(p.a.total-v if t else v) for (*_,length,v),t in zip(p.chunks,labels(p.chunks,a)))
        assert U*r.lines[81][0].denominator==dual+820*P+u
        full=lift(p.a.atlas,{i:a[i] for i in p.a.source},p.a.archive)
        image=observe(p.a.atlas.paths,p.a.atlas.materialize(full),Work())
        print('winner',k,h,n,fingerprint(image),len(image),sum(map(len,image.values())))
        if k==820:assert n==1 and fingerprint(image)=='a7eb1b9cf8879c4b3f34d7bb4d9f8a2ea4d364f64860a6700c494aaa3694cd3e'
        if k==33298:
            print('inventory',p.screen.verify(image,a,Work()),check(p.projections,PATH,image))
if __name__=='__main__':main()
