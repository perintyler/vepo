from blockdp import *
from fractions import Fraction

def residual(f,x,y):
    # incremental cost at x, optional digits y minus x
    t=SimpleNamespace(U=x^y,old=Counter(),new=Counter())
    for m,v in f.old.items():
        if not m&x and m&y:t.old[m&y]+=v
    for m,v in f.new.items():
        if not m&~y and m&~x:t.new[m&~x]+=v
    t.total=t.old.total()
    t.cost=lambda z:Family.cost(t,z)
    t.n=t.U.bit_count()
    assert t.cost(t.U)==f.cost(y)-f.cost(x)
    return t
def lighten(t):
    weight=t.old.pop(t.U,0)
    t.total-=weight
    return weight
def cuts(f,M,C,w):
    O=M^C
    t=residual(f,O,M)
    h=lighten(t)
    parts=safechain(t,w)
    return h,[(x.bit_count(),t.cost(x)) for x in parts],t,parts
def safechain(t,w):
    view=SimpleNamespace(**vars(t))
    view.total=max(t.total,t.new.total())
    return chain(view,w)
def guard(f,M,C,w):
    h,knots,t,parts=cuts(f,M,C,w)
    out=[]
    w['support']+=(M^C).bit_count()*(2*C.bit_count()+1)*(len(f.old)+len(f.new))
    assert w['support']<=40000000
    for b in bits(M^C):
        z=max(f.cost(j|b)-f.cost(j) for j in bits(C))
        delta=max(f.cost(b)+(k-1)*z-v-h for k,v in knots)
        out.append((delta,b.bit_length(),z))
    return sorted(out,reverse=True),t,parts

def run():
    for tag,f,M,p in series():
        b,(lo,avoid,*_),c=next(boundary(f,plan(tag),max(map(f.cost,get(tag)[1])),Counter()))
        hi=f.U^avoid
        for domain in (M,hi):
            w=Counter()
            C=f.old.most_common(1)[0][0]&domain
            O=domain^C
            guardrows,t,parts=guard(f,domain,C,w)
            a=residual(f,0,O)
            front=safechain(a,w)
            blocks=lambda parts:max((i^j).bit_count() for i,j in zip(parts,parts[1:]))
            try:
                left,P=solve(a,front,w)
                right,Q=solve(t,parts,w)
                order=P+Q
                values=list(map(f.cost,accumulate(order,or_)))
                partial=sum(values),max(values)
            except OverflowError as ex:partial=('cap',str(ex))
            print(tag,domain.bit_count(),guardrows[:1],[d for d in guardrows if d[0]>0],blocks(front),blocks(parts),partial,w,flush=True)
if __name__=='__main__':run()
