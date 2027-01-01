from pathlib import Path
import json
total=[]
for line in Path(__file__).with_name("first.log").read_text().splitlines():
    if not line.startswith("graph"):continue
    _,t,s=line.split()
    Q,A=json.loads(s)
    def union(R):
        u=0
        for v in R:u|=v
        return u
    unstable=union(a^b for a,b,*_ in A)
    missed=sum(((a^b)&~(l^h)).bit_count() for a,b,l,h,*_ in A)
    row=[len(Q),union(r[0] for r in A).bit_count(),unstable.bit_count(),sum(a!=b for a,b,*_ in A),sum((a^b).bit_count() for a,b,*_ in A),missed,sum((upper^a).bit_count() for a,b,l,h,upper,lower,w in A),sum((lower^b).bit_count() for a,b,l,h,upper,lower,w in A)]
    print(t,*row)
    total.append(row)
print("sum",*map(sum,zip(*total)))
