from forced import _requirements
def split(d,k,B,budget=30000):
    req=_requirements(d,50000)
    tab={( (1,), )*k:(0,)*k}
    steps=0
    for i in range(len(d)):
        loc={x:j for j,x in enumerate(req[i])}
        low=(1<<i)-1
        moves=[(loc[x&low],-1 if x>>i else loc[x|(d[i]&low)]) for x in req[i+1]]
        out={}
        for vec,masks in tab.items():
            skip=[tuple(v[a] for a,b in moves) for v in vec]
            for j,v in enumerate(vec):
                if j and v==vec[j-1]:continue
                steps+=1
                if steps>budget:raise OverflowError((i,len(tab),len(out)))
                take=tuple(v[a]+(0 if b<0 else v[b]) for a,b in moves)
                if take[0]>B:continue
                new=sorted((take if x==j else skip[x],m|(1<<i) if x==j else m) for x,m in enumerate(masks))
                key=tuple(x for x,m in new)
                if sum(x[0] for x in key)+len(d)-i-1<=B*k:
                    out[key]=tuple(m for x,m in new)
        tab=out
        if not tab:return None,steps
    return min(tab.items(),key=lambda t:max(v[0] for v in t[0])),steps
