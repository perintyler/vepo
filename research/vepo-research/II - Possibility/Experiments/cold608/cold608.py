from inspect597 import *
from conditional_prices import minimize
from caller_diagrams import facts,certify
from retention_proof import objective

def fresh():
    path=Path(__file__).parent.parent/'compose584/main.log'
    assert sha256(path.read_bytes()).hexdigest()=='ea13779500f8e51c7fee7b9abc689756d74d1d2362313045015527e3d615aa68'
    K,n,_,variables,C,_,H,R=json.loads(path.read_text().splitlines()[0][6:])
    D=sorted(j for j in H if R[1][j])
    C=list(map(tuple,C))
    A={i:False for i in variables}
    b,T,W=objective(K,n)
    rows=C+[tuple(c)+(pay+i,) for i,t in enumerate(T) for c in t]
    units=[K[j][2:4] for j in D]
    w=Work()
    dag,B=facts(rows,units,w)
    print('init',len(D),len(K),len(C),len(A),len(T),dict(w))
    return K,n,D,C,A,b,T,W,rows,units,dag,B
def loop():
    K,n,D,C,A,b,T,W,rows,units,dag,B=fresh()
    H={}
    w=Work()
    try:
        for i in range(20):
            print('round',i,len(H))
            dag,Y=compact(dag,B|H)
            B={k:Y[k] for k in B}
            H={k:Y[k] for k in H}
            F={t-pay:u for t,u in B.items() if pay<=t<TRUE}
            P=minimize(dag,H,F,W,w)
            proof=defaultdict(list)
            R=reach(dag,B,P,T,rows,w,proof)
            X,bad,gaps=test(dag,R,P,A,rows,w,D)
            print('probe',len(dag.nodes),len(dag.ops))
            if not bad:
                for k,u in gaps[:15]:print('left',k,rows[k])
                if not gaps:
                    certify(dag,X,P,C,units,T,F,H,w)
                return dag,X,P,gaps
            strengthen(dag,B,P,proof,bad,rows,H,w)
    finally:print('work',len(dag.nodes),len(dag.ops),dict(w))
if __name__=='__main__':loop()
