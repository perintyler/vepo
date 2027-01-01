from fixed381 import *
def sweep(L,R,w,k=2,hints=HINTS):
    U,H=refine(L,R,w,k,set(L),set(map(frozenset,hints)))
    print('start',len(U),len(H))
    return U,H
def inspect(L,R,U,H,w,k=2):
    def visit(P,G):
        active,tests=refine(L,R,w,k,P,G)
        if files(active,L)<=k:return
        children=regions(active,R,w)
        if len(children)==1 and children[0]==active:
            yield active,tests
        else:
            for A in children:
                if files(A,L)>k:yield from visit(A,tests)
    return list(visit(U,H))
def run():
    V,C,rep,R,L=data()
    w=Work();U,H=sweep(L,R,w)
    print('init',w)
    w=Work()
    for drop in [set(),{952,1616},{952,1616,1787}]:
        print('drop',sorted(drop))
        for P,G in inspect(L,R,U-drop,H,w):
            print('group',len(P),files(P,L),sorted(P))
            print('paths',sorted((v,sorted(L[v]))for v in P))
            print('tests',sorted({tuple(sorted(t&P))for t in G if len(t&P)>1}))
    print(w)
if __name__=='__main__':run()
