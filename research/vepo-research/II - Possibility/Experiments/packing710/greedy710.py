from form710 import *
def extend(rows,order,w):
    initial,R=simplify_units(rows,w)
    fixed=set(initial)
    for i in order:
        if i in fixed or -i in fixed:continue
        v=simplify_units(R+[(i,)],w)
        if v is None:continue
        u,R=v
        fixed.update(u)
    return fixed,R
def finish(rows,fixed,R,w,depth=0):
    if depth>150:raise OverflowError('depth')
    w.charge('branch',1,10000)
    if not R:return fixed
    t=min(R,key=lambda q:(len(q),q))[0]
    for v in [t,-t]:
        z=simplify_units(R+[(v,)],w)
        if z is None:continue
        more,left=z
        ans=finish(rows,fixed|more,left,w,depth+1)
        if ans is not None:return ans
def record_model(args,opts,rows,model):
    x,B,F,D,K=args
    assert all(any(t in model for t in q) for q in rows)
    assert not any(-t in model for t in model)
    sel=[opts[i] for i in sorted(model) if i in opts]
    x={i:i in model for i in x}
    assert valid(x,B)
    return x,sel
def greedy(args,opts,rows,G,order):
    w=Work()
    fixed,R=extend(rows,order,w)
    x0,B,F,D,K=args
    print('proposal',len(set(opts)&fixed),len(R),dict(w))
    # Disconnected residuals can have long depth. Prefer a complete assignment by propagation.
    pending=sorted({abs(t) for r in R for t in r})
    for i in pending:
        if i in fixed or -i in fixed:continue
        if not R:break
        for t in [-i,i]:
            z=simplify_units(R+[(t,)],w)
            if z:
                u,R=z
                fixed.update(u)
                break
        else:return None
    assert not R
    x,sel=record_model(args,opts,rows,fixed)
    print('done',len(sel),dict(w))
    return x,sel
if __name__=='__main__':
    args,opts,rows,G=input_data()
    order=sorted(G,key=lambda i:len(G[i]))
    ans=greedy(args,opts,rows,G,order)
    if ans:
        x,s=ans
        print('cert',json.dumps([sorted(i for i in x if x[i]),s]))
        d=(x,*args[1:],s)
        c=test(*d)
        n=exact(*d)
        assert n is None or n>=1<<len(c)
