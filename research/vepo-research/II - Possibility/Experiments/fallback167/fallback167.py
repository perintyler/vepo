from fit164 import *
from random import Random
from math import comb
from fractions import Fraction
def derive(files,w):
    old,new,target=files
    paths=sorted(old.keys()|new.keys()|target.keys())
    choices={p:[d.get(p,b'') for d in files] for p in paths}
    inputs={p:list(dict.fromkeys(v for v in choices[p] if v)) for p in paths if any(choices[p])}
    stats=Counter()
    cli=set()
    def cb(p,b,n):
        if p.startswith('crates/vepo-cli/') and target.get(p)==b:cli.add(n)
    ids,tables=observe(inputs,stats,cb)
    pos={p:i for i,p in enumerate(paths)}
    rows={}
    reached={}
    q=[]
    for n,j in sorted(ids.items()):
        answers=rows[j]={}
        for p,opts in tables[j].items():
            lookup=dict(zip(inputs[p],opts,strict=True))
            lookup[b'']=((),0)
            answers[pos[p]]=[lookup[v] for v in choices[p]]
        present=any(z[0] for x,y,z in answers.values())
        reached[j]=0
        if present and n in cli:
            reached[j]=1<<len(q)
            q.append(j)
    todo={j for j in q}
    while todo:
        j=todo.pop()
        for x,y,z in rows[j].values():
            for i in bits(z[1]):
                w.charge('discover',1)
                if reached[j]&~reached[i]:
                    reached[i]|=reached[j]
                    todo.add(i)
    reject=[[0,0] for p in paths]
    for j,table in rows.items():
        for i,(x,y,z) in table.items():
            if x!=z:reject[i][0]|=reached[j]
            if y!=z:reject[i][1]|=reached[j]
    def verify(mask,arms):
        live=union(q[b.bit_length()-1] for b in bits(mask))
        seen=0
        while live:
            j=live&-live
            seen|=j
            live^=j
            for i,opts in rows[j].items():
                w.charge('actual',1)
                answer=opts[arms[i]]
                assert answer==opts[2]
                live|=answer[1]&~seen
        assert seen==union(j for j,k in reached.items() if mask&k)
    return paths,choices,len(q),reject,verify,stats
def cost(mask,terms):
    return sum(c for c,a,b in terms if a&mask and b&mask)
def polynomial(n,terms):
    # Multiplicity-weighted avoidance transform; produce integer sums by rank.
    coef=Counter()
    for c,a,b in terms:
        coef[n]+=c
        coef[n-a.bit_count()]-=c
        coef[n-b.bit_count()]-=c
        coef[n-(a|b).bit_count()]+=c
    return [sum(v*comb(j,k) for j,v in coef.items() if j>=k) for k in range(n+1)]
def run(folders):
    for t,ids,files in triples(folders):
        w=Work()
        paths,choices,n,reject,verify,stats=derive(files,w)
        U=(1<<n)-1
        terms=[(len(choices[p][2]),a,b) for p,(a,b) in zip(paths,reject)]
        modes=[terms,[(c,a,a) for c,a,b in terms],[(c,b,b) for c,a,b in terms],[(c,a&b,a&b) for c,a,b in terms]]
        full=sum(len(z) for x,y,z in choices.values() if z not in [x,y])
        rng=Random(16701)
        for mask in [0,U]+[1<<rng.randrange(n) for _ in range(8)]+[rng.randrange(U+1) for _ in range(8)]:
            arms=[0 if not a&mask else 1 if not b&mask else 2 for c,a,b in terms]
            assert cost(mask,terms)==sum(c for (c,a,b),i in zip(terms,arms) if i==2)
            verify(mask,arms)
        print(t,n,len(paths),full,len(files[2]),stats,dict(w),flush=True)
        for label,rep in zip(['shared','old','new','loose'],modes):
            f=polynomial(n,rep)
            values=[Fraction(a,comb(n,k)) for k,a in enumerate(f)]
            assert values[-1]==cost(U,rep) and values==sorted(values)
            print(label,[round(float(values[k]),3) for k in [0,1,2,5,10,25,n]],next(i for i,v in enumerate(values) if 2*v>=values[-1]),round(float(Fraction(sum(f),1<<n)),3))
        print('graph',t,json.dumps([n,paths,terms],separators=(',',':')),flush=True)
if __name__=='__main__':run(sys.argv[1:])
