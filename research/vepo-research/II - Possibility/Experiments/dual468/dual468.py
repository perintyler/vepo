from tree467 import data,Work,bits,Path,ast
from random import Random

def charge(clauses,weights,L):
    C=sorted(clauses,key=lambda c:(c.bit_count(),c))
    best=0
    orderings=[C,sorted(C,key=lambda c:(c.bit_count(),-c))]
    rng=Random(468)
    for _ in range(6):
        row=C.copy()
        rng.shuffle(row)
        orderings.append(sorted(row,key=int.bit_count))
    for row in orderings:
        total=0
        w=weights.copy()
        for c in row:
            L.charge("charges",c.bit_count())
            v=min(w[i] for i in bits(c))
            if v:
                for i in bits(c):w[i]-=v
                total+=v
        assert min(w.values())>=0
        best=max(best,total)
    return best

def rows(t,masks,L):
    prices={1<<i:sum(2**(p&t.optional).bit_count() for p in col.values() if p&(t.optional|t.fixed)) for i,col in enumerate(t.columns)}
    regrets=set()
    for x in masks:
        assert not x&~t.optional and x|t.fixed
        L.charge("terms",sum(map(len,t.roots)))
        a=[sum(tab[m&x] for m,tab in row) for row in t.roots]
        low=min(a)
        regrets.add(tuple(u-low for u in a))
    return prices,regrets

def clauses(values,b,L):
    L.charge("rows",sum(map(len,values)))
    return {sum(1<<i for i,v in enumerate(row) if v<=b) for row in values}

def inputs():
    E=Path(__file__).parent
    masks={int(line.split()[1]):ast.literal_eval(line.split(' ',2)[2]) for line in (E/'masks').read_text().splitlines()}
    curves={}
    for line in (E.parent/'budget466'/'repeat.log').read_text().splitlines():
        if line.startswith("local "):
            curves[int(line.split()[1])]=ast.literal_eval(line[line.index("["):line.index("]")+1])
        if line.startswith("global "):
            target={b:v for b,v,_ in ast.literal_eval(line[7:])}
    return masks,curves,[target[max(i for i in target if i<=b)] for b in range(100)]

def verify(method):
    ts,W=data()
    masks,curves,target=inputs()
    assert set(ts)==set(masks)==set(curves)
    L=Work()
    dp=[0]*100
    cells=miss=0
    try:
        for n,t in ts.items():
            w,r=rows(t,masks[n],L)
            row=[0]*100
            top=99
            for start,opt,_,_ in reversed(curves[n]):
                c=clauses(r,top,L)
                val=method(c,w,L)
                assert val<=opt
                cells+=1
                if val<opt:
                    miss+=1
                    print("gap",n,top,opt,val,len(c),flush=True)
                row[top]=val
                top=start-1
            assert top==-1
            for b in range(98,-1,-1):row[b]=max(row[b],row[b+1])
            L.charge("pairs",5050)
            dp=[min(dp[b-j]+row[j] for j in range(b+1)) for b in range(100)]
        assert all(a<=b for a,b in zip(dp,target))
        print("covered",sum(map(len,masks.values())),cells,miss,dp[0],dp[99],sum(x==y for x,y in zip(dp,target)),max(y-x for x,y in zip(dp,target)))
    finally:print(n,dict(L),dict(W))
if __name__=="__main__":verify(charge)
