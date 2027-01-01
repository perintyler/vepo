from origins860 import *
from routable858 import compile_path,inputs,json,Path
from donors837 import cases
E=Path(__file__).parent

def data():
    source={k:args[-1] for k,j,args in cases() if not j}
    prior={(r['key'],r['tag']):r for r in map(json.loads,(E.parent/'routable858/main.log').read_text().splitlines())}
    for k,t,A,C,H,steps in inputs():
        old=prior[k,t]
        w=Budget()
        *_,extra,hard=compile_path(A,C,H,old['cap'],w)
        assert sorted(extra)==list(map(tuple,old['cuts']))
        yield k,t,A,C,hard,source[k],{int(i):v for i,v in old['counts'].items()},w
def trial(A,C,H,K,counts,r):
    d=max(counts)
    w=r['work']=Budget()
    hist=compute(A,H,K,w)
    lo,hi,full=Counter(),Counter(),Counter()
    holes=gap=mid=interval=0
    for m,n in hist.items():
        a=(m&-m).bit_length()-1
        b=m.bit_length()-1
        lo[a]+=n;hi[d-b]+=n
        if a<=d-d//2 and b>=d//2:interval+=n
        if m&(1<<(d//2)|1<<(d-d//2)):mid+=n
        if m.bit_count()<b-a+1:holes+=n
        if a<b:gap+=n
        w.charge('positions',m.bit_count())
        while m:
            x=m&-m;m-=x
            full[x.bit_length()-1]+=n
    assert set(full)==set(counts) and all(full[i]<=counts[i] for i in full)
    r.update(hist=hist,full=full,mid=mid,interval=interval,gap=gap,holes=holes,total=sum(hist.values()),physical=sum(counts.values()))
    for tag,x,target in [('old',A,lo),('new',C,hi)]:
        z=EffectSpectrum(x,pins(x),H,{},K)
        assert z.counts==target
        r[tag]=z.work

if __name__=='__main__':
    for k,t,A,C,H,K,counts,w in data():
        r=dict(key=k,tag=t,discovery=w)
        try:trial(A,C,H,K,counts,r)
        except OverflowError as exc:r['unknown']=str(exc)
        print(json.dumps(r,sort_keys=True),flush=True)
