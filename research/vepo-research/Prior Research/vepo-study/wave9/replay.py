from pin import *
sys.path.insert(0,str(base/'final'))
from planner import plan,layout,combine,remap,compile_graph
from explain import explain
from legacy import layers

def candidates():
    usage=read('../wave8/usage')
    rows={}
    for prefix,folder in [('v8','../wave8/'),('v8x','../wave8/replicate/')]:
        key=read(folder+'key')
        for label,hits in read(folder+'results')['coverage'].items():
            name=prefix+key[label][0].lower()
            u=usage[name]['usage']
            rows.setdefault(name,(u['total_tokens']-u['cached_input_tokens'],set()))[1].update(hits)
    for name,r in read('../wave8/memory/results').items():
        rows['v8m'+name]=r['net'],set(r['credit'])
    return dict(sorted(rows.items()))

def replay(rows):
    names=list(rows)
    n=len(names)
    hits=set.union(*(s for c,s in rows.values()))
    signals=[((i,),cost,0) for i,(cost,s) in enumerate(rows.values())]
    signals.extend((tuple(i for i,(c,h) in enumerate(rows.values()) if x in h),0,1)for x in sorted(hits))
    table={}
    for mask in range(1<<n):
        selected=[rows[name] for i,name in enumerate(names)if mask>>i&1]
        cost=sum(c for c,h in selected)
        score=len(set().union(*(h for c,h in selected)))
        table[cost]=max(table.get(cost,(-1,0)),(score,-mask))
    best=-1
    oracle=[]
    for cost,(score,negative) in sorted(table.items()):
        if score>best:
            best=score
            oracle.append((cost,score,-negative))
    winners={}
    for limit in [12000,16000,24000,32000,max(table)]:
        points=plan(n,signals,[],limit)
        assert points==tuple(p for p in oracle if p[0]<=limit)
        cost,score,mask=points[-1]
        chosen=[name for i,name in enumerate(names)if mask>>i&1]
        verdict,c,v,lost=explain(n,signals,[],mask)
        assert (verdict,c,v)==('P',cost,score)
        for i,name in enumerate(names):
            if name in chosen:
                other=set().union(*(rows[k][1] for k in chosen if k!=name))
                assert lost[i]==('P',rows[name][0],score-len(other))
        winners[str(limit)]=cost,score,chosen
    p=layout(n,signals,[])
    return dict(names=names,frontier=oracle,winners=winners,edges=edges(compile_graph(n,*remap(p,combine(signals),[]))))

def edges(graph):return sum(map(len,graph[1]))
def counts():
    scope=tuple(range(12))
    prev=edges(layers(12,[(scope,'F'+'P'*4095)]))
    new=edges(compile_graph(12,[(scope,0,1)],[]))
    control=[edges(layers(12,[((i,),'FP')for i in scope])),edges(compile_graph(12,[((i,),0,1)for i in scope],[]))]
    wide=[(tuple(range(2000)),0,1)]
    assert plan(2000,wide,[],0)==((0,1,1),)
    pairs=[((i,i+10),1,1)for i in range(10)]
    p=layout(20,pairs,[])
    assert plan(20,pairs,[],10)==plan(20,pairs,[],10,tuple(range(20)))
    return dict(all12=[prev,new],control=control,wide=edges(compile_graph(2000,wide,[])),pairs=[edges(compile_graph(20,pairs,[])),edges(compile_graph(20,*remap(p,pairs,[])))])
def run():
    rows=candidates()
    return dict(counts=counts(),original=replay({k:v for k,v in rows.items()if not k.startswith('v8m')}),with_memory=replay(rows))
if __name__=='__main__':
    results=run()
    save('replay',results)
    print(results['counts'])
    for k in ('original','with_memory'):print(k,results[k]['edges'],results[k]['winners'])
