import json
from collections import Counter,defaultdict
from pathlib import Path
from indexer import load
from trace_index import Router,correction,revealed
from route_bounds import direct
from dictionary_proof import CONTROLS
from guarded_reach import digit
from products import bits

class Groups(Router):
    def __init__(self,tag):
        self.ob={}
        spec,ids,self.g,self.m,n=load(tag)
        forms={digit(int(j)):v for j,v in spec['rows'].items()}
        super().__init__(n,ids,self.g,self.m,forms,tag=='021')
        assert self.size==spec['expected']
        self.w=Counter()
        self.tag=tag
        self.witness=json.loads(Path(__import__('trace_index').__file__).with_name('routing_witnesses.json').read_bytes())[tag][0]
        assert len(self.ob)<1000000
    def register(self,i,k,e,spare,normalize):
        self.ob[i,k]=normalize,e,spare
        super().register(i,k,e,spare,normalize)
    def fit(self,item):
        norm,e,spare=item
        self.w['checks']+=1
        assert self.w['checks']<=2000000
        if spare.bit_count()<e.bit_count():return False
        self.w['elimination_cap']+=e.bit_count()**2
        assert self.w['elimination_cap']<=10000000
        try:self.steps(e,spare)
        except ValueError:return False
        return True

def merge(a,b):
    if a[0]!=b[0]:return None
    return a[0],a[1]|b[1],a[2]&b[2]

def group(t,items):
    teams=[]
    for item in sorted(items,key=lambda q:(q[2].bit_count()-q[1].bit_count(),-q[1].bit_count(),q)):
        for j,(q,members) in enumerate(teams):
            m=merge(q,item)
            if m and t.fit(m):
                teams[j]=m,members+items[item]
                break
        else:
            assert t.fit(item)
            teams.append((item,items[item]))
    return teams

def insert(t):
    entries=[defaultdict(list) for k in range(1<<len(CONTROLS) if t.cells else 1)]
    sp=[[] for k in entries]
    for (i,k),p in t.plans.items():
        if p is None:sp[k].append(i)
        else:entries[k][t.ob[i,k]].append(i)
    return entries,sp

def combine(t):
    entries,sp=insert(t)
    sizes=Counter()
    for k,items in enumerate(entries):
        teams=group(t,items)
        sizes[1+len(teams)+len(sp[k])]+=1
        for (normalize,e,spare),members in teams:
            schedule=t.steps(e,spare)
            for i in members:
                assert merge((normalize,e,spare),t.ob[i,k])==(normalize,e,spare)
                t.plans[i,k]=(normalize,schedule)
    return sizes

def concrete(t,x):
    required=direct(t,t.g,t.m,x)
    anchors={}
    for name,i in t.ids.items():
        j=t.route(name,x)
        if j not in anchors:anchors[j]=t.anchor(j)
        assert not required[i]&(x^anchors[j])
    return len(anchors)
if __name__=='__main__':
    for tag in ['402','513','604','615','021']:
        t=Groups(tag)
        sizes=combine(t)
        n=concrete(t,t.witness)
        assert n<=max(sizes)
        print(tag,len(t.ob),sizes,n,t.d.visits,t.w,flush=True)
