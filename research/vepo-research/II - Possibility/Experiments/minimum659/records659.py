from certificate658 import *
def missed(weak,strong,w):
    groups,weights,A,C=refine(weak,strong)
    labels={}
    for j,k in sorted(groups.items()):labels.setdefault(k,j)
    for e in C:
        w.charge('compare',len(A))
        if not any(t&e==t for t in A):
            yield tuple(sorted(labels[i] for i in bits(e)))

def coverall(p,V,B,T,G,D,K,plan):
    W=Work()
    weak,strong,choices,A,C,lost=losses(V,B,T,G,D,W)
    base=weak.clauses
    rows=base+sorted(T)
    included=set()
    records=defaultdict(list)
    step=0
    extra=[tuple(sorted(choices[b][0] for b in bits(e))) for e in lost]
    acc=Work()
    for j in range(28):
        for Q in extra:
            pins=set(t for i in Q for t in D[i])
            reason=explain(rows,pins,W)
            assert reason is not None
            R=reason&T
            assert R and refuted(base+sorted(R),[tuple(pins)],W)[0]
            included.update(R)
            for r in R:records[r].append((Q,sorted(R)))
        projected=Projection(V,base+sorted(included),D)
        for key,n in projected.work.items():acc.charge(key,n,1000000 if key=='pairs' else 40000000)
        extra=list(missed(projected,strong,W))
        assert not list(missed(strong,projected,W))
        print('step',p,j,len(included),len(extra),dict(projected.work))
        if not extra:
            print('sufficient',p,len(included),dict(W))
            print('rows',json.dumps([p,sorted(included)]))
            print("proofs",json.dumps([p,[[r,records[r]] for r in sorted(records)]]))
            return included
    print('unknown',p)

if __name__=='__main__':
    for args in problems():coverall(*args)
