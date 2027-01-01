from collections import defaultdict
from offset import candidates, evaluate, place, ordered


def instance(formula):
    """Input literals ±1, ±2, ... with 0 reserved for the escape variable."""
    assert formula and all(x!=0 for row in formula for x in row)
    copies=defaultdict(list)
    clauses=[]
    n=0
    for row in formula:
        clause=[]
        for x in [0,*row]:
            n+=1
            copies[abs(x)].append(n)
            clause.append(n if x>=0 else -n)
        clauses.append(clause)
    for group in copies.values():
        if len(group)>1:
            clauses.extend([[-a,b] for a,b in zip(group,group[1:]+group[:1])])
    slots=defaultdict(list)
    for i,clause in enumerate(clauses):
        for x in clause:
            slots[abs(x),x<0].append(n+1+i)
    # All copies true satisfies the escape clauses and implications.
    raw=[]
    ref={}
    for var in range(1,n+1):
        for truth in (False,True):
            active=slots[var,truth]
            assert len(active)<=2
            if truth:
                ref[var]=len(raw)+3
            else:
                for k,c in enumerate(active):
                    ref.setdefault(c,len(raw)+1+4*k)
            s,t=(active+[-1,-1])[:2]
            raw.extend([0,s,0,var,0,t,0,-2])
    width=len(str(n+len(clauses)+2))
    data=tuple(b'a'+str(i+2).zfill(width).encode()+b'\n' for i in raw)
    fresh=b'b'+data[3][1:]
    centers=tuple(ref[i] for i in range(1,n+len(clauses)+1))
    return data,centers,fresh


def run(formula):
    data,ref,fresh=instance(formula)
    watched=3*len(data[0])
    anchor=b''.join(data)
    assert evaluate(data,ref,ref,0,fresh)[watched]==anchor[watched]
    patterns=[data[c-1:c+2] for c in ref]
    hits=candidates(data,patterns)
    assert hits[0]==[3,11]
    order=sorted(range(len(ref)),key=ref.__getitem__)
    narrow=ordered([hits[i] for i in order],order.index(0))
    assert 11 in narrow
    witness=place([[3],*hits[1:]])
    if witness is not None:
        output=evaluate(data,ref,witness,0,fresh)
        assert output[watched]!=anchor[watched]
        assert len(output)==len(anchor)
        assert sum(x!=y for x,y in zip(output,anchor))==1
    return witness is not None, 3 in narrow
