from pathlib import Path
import json, gc
from scope719 import cases
from factored_spectrum import FactoredSpectrum
from factored_query import Slice
from marginals803 import conditional, Budget
from effect_prices import witness

E=Path(__file__).parent
def trial(key,args,ref):
    assert json.loads(json.dumps(key))==ref['name']
    delay=8 if key in ['double','greedy',((16,0),5)] else 2
    z=FactoredSpectrum(*args,delay=delay)
    d=ref['d']
    q=Slice(z,d)
    weights=[j%13-6 for j in range(z.size)]
    work=Budget()
    out=dict(key=key,d=d,work=work,baseline=ref['price'])
    try:
        opt,pairs=conditional(q,weights,work)
        v,n=opt
        assert v==ref['signed'] and n==ref['ties']
        optional=[i for i,(a,b) in enumerate(pairs) if a and b and a[0]==b[0]]
        flexible=[i for i,(a,b) in enumerate(pairs) if a and b]
        gaps=[(abs(a[0]-b[0]),i,int(a[0]<b[0])) for i,(a,b) in enumerate(pairs) if a and b and a[0]!=b[0]]
        out.update(size=z.size,v=v,ties=n,optional=optional,flexible=len(flexible),
             strict=len(gaps),maxgap=max(gaps,default=None),pair=pairs,
             lockedin=sum(bool(b and b[0]==v and b[1]==n) for a,b in pairs))
        zero=Budget()
        base,counts=conditional(q,[0]*z.size,zero)
        assert base==(0,q.total)
        assert [r[1] if r else 0 for l,r in counts]==list(q.frequency)
        out.update(zero=zero)
        if key in ('double','greedy'):
            force=sum(map(abs,weights))+1
            if gaps:
                gap,i,bit=max(gaps)
                costs=weights.copy()
                costs[i]+=(-force if bit else force)
                ans=q.minimize(costs,Budget())
                assert (i in ans.changes)==bit
                assert (ans.cost+bit*force,ans.count)==pairs[i][bit]
                bill,old,new,ctrl=witness(*args,ans.changes,d)
                assert sum(old[t]!=new[t] for t in old)==d
                out.update(forced=bill,direct=ctrl)
            if optional:
                ii=max(optional,key=lambda j:abs(pairs[j][1][1]*2-n))
                costs=weights.copy()
                costs[ii]+=force
                extra=Budget()
                (m,k),cond=conditional(q,costs,extra)
                assert (m,k)==pairs[ii][0]
                deps=[]
                for j in optional:
                    if j==ii:continue
                    value=cond[j][1]
                    joint=value[1] if value[0]==v else 0
                    if joint*n!=k*pairs[j][1][1]:
                        deps.append((j,joint,pairs[j][1][1]))
                out.update(row=ii,absent=k,dependencies=deps,extra=extra)
    except OverflowError as e:out['unknown']=str(e)
    print(json.dumps(out,sort_keys=True))
if __name__=='__main__':
    saved=(E/'../native802/sweep.log').read_text().splitlines()
    for (key,args),line in zip(cases(),saved,strict=True):
        gc.collect()
        trial(key,args,json.loads(line))
