from shift import *
def block(f,x,z,w):
    if x==z:return []
    t=residual(f,x,z)
    lighten(t)
    t.new.pop(t.U,None)
    parts=safechain(t,w)
    w['big']=max(w['big'],max((u^v).bit_count() for u,v in zip(parts,parts[1:])))
    w['support']+=(len(f.old)+len(f.new))*3
    assert w['support']<40000000
    return solve(t,parts,w)[1]
def optimize(f,p,L,w,split,use=block):
    best=None
    rev=orientations(f)[1]
    for b,rel,c in boundary(f,p,L,Counter()):
        lo,avoid,*_=rel
        hi=f.U^avoid
        assert sum(c)==1<<(hi^lo).bit_count()
        free=hi^lo
        neutral=sum(j for j in bits(free) if f.cost(j)==0 and f.cost(f.U^j)==0)
        C=0
        if split:
            C=f.old.most_common(1)[0][0]&hi
            assert C and not C&~lo
            rows,_,_=guard(f,hi,C,w)
            assert not rows or rows[0][0]<=0
        for s in bk.subsets(free^neutral):
            x=lo|s
            y=f.U^(x|b)
            order=list(bits(neutral))+use(f,0,x^C,w)+use(f,x^C,x,w)+[b]+use(rev,0,y^neutral,w)[::-1]
            assert len(order)==len(set(order))==f.n
            w['support']+=f.n*(len(f.old)+len(f.new))
            w['masks']+=1
            if w['support']>40000000:raise OverflowError('support')
            vals=list(map(f.cost,accumulate(order,or_)))
            row=sum(vals),max(vals),order
            best=min(best,row) if best else row
    return best
def run(use,tags0=cases):
    for tag in tags0:
        f,_,L=get(tag)
        w=Counter()
        try:
            val,peak,order=optimize(f,plan(tag),L,w,tag in tags,use)
            print('total',tag,val,peak-L,w,flush=True)
            print('witness',tag,[j.bit_length() for j in order],flush=True)
        except OverflowError as ex:print('cap',tag,ex,w,flush=True)
if __name__=='__main__':run(block)
