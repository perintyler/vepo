from candidates import corpus
from order_portfolio import optimize, check
import json
for tag,f,L in corpus():
    names=list(range(f.n))
    row=optimize(names,f.a,f.b)
    print(tag,row["status"],row.get("method"),row.get("total"),row.get("lower"),row.get("upper"),row.get("attempts"),row["work"],row["construction"]['work'],flush=True)
    if row["status"]=="certified":
        assert row["plan"]["upper"]==L
        r=check(names,f.a,f.b,json.loads(json.dumps(row)))
        print("replay",r["work"],flush=True)
