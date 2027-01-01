from collections import Counter
from itertools import combinations
from pathlib import Path
from functools import cache
from trace_model import observe
from atomic_groups import Groups,union
from source import fetch,lines,pins,direct
from closure import ranked,Work as Flow
from order_blocks import Work
from products import bits
from alignment import distance,Budget
import sys,json
E=Path(__file__).parent
def triples(folders):
    for t,i in zip(('021','604','513'),([0,2,1],[6,0,4],[5,1,3])):
        refs=pins if t=='021' else (E.parent/'search14'/'pins.txt').read_text().splitlines()
        index=json.loads((E.parent/('obligations11' if t=='021' else 'search14')/'sources.json').read_bytes())
        ids=[refs[j] for j in i]
        yield t,ids,[fetch(index,folders[int(t!='021')],ref) for ref in ids]
def compile3(files,w):
    old,new,target=files
    groups=Groups.compile(old,new)
    idx={p:1<<i for i,p in enumerate(groups.paths)}
    paths=sorted(old.keys()|new.keys()|target.keys())
    choices={p:[d.get(p,b'') for d in files] for p in paths}
    inputs={p:list(dict.fromkeys(v for v in choices[p] if v)) for p in paths if any(choices[p])}
    stats=Counter()
    ids,tables=observe(inputs,stats)
    N=len(ids)
    rows={}
    for i,record in tables.items():
        data={}
        for p,options in record.items():
            look=dict(zip(inputs[p],options,strict=True))
            look[b'']=((),0)
            data[p]=[look[v] for v in choices[p]]
        rows[i]=data
    # Local obligations, target reachability, closure.
    graph={}
    demand={}
    for i,record in rows.items():
        on=off=0
        for p,(a,b,c) in record.items():
            if c!=a and c!=b:on=off=1<<len(idx)
            elif a!=b:
                if c==b:on|=idx[p]
                else:off|=idx[p]
        demand[i]=on,off
        graph[i]=union(r[2][1] for r in record.values())
    def requirements(root):
        seen=on=off=0
        todo=root
        while todo:
            k=todo&-todo
            seen|=k
            todo=(todo|graph[k])&~seen
            u,v=demand[k]
            on|=u
            off|=v
            w.charge('target',1)
        return on,off
    cubes=[requirements(1<<i) for i in range(N)]
    def concrete(mask):
        # Rebuild graph on proposed files. Flood local disagreements back to every caller.
        parents={i:0 for i in rows}
        bad=0
        for i,record in rows.items():
            for p,options in record.items():
                choice=options[int(bool(mask&idx.get(p,0)))]
                if choice!=options[2]:bad|=i
                for j in bits(choice[1]):
                    parents[j]|=i
                    w.charge('check',1)
        pending=bad
        while pending:
            k=pending&-pending
            pending=(pending^k)|(parents[k]&~bad)
            bad|=pending
        hits=sum(1<<i for i,(a,b) in enumerate(cubes) if not a&~mask and not b&mask)
        assert hits^bad==(1<<N)-1
        return hits.bit_count()
    budget=Budget()
    def cost(p,d):return distance(lines(d.get(p,b'')),lines(target.get(p,b'')),budget)
    base=sum(cost(p,old) for p in paths)
    gains=[cost(p,old)-cost(p,new) for p in groups.paths]
    return groups,cubes,concrete,stats,budget,base,gains
def normalize(groups,cubes):
    counts=Counter()
    result=Counter()
    for a,b in cubes:
        if a&b:
            counts['impossible']+=1
            continue
        x,y=groups.project(a),groups.project(b)
        x|=union(groups.pred[i] for i in bits(x))
        y|=union(groups.succ[i] for i in bits(y))
        if x&y:counts['illegal']+=1
        else:
            counts['constant' if x==y==0 else 'feasible']+=1
            result[x,y]+=1
    return counts,result
def mwis(rewards,w):
    nodes=sorted(rewards)
    n=len(nodes)
    graph={}
    for i,(a,b) in enumerate(nodes):
        w.charge('pairs',n)
        graph[1<<i]=sum(1<<j for j,(x,y) in enumerate(nodes) if a&y or b&x)
    @cache
    def solve(mask):
        w.charge('states',1,200000)
        w.charge('visits',mask.bit_count())
        if not mask:return 0,0
        k=max(bits(mask),key=lambda i:(graph[i]&mask).bit_count())
        comp=todo=k
        while todo:
            j=todo&-todo
            todo^=j
            diff=graph[j]&mask&~comp
            todo|=diff
            comp|=diff
        if comp!=mask:
            a,x=solve(comp)
            b,y=solve(mask^comp)
            return a+b,x|y
        v,s=solve(mask&~(k|graph[k]))
        t=nodes[k.bit_length()-1]
        take=(v+rewards[t],s|k)
        return max(take,solve(mask^k)) if graph[k] else take
    try:
        value,selected=solve((1<<n)-1)
        return value,union(nodes[j.bit_length()-1][0] for j in bits(selected)),sum(m.bit_count() for m in graph.values())//2
    finally:solve.cache_clear()
def run(folders):
    for t,ids,files in triples(folders):
        w=Work()
        G,cubes,concrete,stats,budget,base,gains=compile3(files,w)
        counts,rewards=normalize(G,cubes)
        value,x,m=mwis(rewards,w)
        flow=Flow()
        [(gain,mask)]=ranked(gains,G.rules,work=flow)
        opt=sum(G.units[i.bit_length()-1] for i in bits(x))
        legal=direct(*files[:2])
        def check(mask):
            selected={p for i,p in enumerate(G.paths) if mask>>i&1}
            src={p:files[int(p in selected)].get(p,b'') for p in files[0].keys()|files[1].keys()}
            assert legal({p:b for p,b in src.items() if b})
            return concrete(mask),base-sum(gains[j.bit_length()-1] for j in bits(mask))
        outcomes=list(map(check,[0,(1<<len(G.paths))-1,mask,opt]))
        assert outcomes[-1][0]==value and outcomes[2][1]==base-gain
        print(t,ids,len(cubes),counts,len(rewards),m,outcomes,mask,opt,stats,budget,dict(w),flow,flush=True)
        print('graph',t,json.dumps([G.paths,G.rules,cubes,gains,base],separators=(',',':')),flush=True)
if __name__=='__main__':run(sys.argv[1:])
