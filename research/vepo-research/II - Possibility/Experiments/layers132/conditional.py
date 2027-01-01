import buckets as bk
from baseline import *
from types import SimpleNamespace
from principal import inputs
def projected(f,hi):
    r=SimpleNamespace(old=Counter(),new=Counter(),U=hi)
    constant=f.total
    for a,v in f.old.items():
        if a&hi:r.old[a&hi]+=v
        else:constant-=v
    for a,v in f.new.items():
        if not a&~hi:r.new[a]+=v
    return r,constant

def frontier(f,hi):
    r,c=projected(f,hi)
    s=bk.Buckets(r,'dynamic')
    wide=[m for m,i,v in s.data if m.bit_count()>=10]
    if wide and bk.reduce(bk.and_,wide):
        out=s.run()
    elif wide:out=s.solve(hi,s.data)
    else:out=s.narrow(s.data)
    result=[(c-v,t,x) for v,t,x in out]
    for k,(a,t,x) in enumerate(result):
        assert a==f.cost(x) and x.bit_count()==k and not x&~hi
    print('work',s.w,flush=True)
    return result
def lower(f,L,b,lo,hi):
    A,B=[frontier(g,side) for g,side in zip(orientations(f),(hi,f.U^(lo|b)))]
    best=None
    for j in range(lo.bit_count(),hi.bit_count()+1):
        count=f.n-j-1
        left=A[:j]
        right=B[:count+1]
        v=sum(t[0] for t in left+right)+L
        moves=sum(bool(s[2]&~t[2]) for side in (left,right) for s,t in zip(side,side[1:]))
        if best==None or (v,j)<best[:2]:best=(v,j,moves)
    return best
if __name__=='__main__':
    for tag,path in inputs():
        f,_,L=get(tag)
        try:
            result=[]
            for b,rel,c in boundary(f,plan(tag),L,Counter()):
                lo,avoid,*_=rel
                result.append(lower(f,L,b,lo,f.U^avoid))
            upper=sum(map(f.cost,path))
            bound=min(result)[0]
            assert bound<=upper
            print('result',tag,result,upper,round(1-bound/upper,5),flush=True)
        except OverflowError as ex:print('cap',tag,ex,flush=True)
