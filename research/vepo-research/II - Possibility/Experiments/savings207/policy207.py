from cube205 import *
def action(p,r,n):
    best=(0,0,0,0,0,0)
    for flag,D in enumerate((p,inverse(p))):
        s=inverse(D)
        sets={}
        U=sum(p)
        idx=Ideals(SimpleNamespace(pred=D,succ=s,universe=U),W)
        for b in p:
            if not s[b] and D[b]:sets[D[b]]=sets.get(D[b],0)|b
        for support,A in sets.items():
            k=A.bit_count()
            if k<=r+1:continue
            L=idx.size(U&~(A|support))
            outside=n-(L<<k)
            assert outside>=0
            charge=outside
            for t in range(k):
                W.charge('terms',1)
                charge+=comb(k,t)*L
                benefit=(k-r)*comb(k-1,t)*L-charge
                best=max(best,(benefit,flag,k,t,support&-support,A))
    return best
if __name__=='__main__':
    from modules202 import spec,files
    from atomic_groups import Groups
    for t,p in [(t,p) for t,p,_ in inputs()]+[('bridge',Groups.compile(*files(spec(225,2,False)[0])).pred)]:
        n,r,k,u,a,b,c=cube(p)
        value=action(p,r,n)
        print(t,value[:4],value[4].bit_length(),value[5],value[0]/n,(u-b-value[0])/n,(u-b-value[0])<=n*r,flush=True)
    print(W)
