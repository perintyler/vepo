from couple845 import cases,load,coupled,widths,groupby,Path,json
from joint846 import solve,Budget,Counter
import gc
E=Path(__file__).parent
if __name__=='__main__':
    old=load()
    for key,g in groupby(cases(),lambda x:x[0]):
        (_,_,args),(_,_,new)=g
        x,B,F,_,K=args
        for tag,H in [('base',B),('provider',F)]:
            gc.collect()
            w=Budget()
            out=dict(key=key,tag=tag,work=w)
            try:
                z=solve(x,new[0],B,H,K,w)
                X,Y=[old[key,tag,j] for j in [0,1]]
                left,right=Counter(),Counter()
                transitions=Counter()
                for (i,j),n in z.items():
                    left[i]+=n;right[j]+=n
                    transitions[str(X[i][1])+str(Y[j][1])]+=n
                    assert i+j<=len(x)
                assert left=={i:v[0] for i,v in X.items()}
                assert right=={i:v[0] for i,v in Y.items()}
                a,b,c,d,e=coupled(X,Y,widths(args,new[0]))
                N=sum(z.values())
                assert a*N<=transitions['10'] and b*N<=transitions['01']
                assert c*N<=transitions['10']+transitions['01']<=e*N
                out.update(joint=sorted((i,j,n) for (i,j),n in z.items()),status=transitions,size=N)
            except OverflowError as exc:out['unknown']=str(exc)
            print(json.dumps(out,sort_keys=True),flush=True)
