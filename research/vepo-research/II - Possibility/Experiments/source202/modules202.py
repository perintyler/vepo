from atomic_groups import Groups
from line_edits import compile_family
from collections import Counter
from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
from subprocess import run,PIPE
def spec(n,m,ring):
    ids=[]
    def block(count):
        out=list(range(len(ids),len(ids)+count))
        ids.extend(out)
        return out
    b=block(n if ring else 1)
    mid=block(n)
    q=block(n+m if ring else 1)
    tops=block(m)
    adj={i:set() for i in ids}
    for nodes in (b,q):
        if len(nodes)>1:
            for i,j in zip(nodes,nodes[1:]+nodes[:1]):adj[i].add(j)
    for i,x in enumerate(mid):
        adj[x].add(b[i%len(b)])
        adj[q[i%len(q)]].add(x)
    for i,x in enumerate(tops):adj[x].add(q[(i+n)%len(q)])
    return adj,[b]+[[i]for i in mid]+[q]+[[i]for i in tops]
def files(adj):
    old={}
    new={}
    lib=[]
    for i,calls in adj.items():
        p=f"m{i:04}.rs"
        lib.append(f"pub mod m{i:04};\n")
        old[p]=b''
        body=''.join(f'crate::m{j:04}::f{j}(false);' for j in sorted(calls))
        new[p]=(f'pub fn f{i}(go: bool) {{ if go {{ {body} }} }}\n').encode()
    old['lib.rs']=new['lib.rs']=''.join(lib).encode()
    return old,new
def width(n,m,units):
    b,q=units[0],units[n+1]
    if len(b)==1:return [{*b,*q,*u} for u in units[1:n+1]+units[n+2:]]
    bags=[]
    for i in range(n+m):
        live={q[0],q[i]}
        if i<n:
            live.update([b[0],b[i]])
            bags.append(live|set(units[i+1]))
            if i<n-1:
                bags.append(live|{b[i+1]})
                live.discard(b[i])
                live.update([b[0],b[i+1]])
            else:live={q[0],q[i]}
        else:bags.append(live|set(units[i+2]))
        if i+1<n+m:bags.append(live|{q[i+1]})
    return bags
