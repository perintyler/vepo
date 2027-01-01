from median770 import *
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
        p=path/'greedy.log' if key=='greedy' else path.parent/'gradient769/scope.log'
        prefix='counts '+str(key)+' '+str(d)+' '
        counts=ast.literal_eval(next(line[len(prefix):] for line in p.read_text().splitlines() if line.startswith(prefix)))
        n=z.counts[d]
        try:
            x,v,t,lb,mid,r=solve(z,d,counts,w)
            bill,old,new,ctrl=witness(*args,x,d)
            print('ok',key,d,len(x),bill,lb/n,v/n,mid/n,t,dict(w))
            print('exact',key,d,v,t,lb,mid,r,sorted(x),dict(ctrl))
        except OverflowError as e:print('unknown',key,d,str(e),dict(w))
if __name__=='__main__':
    for key,args in cases():
        if key in sample:trial(key,args)
