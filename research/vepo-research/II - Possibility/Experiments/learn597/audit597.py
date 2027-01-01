from inspect597 import *
def preload(dag,B,H,rows):
    K={tuple(sorted(set(r))) for r in rows}
    proofs=0
    for line in Path(__file__).with_name('inspect.log').read_text().splitlines():
        if not line.startswith('certificate '):continue
        c,J,L,steps=json.loads(line[12:])
        replay(K,tuple(c),J,L,[(t,tuple(r)) for t,r in steps])
        j=tuple(J)
        g=1
        for t in L:g=dag.apply(g,B[t])
        H[j]=dag.apply(H.get(j,0),g,True)
        proofs+=1
    assert proofs==200
def main():
    p,D,A,rows,dag,B,T,W,b,F,H=instance()
    preload(dag,B,H,rows)
    w=Work()
    P=charge(dag,F,H,W,w)
    C=cached()[2]
    for j in [924,367,887,889,890,891,907,915,937,1326,18,21,22,23]:
        x=1<<D.index(j)
        y={k for k,u in P.items() if next(values(dag,[u],x))}
        f={k for k,u in F.items() if next(values(dag,[u],x))}
        Q=sorted(r for r,u in H.items() if not f.intersection(r) and next(values(dag,[u],x)))
        v,c,h=hit(Q,W,w)
        assert f<=y and all(y.intersection(r) for r in Q) and sum(W[i] for i in y-f)==v
        R=C+[(t,) for t in p.chunks[j][2:4]]+[r for i,t in enumerate(T) if i not in y for r in t]
        print('split',j,c,[simplify_units(R+[(i,),(k,)],w) is not None for i in (1627,-1627) for k in (1628,-1628)])
    print(dict(w))
    try:replay({(-2,1),(-1,2),(-1,pay)},(-1,pay),[0],[],[(1,(-2,1)),(2,(-1,2))])
    except AssertionError:print('cycle rejected')
    else:raise AssertionError()
if __name__=='__main__':main()
