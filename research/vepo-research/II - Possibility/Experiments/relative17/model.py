from pathlib import Path
import sys,json,hashlib
from collections import defaultdict,Counter
here=Path(__file__).resolve().parent
root=here.parent
sys.path.extend([str(root/'search14'),str(root/'obligations11')])
from line_edits import compile_family
from source import direct,fetch
from circuit import Circuit,solve

def instance(src,i=4,limit=3):
    ids=(root/'search14/pins.txt').read_text().splitlines()
    index=json.loads((root/'search14/sources.json').read_text())
    old,new=(fetch(index,src,p) for p in (ids[i+1],ids[i]))
    f=compile_family(old,new)
    groups=defaultdict(list)
    for j,(p,*_) in enumerate(f.locations,1): groups[p].append(j)
    budget=(10 if json.loads((here/'dispatch.json').read_text())['advisories'] else 20)*1024**2
    sizes=Counter()
    for path,v,rows in f.blocks:
        sizes[path,not v]+=sum(map(len,rows))
    def volume(p,k):
        return (2*sizes[p,True]+sizes[p,False])*(1<<(k-1))
    widths={p:min(limit,len(vs)) for p,vs in groups.items()}
    while sum(volume(p,k) for p,k in widths.items())>budget:
        available=[p for p,k in widths.items() if k>1]
        p=min(available,key=lambda p:(-volume(p,widths[p]),p))
        widths[p]-=1
    scopes={}
    g=[]
    ren={}
    for p,vars in groups.items():
        h=len(vars)
        k=widths[p]
        scope=tuple(range(len(g)+1,len(g)+1+k))
        scopes[p]=scope
        g.extend([0]*k)
        for j,v in enumerate(vars):
            ren[v]=scope[j%k]
            g[ren[v]-1]+=f.gains[v-1]
    rules=set()
    for c in f.clauses:
        terms={ren[abs(v)]*(1 if v>0 else -1) for v in c}
        if not any(-v in terms for v in terms): rules.add(tuple(sorted(terms)))
    table={}
    for p,scope in scopes.items():
        for m in range(1<<len(scope)):
            rows=[]
            for q,v,lines in f.blocks:
                if q!=p: continue
                if not v or bool(m>>scope.index(ren[abs(v)])&1)==(v>0): rows.extend(lines)
            table[p,m]=b''.join(rows)
    def expand(m):
        return f.materialize(sum(1<<(x-1) for x,y in ren.items() if m>>(y-1)&1))
    return old,new,scopes,g,rules,table,expand

def selections(scopes,m):
    return {(p,sum(1<<i for i,v in enumerate(scope) if m>>(v-1)&1)) for p,scope in scopes.items()}

def exclude(scopes,key):
    p,m=key
    return tuple(sorted(-v if m>>i&1 else v for i,v in enumerate(scopes[p])))

class Solver:
    def __init__(self,scopes,g,rules):
        self.scopes=scopes
        self.g=g
        self.rules=rules
        self.stats=Counter()
    def __call__(self,bad,extra=()):
        clauses=tuple(sorted(self.rules|{exclude(self.scopes,k) for k in bad}|set(extra)))
        c=Circuit()
        assert self.stats['calls']<2000
        self.stats['calls']+=1
        result,_=solve(clauses,self.g,c)
        self.stats['slots']+=c.work['restriction_slots']
        self.stats['nodes']+=len(c.nodes)
        assert self.stats['slots']<=5000000
        return result
if __name__=='__main__':
    a,b,s,g,f,t,expand=instance(sys.argv[1])
    print('changed paths bits clauses projections bytes',len(s),len(g),len(f),len(t),sum(map(len,t.values())))
    print('scopes',Counter(map(len,s.values())))
