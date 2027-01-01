import json,gc
from pathlib import Path
from collections import Counter,defaultdict
from route_components import closure,components,contexts,lifetime,endpoints
from route_saturation import minimum_total_bound
from repair_rules import labels
from effect_spectrum import Budget
E=Path(__file__).parent

def src(name,key=16):
    def read(f):return next(r for r in map(json.loads,(E.parent/f).read_text().splitlines()) if r.get('key')==key)
    z=read('buffer881/data.log')
    f=set(map(tuple,z['F']))
    if name in ('both','co'):f.update(map(tuple,read('cooccur915/main.log')['new']))
    if name in ('both','unix'):f.update(map(tuple,read('unix922/main.log')['allnew']))
    return z,f

def prepare(z,f,w):
    obs={i:tuple(q) for i,(_,q,_) in enumerate(z['K'])}
    inputs=[labels({i:i in ids for i in z['V']},obs) for ids in z['inputs']]
    a,b,k=endpoints(set(z['V']),f,obs,*inputs,w)
    k=minimum_total_bound(a,b,f,k,w)
    g,rules,_=lifetime(a,b,f,w)
    weights={i:len(ids) for i,ids in g.items()}
    return a,b,k,g,rules,weights

def blocks(graph):
    seen={}
    edge=[]
    pairs=[]
    def visit(i,parent):
        seen[i]=low=len(seen)
        for j in sorted(graph[i]):
            if j==parent:continue
            if j not in seen:
                edge.append((i,j))
                val=visit(j,i)
                low=min(low,val)
                if val>=seen[i]:
                    q=set()
                    while True:
                        a,b=edge.pop()
                        q.update([a,b])
                        if (a,b)==(i,j):break
                    pairs.append(q)
            elif seen[j]<seen[i]:
                edge.append((i,j))
                low=min(low,seen[j])
        return low
    for i in sorted(graph):
        if i not in seen:visit(i,None)
    return pairs

def subgraph(bits,local,w):
    graph={i:set() for i in bits}
    for r,a,t in local:
        w.charge('pairs',(len(r)+len(a))**2)
        for i in r|a:graph[i]|=(r|a)-{i}
    return graph

def profile(bits,local,weights,w):
    d=Counter((len(r),len(a),len(t)) for r,a,t in local)
    ext=set().union(*(t for r,a,t in local))
    graph=subgraph(bits,local,w)
    pivot=max(sorted(bits),key=lambda i:(weights[i],len(graph[i])))
    induced={i:s-{pivot} for i,s in graph.items() if i!=pivot}
    scc=components({i:weights[i] for i in induced},[(r-{pivot},a-{pivot}) for r,a,t in local],w)
    def stats(parts):return sorted(((sum(weights[i] for i in S),len(S)) for S in parts),reverse=True)[:4]
    return dict(arity=sorted(d.items()),outside=len(ext),pivot=pivot,
        bcc=stats(blocks(graph)),without=stats(blocks(induced)),scc=stats(scc),
        rows=[[sorted(r),sorted(a),sorted(t)] for r,a,t in local])

def main():
    for name in ['base','co','unix','both']:
        gc.collect()
        z,f=src(name)
        w=Budget()
        w.charge('live',128)
        a,b,k,g,rules,weights=prepare(z,f,w)
        groups=[]
        for bits in components(weights,rules,w):
            weight=sum(weights[i] for i in bits)
            if weight<=k:continue
            left,right=contexts(bits,rules,w)
            groups.append(dict(count=len(bits),weight=weight,weights=sorted((i,weights[i]) for i in bits),
                            left=profile(bits,left,weights,w),right=profile(bits,right,weights,w)))
        print(json.dumps(dict(name=name,peak=k,classes=len(g),groups=groups,work=w),sort_keys=True),flush=True)
if __name__=='__main__':main()
