from matrix import *
from fractions import Fraction as F
from collections import Counter
sys.path.insert(0,str(base/'final'))
from witness import choose

def components(edges):
    groups=[]
    for e in edges:
        support=set(e)
        members=[e]
        for vs,group in groups[:]:
            if vs&support:
                groups.remove((vs,group))
                support.update(vs)
                members.extend(group)
        groups.append((support,members))
    return groups

def policy(edges,probe,kind,solver=choose,limit=10):
    findings={}
    trace=[]
    while True:
        open_edges=[e for e in edges if all(findings.get(v)!='hit' for v in e)]
        residual=[tuple(v for v in e if v not in findings)for e in open_edges]
        count=Counter(itertools.chain.from_iterable(residual))
        if not count:break
        def greedy(vs):return min(vs,key=lambda v:(-count[v],v))
        fallback=False
        if kind=='code':action=min(count)
        elif kind=='tests':action=min(count,key=lambda v:(v.startswith('code/'),v))
        elif kind=='degree':action=greedy(count)
        else:
            p={'uniform':F(1,2),'codeprior':F(3,4),'testprior':F(1,4)}[kind]
            actions=[]
            for vertices,group in components(filter(bool,residual)):
                if len(vertices)>limit:
                    actions.append((greedy(vertices),True))
                else:
                    ps={v:p if v.startswith('code/')else 1-p for v in vertices}
                    v,value=solver(group,dict.fromkeys(vertices,1),ps,{})
                    actions.append((v,False))
            action,fallback=min(actions)
        assert action in count
        findings[action]=probe(action)
        trace.append([action,findings[action],fallback])
    return dict(trace=trace,unresolved=open_edges)
def compare(edges,probes,solver=choose,limit=10):
    results={}
    for kind in ['uniform','code','tests','degree','codeprior','testprior']:
        out=policy(edges,lambda v:probes[v]['status'],kind,solver,limit)
        assert out['unresolved']==[e for e in edges if all(probes[v]['status']!='hit'for v in e)]
        results[kind]=out
    return results
def collect(c):
    matrix=load(base/(c+'.json'))
    src,info=inventory(c)
    assert matrix['meta']==info and matrix['control']['status']=='miss'
    edges=[r['vs']for r in matrix['pairs']if r['status']=='hit']
    probes={}
    def check(v):
        assert v not in probes
        probes[v]=run(c,src,[v])
        return probes[v]['status']
    primary=policy(edges,check,'uniform')
    for v in sorted(set(itertools.chain(*edges))-probes.keys()):check(v)
    results=compare(edges,probes)
    assert results['uniform']==primary
    print(c,len(edges),len(probes),[len(g)for g,_ in components(edges)],len(primary['unresolved']),[len(r['trace'])for r in results.values()],sum(row[-1]for row in primary['trace']),flush=True)
    return dict(probes=probes,results=results)
if __name__=='__main__':
    for c in modules:write(base/(c+'.probes.json'),collect(c))
