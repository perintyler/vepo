from model import *
from itertools import combinations
from closure import ranked
data=json.loads((here/'answers.json').read_bytes())
old,new,scopes,g,rules,table,expand=instance(sys.argv[1],limit=2)
answers={(p,m):v for p,m,v in data['labels']}
bad={k for k,v in answers.items() if not v}
assert set(answers)==set(table)
def run():
    solver=Solver(scopes,g,rules)
    all_keys={k:{k} for k in sorted(bad)}
    local={k for row in data['rounds'] for p,m in row[-1] for k in [(p,m)]}
    for domain in ('all','observed','bytes'):
        if domain=='bytes':
            bydata=defaultdict(set)
            for key in sorted(bad):
                bydata[table[key]].add(key)
            groups=list(bydata.values())
            assert all(len(set(answers[k] for k in table if table[k]==raw))==1 for raw in bydata)
        else:
            groups=[all_keys[k] for k in sorted(bad if domain=='all' else local)]
        for size in range(1,5):
            hit=None
            for subset in combinations(groups,size):
                if solver.stats['calls']>=1900: break
                if solver(set.union(*subset))[0]==0:
                    hit=subset
                    break
            if hit: break
            if solver.stats['calls']>=1900: break
        print(domain,len(groups),size,hit,dict(solver.stats))
        if hit is None: break
    full=(1<<len(g))-1
    checks=0
    for free in (0xff,0xff<<16,0xff<<34):
        for anchor in (0,full):
            pins=[(i if anchor>>(i-1)&1 else -i,) for i in range(1,len(g)+1) if not (free>>(i-1)&1)]
            for exclusions in (set(),bad):
                opts=[]
                for m in range(256):
                    checks+=1
                    mask=(anchor&~free)|(m<<((free&-free).bit_length()-1))
                    bits={i if mask>>(i-1)&1 else -i for i in range(1,len(g)+1)}
                    if all(bits.intersection(c) for c in rules) and not exclusions.intersection(selections(scopes,mask)):
                        opts.append((sum(g[i-1] for i in bits if i>0),-mask))
                ans=solver(exclusions,extra=pins)
                assert ans==(len(opts),*max(opts,default=(0,0)))
    print('slices',checks,dict(solver.stats))
    print('lexical rank',ranked(g,rules))
    lines=(here/'receipts.jsonl').read_text().splitlines()
    assert lines==(here/'second.jsonl').read_text().splitlines()[:len(lines)]
    print('same lazy replies',len(lines))
run()
