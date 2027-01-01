from solve881 import *
from route_components import components,contexts,lifetime
from route_image import Image
from streams866 import measure,layouts,toggle
E=Path(__file__).parent

def specs():
    pair={(r['key'],r['kind']):r for r in map(json.loads,(E.parent/'buffer881/main.log').read_text().splitlines())}
    for z in map(json.loads,(E.parent/'buffer881/data.log').read_text().splitlines()):
        x,y,H,K=args(z)
        table,r=[pair[z['key'],k] for k in ('table','symbolic')]
        A,C=[{i:i in r[k] for i in x} for k in ('start','endbits')]
        yield z,A,C,H,K,table,r

def groups(A,C,H,cap,w):
    G,rules,pins=lifetime(A,C,H,w)
    W={i:len(g) for i,g in G.items()}
    jobs=[]
    for block in components(W,rules,w):
        if sum(W[i] for i in block)<=cap:continue
        for j,local in zip((1,-1),contexts(block,rules,w)):
            ext=sorted(set().union(*(q for _,_,q in local)))
            jobs.append((j,sorted(block),local,ext))
    return G,rules,W,pins,jobs

def forecast(A,K,steps,w):
    def walk(x):
        yield x,layouts(x,K,w)[0]
        for g in steps:
            x=toggle(x,g)
            yield x,layouts(x,K,w)[0]
    return measure(walk(A),K,w)

if __name__=='__main__':
    for z,A,C,H,K,a,r in specs():
        w=Budget()
        G,_,W,pins,jobs=groups(A,C,H,r['peak'],w)
        out=dict(key=z['key'],work=w,jobs=[(s,len(b),len(e),len(l)) for s,b,l,e in jobs])
        for p in (a,r):
            if 'steps' in p:out[p['kind']]=forecast(A,K,p['steps'],w)
        print(json.dumps(out,sort_keys=True))
