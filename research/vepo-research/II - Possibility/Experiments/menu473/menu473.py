from files471 import *
from length411 import CALL
from spelling_cost import Dictionary
from spelling_cover import minimum_entries,entry_count
from types import SimpleNamespace

def expressions(t,C):
    return {t.index[s.encode()]:v for s,v in C.items() if len(s)==t.n}

def keys(t,terms,x):
    return t.fixed|sum(k for k,(a,b) in terms.items() if a&~x or b&x)

def lift(t,C,L):
    # Synthetic constant bit counts every key class, including zero-variable.
    logic=expressions(t,C)
    used=reduce(or_,(a|b for a,b in logic.values()),0)
    fixed=1<<used.bit_length()
    roots=[]
    columns=[]
    details=[]
    for col in t.columns:
        terms=[]
        group={}
        extra=[]
        for byte,part in sorted(col.items()):
            base=t.fixed&part
            m=t.optional&part
            if not (base or m):continue
            cond=[(k,*logic[k]) for k in bits(m)]
            variables=reduce(or_,(a|b for k,a,b in cond),0)
            group[byte]=fixed|variables
            r=t.sample&part
            lookup={}
            price={}
            L.charge("entries",1<<variables.bit_count(),2000000)
            L.charge("membership",len(cond)<<variables.bit_count())
            for x in subsets(variables):
                d=base|sum(k for k,a,b in cond if a&~x or b&x)
                lookup[x]=d
                price[x]=(t.n-1)*t.weight(d)+t.negative_cost(d,r&~d)
            if r:terms.append((variables,price))
            extra.append((byte,variables,m,lookup))
        roots.append(terms)
        columns.append(group)
        details.append(extra)
    return SimpleNamespace(n=t.n,roots=roots,columns=columns,fixed=fixed,optional=used,old=0,new=used,details=details,logic=logic)

def data(root,L):
    paths,D,stable=load(root,L)
    f,C=discover(D,stable,L)
    ix=json.loads((Path(__file__).parent.parent/'obligations11'/'sources.json').read_bytes())
    profile=defaultdict(Counter)
    for buf in fetch(ix,root,REFS[1]).values():
        for m in CALL.finditer(buf):profile[len(m[1])][m[1]]+=1
    lo={s.encode() for s in f}
    hi=lo|{s.encode() for s in C}
    return paths,D,stable,C,{n:Dictionary(n,{s for s in lo if len(s)==n},{s for s in hi if len(s)==n},profile[n],L) for n in sorted(set(map(len,hi)))}

def verify(paths,D,stable,ts,models,plans,L):
    rng=Random(473)
    for x in [0,(1<<len(paths))-1]+[rng.getrandbits(len(paths)) for _ in range(24)]:
        files=assemble(D,stable,x)
        group=defaultdict(set)
        for s in files:group[len(s)].add(s.encode())
        for n,t in ts.items():
            model=models[n]
            d=t.encode(group[n])
            assert d==keys(t,model.logic,x)
            cost=t.choose(d)[0]
            got=min(sum(tab[x&m] for m,tab in model.roots[i]) for i in plans[n])
            assert (got+t.mass if d else 0)==cost
            L.charge("score",sum(map(len,t.roots))+sum(len(model.roots[i]) for i in plans[n]))
def main():
    W,L,A,B=Work(),Work(),Work(),Work()
    paths,D,stable,C,ts=data(sys.argv[1],W)
    models={}
    plans={}
    total=[]
    try:
        for n,t in ts.items():
            model=models[n]=lift(t,C,L)
            s=plans[n]=minimum_entries(model,A)
            u=minimum_entries(t,B)
            def count(t,v):return sum(entry_count(t,i) for i in v)
            z=sum(len(set(tab.values())) for i in s for byte,m,k,tab in model.details[i])
            stats=(len(u),count(t,u),len(s),count(model,s),z,count(model,range(n)))
            total.append(stats)
            print("length",n,stats,s,A["terms"],B["terms"],flush=True)
        print("total",list(map(sum,zip(*total))))
        verify(paths,D,stable,ts,models,plans,L)
    finally:print(n,dict(W),dict(L),dict(A),dict(B))
if __name__=="__main__":main()
