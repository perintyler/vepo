from capacity168 import *
E176=Path(__file__).parent
def tables():
    for line in (E176/'first.log').read_text().splitlines():
        if line.startswith('graph'):
            _,t,n,start,data=line.split()
            yield t,int(n),int(start),[(v,a,a) for v,a in json.loads(data)]
class Limits(Work):
    def charge(self,k,v,limit=40_000_000):
        if k=='states':limit=20000
        if k=='term':limit=4000000
        super().charge(k,v,limit)
def components(R):
    c=[]
    for v,a,b in R:
        nxt=[]
        for x in c:
            if x&a:a|=x
            else:nxt.append(x)
        c=nxt+[a]
    return sorted([x.bit_count() for x in c],reverse=True)
if __name__=='__main__':
    for t,n,start,R in tables():
        w=Limits()
        print('start',t,n,start,len(R),len(groups(n,R)),components(R)[:4],flush=True)
        try:
            out=compile_cost(n,R,w)
            L=ranks(out,w)
            assert all(m.bit_count()==k and cost(m,R)==v for k,(v,num,m) in enumerate(L))
            print('prices',t,start,[64+2*k+L[k][0] for k in [1,10,n//2,n]],dict(w),flush=True)
        except OverflowError as er:print('abstain',t,start,er,dict(w),flush=True)
