"""Deterministic packet construction and evaluation. No access to prior labels."""
from inputs import *
from collections import defaultdict
from math import ceil,log,sqrt
import numpy as np
import networkx as nx
import json

def bundles(c,paired=True):
    g=nx.Graph()
    g.add_nodes_from(c.paths)
    if paired:g.add_edges_from(c.pairs)
    return sorted(tuple(sorted(v)) for v in nx.connected_components(g))
def pad(c,groups):
    result=[sorted(a) for a in groups]
    if c.blocked:result.append(c.blocked)
    return result
def mass(c,group):
    return sum(c.size[p] for p in group)
def ordered(c,k,chrono=False,paired=True):
    # Exact minimax partition of this fixed order. Break ties by squared workload.
    items=bundles(c,paired)
    if chrono:
        since={p:i for i,h in reversed(list(enumerate(c.train))) for p in h}
        items.sort(key=lambda group:min(since.get(p,len(c.train)) for p in group))
    n=len(items)
    sums=[0]+list(np.cumsum([mass(c,x) for x in items]).astype(int).tolist())
    def fits(cap):
        count,load=1,0
        for a,b in zip(sums,sums[1:]):
            if b-a>cap:return False
            if load+b-a>cap:count+=1;load=0
            load+=b-a
        return count<=k
    lo,hi=0,sums[-1]
    while hi-lo>1:
        mid=(lo+hi)//2
        if fits(mid):hi=mid
        else:lo=mid
    dp={0:(0,[])}
    for _ in range(k):
        d={}
        for i,(cost,prev) in dp.items():
            for j in range(i+1,n+1):
                w=sums[j]-sums[i]
                if w>hi:break
                v=cost+w*w
                if j not in d or v<d[j][0]:d[j]=v,prev+[j]
        dp=d
    bounds=[0]+dp[n][1]
    return pad(c,[[p for g in items[a:b] for p in g] for a,b in zip(bounds,bounds[1:])])

def features(c):
    paths=c.paths
    n=len(paths)
    idx={p:i for i,p in enumerate(paths)}
    def sparse(view):
        # Sum the directed, top eight, normalized neighbor weights, symmetrize.
        np.fill_diagonal(view,0)
        a=np.zeros_like(view)
        for i,row in enumerate(view):
            ids=np.argsort(-row,kind='stable')[:8]
            a[i,ids]=row[ids]/max(1,row[ids].sum())
        return a+a.T
    def words(s):
        return re.findall('[a-z]{3,}',re.sub('([a-z])([A-Z])',r'\1 \2',s).lower())
    def cosine(docs):
        freq=Counter(x for d in docs for x in set(d))
        vocab={w:i for i,w in enumerate(sorted(k for k,v in freq.items() if 1<v<n*.75))}
        mat=np.zeros((n,len(vocab)))
        for i,d in enumerate(docs):
            for w,count in Counter(d).items():
                if w in vocab:mat[i,vocab[w]]=(1+log(count))*log(n/freq[w])
        mat/=np.maximum(np.linalg.norm(mat,axis=1,keepdims=True),.0001)
        return sparse(np.round(mat@mat.T,8))
    path=cosine([words(str(Path(p).parent)) + 3*words(stem(p)) for p in paths])
    lex=cosine([words(' '.join(h.plus+' '+h.minus for h in c.hunks[p])) for p in paths])
    hist=np.zeros((n,n))
    for commit in c.train:
        for a,b in combinations(sorted(commit),2):
            hist[idx[a],idx[b]]+=1/(len(commit)-1)
    co=sparse(hist+hist.T)
    rel=np.zeros((n,n))
    arcs=set(c.arcs)
    for a,b in c.edges:
        rel[idx[a],idx[b]]=2 if (a,b) in arcs or (b,a) in arcs else 1
    # Downweight ubiquitous providers without discarding their directed landing edges.
    rel/=np.sqrt(1+rel.sum(axis=0,keepdims=True))
    return dict(path=path,lex=lex,hist=co,refs=rel+rel.T)

def cluster(c,k,views,weights,limit=1.8):
    items=bundles(c)
    ix={p:i for i,p in enumerate(c.paths)}
    rows=np.zeros((len(items),len(ix)))
    for i,x in enumerate(items):
        for p in x:rows[i,ix[p]]=1
    w=np.round(rows@sum(v*views[name] for name,v in weights.items())@rows.T,7)
    np.fill_diagonal(w,0)
    costs=np.array([mass(c,b) for b in items])
    goal=sum(c.size.values())/(k+bool(c.blocked))
    cap=max(max(costs),ceil(goal*limit))
    # Merge cohesive bundles while feasible. Reject large units near the cap.
    groups=[[i] for i in range(len(items))]
    link=w.copy()
    sizes=costs.copy()
    counts=np.ones(len(items))
    while len(groups)>k:
        total=sizes[:,None]+sizes
        score=(link+.00001)/((counts[:,None]*counts)**.48*(1+(total/goal)**2))
        score=np.where(np.triu(total<=cap,1),score,-1)
        if score.max()<0: raise ValueError('merge stalled at cap')
        i,j=np.unravel_index(np.argmax(np.round(score,9)),score.shape)
        groups[i]+=groups.pop(j)
        sizes[i]+=sizes[j];counts[i]+=counts[j]
        link[i]+=link[j];link[:,i]+=link[:,j]
        sizes=np.delete(sizes,j);counts=np.delete(counts,j)
        link=np.delete(np.delete(link,j,axis=0),j,axis=1)
    # Coordinate ascent on internal affinity with squared-load regularization.
    strength=.30*w.sum()/2/k
    for _ in range(300):
        best=(1e-7,None)
        membership=np.zeros((len(items),k))
        for a,g in enumerate(groups):membership[g,a]=1
        scores=w@membership
        load=costs@membership
        for a,g in enumerate(groups):
            if len(g)==1:continue
            for i in g:
                for b in range(k):
                    if b==a or load[b]+costs[i]>cap:continue
                    gain=scores[i,b]-scores[i,a]-strength*2*costs[i]*(load[b]+costs[i]-load[a])/goal**2
                    if round(gain,7)>best[0]:best=round(gain,7),(i,a,b)
        if not best[1]:break
        i,a,b=best[1]
        groups[a].remove(i);groups[b].append(i)
    return pad(c,sorted([sorted(p for i in group for p in items[i]) for group in groups]))

def routing(c,groups):
    # One extra file visit. Move one prefix or suffix to a consumer of changed methods.
    # Keep the canonical owner for all other edges and atomic landing.
    label={p:i for i,g in enumerate(groups) for p in g}
    sizes=[mass(c,g) for g in groups]
    cap=ceil(1.8*sum(sizes)/len(groups))
    candidates=[]
    for p,hunks in c.hunks.items():
        if test(p) or len(hunks)<10 or c.size[p]<120 or c.files[p][4]!='M':continue
        by_method={}
        for i,r in enumerate(hunks):
            for key in sorted(methods(r.plus)):by_method[key]=i
        uses=sorted({(v,key) for v,_,q,key,side,_ in c.refs if q==p and key in by_method and side=='+'})
        home=label[p]
        for cut in range(1,len(hunks)):
            gap=hunks[cut].i-hunks[cut-1].j
            if gap<5:continue
            for a,b in [(0,cut),(cut,len(hunks))]:
                churn=sum(r.mass for r in hunks[a:b])
                if min(churn,c.size[p]-20-churn)<25:continue
                moved=[(v,k) for v,k in uses if a<=by_method[k]<b]
                lost=sum(label[v]==home for v,k in moved)
                for dest in sorted({label[v] for v,k in moved}-{home}):
                    if sizes[dest]+churn+20>cap:continue
                    found=[(v,k) for v,k in moved if label[v]==dest]
                    if len(found)<=lost:continue
                    candidates.append((len(found)-lost,len(set(k for v,k in found)),gap,-churn,p,a,b,home,dest,found,lost))
    if not candidates:return None
    gain,distinct,gap,n,p,a,b,home,dest,found,lost=max(candidates)
    return dict(path=p,regions=[a,b],home=home,dest=dest,relocated=-n,gained=found,lost=lost,net=gain,gap=gap)

def labelof(groups):
    return {p:i for i,g in enumerate(groups) for p in g}
def graph(c,groups,route=None):
    label=labelof(groups)
    g=nx.DiGraph()
    g.add_nodes_from(range(len(groups)))
    g.add_edges_from((label[u],label[v]) for u,v in c.arcs if label[u]!=label[v])
    if route:g.add_edges_from([(route['home'],route['dest']),(route['dest'],route['home'])])
    return g
def landing(c,groups,route=None):
    g=graph(c,groups,route)
    dag=nx.condensation(g)
    return [sorted(dag.nodes[v]['members']) for v in nx.lexicographical_topological_sort(dag,key=lambda a:min(dag.nodes[a]['members']))]

def evaluate(c,groups,route=None):
    label=labelof(groups)
    assert len(label)==sum(map(len,groups))==len(c.files) and set(label)==set(c.files)
    loads=[mass(c,g) for g in groups]
    if route:
        loads[route['home']]-=route['relocated']
        loads[route['dest']]+=route['relocated']+20
    def cut(pairs):return sum(label[p]!=label[q] for p,q in pairs)
    hold=[cut(list(combinations(sorted(commit),2)))/(len(commit)*(len(commit)-1)/2) for commit in c.hold if len(commit)>=2]
    sets=landing(c,groups,route)
    return dict(count=len(groups),peak=max(loads),loads=loads,peak_over_mean=round(max(loads)*len(groups)/sum(loads),3),
                cuts=cut(c.edges),edges=len(c.edges),arc_cuts=cut(c.arcs),arcs=len(c.arcs),
                split_tests=cut(c.pairs),pairs=len(c.pairs),held_out_commits=len(hold),
                later_cut=round(sum(hold)/len(hold),4) if hold else None,landing_sets=len(sets),
                max_atomic=max(sum(loads[x] for x in s) for s in sets),
                revisits=int(bool(route)),max_paths=max(map(len,groups)),
                small=[i for i,g in enumerate(groups) if len(g)<2 and loads[i]<100 and set(g)-set(c.blocked)])
DEFAULT=dict(refs=2,path=1,lex=2,hist=2)
def experiment(c,counts):
    views=features(c)
    runs={}
    for count in counts:
        k=count-bool(c.blocked)
        for name,groups in [('path',ordered(c,k,paired=False)),('first_touch',ordered(c,k,True,False)),
                            ('paired_path',ordered(c,k)),('paired_first',ordered(c,k,True)),
                            ('git_graph',cluster(c,k,views,dict(hist=1,path=.01))),
                            ('static',cluster(c,k,views,dict(refs=2,path=1,lex=2))),
                            ('default',cluster(c,k,views,DEFAULT))]:
            route=routing(c,groups) if name=='default' else None
            runs[f'{name}-{count}']=dict(groups=groups,route=route,metrics=evaluate(c,groups,route),landing=landing(c,groups,route))
    return runs

def save(path,x):
    path.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':
    import sys
    out=Path(sys.argv[1])
    for tag,pins,counts in [('main',(B,H),[10,13,16,19]),('second',OTHER,[4,5])]:
        c=Case(*pins)
        save(out/(tag+'-inputs.json'),c.metadata())
        runs=experiment(c,counts)
        save(out/(tag+'-runs.json'),runs)
        for name,r in runs.items():
            m=r['metrics']
            print(name,*[m[k] for k in ['peak','cuts','arc_cuts','split_tests','later_cut','landing_sets','max_atomic','small']])
            if r['route']:print(r['route'])
