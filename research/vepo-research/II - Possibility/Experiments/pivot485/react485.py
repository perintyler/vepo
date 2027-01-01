from fixed485 import *

def menu(W,Q,L):
    return hit(Q,{1<<i:w for i,w in enumerate(W)},L)

def active(F,S,n):
    return [(i,b+1,m,x) for i,s in S.items() if i!=n for b,m,x,z in F[i][2] if not z&s]

def response(F,S,n,L):
    W,req,E=F[n]
    rows=active(F,S,n)
    Q=set(req)
    for b,m,x,z in E:
        if z in Q:continue
        L.charge("filter",len(rows))
        V=[r for r in rows if possible(r,(n,b+1,m,x))]
        if any(r[1]+b+1>2 for r in V):Q.add(z)
        else:
            L.charge("tri",len(V)**2)
            if any(possible(a,c) for a,c in combinations(V,2)):Q.add(z)
    return menu(W,Q,L)

def recover(F,base,allowed,L):
    S={}
    for n,(W,Q,E) in F.items():
        S[n]=menu(W,set(Q)|{z for b,m,x,z in E if (n,b+1,z) not in allowed},L)
    def show():
        assert check(F,S,L)<=2
        r={n:v for n,v in S.items() if cost(F[n][0],v)<base[n]}
        print('plan',sum(base[n]-cost(F[n][0],v) for n,v in S.items()),r,flush=True)
    show()
    for row in (sorted(F,key=lambda n:-base[n]),list(F)):
        for n in row:
            v=response(F,S,n,L)
            if cost(F[n][0],v)<cost(F[n][0],S[n]):S[n]=v
        show()
if __name__=='__main__':
    W,A,L=Work(),Work(),Work()
    F,curves=run(sys.argv[1],2,W,A,L)
    base={n:r[0][0] for n,r in curves.items()}
    sol=ast.literal_eval((Path(__file__).parent/'fixed.log').read_text().split('solution ')[-1])
    recover(F,base,{(n,b,z) for p,n,b,z in sol},L)
    print(dict(L))
