from fixed888 import *
from effect_spectrum import formula
from route_components import closure
E=Path(__file__).parent
for z,_,_,_,_,a,b in specs():
    if z['key'] not in [48,16]:continue
    route,K=prepare(z,Budget())
    for x in [route.start,route.end]:
        w=Budget()
        raw,pay,flags=formula(x,pins(x),route.rows,{},K,w)
        rows,V,f,rep=closure(raw,pay|set(flags),w)
        S={abs(rep[i]) for i in flags if i in rep}
        cost=Counter(rep[i] for i in pay if i in rep)
        g,parts=partition(V,rows,w)
        freq=Counter(i for c in rows for i in c)
        print(z['key'],len(V),len(S),len(rows),len(parts),[(len(q),len(q-S)) for q in parts[:6]])
        print('arity',sorted(Counter((len(c),sum(abs(i) in S for i in c)) for c in rows).items()))
        print('hidden',Counter((min(4,len(g[i])),abs(cost[i]-cost[-i]),bool(freq[i]*freq[-i])) for i in V-S))
        print('top',sorted([(len(g[i]),i,i in S,len(g[i]&S),freq[i],freq[-i]) for i in V],reverse=True)[:20])
