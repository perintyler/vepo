from solve import history,visible
from row_hint import receive,certify
from pathlib import Path
from collections import Counter,defaultdict
import json


def load():
    g=history()
    path=Path(__file__).parent.parent/'32-hitting'/'git.jsonl'
    obligations=[]
    plans={}
    for rec in path.read_text().splitlines()[:-1]:
        tips,_,k,_,wire,cores,_=json.loads(rec)
        tips=tuple(tips)
        rows={}
        def fetch(v):
            rows[v]=g[v]
            return g[v]
        answer=receive(bytes.fromhex(wire),tips,(1,1),fetch,budget=k)
        assert answer and len(rows)==k and tips not in plans
        plans[tips]=(frozenset(rows),answer)
        obligations.extend((tips,frozenset(c)) for c in cores)
    return g,plans,obligations


def baseline():
    g,plans,obs=load()
    used=frozenset().union(*(p for p,_ in plans.values()))
    allrows=set().union(*(set(visible(g,t,g)[0]) for t in plans))
    forced={next(iter(c)) for _,c in obs if len(c)==1}
    residual={c for _,c in obs if c.isdisjoint(forced)}
    print('sets',len(g),len(plans),len(allrows),sum(len(p) for p,_ in plans.values()),len(used),len(forced),len(residual))
    print('support',sorted(Counter(Counter(v for p,_ in plans.values() for v in p).values()).items()))
    for subset in (used,forced):
        miss=[]
        nodes=0
        for t,(_,expected) in plans.items():
            part,pending=visible(g,t,subset)
            nodes+=len(part)+len(pending)
            if certify(part,t,(1,1))!=expected:
                miss.append(t)
        print(len(subset),len(miss),miss[:8],nodes)
    print('unused by mandatory',len(used-forced),'core sizes',Counter(map(len,residual)))
    print('pool',len(set().union(*residual)))
    print('hard',[(t,len(p-forced)) for t,(p,e) in plans.items() if len(p-forced)>1][:10])


if __name__=='__main__':
    baseline()
