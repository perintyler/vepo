from pathlib import Path
from collections import Counter,defaultdict
import sys,itertools,math,json
base=Path(__file__).resolve().parent.parent
sys.path.append(str(base/'nested77'))
from model import load,bits
def product(data):
    names,ds,obs,defs=data
    var=[p for p,m in enumerate(ds) if m>1]
    domains=tuple(ds[p] for p in var)
    boxes=Counter()
    largest=[]
    work=Counter()
    grouped=defaultdict(set)
    flags={}
    for (p,name,body,t,k),active in obs.items():
        assert flags.setdefault((p,name,body),active)==active
        grouped[p,name,body].add(t)
    for (p,name,body),targets in grouped.items():
        table={}
        for t in sorted(targets):
            for q,values in defs.get(t,{}).items():
                if q==p or ds[q]==1 or all(v==values[0] for v in values):continue
                if q not in table:table[q]=[[] for _ in values]
                for x,v in zip(table[q],values):
                    work['dest']+=1
                    assert work['dest']<=5000000
                    x.append(tuple(v))
        parts={p:[flags[p,name,body]]}
        for q,vals in table.items():
            m=defaultdict(int)
            for j,v in enumerate(vals):m[tuple(v)]|=1<<j
            parts[q]=sorted(m.values())
        scope=sorted(q for q in parts if parts[q]!=[ds[q]])
        n=math.prod(len(parts[q]) for q in scope)
        largest.append((n,names[p],name,body,[(var.index(q),len(parts[q])) for q in scope]))
        work['events']+=n
        assert work['events']<=200000
        for z in itertools.product(*(parts[q] for q in scope)):
            b=list(domains)
            for q,s in zip(scope,z):b[var.index(q)]=s
            boxes[tuple(b)]+=1
    print('group',len(grouped),work,len(boxes),flush=True)
    print('largest',sorted(largest,reverse=True)[:8],flush=True)
    for i,d in enumerate(domains):
        for x in bits(d):
            b=list(domains)
            b[i]=x
            boxes[tuple(b)]+=1
    return [names[i] for i in var],domains,sorted(boxes)
if __name__=='__main__':
    names,ds,boxes=product(load(Path(sys.argv[1])))
    print('events',len(boxes),Counter(sum(x!=d for x,d in zip(b,ds)) for b in boxes))
    Path(sys.argv[2]).write_text(json.dumps([names,ds,boxes]))
