from split147 import *
def conditional(H,x,t):
    return (heavy(H,t) + sum(v for m,v in H if m&t)*(x^t).bit_count()
            +heavy([(m,v) for m,v in H if not m&t],x^t))
def hybrid(g,h,T,w,cap,proof):
    H,A=separate(h,T,w)
    R=Costs(h.new,h.old,w)
    L=Costs(h.old,h.new,w)
    jobs=[]
    for x,j,y in boundaries(g,h,T,w):
        right,suffix=proof.segment(R,0,y)
        left,_=proof.segment(A,0,x)
        t=left+right+heavy(H,x)
        if t<cap:jobs.append((t,left,right,x,j,suffix))
    best=cap,None
    for t,left,right,x,j,suffix in sorted(jobs):
        if t>=best[0]:continue
        w['jobs']+=1
        todo={0:(0,[])}
        while todo:
            future={}
            for s,(prefix,order) in todo.items():
                w.charge('dp',1,250000)
                if left+right+conditional(H,x,s)>=best[0]:continue
                free=x^s
                if not any(m&free and not m&s for m,v in H):
                    w['tails']+=1
                    tail,seq=proof.segment(L,s,free)
                    z=prefix+tail+right
                    if z<best[0]:best=z,order+seq+[j]+suffix[::-1]
                    continue
                for k in bits(free):
                    w.charge('trials',1)
                    if g.pred[k]&~s:continue
                    q=s|k
                    v=L.cost(q)
                    if v>T:continue
                    if q not in future or prefix+v<future[q][0]:
                        future[q]=prefix+v,order+[k]
            todo=future
    return best
if __name__=='__main__':
    raw=loadraw()
    for tag,g,f,r,h,T in hard():
        w=Work()
        proof=Proof(None)
        plan=raw[tag]['order']
        assert g.legal(plan)
        z=curve(g,plan)
        assert max(z)==T
        try:
            cost,seq=hybrid(g,h,T,w,sum(z),proof)
            seq,swaps=sort(g,seq or plan)
            new=curve(f,[r['groups'][j.bit_length()-1] for j in seq])
            assert new==curve(g,seq) and sum(new)<=cost
            print(tag,cost,sum(new),max(new),T,swaps,dict(w),flush=True)
        except OverflowError as e:print(tag,'cap',e,dict(w),flush=True)
