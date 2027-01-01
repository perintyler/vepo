from formula636 import formulas
from build666 import *
from random import Random
from statistics import median

def minimums():
    lines=(Path(__file__).parent.parent/'dominate665/separate.log').read_text().splitlines()
    return {tuple(p):set(map(tuple,rows)) for p,rows in [json.loads(l[7:]) for l in lines if l.startswith('choice ')]}
def signed(D,A):
    rows=set()
    for j,r in D.items():
        if j in A:rows.update((t,) for t in r)
        else:rows.add(tuple(-t for t in r))
    return {tuple(t for t in r if t!=-TRUE) for r in rows if TRUE not in r}
def measure(p,V,B,T,D,C,S,examples):
    doc=quotient(p,V,augmented(B,C),T,D)
    assert S<=T and all(c&S for c in C)
    rng=Random(666)
    report=[]
    patterns=set()
    for j in range(12):
        n=[0,1,16,64,256,len(V)][j//2]
        pinned={i if i in examples[j%2] else -i for i in rng.sample(sorted(V),min(n,len(V)))}
        build=Work()
        x=model(V,sorted(B|S),tuple(sorted(-t for t in pinned)),[],build)
        assert x is not None and valid(x,B|S)
        active=labels(x,D)
        patterns.add(frozenset(active))
        direct=Work()
        z=model(V,sorted(B|T|signed(D,active)),(),[],direct)
        assert z and valid(z,B|T) and labels(z,D)==active
        d=lambda y:sum(x[i]!=y[i] for i in V)
        a,b=Work(),Work()
        default=restore(V,x,D,doc,False,a)
        preferred=restore(V,x,D,doc,True,b)
        assert valid(default,B|T) and valid(preferred,B|T)
        if valid(x,T):assert x==preferred
        violations=sum(not valid(x,[r]) for r in T)
        r=[violations,len(active),d(default),d(preferred),d(z),a['read'],b['read'],direct['scan'],direct['pairs'],direct['order'],build['order']]
        report.append(r)
        print('sample',json.dumps([p,j,hex(sum(1<<i for i in V if x[i])),r,dict(direct)]))
    print('summary',p,len(patterns),max(r[0] for r in report),[median(col) for col in zip(*report)],sum(r[2]<r[3] for r in report),sum(r[0]>0 for r in report))
if __name__=='__main__':
    data=facts()
    choices=minimums()
    samples={p:ex for p,V,F,T,D,ex in formulas()}
    for args in trials():
        p=args[0]
        measure(*args,data[p],choices[p],samples[p])

