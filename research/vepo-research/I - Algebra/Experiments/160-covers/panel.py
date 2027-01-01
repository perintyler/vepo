from covers import Network,partition
from git_replay import TIP,git,changes
from guards import apply,Leaf
commits=git('rev-list','--reverse','--first-parent',TIP).decode().splitlines()
names=[{p for p,_,_ in changes(i and commits[i-1],x)} for i,x in enumerate(commits)]
for window in [1,5,20,len(names)]:
    arcs=[(u,v) for v in range(len(names)) for u in range(max(0,v-window),v) if names[u]&names[v]]
    g=Network(len(names),arcs)
    paths=partition(g.n,g.arcs)
    word=g.realize(paths)
    assert g.extract(word)==paths
    print(TIP,window,len(names),len(arcs),len(paths),len(g.plan.roots),len(word),g.n-len(paths),flush=True)
