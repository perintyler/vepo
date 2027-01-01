from address766 import *
from shape764 import get
from effect_prices import witness

def trial(key,args):
    gc.collect()
    memory()
    a=Reform(args)
    seq=biased(a,8 if key==((16,0),5) else 2)[0]
    z=Index(seq)
    try:
        t=z.solve(a,seq)
        d,c=get(key)
        assert t=={d+j:f for j,f in enumerate(c) if f}
        mode=max(t,key=t.get)
        tried=0
        for fee in sorted({min(t),mode,max(t)}):
            for r in sorted({0,t[fee]//2,t[fee]-1}):
                x=z.select(fee,r)
                assert z.address(x)==(fee,r)
                tried+=1
                if fee in (mode,max(t)) and r==t[fee]//2:
                    try:
                        bill,old,new,w=witness(*args,x,fee)
                        print("direct",key,fee,len(x),bill,dict(w))
                    except (OverflowError,RecursionError) as e:print("miss",key,fee,str(e))
        print("ok",key,tried,dict(z.w))
    except (OverflowError,RecursionError) as e:print("unknown",key,str(e),dict(z.w))
if __name__=="__main__":
    for key,args in cases():trial(key,args)
