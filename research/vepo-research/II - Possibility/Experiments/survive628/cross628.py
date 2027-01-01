from run628 import *
from normal613 import counter
if __name__=='__main__':
    old=None
    for name in ['base','parse','direct','wide','ground']:
        V,C,D=inputs628(name) if name!='base' else inputs()[:3]
        if name=='direct':direct=set(C)
        if name=='ground':print("missing",len(direct-set(C)),len(set(last)-set(C)))
        elif name!='base':assert set(last)<=set(C)
        last=C
        w=Work()
        print(name,len(C))
        try:
            Q,A=project(V,C,D,w,False,1000000)
            assert not w['left']
            if old==None:old=Q
            print("minimal",len(Q),Counter(map(len,Q)),Q==old,len(set(Q)-set(old)),all(t<-offset for r in Q for t in r))
            n=counter(Q,{offset+j for j in D},w)
            print('requests',n,log2(n))
        except OverflowError as e:print('limit',str(e))
        finally:print(dict(w))
    for name in ['direct','wide','ground']:
        gc.collect()
        projected(name,True,35,True)
