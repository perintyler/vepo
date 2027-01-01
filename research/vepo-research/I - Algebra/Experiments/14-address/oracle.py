from itertools import product
from collections import Counter
from random import Random
from pins import Edit, optimize, intervals


def outputs(source,edits):
    table={}
    for pos in product(*(e.starts for e in edits)):
        last=0
        out=[]
        for i,(p,e) in enumerate(zip(pos,edits)):
            if i and p<=last:
                break
            out.extend((source[last:p],e.new))
            last=p+len(e.old)
        else:
            table[pos]=b''.join(out)+source[last:]
    return table


def verify(source,edits,weights,stats):
    table=outputs(source,edits)
    actual=tuple(e.intended for e in edits)
    expected=table[actual]
    stats['instances']+=1
    stats['tuples']+=len(table)
    n=len(edits)
    constraints=[intervals(source,edits,k) for k in (False,True)]
    best=[[sum(weights)+1,n+1] for _ in range(2)]
    for subset in range(1<<n):
        pins=[i for i in range(n) if subset>>i&1]
        cost=sum(weights[i] for i in pins)
        valid=[p for p in table if all(p[i]==actual[i] for i in pins)]
        ok=(all(table[p]==expected for p in valid), len(valid)==1)
        for k,spans in enumerate(constraints):
            assert ok[k]==all(any(l<=i<=r for i in pins) for l,r in spans),(source,edits,pins,k)
            if ok[k]:
                best[k]=[min(best[k][0],cost),min(best[k][1],len(pins))]
        stats['pin sets']+=1
    for k in (0,1):
        for j,w in enumerate((weights,[1]*n)):
            value,pins=optimize(source,edits,w,k)
            assert value==best[k][j]==sum(w[i] for i in pins)
            assert all(any(l<=i<=r for i in pins) for l,r in constraints[k])
    d=best[0][1]
    assert len(set(table.values()))>=2**((d+1)//2)
    stats['byte cheaper']+=best[0][1]<best[1][1]
    stats['unweighted']+=d
    return d,len(set(table.values()))


if __name__=='__main__':
    stats=Counter()
    for k in range(1,5):
        text=b'aabb.'*k
        edits=[e for i in range(0,len(text),5) for e in
               [Edit(b'',b'a',i,(i,i+3)),Edit(b'',b'b',i+4,(i+1,i+4))]]
        pair=verify(text,edits,[1]*len(edits),stats)
        print('collision',k,pair,flush=True)
        assert pair==(2*k,2**k)
    rng=Random(1219)
    for t in range(2500):
        text=bytes(rng.choices(b'ab',k=rng.randint(1,8)))
        stop=0
        edits=[]
        while stop<=len(text) and len(edits)<4:
            p=rng.randint(stop,len(text))
            m=rng.randint(0,min(2,len(text)-p))
            old=text[p:p+m]
            new=bytes(rng.choices(b'ab',k=rng.randint(0,3)))
            starts=tuple(i for i in range(len(text)+1) if text.startswith(old,i)
                         and (i==p or rng.randrange(2)))
            edits.append(Edit(old,new,p,starts))
            stop=p+m+1
        verify(text,edits,[rng.randrange(5) for e in edits],stats)
    print(dict(stats))
