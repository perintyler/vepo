from union857 import *
from ladder853 import valid,records,toggle
from effect_spectrum import EffectSpectrum
E=Path(__file__).parent

def forbid(V,ext,local,weights,cap,w):
    n=len(V)
    if n>12 or n+len(ext)>16:raise OverflowError('scope')
    count=1<<n
    w.charge('subsets',count<<len(ext),2000000)
    amounts=[0]
    for i in V:amounts.extend([d+weights[i] for d in amounts])
    idx={i:1<<j for j,i in enumerate(V)}
    clauses=[]
    for env in range(1<<len(ext)):
        X={i for j,i in enumerate(ext) if env>>j&1}
        active=[(sum(idx[i] for i in N),sum(idx[i] for i in P)) for N,P,t in local if not X&t]
        ok=1;bad=0
        for m in range(1,count):
            w.charge('tested',len(active))
            if any(m&a==a and not m&p for a,p in active):continue
            sub=m
            while sub:
                w.charge('moves',1)
                if amounts[sub]<=cap and ok>>(m^sub)&1:
                    ok|=1<<m
                    break
                sub=(sub-1)&m
            else:bad|=1<<m
        guard=tuple(-i if i in X else i for i in ext)
        w['negative']+=bad.bit_count()
        while bad:
            m=(bad&-bad).bit_length()-1
            cube=1<<m
            clause=[]
            for j,i in enumerate(V):
                w.charge('cube_words',(count+63)//64)
                t=1<<j
                wider=cube|(cube>>t if m&t else cube<<t)
                if wider&ok:clause.append(-i if m&t else i)
                else:cube=wider
            assert cube.bit_length()<=count and not cube&ok
            bad&=~cube
            w.charge('nogood',len(guard)+len(clause),2000000)
            clauses.append(guard+tuple(clause))
    return clauses

def cuts(weights,rules,cap,w):
    result=set()
    for g in components(weights,rules,w)[0]:
        if sum(weights[i] for i in g)<=cap:continue
        for sign,part in zip([1,-1],context(g,rules,w)):
            ext=sorted(set().union(*(t for n,p,t in part)))
            for c in forbid(sorted(g),ext,part,weights,cap,w):
                result.add(tuple(sign*t for t in c))
    return result

def compile_path(A,C,H,cap,w):
    groups,rules=lifetime(A,C,H,w)
    weights={i:len(g) for i,g in groups.items()}
    clauses=cuts(weights,rules,cap,w)
    def lit(t):
        i=groups[abs(t)][0]
        return i if (t>0)==C[i] else -i
    extra={tuple(map(lit,c)) for c in clauses}
    pins={(i if A[i] else -i,) for i in A if A[i]==C[i]}
    return groups,rules,weights,extra,set(H)|pins|extra

def expand(A,C,H,groups,rules,weights,cap,delta,w):
    T={i for i,g in groups.items() if g[0] in delta}
    result=ordered(weights,rules,cap,T,w)
    assert result is not None
    def flatten(side):return [sorted(i for j in row for i in groups[j]) for row in side]
    left,right=map(flatten,result)
    steps=left+right
    assert {j for block in left for j in block}==delta and max(map(len,steps))<=cap
    verify(A,C,H,steps,w)
    return steps,len(left)

def trial(A,C,H,cap,L,prior,out,w):
    groups,rules,weights,extra,hard=compile_path(A,C,H,cap,w)
    order=sorted(A)
    ix=EffectSpectrum(A,set(),hard,{},[(0,(i,),1) for i in order])
    out.update(compile=ix.work,counts=ix.counts,cuts=sorted(extra),old=valid(L,hard))
    assert set(map(str,ix.counts))==set(prior['static'])
    for d,n in ix.counts.items():
        assert prior['ideal'].get(str(d),0)<=n<=prior['static'][str(d)]
    d=prior['mid']
    rank=ix.counts[d]//2
    bits=ix.select(d,rank,w)
    assert ix.address(bits,w)==(d,rank)
    delta={order[i] for i in bits}
    assert len(delta)==d and valid(toggle(A,delta),hard)
    path,split=expand(A,C,H,groups,rules,weights,cap,delta,w)
    out.update(path=path,split=split,rank=rank,mid=d,selected=sorted(delta))

if __name__=='__main__':
    prior={(r['key'],r['tag']):r for r in map(json.loads,(E.parent/'ideals856/main.log').read_text().splitlines())}
    for (k,t,A,C,H,steps),rec in zip(inputs(),records(),strict=True):
        w=Budget()
        out=dict(key=k,tag=t,cap=max(map(len,steps)),work=w)
        try:trial(A,C,H,out['cap'],rec[-2],prior[k,t],out,w)
        except OverflowError as exc:out['unknown']=str(exc)
        print(json.dumps(out,sort_keys=True),flush=True)
