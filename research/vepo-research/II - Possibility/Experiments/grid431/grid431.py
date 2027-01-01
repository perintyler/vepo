from sparse431 import *
def shuffle(ts,a,b,x):
    W=Work()
    ss={n:Score(t,W) for n,t in ts.items()}
    score,h,x=optimize(ss,x,[],a,b,W,3000)
    peaks=[h]
    r=Random(431)
    for _ in range(40):
        p,q=[],[]
        for s in x:r.choice((p,q)).append(s)
        new,h,x=optimize(ss,p,q,a,b,W,h)
        assert new<=score
        score=new
        peaks.append(h)
    print("path",peaks,dict(W),flush=True)
    return score,h,x
def get(name):
    data=(Path(__file__).parent.parent/name/'main.log').read_text()
    return [s.encode() for s in json.loads(data.split("witness ")[-1].splitlines()[0])]
def main():
    ts,order,L=load()
    parts=[per_length(t,L) for t in ts.values()]
    W=Work()
    U=balanced(parts,W)
    a,b=[h[0][0] for h in U],[h[-1][1] for h in U]
    _,h,x=min(shuffle(ts,a,b,s) for s in [order,get("beam430")])
    assert sorted(x)==sorted(order)
    V=prefixes(ts,x,L)
    assert max(max(z[0][0]-u,z[-1][1]-v) for z,u,v in zip(V,a,b))==h
    print("work",dict(L),dict(W))
    compare(V,U)
    print("witness",json.dumps([s.decode() for s in x]))
if __name__=="__main__":main()
