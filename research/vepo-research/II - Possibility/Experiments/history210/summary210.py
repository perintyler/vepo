from pathlib import Path
import json
from collections import Counter
C=Counter()
for row in Path(__file__).with_name("pass.log").read_text().splitlines():
    t=row[:3]; r=json.loads(row[4:])
    print(t,end=" ")
    for j,(n,a,b,s,u,v)in enumerate(r['controls']):
        print("%.2f %.2f..%.2f"%(s/n,100*u/n,100*(u+v)/n),end=" ")
        C[j]+=s/n
        C["min"+str(j)]+=a
        C["max"+str(j)]+=b
    for j,(l,*_)in enumerate(r["plans"]):C["plan"+str(j)]+=l
    C["hindsight"]+=min(p[0]for p in r["plans"][:2])
    C["literal"]+=r['after'][0][1]
    C["legal"]+=r["controls"][0][0]
    C["u"]+=r["ops"][0];C["p"]+=r["ops"][1]
    print()
print(C)
