from collections import Counter
from itertools import product, permutations
from producers import Problem, Refused, propagate
from line_order import START, END, File, Hunk

def check(size,packets,counts):
    actual={}
    for order in permutations(packets):
        counts['permutations']+=1
        f=File(0,[b'i']*size)
        try:
            for j in order:
                f.apply(j,packets[j])
        except ValueError:
            continue
        actual[order]=tuple(f.items())
    assert len(set(actual.values()))<=1
    predicted=set()
    p=Problem()
    try:
        p.add(0,0,size,packets,token_rules=False)
    except Refused:
        assert not actual
        counts['structural']+=1
        return
    domains={(s,j):sorted(ws) for s,(ws,rs,ks) in p.sites.items() for j in rs}
    good=[]
    for owners in product(*domains.values()):
        counts['assignments']+=1
        cert=dict(zip(domains,owners))
        try:
            edges=p.certificate(cert)
        except Refused:
            continue
        good.append(cert)
        for order in permutations(packets):
            seq=(0,)+order
            if all(seq.index(a)<seq.index(b) for a,b in edges):
                assert order not in predicted
                predicted.add(order)
    assert set(actual)==predicted,(size,packets,actual,predicted)
    counts['valid_orders']+=len(actual)
    counts['valid_assignments']+=len(good)
    try:
        inferred,domains,_=propagate(p,{},counts)
        for cert in good:
            assert all(cert[k]==v for k,v in inferred.items())
            assert all(cert[k] in choices for k,choices in domains.items())
    except Refused:
        assert not good

def main():
    stats=Counter()
    for size in (0,1):
        tokens=[(i,0) for i in range(4)]
        choices=[Hunk((START,END),1,1),Hunk((START,END),1,1,(b'v',))]
        for t in tokens:
            choices.extend([Hunk((START,t,END),1,2), Hunk((t,END),1,1),
                            Hunk((t,END),1,1,(b'y',))])
        for row in product(choices,repeat=3):
            check(size,{i+1:[a] for i,a in enumerate(row)},stats)
    for k in (1,2,3):
        ops={}
        for i in range(k):
            j=2*i+1
            ops[j]=[Hunk((START,END),1,1,(b'x',))]
            ops[j+1]=[Hunk((START,(j,0),END),1,2)]
        if k<3:
            ops[9]=[Hunk((START,END),1,1)]
        check(0,ops,stats)
    print(dict(stats))
if __name__=='__main__':
    main()
