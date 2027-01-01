from cert406 import *

def assess(D,C,t,b):
    R={x:w for x,w in C.items() if x not in D}
    order={d:positive_order(t,d) for d in D}
    cost=sum(walk(t,x)[0]*w for x,w in R.items())
    lb=bound(D,R,order,b)
    simple,one=branch(D,R,order,b)
    assert max(lb+[simple,one])<=cost
    return (sum(R.values()),*lb,simple,one,cost)
def real(root):
    names,pre=assemble(root)
    d=dictionary(names)
    for label,p in profiles(root,names):
        if not label.endswith("quotes"):
            continue
        buckets,stats=samples(d,p)
        t,c=train(d,buckets,0)
        b=Budget()
        rows=[assess(D,buckets[k],t[k],b) for k,D in d.items()]
        print(label,"total",list(map(sum,zip(*rows))),"tight",[sum(r[j]==r[-1] for r in rows) for j in range(len(rows[0]))])
        print("charges",dict(b))
        print("gaps",[(k,v) for k,v in zip(d,rows) if max(v[:-1])<v[-1]])
if __name__=="__main__":
    real(sys.argv[1])
