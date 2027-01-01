from buffer881 import *
from route_components import endpoints,Route
from route_image import SymbolicRoute
from route_address import select
from route_branch import BranchSpectrum
from route_packets import compact
from effect_spectrum import EffectSpectrum
from repair_rules import valid,labels
from attached_rules import TRUE

def args(z):
    x,y=[{i:i in bits for i in z['V']} for bits in z['inputs']]
    B,F=[set(map(tuple,z[t])) for t in ('B','F')]
    K=[(p,tuple(q),n) for p,q,n in z['K']]
    assert valid(x,B) and valid(y,B)
    return x,y,F,K

def solve(z,kind,r):
    x,y,H,K=args(z)
    obs={i:q for i,(_,q,_) in enumerate(K)}
    w=r['work']=Budget()
    r['stage']='endpoints'
    A,C,cap=endpoints(set(x),H,obs,labels(x,obs),labels(y,obs),w)
    d=sum(A[i]!=C[i] for i in A)
    r.update(start=sorted(i for i in A if A[i]),endbits=sorted(i for i in C if C[i]),peak=cap,distance=d)
    r['stage']='compile'
    symbolic=kind=='symbolic'
    route=(SymbolicRoute if symbolic else Route)(A,C,H,cap,w)
    r.update(cuts=sorted(route.cuts),stage='rank')
    def factory(*args):
        cls=BranchSpectrum if symbolic else EffectSpectrum
        q=cls.__new__(cls)
        try:cls.__init__(q,*args)
        finally:r.setdefault('compilers',[]).append(q.work)
        return q
    mid=select(A,C,route.rows,K,d//2,(d+1)//2,None,r,factory)
    if mid is None:
        r.update(stage='empty')
        return
    r.update(stage='path',selected=sorted(i for i in mid if mid[i]))
    steps,split=route.expand(mid,w)
    if symbolic:
        r['stage']='packing'
        steps,split,r['packing']=compact(route,mid,steps,split,w)
    assert max(map(len,steps),default=0)==cap
    r.update(stage='done',steps=steps,split=split)

def main(kind,key):
    row=next(z for z in map(json.loads,(E/'data.log').read_text().splitlines()) if z['key']==key)
    r=dict(key=key,end=row['end'],stage=row['stage'],kind=kind)
    if 'error' in row:r.update(error=row['error'])
    else:
        try:solve(row,kind,r)
        except (ValueError,OverflowError,RuntimeError) as exc:r.update(error=error(exc))
    print(json.dumps(r,sort_keys=True))
if __name__=='__main__':main(sys.argv[1],int(sys.argv[2]))
