from dd665 import *
from proof636 import model
from repair_rules import valid,labels

def audit(p,V,B,T,D,C,queries):
    prev=readresults()[p]
    assert set(queries)==C-prev
    U,F,M=encode(V,B,D)
    s=Work()
    bad=0
    for c,pins in queries.items():
        assert all(e-c for e in prev)
        w=Work()
        x=model(U,sorted(F|(T-c)),tuple(-t for t in pins),[],w)
        assert x and valid(x,F) and {r for r in T if not valid(x,[r])}==c
        active=labels(x,D)
        exact=tuple(sorted({M[2*j+int(j not in active)][0] for j in D}))
        assert all(x[abs(t)]==(t>0) for t in exact)
        proof=refuted(sorted(F|T),[exact],s)[0]
        if not proof:
            flags=refuted(sorted(F|T),[exact+(t,) for i in sorted(V) for t in (i,-i)],s)
            proof=any(a and b for a,b in zip(flags[::2],flags[1::2]))
        if not proof:bad+=1
        print("witness",json.dumps([p,sorted(c),hex(sum(1<<i for i in V if x[i])),proof,dict(w)]))
    print('checked',p,len(queries),bad,dict(s))

def saved(name='index'):
    for line in Path(__file__).with_name(name+'.log').read_text().splitlines():
        if line.startswith('pins '):
            p,Q=json.loads(line[5:])
            yield tuple(p),{frozenset(map(tuple,c)):q for c,q in Q}
if __name__=='__main__':
    answers=dict(data665())
    docs=dict(saved())
    for args in trials():
        p=args[0]
        if p in docs and p[0]<=16:audit(*args,answers[p],docs[p])
