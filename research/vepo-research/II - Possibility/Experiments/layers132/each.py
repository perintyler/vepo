from conditional import *
def adversary():
    for m in range(2,9):
        N=m**3
        n=(4*m+1)*N
        a=2*m
        h=2*m+1
        b={(a*(q-j)+h*j) for q in range(2*N+1) for j in range(max(0,q-N),min(q,N)+1)}
        assert n+1-len(b)<=4*m*m
        edges=[(i,j) for i in range(h) for j in range(i+1,h) if j-i!=m+1]
        assert max(sum(i<k<=j for i,j in edges) for k in range(h))==m*m
        print('limit',m,n,len(b))
def sides(f,b,lo,hi):
    free=hi^lo
    g,h=orientations(f)
    A,B=[bk.Solver(t,'dynamic') for t in (g,h)]
    best=(10**12,)
    sub=free
    while True:
        x=lo|sub
        y=f.U^(x|b)
        val=miss=0
        for s,t,d in ((A,g,x),(B,h,y)):
            rows=s.split(t.U,s.data,f.U^d,0)
            assert len(rows)==1+d.bit_count()
            val+=sum(t.total-v for v,_,_ in rows)
            miss+=sum(bool(v[2]&~z[2]) for v,z in zip(rows,rows[1:]))
        best=min(best,(val,miss,x.bit_count(),x))
        if not sub:break
        sub=(sub-1)&free
    return best,A.w,B.w
if __name__=='__main__':
    adversary()
    for tag,path in inputs():
        f,_,L=get(tag)
        result=[]
        try:
            for b,rel,c in boundary(f,plan(tag),L,Counter()):
                lo,avoid,*_=rel
                result.append(sides(f,b,lo,f.U^avoid))
            best=min(t[0] for t in result)
            upper=sum(map(f.cost,path))
            assert best[0]<=upper
            print(tag,best,upper,round(1-best[0]/upper,5),result[0][1:],flush=True)
        except OverflowError as ex:print(tag,'cap',ex,flush=True)
