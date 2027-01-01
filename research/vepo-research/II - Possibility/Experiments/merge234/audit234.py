from merge234 import *
def solve(t,kind,g,s,T,h,B):
    w=Work()
    old,A=linear(g,T,h,w)
    L,F,cls,Q,e,k=compact(g,A,w)
    offset=sum(r[b.bit_length()-1]for r in A for b in bits(L))
    X=frontier(g,s,Q,w)
    Y={}
    for c,(v,p)in X.items():
        path=[L|(x&F)for part,x in zip(cls,unpack(s,len(cls),p),strict=True)for i in part]
        assert measure(g,s,T,h,path)==(old-v-offset,c)
        Y[c]=(v+offset,path)
    if len(h)==16:
        gold=next(json.loads(line.split(' ',3)[3])[1]for line in
            (Path(__file__).parent.parent/'caps233'/'main.log').read_text().splitlines()
            if line.startswith('graph '+t+' '+kind+' '))
        assert {c:v for c,(v,p)in Y.items()}=={int(c):v for c,(v,p)in gold.items()}
    f=Flow()
    for fee in [1,1000]:
        v,p=cut(g,s,A,fee,f)
        assert v==max(u-fee*c for c,(u,p)in Y.items())
    print(t,kind,len(Q),len(Y),len(supported(Y)),max(Y),old-Y[0][0],old-Y[max(Y)][0],f.arc_visits,dict(w),flush=True)
    print('graph',t,kind,json.dumps([cls,old,Y]))
if __name__=='__main__':
    for z in workloads():solve(*z)
