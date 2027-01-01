"""Read Lean fee tables, then check each path realization by independent BFS."""
from ast import literal_eval
from itertools import combinations_with_replacement
from historycaps_lift_control import winner
from historycover_controls import execute
from range_order_control import answer


def rows(where,words):
    src="""def readFees (w : Word) : IO Unit := do
  IO.println (center w)
  for x in w.eraseDups do
    IO.println (x,(center w,base w) :: (w.eraseDups.flatMap fun i =>
      [true,false].map fun b => (rival w i b,fee w i b x)))
#eval do
"""
    lines=iter(map(literal_eval,execute(where,src+"".join(f"  readFees {v}\n" for v in words))))
    for w in words:
        c=next(lines)
        h={}
        for x in dict.fromkeys(w):
            y,ds=next(lines)
            assert y==x and len(set(i for i,t in ds))==1+2*len(set(w))
            assert ds[0]==(c,len(w)+1) and all(i>c and t>0 for i,t in ds[1:])
            h[x]={x:0}|dict(ds)
        g={x:{i:t for i,t in d.items() if i!=c} for x,d in h.items()}
        yield c,h,g
    assert not list(lines)


def paths(h):
    nxt=1+max(max(d) for d in h.values())
    edges=[]
    for x,d in h.items():
        for y,n in d.items():
            if x==y:
                continue
            chain=[x]+list(range(nxt,nxt+n-1))+[y]
            nxt+=n-1
            edges.extend(zip(chain,chain[1:]))
    return edges


def ratio(v,w):
    return all(len(w)*v.count(i)==len(v)*w.count(i) for i in set(v)|set(w))


def run(where,build=False):
    words=[[0,0,1],[2,0,2,1],[0,1,2],[3,5,5,5]]
    tests=hits=0
    for w,(c,h,g) in zip(words,rows(where,words),strict=True):
        hi,lo=paths(h),paths(g)
        for k in range(2,9):
            for v in combinations_with_replacement(sorted(h),k):
                x,y=winner(h,v),winner(g,v)
                assert answer(hi,v)==x and answer(lo,v)==y
                assert (x!=y)==ratio(v,w)==(x[1]==c)
                tests+=1
                hits+=x!=y
        # Keeping only the plus rival for one coordinate misses a deviation.
        i=w[0]
        other=next(j for j in w if j!=i)
        alt=[i]*len(w)+[other]
        assert not ratio(alt,w)
        one=c+1+2*i+1
        partial={x:{j:d[j] for j in [x,c,one]} for x,d in h.items()}
        assert winner(partial,alt)[1]==c!=winner(h,alt)[1]
    print(tests,"word and graph checks,",hits,"exact proportion hits")
