from route_components import components,contexts,endpoints,lifetime,reachable,valid,labels
from effect_spectrum import Budget
from transfer870 import Path,json,gc
E=Path(__file__).parent

def inputs():
    for row in map(json.loads,(E.parent/'transfer870/main.log').read_text().splitlines()):
        gc.collect()
        w=Budget()
        hard=set(map(tuple,row['F']))
        K=[(p,tuple(q),c) for p,q,c in row['K']]
        obs={j:q for j,(p,q,c) in enumerate(K)}
        patterns=[labels({i:i in ids for i in row['V']},obs) for ids in row['inputs']]
        A,C,cap=endpoints(set(row['V']),hard,obs,*patterns,w)
        groups,rules,pins=lifetime(A,C,hard,w)
        weights={i:len(g) for i,g in groups.items()}
        yield row,A,C,hard,K,cap,groups,rules,weights,pins,w

def scope(local):return sorted(set().union(*(e for _,_,e in local)))
if __name__=='__main__':
    for r,A,C,H,K,cap,G,rules,W,pins,w in inputs():
        print(r['key'],cap,[(len(b),[(len(scope(c)),len(c)) for c in contexts(b,rules,w)]) for b in components(W,rules,w) if sum(W[i] for i in b)>cap])
