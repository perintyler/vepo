from live725 import *
from image_front import signed
for key,args in cases():
    if key!=((16,0),7):continue
    x,B,F,D,K=args
    a=Reform(args)
    seq,plain,*_=views(a)
    freq=Counter(abs(t) for c in a.rows for t in c)
    ids=sorted(a.channels,key=lambda j:(-freq[abs(a.channels[j])],j))
    want=Live(seq,seq).solve(a,seq)
    for j in ids[:2]:
        result=None
        for y,n in [({j},set()),(set(),{j})]:
            t=Live(seq,seq).solve(a,seq,y,n)
            obs={j:K[j][1]}
            ix=EffectFamily(x,B,set(F)|signed(obs,labels(x,obs)^y),D,K)
            assert bool(ix.count)==bool(t)
            if t:assert ix.root[1]==t[2]
            result=combine(result,t,False)
        assert result==want
        print(j,'ok',want[2:])
