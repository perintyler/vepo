from effect_spectrum import *
from main711 import data
import gc

def inspect(name):
    args=data(name)
    w=Budget()
    rows,pay,flags=formula(*args,w)
    small,vis,fixed,expand=reduce_formula(rows,set(flags),w)
    signs={j:expand[i] for i,j in flags.items() if i in expand}
    price=Counter(expand[i] for i in pay if i in expand)
    return args,small,vis,signs,price,w

def local(name):
    args,small,vis,signs,price,w=inspect(name)
    i,j=signs[1459],signs[1464]
    core={abs(i),abs(j)}
    rows=sorted(sorted(q) for q in small if any(abs(t) in core for t in q))
    print('formula',name,len(small),len(vis),i,j,dict(w))
    print('incident',rows)
    adjacent={abs(t) for q in rows for t in q}
    print('hidden',sorted(adjacent-vis))
    print('labels',sorted((k,v) for k,v in signs.items() if abs(v) in adjacent))
    print('price',[(u,price[u],price[-u]) for u in sorted(adjacent)])
    for s in sorted(adjacent-vis):
        touch=sorted(sorted(q) for q in small if s in q or -s in q)
        print('hidden rows',s,len(touch),touch[:25])

if __name__=='__main__':
    for n in ['double','greedy']:local(n)
