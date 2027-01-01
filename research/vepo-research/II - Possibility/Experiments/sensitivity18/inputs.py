import sys,json
from pathlib import Path
here=Path(__file__).resolve().parent
base=here.parent/'relative17'
sys.path.append(str(base))
from model import instance
from circuit import split,support

def source(directory):
    _,_,s,g,r,_,_=instance(directory)
    answers=json.loads((base/'answers.json').read_text())
    eligible=set(answers['eligible'])
    failed={(p,m) for p,m,v in answers['labels'] if not v and p in eligible}
    extra=set()
    for p,vs in s.items():
        ok=[m for m in range(1<<len(vs)) if (p,m) not in failed]
        edges=[(i,j) for i in range(len(vs)) for j in range(len(vs)) if i!=j and
               all(not (m>>i&1) or m>>j&1 for m in ok)]
        assert all((m in ok)==all(not m>>i&1 or m>>j&1 for i,j in edges) for m in range(1<<len(vs)))
        extra.update((-vs[i],vs[j]) for i,j in edges)
    assert len(g)==76 and len(extra)==6
    return len(g),tuple(sorted(r)),tuple(sorted(extra))

def affected(r,extra):
    return [c for c in split(tuple(sorted(set(r)|set(extra)))) if set(c)&set(extra)]

def order(graph,mode):
    adj={x:set() for x in support(graph)}
    for a,b in graph:
        adj[-a].add(b)
        adj[b].add(-a)
    def metric(v):
        a=adj[v]
        return (sum(len(a-adj[u])-1 for u in a),len(a),v)
    seq=[]
    while adj:
        if mode=='fill': v=min(adj,key=metric)
        elif mode=='file': v=min(adj)
        elif mode=='degree': v=min(adj,key=lambda x:(len(adj[x]),x))
        else: v=max(adj)
        seq.append((v,len(adj[v])))
        for x in adj[v]:
            adj[x].update(adj[v]-{x})
            adj[x].remove(v)
        del adj[v]
    return seq
if __name__=='__main__':
    n,r,e=source(sys.argv[1])
    print(n,len(r),e)
    for c in affected(r,e):
        print('component',len(support(c)),len(c),sorted(support(c)))
        for mode in ('fill','file','degree'):
            o=order(c,mode)
            print(mode,max(v for _,v in o),[x for x,v in o])
