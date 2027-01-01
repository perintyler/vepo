from uniform229 import *

def certify(t,n,g,R,C,F,H,a,M,missing):
    T=[r[:4]for r in R]
    w=Work()
    f=Flow()
    s=sizes[t]
    d=len(s)+1
    witnesses={}
    def check(x,h):
        old,A=linear(g,T,h,w)
        K=[[d*v for v in r]for r in A]
        for y in bits(F):K[-1][y.bit_length()-1]+=(-1 if y&x else 1)
        v,p=cut(g,s,K,d,f)
        u,b=measure(g,s,T,h,p)
        assert v==d*(old-u-b)+((x^p[-1])&F).bit_count()-x.bit_count()
        return p[-1]&F==x
    for x,m in M.items():
        assert check(x,[a,m])
    for z in missing:
        for x,m in M.items():
            if x&~z:continue
            for y,q in M.items():
                w.charge('offers',1)
                if x|y==z and check(z,[a,m,q]):
                    witnesses[z]=[a,m,q]
                    break
            if z in witnesses:break
    print(t,len(M),len(missing),len(witnesses),f,dict(w))
    print('graph',t,json.dumps(witnesses))
for line in (Path(__file__).parent/'main.log').read_text().splitlines():
    if line.startswith('graph'):
        _,t,raw=line.split(' ',2)
        F,H,a,M,missing=json.loads(raw)
        certify(*next(v for v in fixtures()if v[0]==t),F,H,a,{int(i):j for i,j in M.items()},missing)
