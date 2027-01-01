from gate932 import *
from random import Random
E=Path(__file__).parent

class System:
    def __init__(self,hard,soft,w):
        self.w=w
        self.table=[(None,c) for c in sorted(hard)]
        self.table += [(j,c) for j in sorted(soft) for c in soft[j]]
        self.by=defaultdict(list)
        self.units=[]
        for j,(group,c) in enumerate(self.table):
            w.charge('clause',len(c),2000000)
            if len(c)<=1:self.units.append(j)
            for i in c:self.by[-i].append(j)
    def refute(self,skip):
        w=self.w
        w.charge('queries',1,1000)
        todo=self.units.copy()
        reason={}
        for j in todo:
            group,c=self.table[j]
            w.charge('scans',1+len(c))
            if group in skip or any(t in reason for t in c):continue
            free=[t for t in c if -t not in reason]
            if not free:
                used={j}
                pending=[-t for t in c]
                for t in pending:
                    k=reason[t]
                    if k in used:continue
                    used.add(k)
                    pending.extend(-s for s in self.table[k][1] if s!=t)
                trail=[k for k in reason.values() if k in used]+[j]
                w.charge('proof',len(trail),200000)
                proof=[self.table[k] for k in trail]
                check(proof)
                return proof
            if len(free)==1:
                t=free[0]
                reason[t]=j
                todo.extend(self.by[t])
        return None

def check(proof):
    false=set()
    for _,row in proof[:-1]:
        t,=set(row)-false
        assert -t not in false
        false.add(-t)
    assert set(proof[-1][1])<=false

def pack(hard,soft,w):
    s=System(hard,soft,w)
    used=set()
    proofs=[]
    while True:
        p=s.refute(used)
        if p is None:return proofs
        keys={i for i,row in p if i is not None}
        assert keys and not used&keys
        proofs.append(p)
        used.update(keys)

def encode(a,b,F,B,obs,fix,w):
    V=set(a)
    n=max(V)
    hard=gate(F,B,a)
    soft={}
    for j,x in enumerate([a,b],1):
        off=j*n
        def shift(t):return t+off if t>0 else t-off
        S=F|signed(obs,labels(x,obs))
        units=closure(S,V,w)[2] if not fix else {lit(i,x) for i in V}
        hard|={tuple(shift(t) for t in c) for c in S}
        hard|={(shift(t),) for t in units}
        for i in V:
            if a[i]==b[i]:soft[shift(i)]=[(-i,shift(i)),(i,-shift(i))]
    return hard,soft,n

def panels():
    from peel926 import src
    records=list(map(json.loads,(E.parent/'gate932/main.log').read_text().splitlines()))[1:]
    for r in records:
        key=r['key']
        z,F=src('both' if r['both'] else 'co',key)
        f=E.parent/('cross927' if r['both'] else 'routes920')/'main.log'
        s=next(q for q in map(json.loads,f.read_text().splitlines()) if q['key']==key)
        a,b=[{i:i in l for i in z['V']} for l in [s['start'],s['end']]]
        obs={j:tuple(ts) for j,(_,ts,n) in enumerate(z['K'])}
        yield r,a,b,F,obs,set(r['gates'][-1]['ids'])

def tests():
    rng=Random(933)
    d=Counter()
    for step in range(200):
        V=set(range(1,6))
        models=[{i:bool(k>>(i-1)&1) for i in V} for k in range(32)]
        def clause():
            return tuple(i*rng.choice([-1,1]) for i in rng.sample(sorted(V),rng.randint(1,3)))
        hard={c for c in [clause() for _ in range(10)] if valid(models[0],[c])}
        soft={i:[clause(),clause()] for i in range(10)}
        lb=len(pack(hard,soft,Budget()))
        optimum=min(sum(not valid(x,r) for r in soft.values()) for x in models if valid(x,hard))
        assert lb<=optimum
        d['cases']+=1
        d['exact']+=lb==optimum
        d['lower']+=lb
        d['opt']+=optimum
    print(json.dumps(d,sort_keys=True),flush=True)

def main():
    tests()
    for r,a,b,F,obs,B in panels():
        if r['key']==80:
            w=Budget()
            p=System(gate(F,B,a),{},w).refute(set())
            assert p is not None
            print(json.dumps(dict(key=80,proof=p,work=w)),flush=True)
            continue
        x=r['gates'][0]
        z={i:i in x['witness'] for i in a}
        assert valid(z,gate(F,B,a))
        for fix in [True,False]:
            w=Budget()
            w.charge('live',128)
            hard,soft,n=encode(a,b,F,B,obs,fix,w)
            proofs=pack(hard,soft,w)
            joint=z|{i+n:a[i] for i in a}|{i+2*n:b[i] for i in b}
            assert valid(joint,hard)
            val=sum(not valid(joint,rows) for rows in soft.values())
            assert len(proofs)<=val
            if 'prior' in x:assert r['distance']+len(proofs)<=x['prior']
            cores=[sorted({g for g,c in p if g is not None}) for p in proofs]
            print(json.dumps(dict(key=r['key'],both=r['both'],canonical=fix,n=n,proofs=proofs,cores=cores,
                      lower=len(proofs),candidate=val,work=w),sort_keys=True),flush=True)
if __name__=='__main__':main()
