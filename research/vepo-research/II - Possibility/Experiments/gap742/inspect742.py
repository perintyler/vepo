from conditional742 import *
from effect_prices import witness
from repair_rules import labels,toggle,valid

def recover(args,ix,d,p,star):
    x,B,F,D,K=args
    extra={(668,),(694,)}
    assert tuple(ix.obs[647])==(668,694)
    other=Nearest(x,B,F|extra,D,K)
    assert (other.distance,other.count)==(60,2304)
    print("condition",other.distance,other.count,dict(other.work))
    w=Work()
    records=[]
    for k in [0,1,2,1149,1150,1151,1152,1153,2302,2303]:
        a,u,v=other.select(k,w)
        bill,r,s,c=witness(*args,a,60)
        assert bill[2]==60
        mask={i for i in u if u[i]!=v[i]}
        assert 668 in mask
        t=toggle(u,p)
        outside=sorted((a^d)-star)
        print("rank",k,outside,sorted(a&star),sorted(mask-p),sorted(p-mask),valid(t,F),labels(t,ix.obs)==ix.active^d,sorted(i for i in u if (r[i]!=s[i])!=(i in mask)))
        if outside:records.append((mask,outside))
    return records

if __name__=='__main__':recover(*setup())
