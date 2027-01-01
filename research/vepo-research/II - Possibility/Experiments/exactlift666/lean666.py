from sample666 import *
def kernel(V,x,D,U,seen,history,rep,M,w):
    y={i:x[i] for i in seen&V}
    for j,r in D.items():
        i=M[2*j][0]
        if i in seen and i not in y:
            w.charge('boundary',len(r))
            y[i]=all(holds(x,t) for t in r)
    assert y.keys()==seen
    for i,pos,neg in reversed(history):
        y[i]=x[i]
        for row in neg if y[i] else pos:
            w.charge('read',len(row))
            if not valid(y,[row]):
                y[i]=not y[i]
                break
    return {i:holds(y,rep[i]) for i in V}
def audit():
    rows=[json.loads(l[7:]) for l in Path(__file__).with_name("sample.log").read_text().splitlines() if l.startswith("sample ")]
    data=facts()
    allcost=Counter()
    for p,V,B,T,D in trials():
        guard=augmented(B,data[p])
        doc=quotient(p,V,guard,T,D)
        U,F,M,seen,rep,H,R,_=doc
        stats=Work()
        for pair,j,integer,r,_ in rows:
            if tuple(pair)!=p:continue
            x={i:bool(int(integer,16)>>i&1) for i in V}
            assert valid(x,guard)
            if valid(x,T):continue
            w=Work()
            y=kernel(V,x,D,U,seen,H,rep,M,w)
            assert y==restore(V,x,D,doc,True,Work()) and valid(y,B|T)
            assert r[6]==w["read"]
            w["guard"]=sum(map(len,guard))
            w["map"]=len(V)
            w["test"]=sum(map(len,T))
            w["final"]=sum(map(len,B|T))+2*sum(map(len,D.values()))
            w['redundant']=sum(map(len,R))
            stats.update(w)
        allcost.update(stats)
        print("cost",p,dict(stats))
    print("all",dict(allcost))
if __name__=='__main__':audit()
