from chain437 import *

def window(ss,a,b,x,start,end,groups,L,h):
    def bit(s):
        t=ss[len(s)]
        return 1<<t.all.index(t.t.bits[s])
    right={n:t.m for n,t in ss.items()}
    for s in x[end:]:right[len(s)]^=bit(s)
    seq=x[start:end]
    y=[s for s in reversed(seq) if len(s) not in groups]
    active=[s for s in seq if len(s) in groups]
    moves=[(len(s),bit(s)) for s in active]
    p,q=map(sum,zip(*(ss[n].cost(z) for n,z in right.items())))
    out=[(p,q)]
    for s in y:
        n=len(s)
        u,v=ss[n].cost(right[n])
        right[n]^=bit(s)
        f,g=ss[n].cost(right[n])
        p+=f-u
        q+=g-v
        out.append((p,q))
    total=(1<<len(active))-1
    deltas={0:(0,0)}
    def adjust(z):
        if z not in deltas:
            if len(deltas)>=125000:raise OverflowError("delta")
            i=z&-z
            n,c=moves[i.bit_length()-1]
            m=right[n]
            for j in bits(z^i):
                length,mask=moves[j.bit_length()-1]
                if length==n:m^=mask
            u,v=ss[n].cost(m)
            f,g=ss[n].cost(m^c)
            r,s=adjust(z^i)
            deltas[z]=r+f-u,s+g-v
        return deltas[z]
    live={0:0}
    history=[]
    size=len(a).bit_length()
    count=0
    for i in range(1,len(seq)+1):
        cand={}
        for z,w in live.items():
            extra=i-1-z.bit_count()<len(y)
            L.charge("edges",(total^z).bit_count()+extra)
            if extra and (z not in cand or cand[z][0]>w):cand[z]=w,0
            for c in bits(total^z):
                child=z^c
                if child not in cand or cand[child][0]>w:cand[child]=w,c
            if len(cand)>80000:raise OverflowError("candidate")
        parent={}
        live={}
        for z,(w,c) in cand.items():
            p,q=out[i-z.bit_count()]
            u,v=adjust(z)
            value=max(p+u-a[end-i],q+v-b[end-i])
            assert min(p+u-a[end-i],q+v-b[end-i])>=0
            if value<=h:
                live[z]=w+(1<<(size*value))
                parent[z]=c
                if len(live)>30000:raise OverflowError("live")
        count+=len(live)
        if count>300000:raise OverflowError("parents")
        L.charge("parents",len(live))
        history.append(parent)
    z=total
    result=x[:start]
    for i in range(len(seq),0,-1):
        c=history[i-1][z]
        result.append(active[c.bit_length()-1] if c else y[i-z.bit_count()-1])
        z^=c
    assert z==0
    return result+x[end:]
