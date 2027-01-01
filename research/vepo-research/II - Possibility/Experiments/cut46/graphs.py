from collections import Counter,defaultdict
from itertools import combinations,product
from pathlib import Path
import sys,json
from line_edits import compile_family,_lines
from alignment import project,Budget
from synthesis import _group,_solve
from closure import Work
sys.path.append(str(Path(__file__).resolve().parent.parent/'obligations11'))
from source import direct
from test_synthesis import scalar,legal

stats=Counter()
def charge(name,n=1):
    cap=dict(masks=100000,cells=2000000,maps=2000,cuts=5000,visits=4000000)
    stats[name]+=n
    assert stats[name]<=cap[name]

def generate(edges):
    def module(i):
        return 'edge'+str(i)
    def function(bit):
        return 'inc'+str(bit)
    incidence=defaultdict(list)
    for i,e in enumerate(edges):
        for j,v in enumerate(e):
            incidence[v].append(2*i+j)
    def arm(bit,v):
        calls=' '.join(f'crate::{module(b//2)}::{function(b)}();' for b in incidence[v] if b!=bit)
        line=f'pub fn {function(bit)}() {{ if false {{ {calls} }} }}\n'.encode()
        return line+marker*2
    a,b,t={}, {}, {}
    root='crates/example/src/'
    marker=b'// mark\n'
    gap=b'// gap\n'
    modules=''
    for i,(u,v) in enumerate(edges):
        p=root+module(i)+'.rs'
        modules+=f'pub mod {module(i)};\n'
        a[p]=b'// left\n'+gap+b'// right\n'
        b[p]=arm(2*i,u)+gap+arm(2*i+1,v)
        t[p]=marker*2
    a[root+'lib.rs']=b[root+'lib.rs']=t[root+'lib.rs']=modules.encode()
    return a,b,t

def graph(n,edges,tiny):
    a,b,t=generate(edges)
    f=compile_family(a,b)
    check=direct(a,b)
    m=len(edges)
    assert len(f.gains)==2*m
    path_incidence={'crates/example/src/edge'+str(i)+'.rs':e for i,e in enumerate(edges)}
    members=defaultdict(list)
    for j,(p,x,y,k,end) in enumerate(f.locations):
        assert (x,y,k,end) in [(0,1,0,3),(2,3,4,7)]
        members[path_incidence[p][int(x==2)]].append(j)
    rules={(-i-1,j+1) for g in members.values() for i in g for j in g if i!=j}
    assert set(f.clauses)==rules
    paths=_group(f,t)
    targets={p:_lines(t[p]) for p in paths}
    c={}
    budget=Budget()
    raw=sum(project(q,targets[p],(1<<(2*m))-1,c,budget) for p,q in paths.items())
    assert raw==3*m and all(x==(0,0) for x in c.values()) and len(c)==2*m
    if tiny:
        for mask in range(1<<(2*m)):
            charge('masks')
            equal=all(len({mask>>bit&1 for bit in group})==1 for group in members.values())
            assert legal(mask,f.clauses)==equal
    opt=5*m
    for v in range(1<<n):
        charge('masks')
        cut=sum((v>>i^v>>j)&1 for i,j in edges)
        expected=5*m-2*cut
        opt=min(opt,expected)
        if tiny:
            charge('maps')
            mask=sum(1<<i for vertex,g in members.items() if v>>vertex&1 for i in g)
            out=f.materialize(mask)
            assert check(out)
            total=0
            for p in paths:
                word=_lines(out.get(p,b''))
                charge('cells',len(word)*len(targets[p]))
                total+=scalar(word,targets[p])
            assert total==expected
    limit=32 if tiny else 64
    assert stats['cuts']+limit<=5000
    result=_solve(2*m,f.clauses,paths,targets,limit,Budget())
    charge('cuts',result.nodes)
    charge('visits',result.visits)
    assert result.lower<=opt<=result.upper
    assert result.root_bound in (None,raw)
    charge('maps')
    out=f.materialize(result.mask)
    assert check(out)
    actual=0
    for p in paths:
        word=_lines(out.get(p,b''))
        charge('cells',len(word)*len(targets[p]))
        actual+=scalar(word,targets[p])
    assert actual==result.upper
    stats['graphs']+=1
    stats['exact']+=int(result.exact)
    if not tiny: print(n,m,raw,opt,result.lower,result.upper,result.nodes,result.visits,flush=True)
def cycle(n):
    return [(i,(i+1)%n) for i in range(n)]
if __name__=='__main__':
    for n in range(1,5):
        pairs=list(combinations(range(n),2))
        for k in range(len(pairs)+1):
            for e in combinations(pairs,k):
                graph(n,e,True)
    print('small',stats,flush=True)
    for n in range(5,13): graph(n,cycle(n),False)
    graph(6,list(product(range(3),range(3,6))),False)
    graph(8,[(i,j) for i,j in combinations(range(8),2) if (i^j).bit_count()==1],False)
    print(stats)
