"""Compute nondominated budget pairs by direct intersection of response classes."""
from historybranchjoint_one_control import bags
from historybranchjoint_pair_control import joint,model


def frontier(n,order,graphs):
    masks={}
    for w in bags(n,2*n+1):
        z=[order[x] for x in w]
        rows=[joint(h,z) for h in graphs]
        for j in (0,1,2):
            out=rows if j==0 else [v[j] for v in rows]
            for s,r in enumerate(out):
                keep=sum(1<<t for t,x in enumerate(out) if x==r)
                masks.setdefault((j,s),{}).setdefault(keep,len(w))
    for (j,s),prices in masks.items():
        cap=2*n+1
        states={(1<<len(graphs))-1:0}
        for q in range(n+2):
            yield j,s,q,states.get(1<<s,cap+1)
            more=dict(states)
            for left,c in states.items():
                for keep,p in prices.items():
                    if c+p<=cap and left&keep!=left:
                        key=left&keep
                        more[key]=min(c+p,more.get(key,cap+1))
            states=more


def expected(n,j,s,q):
    k=s.bit_count()
    bill=n+k+(k<n)
    price=(k+(k<n)) if j==2 else (k>0)+(k<n)
    if q>=price:
        return bill
    return 2*n+1 if j==0 and k==1 and q==1 else 2*n+2


def run(where,build=False):
    count=0
    for n in range(4):
        for j,s,q,b in frontier(n,list(range(n+4)),[model(n,t) for t in range(2**n)]):
            assert b==expected(n,j,s,q)
            count+=1
    print(count,"bounded optimal costs from response partitions")
