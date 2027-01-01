from bills771 import *
from shape764 import get
def trial(key,args):
    gc.collect()
    memory()
    z=EffectSpectrum(*args,delay=8 if key in ['greedy',((16,0),5)] else 2)
    lo,c=get(key)
    assert z.counts=={lo+j:v for j,v in enumerate(c) if v}
    for d in sorted({lo,max(z.counts,key=z.counts.get)}):
        w=Budget()
        path=Path(__file__).parent
        p=path.parent/'median770/greedy.log' if key=='greedy' else path.parent/'gradient769/scope.log'
        prefix='counts '+str(key)+' '+str(d)+' '
        counts=ast.literal_eval(next(line[len(prefix):] for line in p.read_text().splitlines() if line.startswith(prefix)))
        n=z.counts[d]
        weights=[size for _,_,size in args[-1]]
        lines=(path.parent/'median770/scope.log').read_text().splitlines()
        ref=next(s for s in lines if s.startswith('exact '+str(key)+' '+str(d)+' '))
        prior=int(ref.split('exact '+str(key)+' '+str(d)+' ')[1].split()[0])
        y=ast.literal_eval(ref[ref.index('['):ref.index(']')+1])
        reference=sum(weights[j] for j in y)
        for cheap in (False,True):
            w=Budget()
            try:
                x,v,b,t,r=solve(z,d,counts,w,weights,cheap)
                bill,old,new,ctrl=witness(*args,x,d)
                assert bill[1]==b
                if not cheap:
                    assert v==prior and b<=reference
                    cap=b
                else:assert v>=prior and b<=cap
                print("ok",key,d,cheap,len(x),bill,reference,v/n,t)
                print("exact",key,d,cheap,v,t,r,sorted(x),dict(w),dict(ctrl))
            except OverflowError as e:print("unknown",key,d,cheap,str(e),dict(w))
if __name__=='__main__':
    for key,args in cases():
        if key in sample:trial(key,args)
