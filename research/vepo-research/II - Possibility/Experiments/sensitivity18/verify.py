import ast,scalar,membership,random,contextlib,io
from inputs import *
from closure import ranked
from bucket import simplify
from collections import Counter
sys.path.append(str(here.parent/"closure13"))
from graph import from_edges

def correlations(m,root,n):
    # 2^n times mean sign * value. Every occurrence at a level has a
    # known number of prefixes and a conditional mean from each child.
    means=[0]
    for k,a,b,w in m.nodes[1:]:
        val=means[a]+means[b]+(w<<n)
        assert val%2==0
        means.append(val//2)
    level_to_var={k:v for v,k in m.level.items()}
    pre=Counter({root[1]:1<<m.nodes[root[1]][0]})
    corr=Counter()
    for v in range(root[1],0,-1):
        k,a,b,w=m.nodes[v]
        if not pre[v]: continue
        value=pre[v]*(means[b]+(w<<n)-means[a])
        assert value%(1<<(k+1))==0
        corr[level_to_var[k]]+=value>>(k+1)
        for child in (a,b): pre[child]+=pre[v]<<(m.nodes[child][0]-k-1)
    return corr

def evaluate(m,root,w):
    value,node=root
    while node:
        k,a,b,d=m.nodes[node]
        if w[k]>0:
            node=b
            value+=d
        else: node=a
    return value

def small():
    rng=random.Random(721)
    checked=0
    for n in range(3,8):
        for _ in range(12):
            r=tuple(sorted((-i,j) for i in range(1,n+1) for j in range(3,n+1) if i!=j and rng.randrange(5)==0))
            e=((-2,1),(-1,2))
            losses=Counter()
            changes=0
            for x in range(1<<n):
                g=[1 if x>>i&1 else -1 for i in range(n)]
                def opt(f):
                    return max((sum(g[i] for i in range(n) if mask>>i&1),-mask)
                      for mask in range(1<<n) if all(not mask>>(-u-1)&1 or mask>>(v-1)&1 for u,v in f))
                a,b=opt(r),opt(r+e)
                changes+=int(a!=b)
                losses[a[0]-b[0]]+=1
                checked+=1
            with contextlib.redirect_stdout(io.StringIO()):
                assert scalar.solve_reduced(n,r,e,'file',False)==losses
                assert membership.solve_reduced(n,r,e,'file',False)==changes
    print('small preferences',checked)
    assert ranked([1,1,-1],[(-1,3),(-2,3)])[0]==(1,7)
    assert ranked([1,1,-1],[(-2,3)])==[(1,1)]
    assert ranked([1,1,-1],[(-2,3),(-1,2)])==[(1,7)]
    print('source and tie controls passed')

def real():
    n,r,e=source(sys.argv[1])
    seq=next(x for x in (here/'layout.txt').read_text().splitlines() if x.startswith('layout file'))
    order=ast.literal_eval(seq[seq.index('['):])[::-1]
    scalar.order=lambda f,t:[(v,0) for v in order]
    scalar.histogram=lambda m,n,x,y:(m,x,y)
    m,a,b=scalar.solve_reduced(n,r,e,'file')
    raw=from_edges(r,n)[0]
    groups={v:sorted(i for i in raw if raw[v]==raw[i]) for v in order}
    ordered=[x for v in order for x in groups[v]]
    assert set(ordered)==support(r+e) and len(ordered)==len(m.level)
    exact,additional,mult=simplify(r,e,support(r+e))
    same=tuple((-i,v) for v,members in groups.items() for i in members if v!=i)
    same+=tuple((-v,-i) for i,v in same)
    assert from_edges(exact+same,n)[0]==raw
    assert from_edges(exact+same+additional,n)[0]==from_edges(r+e,n)[0]
    ca,cb=correlations(m,a,n),correlations(m,b,n)
    nonzero=[ordered[k] for k in range(len(ordered)) if ca[list(m.level)[k]]!=cb[list(m.level)[k]]]
    print('first-order essential',len(nonzero),sorted(nonzero))
    rng=random.Random(219)
    stress=json.loads((base/'stress.json').read_bytes())
    observations=0
    for g,record in stress:
        for j,graph in [(0,r),(2,r+e)]:
            assert list(ranked(g,graph)[0])==record[j][:2]
    print('all 35 gain vectors confirmed by flow')
    targets=[g for g,_ in stress[1:]]+[[rng.choice([-1,1]) for _ in range(n)] for _ in range(160)]
    found={}
    for g in targets:
        weights=[g[i-1] for i in ordered]
        s,x=ranked(g,r)[0]
        t,y=ranked(g,r+e)[0]
        true=evaluate(m,a,weights)
        restricted=evaluate(m,b,weights)
        assert true-restricted==s-t
        selected=set()
        for u in support(e):
            j=ordered.index(u)
            if weights[j]>0 and true>evaluate(m,a,weights[:j]+[-1]+weights[j+1:]):
                selected.add(u)
        assert selected=={v for v in support(e) if x>>(v-1)&1}
        assert (x!=y)==any(-i in selected and j not in selected for i,j in e)
        observations+=1
        for j,i in enumerate(ordered):
            if i in found: continue
            flipped=weights[:j]+[-weights[j]]+weights[j+1:]
            if evaluate(m,a,flipped)-evaluate(m,b,flipped)!=s-t:
                g2=g.copy()
                g2[i-1]*=-1
                assert ranked(g2,r)[0][0]-ranked(g2,r+e)[0][0]!=s-t
                found[i]=sum(1<<k for k,q in enumerate(g) if q>0)
    print('signed targets',observations,'explicit flip witnesses',len(found),sorted(found))
    print('essential lower bound',len(set(found)|set(nonzero)))
    print('witnesses',sorted(found.items()))

if __name__=='__main__':
    small()
    real()
