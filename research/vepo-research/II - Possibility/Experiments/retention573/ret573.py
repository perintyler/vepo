from both572 import *
from preference_cores import simplify_units,conflict
from overlap_cover import hit

def info573():
    p,R,info,rules=prepare()
    C=p.clauses+clauses(p.chunks,rules)
    alarms=json.loads((Path(__file__).parent.parent/'arity571/main.log').read_text().split('json ')[1])[2]
    J=sorted({t[0] for t in alarms})
    return p,R,info,rules,C,alarms,J

def count(M,C,w):
    if simplify_units(C,w) is None:return 0
    return extensions(M,C,[],[],w)[1][0]

def classify(p,C,J,alarms):
    F=p.chunks
    n=p.a.total
    T=[soft(r,g,2*v>n) for _,_,r,g,b,v in F if 2*v!=n]
    W=[b*abs(2*v-n) for *_,b,v in F if 2*v!=n]
    w=Work()
    Q,v,k,y=refine(C,T,W,w)
    assert k==2
    W2=[u*(len(W)+1)+int(i in y) for i,u in enumerate(W)]
    _,k,Y=hit(Q,W2,w)
    assert k==1 and set(Y)!=set(y) and sum(W[i] for i in Y)==v
    print('cover',dict(w))
    w=Work()
    total=0
    retained=Counter()
    M=p.a.source|p.a.gates.keys()
    for paid in [y,Y]:
        K=C+[c for i,t in enumerate(T) if i not in paid for c in t]
        pins,R=simplify_units(K,w)
        rows=R+[(i,) for i in sorted(pins)]
        size=count(M,rows,w)
        assert size>0
        total+=size
        for j in J:
            r,g=F[j][2:4]
            yes=count(M,rows+soft(r,g,True),w)
            no=count(M,rows+soft(r,g,False),w)
            assert yes+no==size
            retained[j]+=yes
    assert total==109329705931716267052375230722579741441705147323883570394562560
    def tag(j):return 'none' if not retained[j] else 'all' if retained[j]==total else 'some'
    print('chunks',len(J),Counter(tag(j) for j in J),'requests',Counter(tag(row[0]) for row in alarms))
    print('removed',[j for j in J if tag(j)=='none'])
    print('partial',[(j,retained[j]/total) for j in J if tag(j)=='some'])
    print('work',dict(w))

if __name__=='__main__':
    p,R,info,rules,C,alarms,J=info573()
    classify(p,C,J,alarms)
