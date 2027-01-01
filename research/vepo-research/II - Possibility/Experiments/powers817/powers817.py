from factored_spectrum import *
from face815 import *
class Direct:
    """Distance counts over distinct visible edits, without order-dependent ranks."""

    def __init__(self, model, base, final, callers, chunks, delay=2):
        require(type(delay) is int and 0 <= delay <= 16000)
        self.work = Budget()
        self.arithmetic = Budget()
        self.size = len(chunks)
        self.counts = {}
        rows, payments, flags = formula(model, base, final, callers, chunks, self.work)
        try:
            simple, visible, fixed, expand = reduce_formula(rows, set(flags), self.work)
            if len(visible) > 8192:
                raise OverflowError("visible mask")
            self.names = sorted(visible)
            self.on = {j for i, j in flags.items() if i in fixed}
            self.signs = {j: expand[i] for i, j in flags.items() if i in expand}
            cost = Counter(expand[i] for i in payments if i in expand)
            seq = elimination_order(simple, visible, expand, self.work, delay)
            recipe = Recipe(self.work)
            root = Histograms(seq, recipe, self.work).compile(seq, simple, visible, cost, len(payments & fixed))
        except Infeasible:
            return
        self.nodes = [None]
        self.circuit = Coefficients(self.arithmetic)
        self.root = Builder(self).factor(recipe, root)
def expand(row,k,w):
    if k==0:return row
    w.charge('bin_terms',k+1)
    poly={0:1}
    for i in range(k):poly[i+1]=bounded(poly[i]*(k-i)//(i+1))
    return mul(row,poly,w,'expansion')

def mul(a,b,w,label='pairs'):
    row={}
    w.charge(label,len(a)*len(b))
    for i,x in a.items():
        for j,y in b.items():
            if i+j not in row:w.charge("temp",1,2000000)
            row[i+j]=bounded(row.get(i+j,0)+x*y)
    return row

def peel(row,k,w):
    while len(row)>1:
        lo,hi=min(row),max(row)
        w.charge("divtest",len(row))
        if sum(n if i%2 else -n for i,n in row.items()):break
        w.charge("div",hi-lo+1)
        prev=0
        new={}
        for i in range(lo,hi+1):
            prev=row.get(i,0)-prev
            if prev<0:break
            if prev:new[i]=prev
        else:
            assert not prev
            k+=1
            w.charge("removed",1)
            row=new
            continue
        break
    return row,k

def compile_face(z,w,A=1,B=1):
    off,price=prices(z,w)
    order,_=reachable(z,z.root,w)
    scores={0:0};keep={};power={}
    def score(e):
        return scores[e.proof]+A*e.shift-B*price(e.bits)
    for p in order:
        op,x,y=z.nodes[p]
        if op=='power':
            shift=tied=val=0
            w.charge("group",len(x))
            for a,b in x:
                s,t=-B*price(a),A*y-B*price(b)
                shift+=int(s<t)*y
                tied+=s==t
                val+=max(s,t)
            scores[p]=val
            power[p]=(shift,tied,y)
        elif op=='add':
            top=scores[p]=max(score(x),score(y))
            keep[p]=[e for e in (x,y) if score(e)==top]
        else:
            scores[p]=scores[x.proof]+scores[y.proof]
    best=score(z.root)-B*off
    order,uses=reachable(z,z.root,w,keep)
    w['retained']=len(order)
    done={0:({0:1},0)}
    for p in order:
        op,x,y=z.nodes[p]
        if op=='power':
            shift,tied,step=power[p]
            if step==1:row,k={shift:1},tied
            elif step==0:row,k={shift:bounded(1<<tied)},0
            else:
                row={shift+i*step:bounded(comb(tied,i)) for i in range(tied+1)}
                k=0
        elif op=='add':
            k=min(done[e.proof][1] for e in keep[p])
            row={}
            for e in keep[p]:
                r,h=done[e.proof]
                wide=expand(r,h-k,w)
                w.charge("extend",len(wide))
                for d,n in wide.items():row[d+e.shift]=bounded(row.get(d+e.shift,0)+n)
        else:
            a,m=done[x.proof];b,n=done[y.proof]
            row,k=mul(a,b,w),m+n
        if op!='add' or len(keep[p])>1:row,k=peel(row,k,w)
        w.charge('residual',len(row),2000000)
        done[p]=row,k
    return scores,done

def solution(z,w):
    scores,done=compile_face(z,w)
    off,price=prices(z,w)
    r=z.root
    m=scores[r.proof]+r.shift-price(r.bits)-off
    row,k=done[r.proof]
    poly=expand(row,k,w)
    return m,{d+r.shift:n for d,n in poly.items()},k,len(row)

