from pathlib import Path
from collections import Counter
import json
from localchoice import dispatch,assemble
from ancestral import arcs,first_path
from guards import Plan,compose
from git_replay import Index
import burst,churn
from source import job,base,target,scripts,TIP,paths
d=Path(__file__).parent
get=lambda name:json.loads((d/name).read_text())
s=get('../264-portfolio/workflow.json')
p=get('../264-portfolio/program.json')
windows=dispatch(s,p,0)
print(TIP,len(windows),[v.count for v in windows.values() if v.count>1])
def all_paths(window):
    rows={window.start:[(window.start,)]}
    for u,v in sorted(window.edges):rows.setdefault(v,[]).extend(t+(v,) for t in rows[u])
    return sorted(rows[window.stop])
chosen={}
jobs={(a,b):(w,f) for b,row in enumerate(s['jobs']) for a,w,f in row}
for name,bounds,author in [('a',(158,173),burst),('b',(239,281),churn)]:
    edges=get(name+'.json')
    w=windows[bounds]
    assert {(a,b) for a,b,_ in edges}==w.edges
    data={(a,b):x for a,b,x in edges}
    if name=='a':assert all(jobs[e][0]==x for e,x in data.items())
    else:
        table={}
        for e,x in data.items():
            assert [table.setdefault(f,len(table)) for f in jobs[e][1]]==x
    word,visits=author.choose(edges)
    def cost(path):
        fields=[data[e] for e in zip(path,path[1:])]
        if name=='a':return max(fields),sum(x*x for x in fields),path
        freq=Counter(f for row in fields for f in row)
        return max(freq.values()),sum(freq.values()),path
    options=all_paths(w)
    assert word==min(options,key=cost) and len(options)==w.count
    print(name,len(options),visits,cost(options[0]),cost(word),flush=True)
    chosen[bounds]=word
def composed(route):
    plan=Plan()
    for e in arcs(route):
        plan=compose(plan,job(*e))
        assert plan is not None
    return plan
reference=composed(first_path(base))
assert len(base)==len(s['jobs'])
for choice in [{},chosen]:
    path=assemble(windows,choice)
    assert composed(path)==reference
    idx=Index()
    times={}
    height=0
    for e in arcs(path):
        old=sum(idx.work.values())
        idx.serial(scripts[e])
        delta=sum(idx.work.values())-old
        assert delta==jobs[e][0]
        assert [x.decode() for x,_,_ in scripts[e]]==jobs[e][1]
        end=delta+max((times.get(f,0) for f in jobs[e][1]),default=0)
        for f in jobs[e][1]:times[f]=end
        height=max(height,end)
    pair=sum(idx.work.values()),height
    assert idx.files==target and set(times)==set(s['target'])
    assert pair in {(a,b) for a,b,n in p["frontier"]}
    print(len(path),pair,path,flush=True)
