from score483 import *

def cost(W,s):
    return sum(w for i,w in enumerate(W) if s>>i&1)

def main():
    W,A,L=Work(),Work(),Work()
    F,curves=run(sys.argv[1],2,W,A,L)
    base={n:r[0][0] for n,r in curves.items()}
    slack,items=dual(F,base,L)
    cap,bins=bound(items,L)
    print("price",slack,len(items),sum(k[0] for k in items),bins,cap+slack,flush=True)
    seedfile=Path(__file__).parent.parent/"price479"/"checked.log"
    S=ast.literal_eval([line.split(" ",2)[2].rsplit(" ",1)[0] for line in seedfile.read_text().splitlines() if line.startswith("winner ")][-1])
    assert check(F,S,L)==1
    W2,Y=Work(),Work()
    names,data0,fixed,C,ts=lazydata(sys.argv[1],W2)
    D={n:price479.catalog(ts[n],make(ts[n],C,W2),Y) for n,r in curves.items() if n not in S and r[0][0]>r[1][0]}
    try:
        gain,sol=price479.optimize(D,Y,True)
        T={n:m for n,(k,m) in sol.items() if cost(F[n][0],m)<base[n]}
        assert check(F,T,L)==1
        peak=check(F,S|T,L)
        val=sum(base[n]-cost(F[n][0],s) for n,s in (S|T).items())
        assert peak<=2 and val==gain+609 and val<=cap+slack
        print('joint',val,12956-val,peak,S|T)
    finally:print(dict(W),dict(A),dict(L),dict(W2),dict(Y))
if __name__=='__main__':main()
