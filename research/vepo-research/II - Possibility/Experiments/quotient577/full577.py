from final577 import *
B=tables()
w=Work()
tab=B[0][1]
ext={}
for t in range(512):
    d=m=0
    for i,(h,l) in enumerate(B[1:]):
        a,b=l[t>>i&1]
        d+=a
        m^=b
    for s,(a,b) in tab.items():
        ext[s|(t<<8)]=a+d,b^m
for mode in range(3):
    for k,o in solve(tab,mode,9,w):
        it=iter(range(8,17))
        order=[j if j>=0 else next(it) for j in o]
        dd=compile_dd(ext,order,mode)
        assert k==len(dd[1])-1 and k<=200000
        print(mode,k)
        w.charge('check',17*len(ext))
        assert all(check(dd,s)==(a,b if mode==2 else 0) for s,(a,b) in ext.items())
        del dd
print(dict(w))
