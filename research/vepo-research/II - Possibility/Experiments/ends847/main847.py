from couple845 import cases,load,coupled,widths,groupby,Path,json
from summary847 import plan
from ends847 import solve,Budget,Counter
import gc
E=Path(__file__).parent
if __name__=='__main__':
    prior={(r['key'],r['tag']):r for r in map(json.loads,(E.parent/'joint846/main.log').read_text().splitlines())}
    old=load()
    for key,g in groupby(cases(),lambda x:x[0]):
        (_,_,args),(_,_,new)=g
        x,B,F,_,K=args
        for tag,H in [('base',B),('provider',F)]:
            gc.collect()
            w=Budget()
            out=dict(key=key,tag=tag,work=w)
            try:
                X,Y=[old[key,tag,j] for j in [0,1]]
                length,t,lo,hi,ids=plan(X)
                z=solve(x,new[0],B,H,K,w,(lo,hi))
                out.update(length=length,t=t,lo=lo,hi=hi)
                left,right=Counter(),Counter()
                transitions=Counter()
                for (i,j),n in z.items():
                    left[i]+=n;right[j]+=n
                    if X[i][1]==t:transitions[str(t)+str(Y[j][1])]+=n
                    assert i+j<=len(x)
                assert left=={i:v[0] for i,v in X.items() if i<=lo or i>=hi}
                for v in [0,1]:
                    n=sum(m for m,u in Y.values() if u==v)
                    transitions[str(1-t)+str(v)]=n-transitions[str(t)+str(v)]
                assert min(transitions.values())>=0
                for v in [0,1]:assert sum(int(k[0])==v and n or 0 for k,n in transitions.items())==sum(n for n,u in X.values() if u==v)
                saved=prior[key,tag]
                if 'joint' in saved:
                    assert z=={(i,j):n for i,j,n in saved['joint'] if i<=lo or i>=hi}
                    assert transitions==Counter(saved['status'])
                a,b,c,d,e=coupled(X,Y,widths(args,new[0]))
                N=sum(transitions.values())
                assert a*N<=transitions['10'] and b*N<=transitions['01']
                assert c*N<=transitions['10']+transitions['01']<=e*N
                out.update(joint=sorted((i,j,n) for (i,j),n in z.items()),status=transitions,size=N)
            except OverflowError as exc:out['unknown']=str(exc)
            print(json.dumps(out,sort_keys=True),flush=True)
