from headrun615 import *
V,C,H,L,N,K,n=instance()
weights=next(w for name,w,_,_ in queries(H,L,N) if name=='signed0')
g={j:10000*b for j,b in weights.items()}
A=[]
for t in [735,-735]:
    try:
        r=solve((V,C+[(t,)],H,L,N,K,n),g)
        A.append(r[0])
        print('branch',t,r[0]/n)
    except OverflowError as e:print('stop',str(e))
if len(A)==2:
    expected=int(next(t.split()[2] for t in Path(__file__).with_name('suite.log').read_text().splitlines() if t.startswith('ok mixed ')))
    assert min(A)==expected
    print('verified',min(A)/n)
