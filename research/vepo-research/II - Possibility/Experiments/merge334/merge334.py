from template334 import *
def rules334(C,b):
    return [(A,B)for A,B in scenarios(C,b)if b!=0 or 1425 not in A]
def stars(P,V,rules):
    t={x:j for j,r in enumerate(P)for x in r}
    G={x:set()for x in V}
    for A,B in rules:
        v=max(A,key=lambda x:(t[x],-x))
        G[v].update(B)
    return G
def condense(G,blocks,L,w):
    cc=components(G,w)
    ids={i:min(row)for row in cc for i in row}
    rows={min(row):set().union(*(blocks[i]for i in row))for row in cc}
    if any(files(s,L)>8 for s in rows.values()):return None
    H={i:set()for i in rows}
    for i,N in G.items():
        H[ids[i]].update(ids[j]for j in N if ids[i]!=ids[j])
    return H,rows
def tie(G,L,w):
    G,rows=condense(G,{v:{v}for v in G},L,w)
    groups=defaultdict(list)
    for v in sorted(L):
        for f in L[v]:groups[f].append(v)
    bad=[]
    for f in sorted(groups,key=lambda f:(len(groups[f]),f)):
        if len(groups[f])<2:continue
        ids={i:v for v,r in rows.items()for i in r}
        merge=sorted({ids[i]for i in groups[f]})
        if len(merge)<2:continue
        w.charge('ties',2*len(merge),2000000)
        H={v:set(S)for v,S in G.items()}
        for x in merge[1:]:
            H[x].add(merge[0]);H[merge[0]].add(x)
        z=condense(H,rows,L,w)
        if z:G,rows=z
        else:bad.append(f)
    return G,rows,bad
def pack(G,rows,L,w):
    labels={v:set().union(*(L[x]for x in S))for v,S in rows.items()}
    succ=Counter(i for r in G.values() for i in r)
    todo=set(G)
    result=[]
    while todo:
        F=set();D=set()
        while todo:
            w.charge('scan',len(todo))
            candidates=[v for v in todo if len(F|labels[v])<=8 and not G[v]&todo]
            if not candidates:break
            v=max(candidates,key=lambda i:(not labels[i]-F,len(labels[i]&F),succ[i],len(labels[i]),-i))
            todo.remove(v)
            D.update(rows[v]);F.update(labels[v])
        assert D
        result.append(D)
    return result
def sequential(P,L):
    out=[]
    for D in P:
        if out and files(out[-1]|D,L)<=8:out[-1]|=D
        else:out.append(set(D))
    return out
def cost(P,L):return len(P),sum(files(r,L)for r in P)
def attempt(P,V,L,rules):
    w=Work()
    assert not check(P,V,L,rules)
    G=stars(P,V,rules)
    H,blocks,bad=tie(G,L,w)
    R=pack(H,blocks,L,w)
    assert not check(R,V,L,rules)
    return R,(cost(P,L),cost(sequential(P,L),L),cost(R,L),len(H),len(bad),w)
if __name__=='__main__':
    _,_,_,V,C,L=data()
    p,q=plans(V,C,L)
    for b in [0,1,-1]:
        R,z=attempt(fixed(p,q,b),V,L,rules334(C,b))
        print(b,z,Counter(files(r,L)for r in R),flush=True)
