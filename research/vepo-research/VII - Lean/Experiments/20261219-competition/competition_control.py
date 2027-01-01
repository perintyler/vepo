"""Independent winner enumeration and component key for small partial rows."""
from collections import Counter
from itertools import combinations,combinations_with_replacement,product

def profile(table,prefix,suffixes):
    def costs(word):
        return {i:sum(table[x][i] for x in word) for i in range(len(table[0]))
                if all(table[x][i]!=None for x in word)}
    price=costs(prefix)
    faces=set()
    outcomes=[]
    for w in suffixes:
        t=costs(prefix+w)
        best=min(t,key=lambda i:(t[i],i),default=None)
        outcomes.append(best)
        faces.update((best,i) for i in t)
    live=sorted(set(outcomes)-{None})
    edges={(i,j) for i,j in faces if (j,i) in faces}
    root={i:i for i in live}
    for i,j in sorted(edges):
        a,b=sorted([root[i],root[j]])
        root={k:(a if v==b else v) for k,v in root.items()}
    key={i:(root[i],price[i]-price[root[i]]) for i in live}
    gaps={i:t[1] for i,t in key.items()}
    global_key={i:price[i]-min(price.values()) for i in live}
    return outcomes,key,gaps,global_key,edges

def run():
    words=list(combinations_with_replacement(range(3),2))
    # With two targets and per-row differences in [-1,1], any new winner
    # needs at most one exclusion or three repeats of a favorable letter.
    suffixes=[()]+[(i,)*j for i in range(3) for j in range(1,4)]
    counts=Counter()
    for entries in product([None,0,1],repeat=6):
        table=[entries[i:i+2] for i in range(0,6,2)]
        cases={u:profile(table,u,suffixes) for u in words}
        for u,v in combinations(words,2):
            a,k,g,ka,e=cases[u]
            b,l,h,kb,f=cases[v]
            assert (a==b)==(k==l)
            if a==b:
                assert e==f
                if set(u+v)=={0,1,2}:
                    assert ka==kb
                counts["fork" if ka!=kb else "same"]+=1
            else:
                counts["labels needed" if g==h else "different"]+=1
    assert len(counts)==4 and sum(counts.values())==10935
    print(counts)
    # Three-way component with two links but no mutual endpoints.
    table=[[1,1,1],[1,0,None],[0,1,None],[None,0,1],[None,1,0]]
    a=profile(table,(0,0),[()]+[(i,) for i in range(5)])
    assert a[1]=={i:(0,0) for i in range(3)}
    assert len(a[4])==7 and (0,2) not in a[4]
    print("Connected noncomplete graph",sorted(a[4]))

if __name__=="__main__":
    run()
