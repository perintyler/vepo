from mix592 import *
from q588 import domain
for p,C,J,ix,S,trans,P,M,B,A in [domain(),reach()]:
    print('oracle',digest([sorted(B),sorted((sorted(g),d) for g,d in A.items())]))
    if hasattr(ix,'tables'):
        H,T=ix.tables[0]
        old=clean()[0][1]
        always=sum(1<<j for j in [1864,1865,1866,1867,1868,1869,1870,1876,1877])
        h0=H[:8]
        Z=[set(h0[j] for j in bits(s)) for s in range(256)]
        signedfix=multi(p,Z,{i:b for i,b in ix.reference.items()},C+[(-2209,)],Work())
        delta=Counter()
        for s in range(256):
            m=old[s][1]
            y=assignment(ix.reference,m)
            for t,r in signedfix.items():
                if abs(t)<pay and r>>s&1:y[abs(t)]=t>0
            diff=T[s][1]^sum(1<<i for i in y if y[i]!=ix.reference[i])
            delta[m>>2209&1,diff^always if diff else 0,bool(diff)]+=1
        print('reset',delta)
