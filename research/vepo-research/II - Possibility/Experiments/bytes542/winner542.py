from proj542 import *
def main():
    a=Attached(*map(read_snapshot,REFS))
    N,M,D,F=frequencies()
    assert a.mapping==data()[0] and a.total==N
    _,_,L=load()
    for state in map(read_snapshot,REFS):
        image=observe(a.atlas.paths,state,Work())
        x,_=invert(a.atlas,image,a.source,a.rules,a.archive,Work())
        for i,r in a.gates.items():x[i]=satisfies(r,x)
        print('endpoint',len(image),objective(F,N,x)/N)
    cut=[(-2006,2005)]
    _,_,x=search(N,M,cut+a.clauses,Work())
    def build(x):
        assert all(satisfies(c,x) for c in a.clauses)
        y=lift(a.atlas,{i:x[i] for i in a.source},a.archive)
        image=observe(a.atlas.paths,a.atlas.materialize(y),Work())
        assert sum(b for p,t,r,g,b,v in F if bit(x,r) and bit(x,g))==sum(map(len,image.values()))
        return image,y
    assert fingerprint(build(x)[0])=='ab49029a74166a629819a974fea5ad5928aa3c47985d1b95c116b8f63b108b81'
    print('canonical',objective(F,N,x)/N)
    run=native()
    for approx in [False,True]:
        E=reduce_cost(N,M,D,F,True,approx)
        const,U,rows,extra=E
        H=max(map(abs,U.values()))
        W={i:H-v for i,v in U.items()}
        scale=N*N if approx else N
        base=const+sum(min(v,0) for v in U.values())
        for extra_cut in [[],cut]:
            bounds=[]
            for j,l in enumerate(L):
                v,c=certificate(2*H,W,extra_cut+rows+constraints(l),set())
                bounds.append((base+v//2,j))
            bound,j=min(bounds)
            w=Work()
            try:
                v,n,x=projected(extra_cut+constraints(L[j]),E,w)
                rival=min(z for z,k in bounds if k!=j)
                print('solution',approx,extra_cut,j,bound/scale,v/scale,rival/scale,n,dict(w))
                if v>=rival:continue
                true=objective(F,N,x)
                if not approx:assert v==true
                image,y=build(x)
                k=a.rank(image)
                assert a.select(k)==(image,y)
                print('actual',true/N,'decisions',sum(N-u if x[i] else u for i,u in M.items())/N,'bytes',len(image),sum(map(len,image.values())),fingerprint(image))
                print('ordinal',k)
                if not approx:
                    print('batch',run('local',image,True))
                    print('recursive',run('roots',image))
                pins=[i if x[i] else -i for i in M if U[i]]
                assert all(U[i] for i in extra)
                pins.extend(i if bit(x,r) and bit(x,g) else -i for i,(r,g) in extra.items())
                fixedbits,R=simplify(a.clauses+rows+extra_cut,pins,w)
                free=set(U)-set(map(abs,fixedbits))
                graph={i:set() for i in free}
                for c in R:
                    S=set(map(abs,c))
                    for i in S:graph[i].update(S-{i})
                o,_=min_fill(graph,w)
                I=compile_index(free,R,o,w)
                assert I[0]>0
                print('extensions',len(free),I[0],log2(I[0]),w['apply'])
            except OverflowError as e:print('capped',approx,extra_cut,e,dict(w))
if __name__=='__main__':main()
