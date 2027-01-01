from arms343 import *
def search(V,C,L,hints=None):
    w=Work()
    U,depth=peel(V,C,w)
    tests=set(map(frozenset,hints or []))
    for j in range(20):
        if files(U,L)<=8:break
        active={t&U for t in tests if len(t&U)>1}
        assert all(files(t,L)<=8 for t in active)
        local=Work()
        n,rows=problem(V,C,U,sorted(active,key=lambda t:sorted(t)),local)
        w.charge('sumlit',local['encoded'])
        d,bad=propagate(rows,seeds(n,U),w)
        w.charge('capacity',len(U)**2)
        P={v for v in U if not bad>>v&1 and files([u for u in U if not d[-(2*n+u)]>>v&1],L)>=9}
        new=additions(P,d,n,L,w)-tests if hints==None else set()
        print("round",j,len(U),len(active),len(P),files(P,L),len(new),w["read"],flush=True)
        if not new and U==P:break
        tests.update(new);U=P
    print("finish",len(U),files(U,L),len(tests),w,flush=True)
    if U:print('stuck',sorted(U))
    return U,tests
if __name__=='__main__':
    _,_,_,V,C,L=data()
    h=json.loads((Path(__file__).parent.parent/'unit342'/'cuts.log').read_text().splitlines()[-1])
    for hints in [h,None]:search(V,C,L,hints)
