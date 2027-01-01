"""Take the Lean fee table, insert a single directed visible route and use direct rows."""
from itertools import product
from historycover_gap_control import rows,winner,ratio
from historydirect_controls import execute


def examples(where,words):
    fees=execute(where,"".join(f"#eval toll {w}\n" for w in words))
    for w,(center,h,g),fee in zip(words,rows(where,words),fees,strict=True):
        x,y=list(dict.fromkeys(w))[:2]
        assert int(fee)==len(w)*(len(w)+1)+1
        h[x][y]=g[x][y]=int(fee)
        yield w,center,h,g


def observe(h,w):
    top=[x for x in dict.fromkeys(w) if all(y==x or x not in h[y] for y in w)]
    def pick(v):
        z=winner(h,v) if len(v)>=2 else None
        return z[1] if z is not None else None
    return top,pick(w),pick(top)


def run(where,build=False):
    total=hits=0
    for w,c,h,g in examples(where,[[0,1],[1,0,1],[2,1,0],[1,2,2,0]]):
        assert winner(h,w)==(len(w)*(len(w)+1),c) and winner(g,w)[1]!=c
        for n in range(2,7):
            for v in product(h,repeat=n):
                assert (winner(h,v)!=winner(g,v))==ratio(v,w)
                total+=1
                hits+=int(ratio(v,w))
    print(total,"row comparisons,",hits,"proportional switches")
