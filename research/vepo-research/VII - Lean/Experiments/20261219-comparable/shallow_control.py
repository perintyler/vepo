"""Finite DAG controls for Shallow.sharp and failure of reach propagation."""
from itertools import combinations, combinations_with_replacement
from long_control import rows, full


def tiny(d,keep):
    graph={0:[3],1:[4,5],2:[0,5] if d==3 else [],3:[],4:[0],5:[],6:[]}
    graph[4 if d==2 else 1].append(3)
    if keep:
        for x in [1,3]+([2] if d==3 else []):
            graph[x].append(6)
    return graph


def first(a,b,alphabet,limit):
    differences=[]
    tested=0
    for n in range(2,limit+1):
        for w in combinations_with_replacement(alphabet,n):
            tested+=1
            if full(a,w)!=full(b,w):
                differences.append(w)
                assert n==limit
    return tested,differences


def trial(d,extra):
    g,h=tiny(d,True),tiny(d,False)
    alphabet=list(range(d))
    if extra:
        for graph in (g,h):
            graph[7]=list(extra)
            graph[8]=[7,0]
        alphabet.extend([7,8])
    a,b=rows(g),rows(h)
    assert max(n for x in range(d) for n in a[x].values())==2
    n,words=first(a,b,alphabet,2*d)
    witness=(0,1,1,1)+((2,2) if d==3 else ())
    assert witness in words
    if not extra:
        assert words==[witness]
        print("unit DAG",d,witness,full(a,witness),full(b,witness))
    return n


def without_via():
    # 2 reaches 0, and 0 reaches 4, yet 2 cannot reach 4.
    a={0:{0:0,3:2,4:1,6:1},1:{1:0,0:2,3:1,4:1,5:1,6:1},
       2:{2:0,0:1,3:1,5:1,6:2}}
    b={x:{i:v for i,v in r.items() if i!=6} for x,r in a.items()}
    n,words=first(a,b,list(range(3)),7)
    assert words==[(0,0,1,1,1,1,2)]
    print("without transitive reach",words)
    return n


if __name__=="__main__":
    total=without_via()
    for d in (2,3):
        for k in range(d+1):
            for extra in combinations(range(d),k):
                total+=trial(d,extra)
    print("checked",total)
    assert total<25000

