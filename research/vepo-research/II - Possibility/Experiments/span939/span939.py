from cores933 import *
from itertools import chain
E=Path(__file__).parent

def solve(a,b,F,B,r):
    V=set(a)
    w=r['work']=Budget()
    w.charge('live',128)
    n=max(V)
    def shift(i):return i+n if i>0 else i-n
    def join(x,y):return x|{i+n:y[i] for i in V}
    hard=set(F)|{tuple(shift(i) for i in row) for row in F}
    hard|={(lit(i,a),) for i in B}|{(shift(lit(i,b)),) for i in B}
    soft={i:[(-i,i+n),(i,-i-n)] for i in V-B}
    S=System(hard,soft,w)
    seeds=[join(a,toggle(a,B)),join(toggle(b,B),b),join(a,b)]
    r.update(lower=len(B),ids=sorted(B),rounds=[])
    def attempt(skip,cap,seen):
        if skip in seen:return
        seen.add(skip)
        w.charge('live',128)
        used=set(skip)
        root=None
        packed=[]
        while True:
            proof=S.refute(used)
            if proof is None:break
            core={j for j,c in proof if j is not None}
            assert core and not core&used
            if root is None:root=core
            packed.append(sorted(core))
            used.update(core)
            if len(skip)+len(packed)>cap:break
        if not skip:
            r['rounds'].append(dict(cap=cap,packed=packed))
        if len(skip)+len(packed)>cap:return
        if not root:
            w.charge('solves',1)
            rows=hard|set(chain.from_iterable(soft[j] for j in soft if j not in skip))
            M=Models(set(seeds[0]),rows,seeds,w)
            x=M.find(set())
            if x is not None:
                u,v=[{i:x[i+k] for i in V} for k in [0,n]]
                delta={i for i in V if u[i]!=v[i]}
                assert valid(u,F) and valid(v,F) and B<=delta<=B|skip
                assert all(u[i]==a[i] and v[i]==b[i] for i in B)
                return u,v,delta
            root=soft.keys()-skip
        if len(skip)==cap:return
        for i in sorted(root):
            found=attempt(skip|{i},cap,seen)
            if found:return found
    for cap in range(33):
        found=attempt(frozenset(),cap,set())
        if found:
            u,v,delta=found
            assert len(delta)==r['lower']
            r.update(pre=sorted(i for i in V if u[i]),post=sorted(i for i in V if v[i]),
                     delta=sorted(delta),exact=len(delta))
            return
        r['lower']+=1

def controls():
    X=[{i:bool(u>>(i-1)&1) for i in [1,2,3]} for u in range(8)]
    d=Counter()
    for family in range(256):
        good={j for j in range(8) if family>>j&1}
        F={tuple(-lit(i,x) for i in x) for j,x in enumerate(X) if j not in good}
        for B in [{1},{1,2}]:
            old=[u for u in good if not any(X[u][i] for i in B)]
            new=[u for u in good if all(X[u][i] for i in B)]
            if not old or not new:continue
            r={}
            solve(X[min(old)],X[min(new)],F,B,r)
            assert r['exact']==min((u^v).bit_count() for u in old for v in new)
            d['checked']+=1
            d['extra']+=r['exact']>len(B)
    print(json.dumps(d,sort_keys=True),flush=True)

def main():
    controls()
    old=list(map(json.loads,(E.parent/'semantic938/main.log').read_text().splitlines()))[1:]
    for ref,(q,a,b,F,obs,_) in zip(old,panels(),strict=True):
        assert q['key']==ref['key'] and q['both']==ref['both']
        for gate in ref['gates']:
            if not gate['impossible']:continue
            r=dict(key=q['key'],both=q['both'])
            try:solve(a,b,F,set(gate['ids']),r)
            except OverflowError as exc:r['error']=str(exc)
            print(json.dumps(r,sort_keys=True),flush=True)
if __name__=='__main__':main()
